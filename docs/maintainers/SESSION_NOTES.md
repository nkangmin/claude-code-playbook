# 세션 기록 — 2026-12-04 GitHub README 반영

다음 세션 인계용. 플레이북 본문은 아니다(필요 없으면 지운다).

## 요청
1. 스타 많은 Claude Code 저장소 README를 읽고 이 플레이북에 맞는 것을 적용.
2. 범위 확대: 클로드 코드·에이전트 저장소를 스타·npm 다운로드·추천 순으로 모아 README 전부 읽고 적용.

제약: 표준 라이브러리만, 규칙은 적게, en/ko 병렬 유지, 효과 숫자는 측정한 것만, 출처는 docs/13.

## 읽은 것 (38개)
- 1라운드: karpathy-skills, ponytail, rtk, gstack, caveman, headroom, claude-code-best-practice 외 목차만 본 ECC, agent-skills, claude-mem, codegraph, graphify, awesome-claude-skills, awesome-claude-code, learn-claude-code, ruflo.
- 2라운드: superpowers, anthropics/skills, claude-code, claude-code-action, claude-agent-sdk-python, opencode, codex, gemini-cli, cline, OpenHands, security-audit-skill, context7, playwright-mcp, ccusage, claude-code-router, deer-flow, oh-my-openagent, agency-agents, pi, autoresearch, task-master, gsd-core (+ 1라운드 목차만 본 것 정독).
- npm 월간 다운로드(참고): codex 116.8M, claude-agent-sdk 85.2M, claude-code 70.6M, playwright/mcp 45.3M, ccusage 1.01M, claude-mem 583k.
- 이 기기에는 `gh`가 없어 GitHub REST API를 curl로 썼다.

## 바꾼 것
| 파일 | 내용 | 출처 |
|---|---|---|
| global/CLAUDE.en.md, CLAUDE.ko.md | "변경은 최소로" 1줄, "분기·파싱·돈·보안 로직엔 작은 테스트" 1줄 | karpathy-skills, ponytail |
| global/hooks/playbook_trim_tests.py | 잘린 테스트 출력의 전체 로그를 임시 파일에 남기고 경로 표시 | rtk |
| global/hooks/playbook_guard.py | `git checkout -- / .`, `git restore`(--staged 제외), `find -exec rm`에 물음 | ECC |
| global/guard_replay.py (신규) | 과거 Bash 명령을 가드에 재생해 오탐률 측정 | gstack |
| global/token_report.py | 캐시 쓰기/읽기 열 분리 | caveman, ccusage |
| tests/test_install.py | trim 래퍼, 새 가드 패턴 테스트 | — |
| docs/06, 09, 12, 13 | 습관, 미적용 목록과 이유, 가드 재생 결과, 출처 표, 절감 주장 읽는 법 | — |

## 검증
- `python3 -m unittest discover -s tests` → 11개 통과.
- trim 래퍼: 150줄 실패 시 종료 코드 1 유지 + 경로 출력, 5줄이면 경로 없음.
- 가드 재생(이 기기): 서로 다른 명령 1,614개 중 40개(2.48%) 물음. 대부분 실제 `rm -rf`(임시 폴더 다수), 약 4개는 grep/heredoc 글자에 걸린 오탐.
- 확인 안 함: 새 규칙의 품질 효과, Windows Git Bash에서 `mktemp`, 저장소들의 숫자 재현.

## 적용하지 않은 것 (이유)
- claude-mem, codegraph, graphify, context7, claude-code-router, headroom, rtk 프록시: Node·데몬·외부 서비스·키 필요.
- Stop 검증 훅(gstack 42/66): 대화 기록으로 "검증했는지" 판정이 부정확할 수 있어 규칙으로 유지.
- 압축 후 규칙 재주입(superpowers), 반박 에이전트(cloudflare), keep-or-discard 루프(autoresearch), `install.py --check`, `PLAYBOOK_DISABLED_HOOKS`: 측정 근거 없음. 다음 후보.

## 2026-12-04 후속: 가드 오탐 줄이기 (커밋 a260fad)
- `playbook_guard.py`: 따옴표 안 글자·heredoc 본문·`#` 주석은 검사에서 뺀다. 단 명령에 `bash`/`sh`/`zsh`/`eval`/`ssh`/`trap`/`xargs`/`source`/`pwsh`/`cmd`/`iex` 또는 `-c`가 있으면 원문 그대로 검사. `$(`·백틱이 든 큰따옴표는 남긴다.
- 지우는 대상이 모두 `/tmp/`, `/private/tmp/`, `/var/folders/`, `$TMPDIR/` 아래인 평범한 `rm -r`은 묻지 않는다(`/tmp` 자체, `/tmp/*`, `..`, 변수 경로, `$(...)` 안의 rm은 계속 묻는다).
- `guard_replay.py`가 `check()`를 쓰도록 바꿔 훅과 결과가 같다.
- 테스트 12개 통과. 재생(같은 1,669개): 53개(3.18%) → 37개(2.22%). docs/12에 반영.
- 남은 물음: 변수·프로젝트 폴더 `rm -rf`(실제 위험), `python3 -c`·`bash`가 섞인 명령 속 글자(실행 코드와 구분이 어려워 일부러 유지).
- `~/.claude` 재설치 완료: `--uninstall` 후 `--apply --lang ko`. lean 값은 원래 settings.json에 직접 있던 것이라 manifest 밖(`--lean` 미리보기도 차이 없음). 설치본 가드가 저장소와 같음을 확인.

## 남은 일
- 다음 후보(측정 근거 먼저): 압축 후 규칙 재주입, `install.py --check`, `PLAYBOOK_DISABLED_HOOKS`.
- 확인 안 함: Windows Git Bash에서 새 가드 동작, 새 규칙의 품질 효과.

## 2026-12-04 3라운드: 공식 문서·엔지니어링 글·GitHub 2차
- 읽은 것: code.claude.com 문서 34쪽(subagents, skills, hooks, permissions, headless, prompt-caching, statusline, memory 등), anthropic.com/research 글 23편, GitHub 저장소 약 10개. 출처는 docs/13.
- 템플릿: settings.json 훅을 exec 형식 + `onFailure: "block"` + `Bash|PowerShell`로, allow 규칙 `x.py *`(공백), deny에 `Read(.env.*)`·`rm -fr`. `.claude/commands` → `.claude/skills/<name>/SKILL.md`(`disable-model-invocation: true`). run_headless.py에 `--max-turns 40 --permission-prompts none`(CLI 2.1.332에서 실제 실행 확인).
- 가드: 셸로 `.env`·`~/.ssh`·`~/.aws` 읽기에 물음(cc-safety-net 아이디어). 한계: 큰따옴표 안 `"$HOME/.ssh"`는 못 잡음. 테스트 13개.
- docs 01~09, 11~13: 서브에이전트 3단 중첩·frontmatter, structured_output, 별도 평가자, 훅 onFailure·deny 한계·허니토큰, 캐시 규칙, skills 이전, `.claude/rules` paths·MEMORY.md 200줄/25KB, 턴·예산 상한·`--bare`, statusline 퍼센트 기준(v2.1.336+ 압축 창 기준).
- 적용 안 함(다음 후보): Stop 게이트(taskmaster), 실패 연속 넛지 훅, agnix(런타임 필요), 실제 실패 20~50개로 평가 세트(pass^k).
- 확인 안 함: `autoDreamEnabled` 실효(설정 문서에 없음), 새 문서 항목들의 품질 효과, global/CLAUDE.*.md는 바꾸지 않음(규칙 수 유지).

## 2026-12-05 남은 후보 전부 진행
- `install.py --check`: 설치본과 저장소 차이(훅 파일, settings 훅 누락, 오래된 규칙 블록)를 보고, 다르면 종료 코드 1. CI에도 추가.
- `PLAYBOOK_DISABLED_HOOKS=guard,trim,nudge,compact,stop|all`: 훅은 설치된 채로 아무것도 안 하고 끝남.
- 새 훅(기본 설치): `playbook_nudge.py`(PostToolUseFailure Bash, 연속 3번 실패 시 접근 바꾸라고 알림), `playbook_compact.py`(SessionStart compact, 프로젝트 루트의 PLAN.md/PROGRESS.md/SESSION_NOTES.md 끝 8,000자 재주입). 규칙 재주입은 안 함: 공식 문서상 CLAUDE.md는 compact 후 다시 읽힘.
- `playbook_stop.py`: `--stop-gate`로만 설치. 코드 파일 수정 후 명령을 안 돌렸으면 한 번만 막음.
- 설치기: 훅을 PreToolUse 외 이벤트에도 넣고 빼도록 일반화(EVENTS, STOP).
- 측정 `global/session_replay.py`(로그 151개): Bash 실패 108번 중 nudge 3번, 503턴 중 Stop 게이트 1번(0.2%), compact 57번(10세션).
- 평가 세트: `global/eval_mine.py` → `~/.claude/playbook-evals/candidates.jsonl`(저장소 밖) 21개 후보(교정 19, 중단 2, 잡음 섞임). `global/eval_run.py`는 임시 복사본에서 `claude -p`를 k번 돌려 pass@k/pass^k. `--run` 없으면 횟수만 보여줌.
- 테스트 19개 통과. docs 06, 09, 12, 13 반영.
- `~/.claude` 재설치: 자동 모드가 막아 사용자가 직접 `--apply --lang ko` 실행. 이후 `--check` → matches this repo.
- 확인 안 함: 새 훅의 품질 효과, 후보 검토와 `eval_run.py --run` 실제 실행(사용량 소모), Windows에서 새 훅, settings `env`가 훅에 전달되는지(문서 미기재, Bash에선 보임).
- 사용자 지침: `~/.claude/CLAUDE.md` 맨 위(플레이북 블록 밖)에 "답변은 무조건 한국어로" 추가. 메모리에도 저장.
- 푸시: 처음엔 토큰에 `workflow` 권한이 없어 CI 파일 변경이 거부됨. 사용자가 `repo`+`workflow` 권한 토큰을 새로 만들어 직접 푸시해 해결.

## 다음 세션에서 할 일
1. 새 세션에서 새 훅이 실제로 도는지 확인: `/hooks` 대신 `~/.claude/settings.json`의 PostToolUseFailure·SessionStart 항목, Bash를 3번 일부러 실패시켜 넛지 문구가 나오는지.
2. 평가 후보 검토: `~/.claude/playbook-evals/candidates.jsonl` 21개 중 진짜 실패만 골라 `{"id","prompt","dir","check"}` 형식 tasks.jsonl로 만든다(저장소 밖에 둘 것: 대화 내용 포함).
3. `python3 global/eval_run.py tasks.jsonl --run -k 3`로 pass^k 기준값 측정(사용량 소모, 사용자 확인 후).
4. 기준값이 생기면 Stop 게이트(`--stop-gate`)·넛지 효과를 켜고 끈 채 비교.


## 2026-12-05 후속: 훅 확인·평가 후보 검토
- 훅 확인: `~/.claude/settings.json`에 PreToolUse(guard, trim)·PostToolUseFailure(nudge)·SessionStart compact 항목 있음. `install.py --check` → matches this repo. Bash를 일부러 3번 연속 실패시키자 3번째에 넛지 문구가 나옴(실제 동작 확인).
- 확인 안 함: compact 재주입 훅(이번 세션에서 압축이 일어나지 않음).
- 평가 후보 21개 검토 결과 tasks.jsonl로 만들 수 있는 것 0개(상세: `~/.claude/playbook-evals/review.md`, 저장소 밖). 대부분 실패가 아니거나(결정·범위 확장), 노션·캘린더·텔레그램 등 GUI/외부 서비스라 셸 check가 안 되고, 작업 폴더에 git이 없어 이전 상태도 없음.
- 따라서 3·4번(`eval_run.py --run`, Stop 게이트·넛지 비교)은 막힘. 대안 후보: 이 저장소 git 기록을 과제로 쓰기(부모 커밋에서 시작, 커밋 내용을 프롬프트로, check는 `python3 -m unittest discover -s tests`). 사용자 결정 필요.

## 2026-12-05 후속 2: 평가 기준값, 문서 보강
- 평가 과제 3개를 이 저장소 기록에서 만듦(`~/.claude/playbook-evals/tasks.jsonl`, snapshots/, hidden/). 숨긴 테스트로 판정, 부모=실패·정답=통과 확인.
- 기준값(플레이북 설치 상태, 기본 모델, k=3): guard-discard PPP, guard-secrets ..P, guard-quoted PPP → pass@3 100%, pass^3 67%, 약 15분. 실패 시도는 임시 폴더가 지워져 원인 미확인. docs/12 반영.
- 문서: 14~20 추가(일상 흐름, CLAUDE.md, 병렬, MCP, 리뷰·검증, 세션·인계, 권한·샌드박스), 01~11 예시, README 입구. 검사기 `/Users/me` 허용 + 테스트(20개). 푸시 완료(1a08083까지).
- 남은 부족: 효과 측정(과제 3개뿐, 가드 영역만), 한국어판 없음, 템플릿이 파이프라인 전용, Windows·compact 훅 미검증, 문서 속 명령·링크 자동 확인 없음, 그림 없음.
- 다음 후보: 평가 과제를 가드 밖 일반 작업으로 늘리기(실패 시도 출력 보존 옵션도), 문서 명령·링크 확인 CI, 한국어판.

## 2026-12-05 후속 3: 에이전트 구성, 모델 비교, 이름 변경
- 구조 개편: global→setup, templates/project→agent-pipeline, templates/basic 신설, scripts/publish.py→tools/release.py, 문서 01~20 재번호, 한국어판 docs/ko, 플러그인(starter-kit) + 마켓플레이스, 문서 검사기 tools/check_docs.py와 CI 단계.
- 에이전트 구성: 작업 크기(쉬움·중간·어려움)와 위험으로 판단하는 규칙 2줄(setup/CLAUDE.*), 검색자(haiku)·구현자(sonnet)·리뷰어(sonnet, 위험 시 opus) 에이전트, `/team`·`/handoff` 스킬, `install.py --agents`. 토큰 절약 규칙 8개는 docs 12.
- 평가: evals/ 과제 6개(어려운 것 2개 추가). 모델 비교(k=2): haiku·sonnet·opus 모두 pass^2 100%. 시도당 토큰 115.8k·94.6k·101.3k, 비용 $0.007·$0.110·$0.231. 세트가 쉬워 품질 차이를 못 가름. 원자료는 `~/.claude/playbook-evals/models-2026-12-05/`(저장소 밖).
- `~/.claude` 재설치(`--uninstall` 뒤 `--apply --lang ko --agents`), `--check` → matches this repo. 맨 위 한국어 지침 유지 확인.
- 저장소 이름: GitHub 설정에서 사용자가 claude-code-starter-kit으로 바꾼 뒤 `git remote set-url origin https://github.com/nkangmin/claude-code-starter-kit`.
- 커넥터: 실수로 켠 Claude Docs(문서 편집기) 끔. 추천 플러그인(github, plugin-dev, Claude Security, commit-commands, token-usage)은 카드만 띄움, 설치는 사용자 몫.
- 다음 후보: 모델 차이가 드러나는 더 어려운 평가 과제, 크기 판단 규칙 켜고 끈 비교.

## 2026-12-05 후속 4: 1.1.0 (플러그인, 가드, /kit-init, 평가)
- 사용자 요청: "GitHub에서 제일 뛰어나려면" 스스로 판단해 적용. 순서 B→C→E→A→D로 합의.
- B 플러그인: setup/agents, setup/skills에 templates/basic 복사본(동일성 테스트). `--plugin-dir setup` headless에서 starter-kit:searcher/implementer/reviewer와 team이 보임(handoff는 사용자 전용).
- C 가드: 새 패턴, 따옴표 한 번에 해석, EXECUTES_TEXT를 걸러낸 글에서 검색. opus 리뷰가 초안의 회귀 8개를 찾아 모두 고침(명령 치환 안 따옴표, 따옴표 속 인터프리터, force push 경계). 실제 명령 2,331개 오탐 5.53%→3.73%. tests/guard_corpus.jsonl: 위험 80개 중 68개 묻기, 놓침 12개 이유와 기록, 평소 명령 25개 0건.
- E `/kit-init`: 샘플 프로젝트에서 6줄 CLAUDE.md, 테스트 실제 실행. headless에서 프롬프트는 `--allowedTools`보다 앞에 둬야 함(아니면 값으로 읽힘).
- A: 과제 3개 추가(semver, money, inventory, 총 9개). haiku 1회 파일럿 모두 통과 → 통과율 천장, 토큰·비용 비교로 전환. `eval_run.py --vanilla`(`--setting-sources project,local`)로 켬/끔 비교 준비, 끔에서 사용자 규칙·가드가 빠지는 것 확인. 전체 켬/끔 실행은 사용자 승인 대기(사용량 소모).
- D: CHANGELOG.md, docs/maintainers/LISTING.md(설명, topics, awesome 목록 문안), README 실제 화면.
- 남은 일: 켬/끔 전체 실행(승인 후), GitHub 이름 변경·topics·태그 v1.1.0·목록 제출(사용자), 더 어려운 과제(실제 실패에서).

## 2026-12-05 후속 5: 1.2.0 (토큰: 큰 출력)
- 사용자 결정: 전체 켬/끔 실행은 기능을 더한 뒤 마지막에. 토큰 절감 우선.
- 측정(메인 세션만, 서브에이전트 기록 제외 — 처음엔 포함해서 WebFetch 23%로 잘못 봤음): Bash 44.5%, MCP 30.6%, Read 15.1%, WebSearch 4.0%.
- Claude Code는 Bash 출력이 약 12~15KB를 넘으면 파일+2KB 미리보기로 바꾼다(시험). `BASH_MAX_OUTPUT_LENGTH`(문서화됨)로 낮출 수 있음. 그래서 Bash 감싸기는 하지 않음.
- 읽기 가드 훅(20KB 넘는 범위 없는 Read 거부): 재생 추정 7.3%, 작은 시험 150k/194k vs 191k/262k(각 2회).
- web-reader 에이전트(sonnet), 규칙 한 줄. 이 앱에선 2.4%.
- tools/output_replay.py 추가. 남은 일: 전체 켬/끔 실행(사용자 승인), GitHub 이름 변경 등.

## 2026-12-05 후속 6: 1.3.0 컨텍스트 훅, 1.4.0 도구 관리
- 켬/끔 A/B 완료(9과제×3회, Sonnet): 킷 27/27, 바닐라 24/27(hard-expression-eval 0/3). 토큰 −24%, 비용 −11%. 원자료 ~/.claude/playbook-evals/onoff-2026-12-05. 실행 중 find-skills 설치로 일부 오염.
- UserPromptSubmit 컨텍스트 훅(100k부터 50k마다 한 줄). 리뷰 후: 0-usage 응답 무시, 잘못된 환경값 기본값, 빈 session_id 건너뜀, 상태 파일은 ~/.claude/playbook-state.
- /hf-models(trust_remote_code는 승인 후만, 받을 포맷만 크기 합산), /toolkit(작업별 켜고 끄기, 동의는 ~/.claude/toolkit.json, 훅·보안 플러그인·설치 관리 스킬은 auto여도 안 끔).
- 사용자 동의: toggle auto, connectors auto, keep = find-skills, 키트 스킬, Hugging Face, GitHub.
- 남은 일: /toolkit 실제 작업에서 한 번 돌려 보기, 저장소 이름 변경·토픽·태그·awesome 등록(사용자).
