# KartPilot | Autonomous Racing AI

KartSim 기반 강화학습 자율주행 연구 프로젝트. AI 드라이버 이름은 Jemini입니다.

## 목표
PPO 기준 모델 재현, 차량 제어와 관측 공간 분석, 보상 설계, CPU 병렬화 및 물리엔진 비교, 다중 트랙 일반화 연구와 AI 주행 기록 단축에 도전합니다.

## 개발 환경
| 항목 | 실측 환경 |
|---|---|
| Hardware | MacBook Pro 16-inch, M1 Pro 10-core, 16 GiB RAM |
| OS | macOS 27.2.1 ARM64 (터미널 출력 기준) |
| Python / PyTorch | 3.12.16 / 2.15.0 |
| Node.js / npm | 22.23.2 / 10.9.8 |
| 학습 장치 | EXP-001 Auto (미확정), EXP-002 CLI MPS 검증 |
| 설치 용량 | kart-train 6.0 GiB |

## 시스템 개념도
```mermaid
flowchart LR
 A[KartSim environment] --> B[82-D observation]
 B --> C[Policy network]
 C --> D[Vehicle action]
 D --> A
 A --> E[Reward and rollout]
 E --> F[PPO update]
 F --> C
```
실제 Actor-Critic 구현은 [아키텍처 분석](docs/08_ppo_architecture.md)을 참고하세요.

## 개발 현황 (2026-12-15)
- [x] 개발 환경 조사 및 독립 Shell 구성
- [x] KartSim 설치 및 Git LFS checkout 복구
- [x] PyTorch CPU 텐서 연산 및 직접 3D 주행 검증
- [x] 관측 공간, 지도 구간, 학습 설정 UI 조사
- [x] EXP-001 PPO 학습, 리플레이 및 게임 내 AI 주행 검증
- [x] Actor-Critic 및 PPO 기본 설정 분석
- [x] EXP-002 차량 간 정책 전이 및 MPS 학습 검증
- [x] CLI → 웹 모델 연동, 게임용 드라이버 배포 및 일치성 검증
- [ ] 고정 모델 반복 평가 및 보상 개선
- [ ] 성능 최적화 및 다중 트랙 평가

## 개발 기록
- [환경 구축](docs/01_environment_setup.md)
- [설치 및 오류 해결](docs/02_kartsim_installation.md)
- [시뮬레이션 검증](docs/03_simulation_validation.md)
- [관측 공간](docs/04_observation_space.md)
- [트랙 분석](docs/05_track_analysis.md)
- [학습 설정](docs/06_training_configuration.md)
- [소스 구조](docs/07_source_code_structure.md)
- [PPO 신경망 분석](docs/08_ppo_architecture.md)
- [PPO 하이퍼파라미터](docs/09_ppo_hyperparameters.md)
- [차량 간 전이학습](docs/10_transfer_learning.md)
- [모델 배포](docs/11_model_deployment.md)
- [EXP-001 실험 결과](experiments/EXP-001/README.md)
- [EXP-002 실험 결과](experiments/EXP-002/README.md)

## Baseline — EXP-001
| 지표 | 결과 |
|---|---:|
| 학습 시간 | 약 60분 |
| Decisions | 95,797,248 |
| 학습 중 평가 완주 | 94/96 (97.92%) |
| 최고 기록 | 1:44.496 |
| 게임 내 AI 주행 (1회) | 1:44.48 |

학습 중 평가와 고정 정책 반복 평가는 구분합니다. 후자는 아직 미실시입니다.

## Transfer Learning — EXP-002
빌리지 고가의 질주 (village_R01), 2 laps, 광명기사 迅 #1636, 개인/표준, 31.25 Hz, JS.

| 지표 | 결과 |
|---|---:|
| 추가 학습 시간 | 66분 |
| Decisions | 119,390,208 |
| PPO rounds | 2,429 |
| 학습 중 평가 완주 | 120/121 (99.17%) |
| 평균 처리량 (근사) | 30,149 steps/s |
| 최고 기록 (CLI) | **1:37.136** |
| 게임 배포 모델 | 1:37.648 |
| 배포 검증 관측값 불일치 | 0/250,264 |
| 배포 검증 행동 불일치 | 0/3,052 |

EXP-001 대비 최고 기록 7.360초 단축. 차량과 학습 설정이 함께 바뀌었으므로 전이학습 자체의 우위는 아직 입증되지 않았습니다. 공개 세계 순위도 미검증입니다. 다음 목표는 JS/native 처리량 비교 및 1:35 돌파입니다.

## 실행 (설치 완료 환경)
`sh scripts/launch.sh` 실행 후 http://127.0.0.1:8890/ 접속. 게임 내 AI 주행은 패널의 AI 驾驶 버튼으로 진입합니다. 일반 학습은 웹 UI, 미지원 실험은 CLI를 사용합니다.

## Upstream
[KartSim](https://github.com/kbl13350/KartSim), [기준 커밋](https://github.com/kbl13350/KartSim/commit/6c631c8ca1c8ad5986823602b1b5da181052a9e4).
KartSim 원본과 게임 리소스는 로컬에 유지하며 재배포하지 않습니다. 본 저장소는 독립 연구 기록입니다.
