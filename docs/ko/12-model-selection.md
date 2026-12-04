# 12. 모델과 에이전트 팀 고르기

**무엇** 시작 전에 작업 크기를 판단하고, 조율자의 모델, 서브에이전트를 쓸지 말지, 각자 어떤 모델을 줄지 정한다.

**왜** 모든 일에 가장 강한 모델을 쓰면 느리고 한도를 빨리 쓴다. 모든 일에 가장 가벼운 모델을 쓰면 어려운 일에서 실패한다. 서브에이전트는 메인 세션보다 똑똑하지 않다. 병렬로 읽기와, 코드를 쓰지 않은 쪽의 리뷰에 도움이 되고, 각자 자기 토큰을 쓴다([best practices](https://code.claude.com/docs/en/best-practices), [sub-agents](https://code.claude.com/docs/en/sub-agents)).

**1단계: 작업 크기 판단**
| 크기 | 징후 | 구성 |
|---|---|---|
| 쉬움 | 한 곳, 고칠 것이 분명, 되돌리기 쉬움 | 서브에이전트 없음. 메인 세션이 한다 |
| 중간 | 여러 파일, 목표가 분명 | 메인 세션이 하고, 넓은 검색은 `haiku` 서브에이전트에 맡겨 파일 내용이 컨텍스트에 쌓이지 않게 한다 |
| 어려움 | 목표가 모호, 설계 선택, 위험하거나 되돌릴 수 없음, 독립된 부분이 많음 | 계획부터([01](01-daily-workflow.md)), 그다음 아래 팀 |

크기뿐 아니라 위험으로도 판단한다. 인증이나 돈에 관한 한 줄 변경은 어려운 일이다.

**2단계: 조율자 (메인 세션)**
- 조율자는 계획하고, 일을 나누고, 결과를 읽고, 결정한다. 모델은 시작할 때 고른 것이다(`/model`, `claude --model`, 설정의 `model`). 작업 중 스스로 바꿀 수 없으니 시작할 때 고른다.
- `opusplan`은 plan mode에서는 `opus`, 실행에서는 `sonnet`을 쓴다([model config](https://code.claude.com/docs/en/model-config)). 설계와 일상 수정이 섞인 일에 좋은 기본값이다.
- 처음부터 끝까지 어려운 일은 `opus`. 요금제에 있다면 가장 어렵고 긴 일에 `fable`. 대부분의 일상 코딩은 `sonnet`(공식 비용 문서: Sonnet이 대부분의 코딩을 잘 처리하고, Opus는 아키텍처와 여러 단계 추론에 남겨 두라).

**3단계: 어려운 작업 팀**
| 역할 | 모델 | effort | 도구 | 이유 |
|---|---|---|---|---|
| 검색자 (파일 찾기, 로그 읽기, 요약) | `haiku` | `low` | Read, Grep, Glob | 싸게 읽고 요약만 돌려준다 |
| 구현자, 독립 부분마다 하나 | `sonnet` | `medium` | Read, Edit, Bash | 코드에 강하고 opus보다 싸다. 각자 다른 파일, 또는 각자 worktree([06](06-parallel-work.md)) |
| 리뷰어 (새 컨텍스트) | `opus` | `high` | Read, Grep, Glob | 판단이 가장 중요한 자리이고, 작성자의 추론을 보지 않았다([03](03-review-and-verification.md)) |
| "완료" 판정 | 모델 없음 | | 테스트, 타입 검사, CI | 말로 설득해 통과시킬 수 없다([16](16-code-veto.md)) |

바로 쓰는 정의: [templates/basic/.claude/agents](../../templates/basic/.claude/agents). 같은 템플릿의 `/team`은 시작 전에 Claude가 작업 크기를 판단하고 이 구성을 제안하게 한다.

**자동으로 하게 하는 규칙** 설치기의 규칙에 한 줄이 있어, Claude가 모든 작업의 크기를 판단하고 위 팀을 꾸리게 한다([setup/CLAUDE.ko.md](../../setup/CLAUDE.ko.md)). 세션 모델이 너무 가벼우면 `/model opusplan`을 권한다.

**모델 정하기** ([sub-agents](https://code.claude.com/docs/en/sub-agents))
- 에이전트 파일: `model: haiku | sonnet | opus | fable | inherit` 또는 전체 id, 그리고 `effort: low | medium | high | xhigh | max`(쓸 수 있는 단계는 모델에 따라 다름).
- 여러 곳에 정해져 있을 때 순서: 메인 세션이 에이전트를 부르며 넘기는 `model`, 파일의 `model`, `CLAUDE_CODE_SUBAGENT_MODEL`, 메인 세션 모델. `CLAUDE_CODE_SUBAGENT_MODEL_FORCE=1`이면 환경 변수가 모든 것을 이긴다(v2.1.257+).
- 내장 에이전트: Explore는 부모 모델을 쓰고(구독 계정에서는 `opus`로 돈다), Plan과 general-purpose는 물려받는다. 싼 검색에는 `haiku` 검색자를 직접 정의한다.
- `/model`로 바꾸면 물려받는 서브에이전트도 모두 바뀐다. 싼 역할은 파일에 `model`을 적어 싸게 유지한다.
- 세션과 `model`이 다른 스킬·에이전트는 캐시 없이 시작하므로, 바꿀 때마다 컨텍스트를 다시 읽는다([10](10-token-saving.md)).

**에이전트 파이프라인에서는** ([14](14-agent-organization.md)) 같은 생각을 역할별로 고정한다:
| 모델 | 맡기는 일 |
|---|---|
| haiku | 단순 분류, 요약, 투표, 감시, 번역 |
| sonnet | 찬반 토론, 중간 판단, 웹 서류 수집 |
| opus | 조율, 배분, 거부권 |

무인 조율은 최상위 모델을 먼저 쓰고, "usage credits required" 오류가 나면 대체 모델로 다시 돈다. 추가 구매 없음([run_headless.py](../../templates/agent-pipeline/scripts/run_headless.py)).

**예시** 세션을 opus로 바꿔도 싸게 유지되는 검색자:
```markdown
---
name: searcher
description: Finds files and facts in the repository and returns a short summary with paths
model: haiku
effort: low
tools: Read, Grep, Glob
---
Search, read only what is needed, and answer in at most 10 lines with file paths and line numbers.
```
실제로 무엇이 돌았는지 확인: `claude -p --output-format json`의 `modelUsage` 필드에 쓰인 모델이 나온다.

**한계** 싸다고 늘 좋지는 않다. 작은 시험 하나에서 haiku는 웹 수집 3번 모두 빈손이었고 sonnet은 찾았다. 에이전트 팀(실험 기능)은 팀원이 plan mode로 돌 때 보통 세션의 약 7배 토큰을 쓴다(공식 비용 문서). 팀은 작게 유지한다. 이 크기 판단 규칙이 결과를 낫게 하는지는 여기서 측정하지 않았다. [evals](../../evals)가 그것을 시험할 곳이다. 모델 이름과 사용 가능 여부는 요금제에 따라 다르고 시간이 지나며 바뀐다.
