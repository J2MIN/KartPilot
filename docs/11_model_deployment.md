# 11. CLI 모델의 웹 연동과 게임 배포

## PT 가져오기
CLI best.pt를 그대로 가져오면 /api/model-import HTTP 400이 발생했다. 서버가 요구하는 이름은 track-kKart[-mode/speed][-rptN]-best 또는 last-seconds.pt 형식이다. 원본을 유지하고 복사본 village_R01-k1636-best-97.136.pt를 만들어 导入模型 · PT에서 등록했다. 기본 개인/표준/repeat2 조건이다.

## 배포 후보 문제
가져온 모델은 已导入로 표시됐지만 파일명 기록은 未复测 상태였다. live.py driver는 완주한 모델을 찾지 못했다. 가져온 모델을 웹 고급 학습에서 3분 추가 학습하여 완주 이력을 생성했다. 이는 기존 가중치 그대로의 배포가 아니라 별도 학습 모델 생성이다.

## 드라이버 생성
kart-train에서 실행:
```bash
.venv/bin/python -u webclone/live/live.py driver village_R01 \
  --kart 1636 --repeat 2 --mode 个人 \
  --speed-version 国服 --speed-tier 标准
```
학습 환경과 page driver 모두 97.648 s, 3052 decisions. 250264개 관측값과 3052개 행동 결정의 불일치 0. 해당 평가 조건에서의 일치성 검증이며 모든 환경으로 일반화하지 않는다.

## 게임 접속
학습 패널(8890)의 AI 驾驶 버튼으로 게임에 진입한다. 단순 8895 주소 접속에서는 AI UI가 나타나지 않았고 AI 驾驶 경유 후 광명기사 드라이버 목록 및 관람을 확인했다. 원본 97.136 s 모델과 배포 97.648 s 모델은 구분하여 보존한다. 원본 최고 기록 KSV는 별도 리플레이용이다.

## 향후
웹 학습을 기본으로 사용하고 CLI는 UI에서 지원하지 않는 실험에 활용한다. 기존 CLI 모델의 가중치 변경 없는 직접 배포는 아직 검증하지 않았다.
