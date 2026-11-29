# 08. 슬래시 명령과 스킬

**무엇** 반복 절차를 `.claude/commands/*.md` 로 만들어 `/이름` 으로 실행합니다.

**어떻게** ([commands](../templates/project/.claude/commands))
- frontmatter: `description`, `argument-hint`, `model`. 인자는 `$ARGUMENTS`.
- 본문은 번호 절차. 스크립트 종료 코드로 분기를 정합니다(예: 0 진행, 10 반복, 20 중단).
- 끝에 "절대 규칙" 절. 시작·정지·라운드·모드·사후 복기를 각각 명령으로 둡니다. 복기 명령은 실행 동작 없이 분석만 합니다.
- 다른 도구용으로는 `.agents/skills/<이름>/SKILL.md`(frontmatter `name`, `description`)로 옮겼습니다.
- 모든 도구가 읽도록 `CLAUDE.md` 와 같은 내용의 `AGENTS.md` 를 둡니다.

**한계** 사본이 생기므로 한쪽만 고치면 어긋납니다. 명령은 지시문이라 강제력이 없습니다.
