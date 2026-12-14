# 온디바이스 LLM의 자원 한계 분석: KV Cache 저장·복원 vs 재계산

SK하이닉스 기업 수요 과제 「Linux 환경 On-Device AI 워크로드 분석」 · AI P-실무프로젝트 · 2026.09 ~ 2026.12

## 한 줄 결론

**휴대폰처럼 CPU가 약하고, 메모리가 부족하고, 저장장치가 느린 온디바이스 환경에서도 대화를 다시 계산하는 것보다 KV Cache를 저장했다가 복원하는 편이 빨랐다.**
CPU가 약할수록 이득이 커졌고(76 → 709배), 메모리를 40%까지 줄여도 최소 7.5배 빨랐으며, 저장장치가 14MB/s 아래로 느려질 때만 손해였다.

## 왜 온디바이스인가

휴대폰·엣지 기기에서 LLM을 직접 돌리면 서버와 달리 세 가지 자원이 모두 빠듯하다.

| 온디바이스의 한계 | 무엇이 문제인가 |
| --- | --- |
| **약한 CPU** | 지난 대화를 다시 처리(Prefill)하는 데 오래 걸려 첫 응답이 늦어진다 |
| **부족한 메모리** | 다른 앱과 메모리를 나눠 쓰므로 KV Cache(4,096토큰이면 Llama 1B 기준 약 134MB)를 계속 들고 있기 어렵다 |
| **느린 저장장치** | KV Cache를 저장해 두면 메모리는 아끼지만, microSD·저가 eMMC처럼 느린 저장장치에서는 읽기 시간이 커진다 |

그래서 **"KV Cache를 버리고 다시 계산할 것인가, 저장해 두었다가 복원할 것인가"** 의 답은 기기마다 달라진다. 이 프로젝트는 세 자원을 하나씩 휴대폰 수준으로 낮추면서 그 경계를 찾았다. 대화 길이는 실제 온디바이스 모델의 세션 한도(Apple 온디바이스 모델 4,096토큰)에 맞췄다.

## 한계별 결과

최종 결과보고서(2026.12) 기준. Qwen2.5-0.5B·Llama-3.2-1B, 4,096토큰, cold 복원(캐시를 비운 뒤 저장장치에서 읽기), 조건당 5회 반복.

### 1. 약한 CPU: CPU가 약할수록 복원이 더 유리하다

코어 1~8개 × 클럭 0.8~3.6GHz, 23조건.

![CPU 성능에 따른 재계산·복원 시간과 배율](docs/figures/cpu_recompute_vs_restore.png)

<sub>재계산은 CPU 성능에 비례해 10.9초 → 354.5초로 느려졌지만 복원은 0.14초 → 0.50초에 그쳐, 복원 이득이 76배 → 709배로 커졌다.</sub>

![복원 시간 구성](docs/figures/cpu_restore_breakdown.png)

<sub>복원 시간 중 SSD에서 KV Cache를 읽는 시간(약 120ms)은 CPU와 무관하다. CPU 영향을 받는 것은 복원 직후 마지막 토큰 1개 계산뿐이다.</sub>

### 2. 부족한 메모리: 40%까지 줄여도 복원이 빠르다

메모리 상한을 모델별 필요량의 100 → 40%로 낮춤, swap 없음(D1)·디스크 swap(D2), 18조건.

![메모리 상한별 복원 이득과 복원 시간](docs/figures/memory_swap_d1_d2.png)

<sub>모든 조건에서 복원이 재계산보다 빨랐다(최소 7.5배). swap이 없으면 지울 수 없는 메모리(anon)보다 상한이 작아지는 순간 강제 종료(OOM)됐고(Llama 55%·40%), swap은 70%에서는 이득, 55% 이하에서는 스레싱을 일으켰다.</sub>

![메모리 상한별 복원 시간 (RAW vs LZ4)](docs/figures/memory_d4_latency.png)

<sub>768MiB 이상에서는 안정적이다가 512MiB 이하에서 모델 가중치가 메모리에서 밀려나 복원이 5.4~7.9배 느려졌다. 그래도 재계산보다 13.6배 이상 빨랐다.</sub>

### 3. 느린 저장장치: 14MB/s 아래부터 손해

읽기·쓰기 속도 상한 160 → 5MB/s, 읽기만·쓰기만·동시 제한, 21조건.

![저장·복원 시간 독립성과 본전 재사용 횟수](docs/figures/storage_speed_breakeven.png)

<sub>저장·복원 시간은 저장장치 속도에 정확히 반비례했다(R² ≥ 0.9999). 읽기·쓰기를 동시에 제한하면 10MB/s부터 1회 재사용으로는 손해이고, 5MB/s에서는 본전까지 27.2회 재사용이 필요하다.</sub>

### 4. 압축으로 보완할 수 있을까

KV Cache는 LZ4로 압축해도 크기가 약 1.3%만 줄어, 극저속(5MB/s)을 빼면 모든 조건에서 RAW가 빨랐다. → **기기에서는 RAW 저장이 기본.**

## 기기 등급별 판단 기준

저장장치 실험에서 도출한 실무 기준이다.

| 저장장치 수준 | 예시 | 판단 |
| --- | --- | --- |
| 읽기·쓰기 14MB/s 이상 | SSD, eMMC, 라즈베리파이 microSD(40/20MB/s) | **적극 저장**: 1회 재사용만으로 이득 |
| 약 10MB/s | 저가 microSD, USB 2.0 | **조건부 저장**: 2회 이상 재사용이 보장될 때만 |
| 5MB/s 이하 | 극저속 저장장치 | **저장 비권장**: 매번 재계산 |

CPU가 약할수록 재계산이 비싸지므로, 실제 기기에서는 위 경계보다 더 느린 저장장치에서도 저장이 유리해진다.

## 실험 환경: 온디바이스 제약 재현

휴대폰을 직접 쓰는 대신, 한 대의 Linux 장비에서 CPU·메모리·저장장치를 각각 휴대폰 수준으로 제한해 변수를 하나씩 통제했다.

| 항목 | 내용 |
| --- | --- |
| 장비 | Intel i7-9700K 8코어(터보 끔, 3.6GHz 고정) · 32GB · 실험 전용 SATA SSD(Samsung 840 PRO) · Ubuntu 26.04.1 LTS |
| 추론 엔진 / 모델 | llama.cpp `85cc432e2` (CPU 빌드, llama-server) · Qwen2.5-0.5B-Instruct, Llama-3.2-1B-Instruct (GGUF Q4_K_M) |
| 약한 CPU 재현 | `taskset`으로 코어 수 제한 + 최대 클럭 고정(0.8~3.6GHz) |
| 부족한 메모리 재현 | cgroup v2(`systemd-run --scope`)로 메모리 상한·swap 설정 |
| 느린 저장장치 재현 | cgroup v2 `io.max`로 읽기·쓰기 속도 상한 설정 |
| 자동화 | 조건 파일(JSON)을 push하면 GitHub Actions(self-hosted runner)가 실험을 실행하고 결과를 업로드 |
| 관측 | 구간별 메모리·PSI·swap·OOM을 Prometheus로 수집, Grafana 대시보드로 확인 ([`monitoring/`](monitoring/README.md)) |

## 팀과 역할

최종 결과보고서의 역할 분담이다.

| 이름 | 역할 | 관련 결과 |
| --- | --- | --- |
| 배재성 | SSD I/O 자원 분석 실험, 라즈베리파이 관리 | [`docs/results/phase_rwspeed/`](docs/results/phase_rwspeed/REPORT.md) |
| 이준호 | CPU 자원 분석 실험, 벤치마크 자동화 환경 구축 | [`docs/results/phase_cpu/`](docs/results/phase_cpu/REPORT.md) |
| 임현지 | SSD I/O 자원 분석 실험, 발표 진행 | [`docs/results/phase_rwspeed/`](docs/results/phase_rwspeed/KV_Cache_Restore_Experiment.md) |
| 정유진 | Memory 자원 분석 실험, 시각화 결과물 도출 | [`configs/memory/`](configs/memory/) · [`monitoring/`](monitoring/README.md) · [`docs/results/phase2/`](docs/results/phase2/REPORT.md) |
| 조유진 | Memory 자원 분석 실험, 프로젝트 총괄 | [`docs/results/phase_memory/`](docs/results/phase_memory/README.md) |

기업 멘토: SK하이닉스 (대면 멘토링 2회, 이메일 피드백)

## 저장소 구조

```
configs/            조건 파일 (phase2 = 2차 실험, phase_cpu, phase_rwspeed, memory)
scripts/            run_bench.py(측정) · run_sweep.py(일괄 실행) · analyze/plot_results.py(분석)
                    cgmem.py · kvb_exporter.py(메모리 지표 수집)
monitoring/         Prometheus · Grafana · systemd 설정
docs/results/       자원별 보고서와 그래프 (phase2, phase_cpu, phase_rwspeed, phase_memory)
docs/figures/       README 그래프 (최종 결과보고서 수록본)
docs/               SETUP(환경 구성) · CONFIG_GUIDE · EXPERIMENTS · OPERATIONS(팀 운영)
.github/workflows/  kv-bench(실험 실행) · conditions-doc(조건 목록 자동 생성)
```
