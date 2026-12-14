# EXP-002 — Vehicle-to-Vehicle Transfer Learning

실험 기간: 2026-12-14~15 (KST). 목적: 연습 카트 V1의 PPO 정책을 광명기사 迅 (#1636)으로 전이하고 기록을 단축하며 웹 게임 배포를 검증한다. Upstream 수정 없이 수행했다.

## 조건
MacBook Pro M1 Pro 10-core / 16 GiB, Python 3.12.16, PyTorch 2.15.0. village_R01, 2 laps, 개인, 중국 표준 속도, 순정 설정, JS physics, repeat=2 (32 ms), seed=165003. CLI 학습은 MPS, 8 workers × 24 envs, rollout=256, torch threads=5, inference threads=2. 웹 단계의 실제 장치 및 worker 구성은 로그 추가 검증 필요.

## 단계별 결과
| Stage | Minutes | Decisions | Rounds | Finished/evaluations | Best (s) | Mean finished (s) | Steps/s |
|---|---:|---:|---:|---:|---:|---:|---:|
| A Zero-shot | 0 | 0 | 0 | 0/1 | — | — | — |
| B Smoke | 3 | 4,964,352 | 101 | 4/5 | 109.888 | 113.715 | 27,580 |
| C Speed | 60 | 109,314,048 | 2,224 | 111/111 | 97.136 | 99.183 | 30,365 |
| D Web integration | 3 | 5,111,808 | 104 | 5/5 | 97.648 | 99.542 | 28,399 |
| Training total (B–D) | 66 | 119,390,208 | 2,429 | 120/121 | 97.136 | — | 30,149 |

전체 병렬 환경의 의사결정 간격을 합산한 가상 시간은 1,061.246시간이다. 처리량은 설정된 학습 시간 기준 근사치. 학습 중 변화하는 정책의 평가 완주율이며 고정 모델 반복 평가가 아니다.

A: EXP-001 best(104.496 s)를 그대로 광명기사에서 CPU 결정론적 평가. noProgress, 28.80 s, 791 m, collisions=50.
B: --init, gauge reward=100, wall penalty=0.4, wall speed penalty=0.3, lr=0.0003, entropy=0.01, official=0.3, weak-start=0, flying-start off. Round 20 noProgress at 7310 m; round 40 first finish 115.488 s; round 60 best 109.888 s.
C: B best에서 새 --init; gauge=0, lr=0.00015, entropy=0.005, weak-start=0.4, flying-start on. 나머지 주요 조건 유지. Round 20 103.920 s / collisions=0; round 240 99.104 s; round 1860 97.136 s (약 50.22분). 마지막 평가 98.43 s. 평가 평균 99.183 s, 표본 표준편차 1.629 s, 마지막 10회 평균 98.128 s. 여러 변수를 동시에 변경했으므로 단일 보상 효과로 해석하지 않는다.
D: C best를 PT 명명 규칙에 맞춰 복사하고 웹 패널에 가져온 뒤 3분 추가 학습. 기존 C best 유지. 웹 기록을 확보한 별도 모델을 배포했다.

## 배포 검증
live.py driver village_R01 --kart 1636 --repeat 2 --mode 个人 --speed-version 国服 --speed-tier 标准
- Source: village_R01-x-k1636-EXP002Web
- Training environment: finished 97.648 s, 3052 decisions
- Page driver: finished 97.648 s, 6103 ticks
- Observation mismatches 0/250264; action mismatches 0/3052; torch action mismatches 0/3052
- RESULT same; AI driver generated. AI 驾驶 버튼으로 접속한 게임에서 광명기사 드라이버 표시 및 사용자 주행 관람 확인.

## 분석 및 제한
EXP-001 best 대비 7.360 s 단축, B best 대비 12.752 s 단축. 차량과 학습 설정이 함께 달라졌으므로 차량 또는 전이학습의 독립 효과는 미검증. 신규 학습 대조군, 다중 seed, 고정 정책 반복 평가 필요. C 최고 기록과 D 배포 기록은 별개. 최고 기록의 충돌 수는 상세 JSON 확인 전까지 미확정. CPU/RAM 실측 및 실제 wall-clock 세부 측정 미확보. 세계 순위 미검증.

## 재현 및 파일
- data/: 단계별 progress CSV와 공개용 config JSON (init 절대 경로를 프로젝트 상대 경로로 변경)
- figures/: analyze_training.py로 생성한 SVG 및 summary.json
- records/: 기록 갱신 메타데이터 JSON
- checkpoints/, KSV, 영상, 원본 로그는 로컬 보존 정책 적용 (영상 정리 미완료).
- 다음: EXP-003 JS/native 처리량 비교, 이후 장기 학습 및 제어 주기 비교.
