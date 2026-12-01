#!/usr/bin/env python3
"""
cgroup v2 메모리 상태 읽기 (run_bench.py와 kvb_exporter.py가 같이 씀).

같은 함수로 읽어야 CSV 숫자와 Grafana 숫자가 서로 어긋나지 않는다.
표준 라이브러리만 사용한다.

읽는 파일 (llama-server가 들어 있는 systemd-run scope 디렉터리 기준)
  memory.current        현재 사용량 (byte)
  memory.peak           시작 이후 최대 사용량 (byte, 커널 5.19+)
  memory.max            절대 상한. 넘으면 OOM
  memory.swap.current   swap으로 밀려난 양 (byte)
  memory.pressure       PSI. 메모리 부족으로 멈춰 있던 누적 시간 (us)
  memory.events         OOM, 상한 도달 횟수 등 누적 횟수
  memory.stat           anon / file / pgmajfault / workingset_refault_anon 등
시스템 전체 값
  /proc/vmstat          pswpin, pswpout (swap 장치와 오간 페이지 수, 디스크·zram 공통)
  /proc/pressure/memory 시스템 전체 PSI
"""

from pathlib import Path

CGROUP_ROOT = Path("/sys/fs/cgroup")
PAGE = 4096

# memory.stat 중 기록할 항목 (없으면 건너뜀. 커널 버전마다 항목이 조금씩 다름)
STAT_KEYS = (
    "anon", "file", "file_mapped", "shmem", "swapcached",
    "pgfault", "pgmajfault",                       # 누적 횟수: majfault = 디스크/swap에서 다시 읽음
    "workingset_refault_anon", "workingset_refault_file",  # swap/파일에서 다시 불러온 페이지
    "pgscan", "pgsteal",                           # 회수 시도·성공 페이지
    "zswpin", "zswpout",
)
EVENT_KEYS = ("low", "high", "max", "oom", "oom_kill", "oom_group_kill")


def _read(path):
    try:
        return Path(path).read_text().strip()
    except (OSError, UnicodeDecodeError):
        return ""


def _int(s):
    s = s.strip()
    if s == "max":
        return None          # 상한 없음
    try:
        return int(s)
    except ValueError:
        return None


def parse_psi(text):
    """'some avg10=0.00 avg60=0.00 avg300=0.00 total=123' 형식.
    반환: {'some_total_us': int, 'some_avg10': float, 'full_total_us': ..., 'full_avg10': ...}"""
    out = {}
    for line in text.splitlines():
        parts = line.split()
        if not parts or parts[0] not in ("some", "full"):
            continue
        kind = parts[0]
        for kv in parts[1:]:
            k, _, v = kv.partition("=")
            if k == "total":
                out[f"{kind}_total_us"] = int(v)
            elif k == "avg10":
                out[f"{kind}_avg10"] = float(v)
    return out


def parse_flat(text, keys=None):
    """'key value' 줄 형식 (memory.stat, memory.events, /proc/vmstat)."""
    out = {}
    for line in text.splitlines():
        parts = line.split()
        if len(parts) != 2:
            continue
        k, v = parts
        if keys is None or k in keys:
            try:
                out[k] = int(v)
            except ValueError:
                pass
    return out


def pid_cgroup(pid):
    """프로세스가 속한 cgroup v2 디렉터리."""
    for line in _read(f"/proc/{pid}/cgroup").splitlines():
        if line.startswith("0::"):
            return CGROUP_ROOT / line[3:].lstrip("/")
    return None


def find_pids(comm_prefix="llama-server"):
    """이름이 comm_prefix로 시작하는 프로세스 PID 목록."""
    pids = []
    for d in Path("/proc").iterdir():
        if d.name.isdigit() and _read(d / "comm").startswith(comm_prefix):
            pids.append(int(d.name))
    return sorted(pids)


def read_cgroup(cg):
    """cgroup 하나의 메모리 상태. 값이 없는 항목은 넣지 않는다."""
    cg = Path(cg)
    snap = {}
    for name, key in (("memory.current", "current_bytes"), ("memory.peak", "peak_bytes"),
                      ("memory.max", "max_bytes"), ("memory.high", "high_bytes"),
                      ("memory.swap.current", "swap_bytes"), ("memory.swap.max", "swap_max_bytes")):
        v = _int(_read(cg / name)) if (cg / name).exists() else None
        if v is not None:
            snap[key] = v
    snap.update({f"psi_{k}": v for k, v in parse_psi(_read(cg / "memory.pressure")).items()})
    snap.update({f"event_{k}": v for k, v in parse_flat(_read(cg / "memory.events"), EVENT_KEYS).items()})
    snap.update({f"stat_{k}": v for k, v in parse_flat(_read(cg / "memory.stat"), STAT_KEYS).items()})
    return snap


def read_system():
    """시스템 전체 swap 입출력(페이지 수)과 PSI."""
    snap = {f"vm_{k}": v for k, v in parse_flat(_read("/proc/vmstat"), ("pswpin", "pswpout")).items()}
    snap.update({f"sys_psi_{k}": v for k, v in parse_psi(_read("/proc/pressure/memory")).items()})
    return snap


def snapshot(cg=None):
    """측정 구간 앞뒤에 찍는 스냅숏 (cgroup + 시스템)."""
    s = read_system()
    if cg:
        s.update(read_cgroup(cg))
    return s


# 구간 차이를 낼 누적값 (나머지는 순간값이라 '구간 끝' 값을 씀)
CUMULATIVE_PREFIX = ("psi_", "event_", "stat_pg", "stat_workingset", "stat_zswp", "vm_", "sys_psi_")


def delta(before, after, wall_s):
    """구간 [before, after] 동안의 변화량. CSV 한 줄에 넣을 값으로 정리한다.

    psi_some_pct : 구간 시간 중 메모리 부족으로 '일부' 작업이 멈춘 비율(%)
    psi_full_pct : 구간 시간 중 '모든' 작업이 멈춘 비율(%) = 스래싱 지표
    swapin_mb / swapout_mb : 시스템 전체 swap 입출력 (실험 중에는 llama-server만 압박받음)
    majfault     : 디스크나 swap에서 다시 읽어 온 횟수
    oom_kill     : 구간 중 강제 종료 횟수
    """
    d = {}
    us = max(wall_s, 1e-9) * 1e6
    for kind in ("some", "full"):
        k = f"psi_{kind}_total_us"
        if k in before and k in after:
            d[f"psi_{kind}_pct"] = round(100.0 * (after[k] - before[k]) / us, 2)
    for src, dst, scale in (("vm_pswpin", "swapin_mb", PAGE / 2**20),
                            ("vm_pswpout", "swapout_mb", PAGE / 2**20),
                            ("stat_pgmajfault", "majfault", 1),
                            ("stat_workingset_refault_anon", "refault_anon", 1),
                            ("event_high", "high_events", 1),
                            ("event_max", "max_events", 1),
                            ("event_oom_kill", "oom_kill", 1)):
        if src in before and src in after:
            v = (after[src] - before[src]) * scale
            d[dst] = round(v, 2) if isinstance(v, float) else v
    for src, dst in (("current_bytes", "mem_current_mb"), ("peak_bytes", "mem_peak_mb"),
                     ("swap_bytes", "mem_swap_mb")):
        if src in after:
            d[dst] = round(after[src] / 2**20, 1)
    return d


if __name__ == "__main__":
    # 점검용: 실행 중인 llama-server의 cgroup 값을 한 번 출력
    import json
    import sys
    pids = find_pids()
    target = sys.argv[1] if len(sys.argv) > 1 else (pid_cgroup(pids[0]) if pids else None)
    print(json.dumps({"cgroup": str(target), **snapshot(target)}, indent=2))
