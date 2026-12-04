# 15. Passing JSON between steps

**What** An agent answers with a single JSON object in a fixed shape, and the next step receives only that JSON and file paths, not the conversation history.

**Why** Context does not pile up, and code can read and check the answer.

**How**
```json
{"agent":"reviewer","verdict":"APPROVED|VETO","violations":["..."],"reason":"150 characters max"}
```
- The definition file states "return only this" with the schema, and caps the reason field at 150 characters. One retry.
- A script records it: size limit, agent ID check, JSON syntax check, then save ([pass_step.py](../../templates/agent-pipeline/scripts/pass_step.py)).
- For unattended `claude -p`, `--output-format json --json-schema '<schema>'` returns the answer in `structured_output`. It is missing when the model declines, so check it exists before use.
- Pass large JSON through stdin (heredoc) instead of a command argument to avoid quoting problems.

**Example** (template output)
```bash
echo '{"agent":"analyst","verdict":"APPROVED"}' | python3 scripts/pass_step.py analyst   # exit 0, saved to data/steps/analyst.json
echo 'not json' | python3 scripts/pass_step.py analyst                                  # "Rejected: not JSON", exit 1
```

**Limits** "Follow the schema" is only an instruction. Important fields must be checked again in code.
