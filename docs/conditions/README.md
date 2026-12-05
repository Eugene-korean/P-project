# 실험 조건 목록

> 자동 생성 문서. `configs/` 아래 JSON에서 만들어진다. 고치려면 JSON을 고치고 push한다.
> main에 `configs/**.json`을 push하면 공용 PC에서 그 파일이 자동 실행되고, 이 문서도 다시 만들어진다.

phase 이름을 누르면 조건별 상세가 나온다. 측정 횟수 = 모델 수 × 길이 개수 × 반복 (한 번마다 재계산·저장·복원을 모두 잰다).

| phase | 파일 | stage | 제목 | 조건 수 | 측정 횟수 |
| --- | --- | --- | --- | --- | --- |
| [check](check.md) | `configs/check/D1.json` | D1 | 기준선 (테스트) | 1 | 1 |
| [check](check.md) | `configs/check/D2.json` | D2 | CPU 변경 (테스트) | 1 | 1 |
| [check](check.md) | `configs/check/D3.json` | D3 | 메모리 상한 (테스트) | 1 | 1 |
| [check](check.md) | `configs/check/D4.json` | D4 | 저장장치 읽기 상한 (테스트) | 1 | 1 |
| [check](check.md) | `configs/check/D5.json` | D5 | 모델·길이 변경 (테스트) | 1 | 1 |
| [phase3](phase3.md) | `configs/phase3/D1.json` | D1 | Context Size에 따른 LLM 메모리 사용량 비교 | 4 | 20 |
| [phase3](phase3.md) | `configs/phase3/D2.json` | D2 | 메모리 용량 제한에 따른 KV Cache 복원 및 재계산 성능 비교 | 6 | 30 |
| [phase_cpu](phase_cpu.md) | `configs/phase_cpu/D1.json` | D1 | CPU 코어 수와 클럭에 따른 KV Cache 복원 및 재계산 성능 비교 | 20 | 200 |
| [phase_cpu](phase_cpu.md) | `configs/phase_cpu/D2.json` | D2 | 코어 수 확장성 보충 (3/5/7코어) | 3 | 15 |
| [phase_rwspeed](phase_rwspeed.md) | `configs/phase_rwspeed/D1.json` | D1 | 디스크 읽기 속도 제한에 따른 KV Cache 복원 성능 비교 | 7 | 35 |
| [phase_rwspeed](phase_rwspeed.md) | `configs/phase_rwspeed/D2.json` | D2 | 디스크 쓰기 속도 제한에 따른 KV Cache 저장 비용 비교 | 7 | 35 |
| [phase_rwspeed](phase_rwspeed.md) | `configs/phase_rwspeed/D3.json` | D3 | 디스크 읽기·쓰기 속도 동시 제한에 따른 KV Cache 저장·복원 결합 효과 비교 | 7 | 35 |
