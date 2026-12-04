# 02. CLAUDE.md 쓰기

**무엇** Claude가 코드를 읽어서는 알 수 없는 규칙만 담은 짧은 파일. 모든 세션에 불러온다.

**왜** 모든 줄이 매 턴 읽히고 작업과 주의를 다툰다. 컨텍스트 파일 연구에서 이런 파일은 대체로 성공률을 올리지 못했고 추론 비용을 20% 넘게 늘렸으며, 표준이 아닌 관행에서만 도움이 됐다([20](20-evidence.md)). 그러니 줄은 적게, 뻔하지 않은 것만.

**어디에 두나** ([memory 문서](https://code.claude.com/docs/en/memory))
| 파일 | 범위 |
|---|---|
| `~/.claude/CLAUDE.md` | 나, 모든 프로젝트 (설치기가 여기에 블록을 넣는다, [13](13-install.md)) |
| `./CLAUDE.md` 또는 `./.claude/CLAUDE.md` | 프로젝트, git으로 공유 |
| `./CLAUDE.local.md` | 나, 이 프로젝트. `.gitignore`에 추가 |
| 하위 폴더의 `CLAUDE.md` | Claude가 그 폴더 파일을 다룰 때만 불러옴 |
| `paths:`가 있는 `.claude/rules/*.md` | 맞는 파일을 다룰 때만 불러옴([09](09-memory.md)) |

작업 폴더와 모든 상위 폴더의 파일이 루트부터 차례로 시작 시 불러진다. `@docs/x.md`는 다른 파일을 가져온다(가져오는 파일 기준 상대 경로, 최대 네 단계). `/init`이 초안을 쓰고, `/memory`가 불러온 것을 보여준다.

**넣을 것, 뺄 것**
- 넣을 것: 빌드·테스트 명령, 기본과 다른 관례, 항상 지켜야 하는 규칙, 뻔하지 않은 위치.
- 뺄 것: 저장소를 읽으면 알 수 있는 모든 것. "코드를 읽으면 알 수 있나?", "실제로 찾아볼까?"를 묻는다. 파일당 200줄 아래로.
- 절대 깨지면 안 되는 규칙은 여기에 두지 않는다. 훅이나 deny 규칙을 쓴다([11](11-hook-guard.md)). 무시되는 규칙에 "IMPORTANT"를 붙여도 거의 안 고쳐진다. 파일이 너무 길거나, 강제해야 하는 규칙이다.

**확인한 명령에서 시작** `/kit-init`([templates/basic](../../templates/basic/.claude/skills/kit-init/SKILL.md), 플러그인, `install.py --agents`에 있음)은 프로젝트의 매니페스트와 CI를 읽고, 테스트 명령을 한 번 돌리고, 15줄 이내로 쓴다. 명령마다 통과, 실패, 안 돌림을 적고, 처음 온 사람이 틀릴 규칙만 넣는다. 이미 있는 CLAUDE.md는 덮어쓰지 않고 diff를 보여준다. 내장 `/init`과 달리 모든 명령 줄에 실제로 돌렸는지가 적힌다. 작은 평가 프로젝트에서 6줄을 썼고, 전체 테스트와 단일 테스트를 돌렸으며, 재시도 코드가 실제로 대기하니 테스트에서 patch해야 한다는 점을 적었다.

**예시: 전과 후**
```markdown
# 나쁨: 모델이 알거나 읽을 수 있는 4줄
This is a FastAPI project using PostgreSQL.
Write clean, readable code. Follow best practices.
The routes are in app/routes/.
IMPORTANT: ALWAYS write tests!!!
```
```markdown
# 좋음: 짐작할 수 없는 것만
- 테스트: `make test` (먼저 `docker compose up db` 필요. 그냥 pytest는 fixture에서 실패).
- 금액은 어디서나 정수 센트. float 금지.
- `migrations/`는 직접 고치지 말고 `make migration name=...`을 실행.
```
[setup/CLAUDE.ko.md](../../setup/CLAUDE.ko.md)의 전역 규칙도 같은 생각을 따른다. 행동 규칙 10줄, 프로젝트 사실 없음, 중요한 것을 먼저(모델은 앞쪽 지시를 더 잘 따른다, [20](20-evidence.md)).

**관리** Claude가 같은 실수를 반복하면 한 줄을 넣고, 더는 중요하지 않은 줄은 지운다. 코드처럼 리뷰한다. git에서, 그 줄이 필요해진 변경과 함께.

**한계** 어떤 줄이 실제로 행동을 바꾸는지는 여기서 측정하지 않았다. 규칙을 넣은 뒤 다음 몇 세션에서 그 실수가 사라지는지 보고, 변화가 없으면 뺀다.
