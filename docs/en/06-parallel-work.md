# 06. Working in parallel

**What** Three ways to run more than one thing at once, picked by what comes back.

| Need | Use | Returns |
|---|---|---|
| A search or review whose answer you need now | Subagent ([14](14-agent-organization.md)) | A summary into this session |
| A separate change you will review on its own | A second session in a git worktree | A branch |
| The same edit over many files | `claude -p` in a loop ([19](19-unattended-runs.md)) | One commit per file |

**Why** A subagent keeps file dumps out of your context. A worktree keeps two writers out of each other's files. A loop turns a 200-file change into 200 small, checkable runs.

**How**
- **Worktree session:** `claude --worktree feature-auth` (or `-w`) starts Claude in a separate checkout on its own branch ([common workflows](https://code.claude.com/docs/en/common-workflows)). The repository needs at least one commit. Ignored files such as `.env` and installed dependencies are not copied; list files to copy in `.worktreeinclude` (gitignore syntax).
- **Writer and reviewer:** one session writes; a second, fresh session reviews the diff without having watched it being written. Give the reviewer read-only tools (`tools: Read, Grep, Glob` for a subagent).
- **Loop:** test the prompt on three files first, then run the rest.
```bash
for f in $(cat files.txt); do
  claude -p "Migrate $f from requests to httpx. Run its tests. Commit only if they pass." \
    --allowedTools "Read,Edit,Bash(pytest *),Bash(git add *),Bash(git commit *)" --max-turns 20
done
```
  Skipping `--bare` keeps the guard hooks on ([19](19-unattended-runs.md)).
- **Rule:** never two writers on the same files. Split by folder or file list before starting.

**Limits** Each session or loop run pays for its own context; parallel work saves time, not tokens. Merging branches back is still yours to do. How much faster this is was not measured here.
