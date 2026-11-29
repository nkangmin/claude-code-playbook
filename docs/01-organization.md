# 01. Agent organization and role separation

**What** One file per role in `.claude/agents/`. Coordinator → analysis → debate (for/against) → decision → verification → execution → report, plus agents for development checks, monitoring and outside paperwork.

**Why** If one agent proposes, approves and executes, it ends up reviewing itself.

**How**
- The proposer, the vetoer, the executor and the reporter are different agents.
- Layout of a definition file: frontmatter (`name`, `description`, `model`, `tools`) + `Mission` / `Output JSON schema` / `Specific rules` / `Common rules`.
- Minimal tools: analysts get `Read` only, judging and execution get `Read, Bash`, the web collector gets only `WebSearch, WebFetch` (no files, no terminal).
- Independent analyses are called in parallel in one go. Monitors run one per target (with an upper bound).
- In the environment used, a subagent could not call other agents, so the **main session** acts as coordinator through a slash command.

**Limits** More agents mean more call cost and more files to maintain. Whether more roles give better quality was not measured.

Template: [agents](../templates/project/.claude/agents)
