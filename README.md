# KartPilot | Autonomous Racing AI

An experiment-driven reinforcement learning study on KartSim: training a PPO racing policy, transferring it to a new vehicle, and measuring what actually limits training speed.

공개 시뮬레이터 [KartSim](https://github.com/kbl13350/KartSim)에서 PPO 주행 정책을 학습하고, 차량 간 전이, 게임 배포, 물리엔진 성능을 실험으로 검증한 프로젝트입니다.

> **담당 범위:** 시뮬레이터, PPO 학습 코드, JavaScript·C++ 물리엔진은 KartSim의 구현이며 수정하지 않았습니다. 이 프로젝트에서는 실험 설계, 학습 실행, 결과 검증과 분석, 분석 스크립트 작성을 맡았습니다.

## 핵심 결과

| 실험 | 결과 |
|---|---|
| 주행 기록 | 1:44.496 → **1:37.136** (7.360초 단축, 차량과 학습 설정을 함께 변경) |
| 엔진 비교 | C++ 엔진 사용 시 평균 학습 처리량 **+58%** (엔진별 3 seeds) |
| 배포 검증 | 학습 환경과 게임 드라이버의 관측값 250,264개, 행동 3,052개 모두 일치 |

![Physics engine throughput](experiments/EXP-003/figures/throughput.svg)

## 실험에서 배운 것

### 1. 다른 차량에는 정책을 그대로 쓸 수 없었다
연습 카트에서 학습한 정책을 새 차량에 그대로 적용하자 791 m에서 더 나아가지 못했습니다. 기존 가중치에서 시작해 새 차량으로 3분간 추가 학습하자 완주하기 시작했고, 이후 60분 학습으로 1:37.136을 기록했습니다.
→ [EXP-002 전이학습](experiments/EXP-002/README.md)

### 2. 시뮬레이션이 빨라지자 병목이 옮겨 갔다
C++ 엔진으로 바꾸자 로그상 시뮬레이션 비중은 33.5%에서 2.6%로 줄고, PPO 업데이트 비중은 35.7%에서 57.7%로 늘었습니다. 다음에 개선할 대상은 물리엔진이 아니라 PPO 업데이트입니다.
→ [EXP-003 물리엔진 비교](experiments/EXP-003/README.md)

### 3. 빠른 엔진을 쓰기 전에 결과가 같은지 확인했다
같은 입력으로 두 엔진을 136,000 ticks 동안 비교해 동등성 테스트 4개를 모두 통과했습니다. 같은 seed로 학습한 674개 라운드의 학습 지표도 시간·속도 항목을 빼고 전부 일치했습니다. 그래서 검증한 트랙과 차량에서는 C++ 엔진을 기본으로 사용합니다.
→ [검증 방법](docs/12_physics_engine_benchmark.md)

## 학습 구조

```mermaid
flowchart TB
    A[KartSim 환경 192개] --> B[82차원 관측값]
    B --> C[Actor-Critic 정책]
    C --> D[조향·가속·드리프트·부스터]
    D --> A
    A --> E[보상과 주행 경험]
    E --> F[PPO 업데이트]
    F --> C
```

관측 공간, 신경망, 하이퍼파라미터는 [PPO 구조 분석](docs/08_ppo_architecture.md)에 정리했습니다.

## 실험 요약

| | EXP-001 기준 모델 | EXP-002 전이학습 | EXP-003 엔진 비교 |
|---|---:|---:|---:|
| 학습 시간 | 약 60분 | 66분 | 36분 (6회 합계) |
| Decisions | 95,797,248 | 119,390,208 | 83,410,944 |
| 학습 중 평가 완주 | 94/96 | 120/121 | 82/82 |
| 최고 기록 | 1:44.496 | **1:37.136** | 1:37.168 |
| 보고서 | [보기](experiments/EXP-001/README.md) | [보기](experiments/EXP-002/README.md) | [보기](experiments/EXP-003/README.md) |

트랙은 빌리지 고가의 질주(2 laps), 장비는 MacBook Pro M1 Pro(16 GiB)입니다. 게임에 배포한 모델은 최고 기록 모델과 별개이며 1:37.648을 기록했습니다.

## 한계

- 차량과 학습 설정을 함께 바꿨으므로 기록 단축이 전이학습의 효과라고 단정할 수 없습니다. 처음부터 학습한 모델과의 비교가 필요합니다.
- 완주율은 학습 중에 바뀌는 정책을 평가한 값입니다. 고정한 모델을 반복 평가한 결과가 아닙니다.
- 한 트랙과 한 대의 컴퓨터에서 얻은 결과입니다. 다른 트랙에서의 성능은 확인하지 않았습니다.

## 다음 단계

- [ ] 처음부터 학습한 모델과 전이학습 모델 비교
- [ ] 고정 모델 반복 평가와 보상 개선
- [ ] PPO 업데이트와 병렬 학습 최적화
- [ ] 여러 트랙에서 일반화 평가

## 재현

저장된 데이터로 EXP-003의 통계와 그래프를 다시 만들 수 있습니다. Python과 Matplotlib이 필요하며, KartSim은 설치하지 않아도 됩니다.

```bash
python3 scripts/analyze_benchmark.py \
  --data experiments/EXP-003/data \
  --output /tmp/kartpilot-exp003
```

직접 학습하려면 [환경 구축](docs/01_environment_setup.md)과 [KartSim 설치](docs/02_kartsim_installation.md)를 마친 뒤 `sh scripts/launch.sh`를 실행하고 http://127.0.0.1:8890/ 에 접속합니다.

<details>
<summary>전체 문서</summary>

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
- [물리엔진 성능 비교](docs/12_physics_engine_benchmark.md)
- [변경 기록](CHANGELOG.md)

</details>

## 출처

[KartSim](https://github.com/kbl13350/KartSim)의 [6c631c8 커밋](https://github.com/kbl13350/KartSim/commit/6c631c8ca1c8ad5986823602b1b5da181052a9e4)을 사용했습니다. KartSim 원본, 게임 리소스, 학습된 모델 파일은 이 저장소에 포함하지 않습니다.
