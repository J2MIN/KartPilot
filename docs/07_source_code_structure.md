# 07. 강화학습 소스 구조

`kart-train/webclone/rl/` 파일 목록을 확인했다. 아래 역할은 파일명과 UI 기능 기반의 분석 후보이며 내부 구현 검증 결과가 아니다.

| 파일 | 조사할 내용 |
|---|---|
| train.py | PPO 및 신경망 |
| action_space.py / frequency.py | 행동 공간과 제어 주기 |
| native_engine.py | C++ 물리엔진 연결 |
| autopilot.py | 자동 주행/학습 관련 동작 |
| imitate.py | 모방학습 |
| ksv_reference.py / ksv_library.py | 참조 경로 및 리플레이 |
| finish_stats.py | 완주 통계 |
| panel.py / panel-task-setup.js | 패널 백엔드 및 설정 |
| spectate.py / export_policy.py | 관전 및 모델 내보내기 |
| farm_benchmark.py / stress_train.py | 처리량 및 부하 측정 |

다음 분석: observe(), 행동 인코딩, 보상 계산, rollout 및 PPO 업데이트, 체크포인트 형식과 재현성.
