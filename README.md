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
| 학습 장치 | EXP-001 Auto (미확정), EXP-002/003 MPS 검증 |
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
- [x] EXP-003 JS/C++ 물리엔진 성능 및 동등성 검증
- [ ] EXP-004 PPO 학습 파이프라인 최적화
- [ ] 다중 트랙 일반화 평가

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
- [물리엔진 성능 비교](docs/12_physics_engine_benchmark.md)
- [EXP-003 실험 결과](experiments/EXP-003/README.md)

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

EXP-001 대비 최고 기록 7.360초 단축. 차량과 학습 설정이 함께 바뀌었으므로 전이학습 자체의 우위는 아직 입증되지 않았습니다. 공개 세계 순위도 미검증입니다. 다음 주행 기록 목표는 1:35 돌파입니다.

## Physics Engine Benchmark — EXP-003

동일한 초기 정책 및 PPO 설정에서 JavaScript와
C++ Native 물리엔진을 비교했습니다.

3 Seeds × 2 Engines, MPS, 8 Workers × 24 Envs,
실험당 6분, 전체 설정 학습 시간 36분.

| 지표 | JS | C++ Native | 변화 |
|---|---:|---:|---:|
| 평균 FPS | 32,543.54 | 51,428.53 | **+58.03%** |
| Decisions | 33,128,448 | 50,282,496 | **+51.78%** |
| PPO rounds | 674 | 1,023 | +51.78% |
| 물리 Worker CPU | 338.73% | 153.23% | -54.76% |
| 시스템 CPU | 64.75% | 30.81% | -52.41% |
| 압축 메모리 | 5.29 GB | 3.63 GB | -31.44% |

![Physics engine throughput](experiments/EXP-003/figures/throughput.svg)

### 동등성 및 재현성 검증

| 검증 항목 | 결과 |
|---|---:|
| Physics parity tests | 4/4 PASS |
| Physics ticks | 136,000 |
| Parity decisions | 68,000 |
| Environment resets | 221 |
| 공통 PPO 라운드 | 674/674 일치 |
| CSV 비교 셀 | 8,762/8,762 일치 |
| 학습 중 평가 완주 | 82/82 |

CPU 및 메모리는 첫 번째 비교 실험의 순간 표본이며,
물리 동등성은 테스트한 조건에 한정됩니다.
CSV 지표의 일치는 모델 가중치의 일치를 의미하지 않습니다.

검증된 트랙 및 차량에서 C++ Native를 기본 학습 엔진으로
사용하며, 다음 단계에서는 PPO 업데이트 및 병렬 학습
파이프라인을 최적화합니다.

현재 최고 주행 기록은 **1:37.136 (EXP-002)** 입니다.

상세 실험 설계, 원본 기반 분석 결과 및 재현 방법은
[EXP-003 보고서](experiments/EXP-003/README.md)를 참고하세요.

## 실행 (설치 완료 환경)
`sh scripts/launch.sh` 실행 후 http://127.0.0.1:8890/ 접속. 게임 내 AI 주행은 패널의 AI 驾驶 버튼으로 진입합니다. 일반 학습은 웹 UI, 미지원 실험은 CLI를 사용합니다.

## Upstream
[KartSim](https://github.com/kbl13350/KartSim), [기준 커밋](https://github.com/kbl13350/KartSim/commit/6c631c8ca1c8ad5986823602b1b5da181052a9e4).
KartSim 원본과 게임 리소스는 로컬에 유지하며 재배포하지 않습니다. 본 저장소는 독립 연구 기록입니다.
