# 02. KartSim 설치 및 오류 해결

기준 커밋: `6c631c8ca1c8ad5986823602b1b5da181052a9e4` (2026-12-08).

```sh
cd ~/Projects/KartPilot
GIT_LFS_SKIP_SMUDGE=1 git clone --depth 1 --branch main https://github.com/kbl13350/KartSim.git
```
221.45 MiB 다운로드 후 git-lfs filter-process 실행 실패로 checkout이 중단되었다. 사용자 전역 Git 설정에 LFS 필터가 있었지만 실행 파일은 없었다. 새 저장소에서만 다음 명령으로 복구했다.
```sh
cd KartSim
git -c filter.lfs.process= -c filter.lfs.smudge= -c filter.lfs.clean= -c filter.lfs.required=false restore --source=HEAD --staged --worktree :/
git status --short --branch
```
주의: restore는 작업 파일을 덮어쓰므로 수정사항이 없는 최초 복제 상태에서만 사용했다. 전역 설정 변경 없음. 상태는 main...origin/main, 저장소 678 MiB (.git 226 MiB).

ARM Homebrew Python 3.12.16 설치 후 `kart-train`에서 실행:
```sh
KART_TOOL_DIRS="" sh start.command
```
공식 스크립트가 .venv 및 의존성과 게임 리소스를 설치했다. PyTorch 다운로드는 SJTU 미러 0.39 MiB/s에서 NJU로 자동 전환됐다. 학습 패널 19:40경 확인 (19:20경 시작, 약 21분). 설치 경고가 있었던 macOS 지원 및 PX4 tap 설정은 변경하지 않았다.
