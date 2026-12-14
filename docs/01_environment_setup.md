# 01. 개발 환경 구축

2026-12-14. M1 Pro 10코어, RAM 16 GiB, 초기 SSD 여유 60 GiB. Xcode CLI clang 21, Git 2.54.0.

기존 Anaconda는 ARM64 Python 3.12.7이며 libmamba가 libarchive.20.dylib를 찾지 못했다. 수리하지 않았다. /usr/local Homebrew는 Rosetta 실행 중 ARM64 Xcode 라이브러리와 충돌했다. /opt/homebrew의 ARM64 Homebrew와 Node 22.23.2를 재사용했다.

전역 Shell 설정을 변경하지 않고 다음 자식 Shell을 사용했다.
```sh
env -i HOME="$HOME" USER="$USER" LOGNAME="$USER" TERM="$TERM" SHELL=/bin/zsh PATH="/opt/homebrew/bin:/opt/homebrew/sbin:/usr/bin:/bin:/usr/sbin:/sbin" /bin/zsh -f
PROMPT='(KartPilot) %~ %# '
```
환경변수 격리이며 파일시스템 격리는 아니다. CONDA_PREFIX가 비어 있고 brew/node가 /opt/homebrew에서 실행됨을 검증했다.

Python 3.12 설치 전 brew dry-run에서 공유 의존성 변경을 확인했다. 공식 방식 재현을 우선하여 ARM Homebrew로 설치했다. mpdecimal 4.0.1 신규 설치, ca-certificates 2026-12-03, readline 8.3.6, sqlite 3.55.0, xz 5.8.5 설치 로그를 확인했다. OpenSSL은 다운로드만 확인되어 실제 변경 여부 미확인. PX4 tap 신뢰 설정 및 Anaconda는 수정하지 않았다. 기존 PX4/ROS 2 전체 기능은 재검증하지 않았다.
