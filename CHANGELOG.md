# Changelog

## Unreleased
- Rewrote the README around results and stated which parts come from upstream KartSim.

## v0.4.0 — 2026-12-15
- EXP-003 completed: JS and C++ native engines compared over 3 seeds each, 36 configured training minutes in total.
- Mean training throughput 32,543.54 → 51,428.53 decisions/s (+58.03%); decisions collected +51.78%.
- Physics parity 4/4 passed over 136,000 ticks; training metrics matched in all 674 common rounds.
- Added benchmark and resource analysis scripts, raw data, logs and figures.
- Scratch control and repeated fixed-policy evaluation still pending.

## v0.3.0 — 2026-12-15
- EXP-002: 66 min, 119,390,208 decisions, 120/121 training evaluations finished; best 97.136 s.
- Verified MPS training, cross-vehicle policy initialization, CLI-to-web import and game deployment.
- Deployed separate 97.648 s model; 0/250,264 observation and 0/3,052 action mismatches in deployment comparison.
- Added transfer learning, deployment and experiment documentation. Published all 29 experiment data, configuration, figure and record-metadata files; remote data verified.
- Scratch control, repeated fixed-policy evaluation and JS/native benchmarking pending.

## v0.2.0 — 2026-12-14
- EXP-001 completed: 95,797,248 decisions, best 104.496 s, live 104.48 s.
- Added verified experiment report and upstream PPO architecture/hyperparameter analysis.
- Fixed-policy repeated evaluation and EXP-001 actual device verification pending.

## v0.1.0 — 2026-12-14 (초기 문서 마일스톤)
- ARM64 환경 구축, LFS checkout 복구, 공식 설치 성공.
- CPU 텐서 연산 및 직접 주행 검증.
- 관측 공간, 지도, 학습 설정 및 파일 목록 조사.
- PPO 학습 및 AI 주행은 예정.
