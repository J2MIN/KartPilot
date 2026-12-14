# 10. 차량 간 정책 전이

같은 트랙에서 연습 카트 V1 (#0)의 Actor-Critic을 광명기사 (#1636)에 적용했다. 관측/행동 공간은 82차원과 [4,3,2,2,2] heads(96개 조합)로 유지하고 차량 동역학을 바꾼다.

## 구현 (upstream train.py)
--resume은 기존 optimizer, counters, best 등을 유지하며 차량/환경 변경을 제한한다. --init은 policy.load_state_dict(weights)로 기존 가중치와 정규화 버퍼를 가져오고 ret_var/ret_count 보상 스케일 상태도 유지한다. Adam과 steps/rounds/best는 초기화한다. Worker의 kart=args.kart가 새 차량 물리 환경을 지정한다. --borrow-kart는 출처 기록용이며 물리/보상에는 영향을 주지 않는다.

## 실행 흐름
1. EXP-001 best를 --race --races 1 --kart 1636 --init <source.pt>로 무학습 평가 (CPU, 32 ms, seed 165003). 791 m에서 noProgress.
2. --init으로 3분 적응: gauge reward 100, lr 3e-4, entropy .01, 192 envs. best 109.888 s.
3. 적응 best에서 새 --init으로 60분 기록 단축: gauge reward 0, lr 1.5e-4, entropy .005, weak-start .4, flying-start. best 97.136 s.
4. 웹 가져오기 후 3분 추가 학습 및 배포.

CLI 장치 로그 device=mps, engine=js를 확인했다. 명령어와 세부 조건은 [실험 보고서](../experiments/EXP-002/README.md)와 config JSON을 참고한다.

## 연구 해석
Zero-shot 실패와 적응 후 완주는 차량 동역학 변화에 대한 재학습 필요성을 보여준다. Scratch 대조군이 없어 전이학습의 샘플 효율 우위는 입증하지 못했다. 향후 동일 보상/학습량/seed 조건에서 비교한다.
