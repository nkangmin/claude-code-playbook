# 06. 병렬로 일하기

**무엇** 여러 일을 한 번에 돌리는 세 가지 방법. 무엇이 돌아오는지로 고른다.

| 필요 | 쓸 것 | 돌아오는 것 |
|---|---|---|
| 지금 답이 필요한 검색이나 리뷰 | 서브에이전트([14](14-agent-organization.md)) | 이 세션으로 요약 |
| 따로 리뷰할 별도 변경 | git worktree의 두 번째 세션 | 브랜치 |
| 많은 파일에 같은 수정 | 반복문 속 `claude -p`([19](19-unattended-runs.md)) | 파일당 커밋 하나 |

**왜** 서브에이전트는 파일 내용을 내 컨텍스트 밖에 둔다. worktree는 두 작성자가 서로의 파일을 건드리지 않게 한다. 반복문은 200개 파일 변경을 작고 확인 가능한 200번의 실행으로 바꾼다.

**어떻게**
- **worktree 세션:** `claude --worktree feature-auth`(또는 `-w`)는 자기 브랜치를 가진 별도 체크아웃에서 Claude를 시작한다([common workflows](https://code.claude.com/docs/en/common-workflows)). 저장소에 커밋이 하나 이상 있어야 한다. `.env` 같은 무시된 파일과 설치된 의존성은 복사되지 않는다. 복사할 파일은 `.worktreeinclude`(gitignore 문법)에 적는다.
- **작성자와 리뷰어:** 한 세션이 쓰고, 작성 과정을 보지 않은 새 세션이 diff를 리뷰한다. 리뷰어에게는 읽기 전용 도구를 준다(서브에이전트라면 `tools: Read, Grep, Glob`).
- **반복문:** 먼저 파일 세 개로 프롬프트를 시험하고 나머지를 돌린다.
```bash
for f in $(cat files.txt); do
  claude -p "Migrate $f from requests to httpx. Run its tests. Commit only if they pass." \
    --allowedTools "Read,Edit,Bash(pytest *),Bash(git add *),Bash(git commit *)" --max-turns 20
done
```
  `--bare`를 빼면 가드 훅이 켜진 채로 돈다([19](19-unattended-runs.md)).
- **규칙:** 같은 파일에 작성자 둘을 두지 않는다. 시작 전에 폴더나 파일 목록으로 나눈다.

**한계** 세션이나 반복 실행마다 자기 컨텍스트 비용을 낸다. 병렬 작업은 시간을 아끼지 토큰을 아끼지 않는다. 브랜치를 다시 합치는 일은 여전히 내 몫이다. 얼마나 빨라지는지는 여기서 측정하지 않았다.
