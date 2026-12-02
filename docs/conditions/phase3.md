# phase3 조건

> 자동 생성 문서. `configs/` 아래 JSON에서 만들어진다. 고치려면 JSON을 고치고 push한다.
> main에 `configs/**.json`을 push하면 공용 PC에서 그 파일이 자동 실행되고, 이 문서도 다시 만들어진다.

[← 전체 목록](README.md)

## `configs/phase3/D1.json`

제목: Context Size에 따른 LLM 메모리 사용량 비교

목적: Context Size에 따른 KV Cache 할당량 및 메모리 사용량의 변화

공통 설정: model=qwen, lengths=4096, repeats=5, threads=8, cores=8, storage=raw,lz4, cache=cold, evict=drop, n_predict=32, warmup=2, measure_disk=True, server_verbosity=4, swap_max=0

| 조건 | 그룹 | 모델 | 길이 | 반복 | 바꾼 값 | 측정 횟수 |
| --- | --- | --- | --- | --- | --- | --- |
| ctx4192 |  | qwen | 4096 | 5 | ctx=4192 | 5 |
| ctx8192 |  | qwen | 4096 | 5 | ctx=8192 | 5 |
| ctx16384 |  | qwen | 4096 | 5 | ctx=16384 | 5 |
| ctx32768 |  | qwen | 4096 | 5 | ctx=32768 | 5 |

## `configs/phase3/D2.json`

제목: 메모리 용량 제한에 따른 KV Cache 복원 및 재계산 성능 비교

목적: 모델, Context Size 및 Prompt Length를 고정하고 Swap을 비활성화한 상태에서 메모리 상한에 따른 KV Cache 복원과 재계산 성능의 변화를 분석한다.

공통 설정: model=qwen, lengths=4096, repeats=5, threads=8, cores=8, storage=raw,lz4, cache=cold, evict=drop, n_predict=32, warmup=2, measure_disk=True, ctx=4192, server_verbosity=4, swap_max=0

| 조건 | 그룹 | 모델 | 길이 | 반복 | 바꾼 값 | 측정 횟수 |
| --- | --- | --- | --- | --- | --- | --- |
| nolimit |  | qwen | 4096 | 5 | (공통 설정 그대로) | 5 |
| mem4G |  | qwen | 4096 | 5 | mem_limit=4G | 5 |
| mem3G |  | qwen | 4096 | 5 | mem_limit=3G | 5 |
| mem2G |  | qwen | 4096 | 5 | mem_limit=2G | 5 |
| mem1G5 |  | qwen | 4096 | 5 | mem_limit=1536M | 5 |
| mem1G |  | qwen | 4096 | 5 | mem_limit=1G | 5 |
