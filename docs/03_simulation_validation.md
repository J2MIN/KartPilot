# 03. 시뮬레이션 검증

| 검사 | 결과 |
|---|---|
| Python | 3.12.16 |
| Torch | 2.15.0 |
| CUDA | False |
| MPS | True (실제 학습 사용 여부 미검증) |
| 기본 CPU threads | 8 (worker 수 아님) |
| torch.rand(2,3) | 성공 |
| kart-train | 6.0 GiB |
| .venv / webclone | 788 MiB / 5.0 GiB |
| SSD 여유 | 52 GiB |
| Swap | 1764.19 MiB |
| memory_pressure 여유 지표 | 67% (실제 빈 RAM 비율 아님) |

학습 패널 8890, 오프라인 게임 8895에서 로비 및 직접 주행 성공. 실제 AI 학습 및 모델 리플레이는 미검증. 키 입력 누락 체감은 있었으나 키보드/브라우저 원인은 미확인.
