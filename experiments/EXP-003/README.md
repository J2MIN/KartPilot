# EXP-003 — Physics Engine Benchmark

실험일: 2026-12-15 (KST)

## 목적

KartSim의 JavaScript 및 C++ Native 물리엔진을 동일한
강화학습 조건에서 비교한다.

- PPO 학습 처리량 비교
- CPU 및 메모리 사용량 비교
- 학습 파이프라인 병목 분석
- 물리엔진의 Float64 비트 단위 동등성 검증
- 다중 랜덤 시드에서 학습 지표 재현성 검증

기존 Upstream 물리엔진을 사용했으며 C++ 엔진을 직접
개발하거나 물리 계산 알고리즘을 수정하지 않았다.

## 실험 환경

| 항목 | 설정 |
|---|---|
| Hardware | MacBook Pro M1 Pro 10-core / 16 GiB |
| Architecture | ARM64 |
| Python | 3.12.16 |
| PyTorch | 2.15.0 |
| Matplotlib | 3.11.2 |
| Training device | MPS |
| Track | village_R01 |
| Kart | 광명기사 迅 (#1636) |
| Race | 개인 / 중국 표준 / 순정 / 2 laps |
| Initial model | EXP-002 best, 97.136 s |
| Workers | 8 |
| Environments per worker | 24 |
| Total environments | 192 |
| Torch threads | 5 |
| Inference threads | 2 |
| Pipeline | 2 |
| Observation dimension | 82 |
| Action space | 96 |
| Repeat | 2 |
| Decision interval | 32 ms |
| Rollout | 256 |
| Decisions per round | 49,152 |
| Minibatch | 4096 |
| PPO epochs | 4 |
| Gamma | 0.997 |
| GAE lambda | 0.95 |
| Clip | 0.2 |
| Learning rate | 0.0003 |
| Entropy coefficient | 0.01 |
| Wall penalty | 0.4 |
| Official start | 0.25 |
| Duration per run | 0.1 h |
| Seeds | 165003, 165004, 165005 |

모든 실험은 동일한 초기 모델을 사용했다. Config JSON
비교에서 이름, 엔진, 시드 외의 차이는 발견되지 않았다.

## 실험 설계

### A. Baseline benchmark

Seed 165003에서 JS와 Native를 각각 6분간 학습했다.

### B. Resource monitoring

첫 번째 학습 쌍에서 macOS Activity Monitor를 사용해
엔진별 세 차례 CPU 및 메모리 상태를 기록했다.

### C. Physics parity

동일한 초기 조건과 조작 시퀀스를 양쪽 엔진에 입력하고
물리 상태, 관측값, 보상 및 환경 초기화 결과를 비교했다.

### D. Repeated benchmark

Seed 165004 및 165005에서 추가 반복 실험을 수행했다.

실행 순서:

1. JS01
2. CPP01
3. CPP02
4. JS02
5. JS03
6. CPP03

실행 순서를 일부 교차하여 순서 효과를 완화했다.
완전한 무작위 배정 또는 균형 설계는 아니다.

## 학습 처리량

| Run | Seed | Mean FPS | Rounds | Decisions |
|---|---:|---:|---:|---:|
| JS01 | 165003 | 31,387.21 | 217 | 10,665,984 |
| CPP01 | 165003 | 52,127.20 | 347 | 17,055,744 |
| JS02 | 165004 | 32,789.90 | 226 | 11,108,352 |
| CPP02 | 165004 | 48,365.39 | 316 | 15,532,032 |
| JS03 | 165005 | 33,453.50 | 231 | 11,354,112 |
| CPP03 | 165005 | 53,793.01 | 360 | 17,694,720 |

| Metric | JS | Native | Change |
|---|---:|---:|---:|
| Mean FPS | 32,543.54 | 51,428.53 | +58.03% |
| Between-run sample SD | 1,054.94 | 2,780.45 | |
| Total decisions | 33,128,448 | 50,282,496 | +51.78% |
| Total rounds | 674 | 1,023 | +51.78% |
| Configured minutes | 18 | 18 | |

총 학습량: 83,410,944 decisions / 1,697 rounds.
전체 설정 학습 시간: 36분.

평균 FPS는 각 실험의 라운드별 FPS 산술평균을
구한 뒤 세 실험을 동일 가중치로 평균한 값이다.
실제 전체 실행 시간 기준 처리량과 구분한다.

![Throughput](figures/throughput.svg)

![FPS](figures/fps.svg)

![Cumulative decisions](figures/cumulative_decisions.svg)

## 시스템 자원

Seed 165003의 엔진별 순간 측정값 3회 평균이다.

| Metric | JS | Native | Reduction |
|---|---:|---:|---:|
| System CPU | 64.75% | 30.81% | 52.41% |
| Physics worker CPU sum | 338.73% | 153.23% | 54.76% |
| Memory used | 13.75 GB | 12.93 GB | 5.96% |
| Compressed memory | 5.29 GB | 3.63 GB | 31.44% |
| Swap | 1.797 GB | 1.790 GB | 0.37% |

Worker 메모리 관측 범위:

- JS: 320–400 MB
- Native: 4.6–6.5 MB

Worker CPU 합계는 CPU 하나를 100%로 하는
프로세스별 사용률의 합이다.

![CPU](figures/cpu.svg)

![Memory](figures/memory.svg)

## 학습 병목

| Logged timing metric | JS | Native |
|---|---:|---:|
| Simulation | 33.47% | 2.57% |
| PPO update | 35.67% | 57.72% |

물리 시뮬레이션의 상대적 비중이 감소하고
PPO 업데이트의 비중이 증가했다.

이는 향후 PPO 연산과 병렬 학습 구조를
최적화할 필요성을 보여준다.

파이프라인 중첩 및 계측 범위의 의미는 추가 분석이
필요하며, 독립적인 전체 실행 시간 분해로 단정하지 않는다.

![Bottleneck](figures/bottleneck.svg)

## 물리엔진 동등성

Upstream의 run-parity.py 및 parity.py를 사용했다.

| Test | Env seed | Action seed | Style | Ticks | Decisions | Resets |
|---|---:|---:|---|---:|---:|---:|
| C-01 | 165003 | 1 | mixed | 16,000 | 8,000 | 26 |
| C-02 | 165003 | 42 | mixed | 40,000 | 20,000 | 68 |
| C-03 | 165003 | 123 | forward | 40,000 | 20,000 | 56 |
| C-04 | 165004 | 777 | mixed | 40,000 | 20,000 | 71 |
| Total | | | | 136,000 | 68,000 | 221 |

4/4 PASS, different=0, skipped=0.

Float64 비교 규칙에 따라 테스트에서 기록된 모든
물리 상태와 환경 출력이 일치했다.
NaN은 Upstream 비교 규칙에 따라 동등하게 처리된다.

race_options.py에서 중국 표준 속도에 해당하는
SpeedType이 7임을 확인했다.

검증 범위에는 드리프트, 충돌, 순간 가속, 부스터 상태
등이 포함되며 관측되지 않은 특수 물리 상태도 존재한다.

![Parity coverage](figures/parity_coverage.svg)

## 학습 재현성

동일 시드 및 동일 라운드의 CSV를 비교했다.
시간 및 처리량 관련 hours, fps 열은 제외했다.

| Seed | Common rounds | Matching rounds | Compared cells |
|---|---:|---:|---:|
| 165003 | 217 | 217 | 2,821 |
| 165004 | 226 | 226 | 2,938 |
| 165005 | 231 | 231 | 3,003 |
| Total | 674 | 674 | 8,762 |

비교 셀 불일치: 0.
공통 평가 주행: 32회.
공통 학습 decisions: 33,128,448.

CSV 기록 정밀도에서의 일치이며 모델 가중치 또는
전체 개별 학습 경험의 비트 단위 일치를 의미하지 않는다.

![Entropy](figures/entropy.svg)

![KL](figures/kl.svg)

![Value loss](figures/value_loss.svg)

## 평가 주행

| Run | Finished | Mean (s) | Best (s) | Collisions |
|---|---:|---:|---:|---:|
| JS01 | 10/10 | 98.368 | 97.424 | 24 |
| CPP01 | 17/17 | 98.813 | 97.424 | 62 |
| JS02 | 11/11 | 98.504 | 97.168 | 34 |
| CPP02 | 15/15 | 98.865 | 97.168 | 70 |
| JS03 | 11/11 | 98.667 | 97.280 | 47 |
| CPP03 | 18/18 | 98.732 | 97.280 | 87 |

전체 평가 완주: 82/82.

기존 최고 기록 97.136 s는 갱신하지 못했다.
이번 실험은 기록 단축보다 시스템 효율 검증이 목적이다.

평가 횟수가 서로 다르므로 누적 충돌 수를 직접적인
엔진별 주행 품질 지표로 해석하지 않는다.

![Learning curve](figures/learning_curve.svg)

## 제한 사항

- 엔진별 독립 실험 수는 3회이다.
- 단일 하드웨어, 트랙 및 차량을 대상으로 했다.
- CPU 및 메모리는 첫 번째 실험의 순간 표본이다.
- 시스템 측정값에 다른 애플리케이션의 부하가 포함된다.
- CPP02의 일시적인 처리량 감소 원인은 미확인이다.
- 부하 상태 JSON은 연속적인 시스템 기록이 아니다.
- CPP03의 부하 스냅샷은 평가 중에 기록되었다.
- 물리 동등성은 실제 테스트한 상태 및 입력에 한정된다.
- 고정 정책 반복 평가와 모델 가중치 비교는 미실시이다.
- 장시간 학습에서의 처리량 유지 여부는 미검증이다.

## 결론

C++ Native는 세 가지 시드에서 모두 JS보다 높은
학습 처리량을 나타냈다.

평균 FPS는 58.03% 증가했고 동일 설정 학습 시간에서
확보한 학습량은 51.78% 증가했다.

검증된 트랙과 차량 조건에서 Native를 기본 학습
엔진으로 채택한다.

다음 실험 EXP-004에서는 PPO 업데이트, 추론,
병렬 환경 구성 및 CPU/MPS 연산 효율을 분석한다.

## 재현 방법

프로젝트 루트에서 실행한다.

~~~bash
KartSim/kart-train/.venv/bin/python \
  scripts/analyze_benchmark.py \
  --data experiments/EXP-003/data \
  --output experiments/EXP-003/figures

KartSim/kart-train/.venv/bin/python \
  scripts/analyze_resources.py \
  --data experiments/EXP-003/data/resource-samples.json \
  --output experiments/EXP-003/figures
~~~

- data/: 학습 설정, CSV, 로그 및 물리 검증 결과
- figures/: 분석 프로그램이 생성한 SVG 그래프
- figures/summary.json: 학습 및 물리 검증 통계
- figures/resource-summary.json: 시스템 자원 통계

모델 체크포인트와 게임 리소스는 로컬에 유지한다.
