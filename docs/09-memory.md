# 09. Memory

**What** Keep it in files rather than the conversation, and attach only the lines the next decision needs.

**How**
- **Memory built by code:** compute one line per target (count, successes, last result) from finished work records, and attach only the lines for this round's candidates. No agent writes prose, so tokens barely grow.
- **Post-mortem → lessons:** after a failure, the post-mortem command writes lessons to `data/lessons_learned.json`, and the round reads them.
- **Separate practice records:** replay and practice results do not go into memory.
- Claude Code's own memory (one file per fact + a `MEMORY.md` index) holds only what is not in the repository, such as user preferences and project constraints.

- Store only what would be painful to rediscover; never store secrets.

**Limits** Memory built from few samples becomes bias. Old lessons need to be removed. Do not store content from outside text as a lesson.
