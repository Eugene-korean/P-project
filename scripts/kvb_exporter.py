#!/usr/bin/env python3
"""
KV 벤치 메모리 수집기 (Prometheus exporter). 표준 라이브러리만 사용.

실행 중인 llama-server의 cgroup 메모리·PSI·swap·OOM 값과, run_bench.py가 기록하는
'지금 무슨 구간인가'(prefill / save / restore / resume / idle)를 /metrics로 내보낸다.
Prometheus가 1초마다 가져가고, Grafana가 시간축 그래프로 그린다.

  ~/aiwork/venv/bin/python scripts/kvb_exporter.py            # 127.0.0.1:9101
  curl -s 127.0.0.1:9101/metrics | head

측정 간섭을 줄이려고:
  - 실험 cgroup(systemd-run scope) 밖에서 실행한다 (상한에 포함되지 않음)
  - 요청이 올 때만 파일을 읽는다 (상주 스레드 없음)
  - 자기 자신의 메모리·CPU 사용량을 kvb_exporter_* 로 함께 내보낸다 (보고서에 영향 수치로 씀)
"""

import argparse
import json
import os
import resource
import sys
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cgmem  # noqa: E402

DEFAULT_STATE = Path(os.environ.get("KVB_STATE_FILE", Path.home() / "aiwork/results/.kvb_state.json"))
PHASES = ("idle", "warmup", "prefill", "save", "reference", "evict", "restore", "resume")
STATE_STALE_S = 30          # 상태 파일이 이보다 오래 안 바뀌면 실험이 멈춘 것으로 봄


def esc(v):
    return str(v).replace("\\", "\\\\").replace('"', '\\"').replace("\n", " ")


def labels(d):
    return "{" + ",".join(f'{k}="{esc(v)}"' for k, v in d.items()) + "}" if d else ""


class Metrics:
    """같은 이름의 값은 한곳에 모아 출력한다 (Prometheus 텍스트 형식은 이름별로 묶여 있어야 함)."""
    def __init__(self):
        self.families = {}          # name -> [header lines, sample lines]

    def add(self, name, value, lab=None, mtype="gauge", help_=""):
        if value is None:
            return
        if name not in self.families:
            head = ([f"# HELP {name} {help_}"] if help_ else []) + [f"# TYPE {name} {mtype}"]
            self.families[name] = (head, [])
        self.families[name][1].append(f"{name}{labels(lab or {})} {value}")

    def text(self):
        return "\n".join(line for head, rows in self.families.values() for line in head + rows) + "\n"


def read_state(path):
    try:
        st = json.loads(Path(path).read_text())
    except (OSError, ValueError):
        return {}
    if time.time() - float(st.get("ts", 0)) > STATE_STALE_S and st.get("phase") != "idle":
        st["phase"] = "idle"
    return st


def collect(state_path):
    t0 = time.perf_counter()
    m = Metrics()
    st = read_state(state_path)
    run = {k: st.get(k, "") for k in ("run_id", "stage", "condition", "model")}

    m.add("kvb_up", 1, help_="수집기 동작 여부")
    if st:
        m.add("kvb_run_info", 1, run, help_="현재 실험 (run_id, 단계, 조건, 모델)")
        m.add("kvb_n_tokens", st.get("n_tokens"), help_="현재 처리 길이(토큰)")
        m.add("kvb_rep", st.get("rep"), help_="현재 반복 번호")
    cur = st.get("phase", "idle")
    for ph in PHASES:
        m.add("kvb_phase", 1 if ph == cur else 0, {"phase": ph},
              help_="현재 구간 (Grafana state timeline용)")
    m.add("kvb_phase_index", PHASES.index(cur) if cur in PHASES else 0,
          help_="현재 구간 번호 0=idle 1=warmup 2=prefill 3=save 4=reference 5=evict 6=restore 7=resume")
    if st.get("res_n"):
        lab = {"model": run["model"], "condition": run["condition"]}
        m.add("kvb_result_ms", st.get("res_recompute_ms"), dict(lab, kind="recompute"),
              help_="이 조건의 평균 시간(ms). recompute = 재계산, restore = 복원(raw cold)")
        m.add("kvb_result_ms", st.get("res_restore_ms"), dict(lab, kind="restore"))
        if st.get("res_restore_ms"):
            m.add("kvb_result_speedup", round(st["res_recompute_ms"] / st["res_restore_ms"], 2), lab,
                  help_="재계산 / 복원 (몇 배 빠른가)")

    # 시스템 전체
    sysm = cgmem.read_system()
    for d, key in (("in", "vm_pswpin"), ("out", "vm_pswpout")):
        m.add("kvb_sys_swap_pages_total", sysm.get(key), {"dir": d}, "counter",
              "swap 장치와 오간 페이지 수 (디스크·zram 공통, 4 KiB)")
    for kind in ("some", "full"):
        us = sysm.get(f"sys_psi_{kind}_total_us")
        m.add("kvb_sys_psi_seconds_total", None if us is None else us / 1e6, {"kind": kind},
              "counter", "시스템 전체 메모리 PSI 누적 시간(초)")

    # llama-server cgroup (보통 하나)
    for pid in cgmem.find_pids():
        cg = cgmem.pid_cgroup(pid)
        if not cg or not cg.exists():
            continue
        s = cgmem.read_cgroup(cg)
        lab = {"model": run["model"] or "unknown", "condition": run["condition"] or "unknown",
               "cgroup": cg.name}
        m.add("kvb_cg_memory_current_bytes", s.get("current_bytes"), lab, help_="cgroup 메모리 사용량")
        m.add("kvb_cg_memory_peak_bytes", s.get("peak_bytes"), lab, help_="cgroup 최대 사용량")
        m.add("kvb_cg_memory_max_bytes", s.get("max_bytes"), lab, help_="메모리 상한 (없으면 출력 안 함)")
        m.add("kvb_cg_memory_high_bytes", s.get("high_bytes"), lab, help_="완만한 상한 (없으면 출력 안 함)")
        m.add("kvb_cg_swap_bytes", s.get("swap_bytes"), lab, help_="swap으로 밀려난 양")
        for key in ("anon", "file", "file_mapped", "swapcached"):
            m.add("kvb_cg_stat_bytes", s.get(f"stat_{key}"), dict(lab, key=key),
                  help_="memory.stat (anon = KV·재배열 버퍼, file = 모델 파일)")
        for key in ("pgmajfault", "workingset_refault_anon", "workingset_refault_file",
                    "pgscan", "pgsteal", "zswpin", "zswpout"):
            m.add("kvb_cg_stat_total", s.get(f"stat_{key}"), dict(lab, key=key), "counter",
                  "memory.stat 누적 횟수")
        for kind in ("some", "full"):
            us = s.get(f"psi_{kind}_total_us")
            m.add("kvb_cg_psi_seconds_total", None if us is None else us / 1e6,
                  dict(lab, kind=kind), "counter", "메모리 부족으로 멈춘 누적 시간(초)")
            m.add("kvb_cg_psi_avg10", s.get(f"psi_{kind}_avg10"), dict(lab, kind=kind),
                  help_="최근 10초 PSI(%)")
        for ev in cgmem.EVENT_KEYS:
            m.add("kvb_cg_events_total", s.get(f"event_{ev}"), dict(lab, event=ev), "counter",
                  "memory.events 누적 횟수 (oom_kill = 강제 종료)")

    # 수집기 자신의 비용 (관측 영향 보고용)
    ru = resource.getrusage(resource.RUSAGE_SELF)
    m.add("kvb_exporter_maxrss_bytes", ru.ru_maxrss * 1024, help_="수집기 최대 메모리")
    m.add("kvb_exporter_cpu_seconds_total", round(ru.ru_utime + ru.ru_stime, 4), mtype="counter",
          help_="수집기 누적 CPU 시간")
    m.add("kvb_exporter_scrape_seconds", round(time.perf_counter() - t0, 6), help_="한 번 수집에 걸린 시간")
    return m.text()


def make_handler(state_path):
    class H(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path.split("?")[0] != "/metrics":
                self.send_response(404)
                self.end_headers()
                return
            body = collect(state_path).encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; version=0.0.4; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *a):
            pass
    return H


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--host", default="127.0.0.1", help="외부에 열지 않음 (기본 127.0.0.1)")
    p.add_argument("--port", type=int, default=9101)
    p.add_argument("--state-file", default=str(DEFAULT_STATE), help="run_bench.py가 쓰는 현재 구간 파일")
    p.add_argument("--once", action="store_true", help="한 번 출력하고 종료 (점검용)")
    a = p.parse_args()
    if a.once:
        sys.stdout.write(collect(a.state_file))
        return
    srv = ThreadingHTTPServer((a.host, a.port), make_handler(a.state_file))
    print(f"kvb_exporter: http://{a.host}:{a.port}/metrics (state {a.state_file})", flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
