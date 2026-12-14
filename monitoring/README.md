# 메모리 관측 대시보드 (M5-①)

M1 메모리 실험 중 llama-server의 메모리·PSI·swap·OOM을 1초 간격으로 기록하고 Grafana로 본다.

```
run_bench.py ──(현재 구간)──▶ ~/aiwork/results/.kvb_state.json
                                    │
llama-server cgroup ──(memory.*)──▶ kvb_exporter.py :9101 ──▶ Prometheus :9090 ──▶ Grafana :3000
```

- CSV(결과 숫자, 밀리초 정밀도)는 그대로 run_bench.py가 남긴다. 대시보드는 **과정(시간축)** 을 보여 주는 용도.
- 세 서비스 모두 `127.0.0.1`에서만 열린다. 관리자 권한 없이 사용자 폴더에 설치된다.
- 수집기는 `systemd --user` 서비스로 돌아서 **실험 cgroup(systemd-run scope) 밖**에 있다. 메모리 상한에 포함되지 않는다.

## 설치 (한 번)

```bash
cd ~/aiwork/P-project
bash monitoring/setup.sh
```

마지막에 `exporter OK`, `prometheus OK`, `grafana OK`가 나오면 끝.

## Mac에서 보기

```bash
ssh -N -L 3000:127.0.0.1:3000 ondevice-ai@100.97.58.124
```
브라우저에서 `http://localhost:3000` → 처음 로그인 `admin / admin` (바로 변경) → 대시보드 **KV Bench · 메모리 압박 (M1)**.

## 패널

| 패널 | 보는 것 |
| --- | --- |
| 현재 실험 | 단계·조건·모델·토큰·반복 |
| 구간 | prefill / save / reference / evict / restore / resume |
| 메모리 사용량 vs 상한 | `memory.current`, `memory.max`, anon(KV·재배열 버퍼), file(모델 파일), swap |
| PSI | 메모리 부족으로 멈춘 시간 비율. some = 일부, full = 전부(스래싱) |
| swap 입출력 | 시스템 전체 swap in/out (디스크·zram 공통) |
| 페이지 다시 읽기 | major fault, swap에서 복귀, 모델 파일 다시 읽기 |
| 상한 도달·OOM | `memory.events`의 max, high, oom, oom_kill |
| 관측 도구 부하 | 수집기 메모리·CPU·수집 시간 (보고서용) |

## CSV에 추가된 열 (run_bench.py)

| 열 | 뜻 |
| --- | --- |
| `prefill_psi_some_pct`, `prefill_psi_full_pct` | 재계산 구간 동안 PSI(%) |
| `prefill_swapin_mb`, `prefill_swapout_mb` | 재계산 구간 swap 입출력(MB) |
| `prefill_majfault`, `prefill_refault_anon` | 재계산 구간 다시 읽기 횟수 |
| `restore_*` | 같은 값, 복원 + 이어서 처리 구간 |
| `mem_peak_mb`, `mem_swap_mb` | cgroup 최대 사용량, 구간 끝 swap 양 |
| `high_events`, `oom_kill` | 구간 중 상한 도달, 강제 종료 |

메모리 상한으로 서버가 강제 종료되면 run_sweep.py가 상태를 `oom`으로 기록하고 다음 조건으로 넘어간다.

## 관측 영향 확인 (M1 전에 한 번)

같은 조건을 수집기 켜고/끄고 돌려 재계산·복원 시간 차이를 기록한다.

```bash
systemctl --user stop kvb-exporter     # 끔
~/aiwork/venv/bin/python scripts/run_bench.py --model llama --lengths 4096 --repeats 5 \
  --storage raw --cache cold --out ~/aiwork/results/phase3/overhead/off
systemctl --user start kvb-exporter    # 켬
~/aiwork/venv/bin/python scripts/run_bench.py --model llama --lengths 4096 --repeats 5 \
  --storage raw --cache cold --out ~/aiwork/results/phase3/overhead/on
```

## 관리

```bash
systemctl --user status kvb-exporter kvb-prometheus kvb-grafana
journalctl --user -u kvb-exporter -n 50
curl -s 127.0.0.1:9101/metrics | head        # 수집기 출력 직접 보기
~/aiwork/venv/bin/python scripts/cgmem.py   # 실행 중인 llama-server의 cgroup 값 한 번 출력
bash monitoring/setup.sh --uninstall         # 서비스 삭제 (데이터는 남김)
```

데이터: `~/aiwork/monitoring/prometheus-data` (180일 보관), `~/aiwork/monitoring/grafana-data`.
