# phase_rwspeed 조건

> 자동 생성 문서. `configs/` 아래 JSON에서 만들어진다. 고치려면 JSON을 고치고 push한다.
> main에 `configs/**.json`을 push하면 공용 PC에서 그 파일이 자동 실행되고, 이 문서도 다시 만들어진다.

[← 전체 목록](README.md)

## `configs/phase_rwspeed/D1.json`

제목: 디스크 읽기 속도 제한에 따른 KV Cache 복원 성능 비교

목적: 모델·프롬프트 길이·CPU·메모리·쓰기 속도를 고정하고 실험 SSD의 읽기 속도(io_read)만 2배수 등비 간격(160M→5M)으로 낮춰 복원 시간, 배율(speedup), 손익분기 임계 구간의 변화량을 분석한다.

공통 설정: model=qwen, lengths=4096, repeats=5, threads=8, cores=8, storage=raw,lz4, cache=cold, evict=drop, n_predict=32, warmup=2, measure_disk=True, ctx=4192, server_verbosity=4

| 조건 | 그룹 | 모델 | 길이 | 반복 | 바꾼 값 | 측정 횟수 |
| --- | --- | --- | --- | --- | --- | --- |
| nolimit | base | qwen | 4096 | 5 | (공통 설정 그대로) | 5 |
| read160M | read_only | qwen | 4096 | 5 | io_read=160M | 5 |
| read80M | read_only | qwen | 4096 | 5 | io_read=80M | 5 |
| read40M | read_only | qwen | 4096 | 5 | io_read=40M, measure_disk_mb=128 | 5 |
| read20M | read_only | qwen | 4096 | 5 | io_read=20M, measure_disk_mb=128 | 5 |
| read10M | read_only | qwen | 4096 | 5 | io_read=10M, measure_disk_mb=64 | 5 |
| read5M | read_only | qwen | 4096 | 5 | io_read=5M, measure_disk_mb=32 | 5 |

참고: 2배수 등비 간격(160M→80M→40M→20M→10M→5M)으로 읽기 속도 절반 감소 시 복원 시간 2배 증가(반비례) 여부를 검증한다. 저속 구간(40M 이하)은 measure_disk_mb를 축소했다.

## `configs/phase_rwspeed/D2.json`

제목: 디스크 쓰기 속도 제한에 따른 KV Cache 저장 비용 비교

목적: 모델·프롬프트 길이·CPU·메모리·읽기 속도를 고정하고 실험 SSD의 쓰기 속도(io_write)만 2배수 등비 간격(160M→5M)으로 낮춰 저장 시간(save+fsync), LZ4 압축·복원 영향, 본전 재사용 횟수의 변화량을 분석한다.

공통 설정: model=qwen, lengths=4096, repeats=5, threads=8, cores=8, storage=raw,lz4, cache=cold, evict=drop, n_predict=32, warmup=2, measure_disk=True, ctx=4192, server_verbosity=4

| 조건 | 그룹 | 모델 | 길이 | 반복 | 바꾼 값 | 측정 횟수 |
| --- | --- | --- | --- | --- | --- | --- |
| nolimit | base | qwen | 4096 | 5 | (공통 설정 그대로) | 5 |
| write160M | write_only | qwen | 4096 | 5 | io_write=160M | 5 |
| write80M | write_only | qwen | 4096 | 5 | io_write=80M | 5 |
| write40M | write_only | qwen | 4096 | 5 | io_write=40M, measure_disk_mb=128 | 5 |
| write20M | write_only | qwen | 4096 | 5 | io_write=20M, measure_disk_mb=128 | 5 |
| write10M | write_only | qwen | 4096 | 5 | io_write=10M, measure_disk_mb=64 | 5 |
| write5M | write_only | qwen | 4096 | 5 | io_write=5M, measure_disk_mb=32 | 5 |

참고: D1과 동일한 2배수 등비 간격(160M→80M→40M→20M→10M→5M)으로 쓰기 속도 단독 변화량을 측정하고, RAW 복원의 쓰기 독립성 및 LZ4 경로의 쓰기 민감도를 비교한다.

## `configs/phase_rwspeed/D3.json`

제목: 디스크 읽기·쓰기 속도 동시 제한에 따른 KV Cache 저장·복원 결합 효과 비교

목적: 실험 SSD의 읽기·쓰기 속도(io_read, io_write)를 동일한 2배수 등비 간격(160M→5M)으로 동시에 낮춰 D1(읽기 단독)·D2(쓰기 단독) 대비 가법성 및 본전 재사용 횟수(breakeven_reuse)의 복합·비선형 변화량을 비교 분석한다.

공통 설정: model=qwen, lengths=4096, repeats=5, threads=8, cores=8, storage=raw,lz4, cache=cold, evict=drop, n_predict=32, warmup=2, measure_disk=True, ctx=4192, server_verbosity=4

| 조건 | 그룹 | 모델 | 길이 | 반복 | 바꾼 값 | 측정 횟수 |
| --- | --- | --- | --- | --- | --- | --- |
| nolimit | base | qwen | 4096 | 5 | (공통 설정 그대로) | 5 |
| rw160M | read_write | qwen | 4096 | 5 | io_read=160M, io_write=160M | 5 |
| rw80M | read_write | qwen | 4096 | 5 | io_read=80M, io_write=80M | 5 |
| rw40M | read_write | qwen | 4096 | 5 | io_read=40M, io_write=40M, measure_disk_mb=128 | 5 |
| rw20M | read_write | qwen | 4096 | 5 | io_read=20M, io_write=20M, measure_disk_mb=128 | 5 |
| rw10M | read_write | qwen | 4096 | 5 | io_read=10M, io_write=10M, measure_disk_mb=64 | 5 |
| rw5M | read_write | qwen | 4096 | 5 | io_read=5M, io_write=5M, measure_disk_mb=32 | 5 |

참고: D1(read_only)·D2(write_only)와 동일한 속도 축(160M→5M)으로 동시 제한하여 단독 제한 대비 결합 효과를 직접 비교한다.
