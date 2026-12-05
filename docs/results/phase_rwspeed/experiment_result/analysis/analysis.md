# 2차 실험 분석 결과

생성: 2026-12-02 17:16 · 입력: `/home/ondevice-ai/aiwork/results/main/phase_rwspeed/20261202_1636/sweep_summary.csv`

단위: 시간 ms, 속도 MB/s(10^6 바이트), 메모리 MiB, s 바이트/토큰, r 토큰/s. "계산값"은 측정값으로 식을 계산한 것, "실측"은 측정에서 직접 읽은 것.

## 토큰당 KV 크기 s

| model | s_bytes_per_token | header_bytes | lengths |
| --- | --- | --- | --- |
| qwen | 12304.2 | 0.0 | 1 |


## 조건별 r, T0, B*, N*

| stage | condition | model | cache | status | r_fit_tok_s | B_MB_s | T0_ms | T0_source | Bstar_MB_s(계산값) | Nstar_tok(계산값) | Nstar_tok(실측 교차) | speedup_4096 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| D1 | nolimit | qwen | cold | ok |  | 397.89 |  |  |  |  | <4096 (모든 길이에서 배율>1) | 66.99 |
| D1 | read10M | qwen | cold | ok |  | 9.99 |  |  |  |  | <4096 (모든 길이에서 배율>1) | 2.15 |
| D1 | read160M | qwen | cold | ok |  | 164.3 |  |  |  |  | <4096 (모든 길이에서 배율>1) | 32.71 |
| D1 | read20M | qwen | cold | ok |  | 19.99 |  |  |  |  | <4096 (모든 길이에서 배율>1) | 4.26 |
| D1 | read40M | qwen | cold | ok |  | 40.52 |  |  |  |  | <4096 (모든 길이에서 배율>1) | 8.78 |
| D1 | read5M | qwen | cold | ok |  | 4.99 |  |  |  |  | <4096 (모든 길이에서 배율>1) | 1.08 |
| D1 | read80M | qwen | cold | ok |  | 80.83 |  |  |  |  | <4096 (모든 길이에서 배율>1) | 17.09 |
| D2 | nolimit | qwen | cold | ok |  | 497.96 |  |  |  |  | <4096 (모든 길이에서 배율>1) | 74.18 |
| D2 | write10M | qwen | cold | ok |  | 518.64 |  |  |  |  | <4096 (모든 길이에서 배율>1) | 87.12 |
| D2 | write160M | qwen | cold | ok |  | 481.09 |  |  |  |  | <4096 (모든 길이에서 배율>1) | 67.75 |
| D2 | write20M | qwen | cold | ok |  | 546.35 |  |  |  |  | <4096 (모든 길이에서 배율>1) | 84.94 |
| D2 | write40M | qwen | cold | ok |  | 545.84 |  |  |  |  | <4096 (모든 길이에서 배율>1) | 87.25 |
| D2 | write5M | qwen | cold | ok |  | 532.05 |  |  |  |  | <4096 (모든 길이에서 배율>1) | 92.64 |
| D2 | write80M | qwen | cold | ok |  | 522.22 |  |  |  |  | <4096 (모든 길이에서 배율>1) | 75.54 |
| D3 | nolimit | qwen | cold | ok |  | 506.24 |  |  |  |  | <4096 (모든 길이에서 배율>1) | 73.14 |
| D3 | rw10M | qwen | cold | ok |  | 9.98 |  |  |  |  | <4096 (모든 길이에서 배율>1) | 2.14 |
| D3 | rw160M | qwen | cold | ok |  | 164.13 |  |  |  |  | <4096 (모든 길이에서 배율>1) | 32.7 |
| D3 | rw20M | qwen | cold | ok |  | 19.98 |  |  |  |  | <4096 (모든 길이에서 배율>1) | 4.27 |
| D3 | rw40M | qwen | cold | ok |  | 40.55 |  |  |  |  | <4096 (모든 길이에서 배율>1) | 8.79 |
| D3 | rw5M | qwen | cold | ok |  | 5.0 |  |  |  |  | <4096 (모든 길이에서 배율>1) | 1.07 |
| D3 | rw80M | qwen | cold | ok |  | 80.86 |  |  |  |  | <4096 (모든 길이에서 배율>1) | 17.12 |


## D2 손익분기식 검증 (B* 예측 vs 실측 교차)

| model | n_tokens | B_cross_MB_s(실측 보간) | Bstar_MB_s(계산값) | Bstar_T0_MB_s(계산값) | err_Bstar_% | err_Bstar_T0_% | speedup_by_B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| qwen | 4096 | <481.09 (최저 B에서도 배율 67.75) | 4.64 |  |  |  | 481.1MB/s→x67.75; 498.0MB/s→x74.18; 518.6MB/s→x87.12; 522.2MB/s→x75.54; 532.0MB/s→x92.64; 545.8MB/s→x87.25; 546.4MB/s→x84.94 |


## 메모리 (제한 없음): RSS 증가 vs 이론 KV 크기

| stage | condition | model | cache | n_tokens | rss_increase_MiB | kv_theory_MiB(계산값) |
| --- | --- | --- | --- | --- | --- | --- |
| D1 | nolimit | qwen | cold | 4096 | 54.0 | 48.1 |
| D1 | read10M | qwen | cold | 4096 | 54.1 | 48.1 |
| D1 | read160M | qwen | cold | 4096 | 54.0 | 48.1 |
| D1 | read20M | qwen | cold | 4096 | 54.0 | 48.1 |
| D1 | read40M | qwen | cold | 4096 | 54.0 | 48.1 |
| D1 | read5M | qwen | cold | 4096 | 53.9 | 48.1 |
| D1 | read80M | qwen | cold | 4096 | 54.1 | 48.1 |
| D2 | nolimit | qwen | cold | 4096 | 54.1 | 48.1 |
| D2 | write10M | qwen | cold | 4096 | 53.9 | 48.1 |
| D2 | write160M | qwen | cold | 4096 | 53.9 | 48.1 |
| D2 | write20M | qwen | cold | 4096 | 54.0 | 48.1 |
| D2 | write40M | qwen | cold | 4096 | 53.9 | 48.1 |
| D2 | write5M | qwen | cold | 4096 | 54.0 | 48.1 |
| D2 | write80M | qwen | cold | 4096 | 54.0 | 48.1 |
| D3 | nolimit | qwen | cold | 4096 | 54.1 | 48.1 |
| D3 | rw10M | qwen | cold | 4096 | 54.0 | 48.1 |
| D3 | rw160M | qwen | cold | 4096 | 54.0 | 48.1 |
| D3 | rw20M | qwen | cold | 4096 | 53.9 | 48.1 |
| D3 | rw40M | qwen | cold | 4096 | 53.8 | 48.1 |
| D3 | rw5M | qwen | cold | 4096 | 53.9 | 48.1 |
| D3 | rw80M | qwen | cold | 4096 | 53.9 | 48.1 |


## D4 컨텍스트 크기별 대화 없을 때 메모리 (서버 시작 전 캐시 비움)

_(데이터 없음)_


## D4 메모리 압박

_(데이터 없음)_


## 저장 비용과 본전 재사용 횟수

| stage | condition | model | cache | n_tokens | save_total_ms | resume_total_ms | recompute_ms | breakeven_reuse |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| D1 | nolimit | qwen | cold | 4096 | 235.51 | 162.69 | 10898.28 | 0.037 |
| D1 | read10M | qwen | cold | 4096 | 174.34 | 5068.16 | 10873.41 | 0.903 |
| D1 | read160M | qwen | cold | 4096 | 194.51 | 334.72 | 10948.41 | 0.05 |
| D1 | read20M | qwen | cold | 4096 | 171.58 | 2548.23 | 10866.67 | 0.327 |
| D1 | read40M | qwen | cold | 4096 | 181.32 | 1238.76 | 10871.86 | 0.147 |
| D1 | read5M | qwen | cold | 4096 | 167.07 | 10107.32 | 10891.81 | 13.097 |
| D1 | read80M | qwen | cold | 4096 | 207.54 | 635.88 | 10866.45 | 0.082 |
| D2 | nolimit | qwen | cold | 4096 | 214.46 | 146.29 | 10850.9 | 0.034 |
| D2 | write10M | qwen | cold | 4096 | 5094.67 | 124.56 | 10851.8 | 0.486 |
| D2 | write160M | qwen | cold | 4096 | 381.17 | 160.77 | 10892.95 | 0.051 |
| D2 | write20M | qwen | cold | 4096 | 2569.27 | 128.34 | 10901.21 | 0.25 |
| D2 | write40M | qwen | cold | 4096 | 1310.02 | 124.88 | 10896.13 | 0.133 |
| D2 | write5M | qwen | cold | 4096 | 10112.26 | 117.45 | 10880.78 | 0.95 |
| D2 | write80M | qwen | cold | 4096 | 684.42 | 143.9 | 10870.56 | 0.077 |
| D3 | nolimit | qwen | cold | 4096 | 205.15 | 148.74 | 10879.34 | 0.033 |
| D3 | rw10M | qwen | cold | 4096 | 5086.28 | 5068.51 | 10869.68 | 1.75 |
| D3 | rw160M | qwen | cold | 4096 | 390.58 | 332.68 | 10877.72 | 0.069 |
| D3 | rw20M | qwen | cold | 4096 | 2568.4 | 2547.79 | 10881.46 | 0.614 |
| D3 | rw40M | qwen | cold | 4096 | 1309.29 | 1237.92 | 10877.11 | 0.264 |
| D3 | rw5M | qwen | cold | 4096 | 10121.33 | 10111.15 | 10856.0 | 27.163 |
| D3 | rw80M | qwen | cold | 4096 | 683.48 | 638.29 | 10925.96 | 0.129 |


## 모델 비교 (Qwen vs Llama)

_(데이터 없음)_


## 기기별 판단 기준 (실측·예측 구분)

| device | model | kind | prefill_tok_s | read_MB_s | write_MB_s | Bstar_MB_s | T0_ms | Nstar_tok | recompute_4096_ms | load_4096_ms | save_4096_ms | speedup_4096 | criterion |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 공용 PC (i7-9700K 8스레드 3.6GHz, SATA SSD) | qwen | 실측 |  | 397.89 |  |  |  |  | 10898.28 | 162.69 | 235.51 | 66.99 | 측정한 모든 길이(16\~4,096토큰)에서 저장·로드가 이득 → 항상 저장 (계산 경계 N*≈토큰, 읽기 MB/s 이하로 느려지면 버리기) |
| 라즈베리파이 흉내 (4코어 1.5GHz, 읽기 44MB/s·쓰기 20MB/s) | qwen | 미측정 |  |  |  |  |  |  |  |  |  |  |  |
| Galaxy S25 (Snapdragon 8 Elite for Galaxy) | qwen | 공개 자료 없음 |  |  |  |  |  |  |  |  |  |  | Qwen2.5-0.5B의 Snapdragon 8 Elite for Galaxy Prefill 공개값을 찾지 못함 (지어내지 않음) |
| iPhone 16 Pro | qwen | 공개 자료 없음 |  |  |  |  |  |  |  |  |  |  | 이 모델의 iPhone 16 Pro Prefill 속도와 저장장치 읽기·쓰기 속도 공개 자료 없음 (지어내지 않음) |


Galaxy S25 예측 근거: Qualcomm AI Hub Llama-v3.2-1B-Instruct 모델 카드, 'Snapdragon 8 Elite For Galaxy Mobile', GENIE 런타임, 컨텍스트 4096: 4,096토큰 프롬프트 TTFT 1.01초(w4a16)\~2.03초(w4), 128토큰 이하 프롬프트(처리 1회) 0.03\~0.06초 (https://huggingface.co/qualcomm/Llama-v3.2-1B-Instruct)


출처: `/home/ondevice-ai/aiwork/results/main/phase_rwspeed/20261202_1636` 아래 각 조건 폴더 (표의 result_dir 열은 `/home/ondevice-ai/aiwork/results/main/phase_rwspeed/20261202_1636/analysis`의 CSV에 있음)
