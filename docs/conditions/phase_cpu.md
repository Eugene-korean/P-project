# phase_cpu 조건

> 자동 생성 문서. `configs/` 아래 JSON에서 만들어진다. 고치려면 JSON을 고치고 push한다.
> main에 `configs/**.json`을 push하면 공용 PC에서 그 파일이 자동 실행되고, 이 문서도 다시 만들어진다.

[← 전체 목록](README.md)

## `configs/phase_cpu/D1.json`

제목: CPU 코어 수와 클럭에 따른 KV Cache 복원 및 재계산 성능 비교

목적: 모델과 Prompt Length를 고정하고 코어 수(8/6/4/2/1)와 CPU 최대 클럭(3600/2400/1600/800MHz)을 조합해, CPU가 약해질 때 재계산은 느려지고 복원은 유지되는지 분석한다.

공통 설정: model=qwen, lengths=2048,4096, repeats=5, storage=raw,lz4, cache=cold, evict=drop, n_predict=32, warmup=2, measure_disk=True, ctx=4192, server_verbosity=4

| 조건 | 그룹 | 모델 | 길이 | 반복 | 바꾼 값 | 측정 횟수 |
| --- | --- | --- | --- | --- | --- | --- |
| c8_f3600 |  | qwen | 2048,4096 | 5 | threads=8, cores=8, max_freq=3600 | 10 |
| c6_f3600 |  | qwen | 2048,4096 | 5 | threads=6, cores=6, max_freq=3600 | 10 |
| c8_f2400 |  | qwen | 2048,4096 | 5 | threads=8, cores=8, max_freq=2400 | 10 |
| c6_f2400 |  | qwen | 2048,4096 | 5 | threads=6, cores=6, max_freq=2400 | 10 |
| c4_f3600 |  | qwen | 2048,4096 | 5 | threads=4, cores=4, max_freq=3600 | 10 |
| c8_f1600 |  | qwen | 2048,4096 | 5 | threads=8, cores=8, max_freq=1600 | 10 |
| c6_f1600 |  | qwen | 2048,4096 | 5 | threads=6, cores=6, max_freq=1600 | 10 |
| c4_f2400 |  | qwen | 2048,4096 | 5 | threads=4, cores=4, max_freq=2400 | 10 |
| c2_f3600 |  | qwen | 2048,4096 | 5 | threads=2, cores=2, max_freq=3600 | 10 |
| c8_f800 |  | qwen | 2048,4096 | 5 | threads=8, cores=8, max_freq=800 | 10 |
| c4_f1600 |  | qwen | 2048,4096 | 5 | threads=4, cores=4, max_freq=1600 | 10 |
| c6_f800 |  | qwen | 2048,4096 | 5 | threads=6, cores=6, max_freq=800 | 10 |
| c2_f2400 |  | qwen | 2048,4096 | 5 | threads=2, cores=2, max_freq=2400 | 10 |
| c1_f3600 |  | qwen | 2048,4096 | 5 | threads=1, cores=1, max_freq=3600 | 10 |
| c4_f800 |  | qwen | 2048,4096 | 5 | threads=4, cores=4, max_freq=800 | 10 |
| c2_f1600 |  | qwen | 2048,4096 | 5 | threads=2, cores=2, max_freq=1600 | 10 |
| c1_f2400 |  | qwen | 2048,4096 | 5 | threads=1, cores=1, max_freq=2400 | 10 |
| c2_f800 |  | qwen | 2048,4096 | 5 | threads=2, cores=2, max_freq=800 | 10 |
| c1_f1600 |  | qwen | 2048,4096 | 5 | threads=1, cores=1, max_freq=1600 | 10 |
| c1_f800 |  | qwen | 2048,4096 | 5 | threads=1, cores=1, max_freq=800 | 10 |
