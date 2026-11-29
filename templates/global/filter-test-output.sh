#!/bin/bash
# Send Claude only the last 100 lines of test command output. Other commands are left untouched.
input=$(cat)
cmd=$(printf '%s' "$input" | jq -r '.tool_input.command')
pattern='^(npm test|pytest|go test)( [^;&|<>`$#\\[:cntrl:]]*)?$'
if [[ "$cmd" =~ $pattern ]]; then
  printf '%s' "$input" | jq --arg c "set -o pipefail; $cmd 2>&1 | tail -n 100" \
    '{hookSpecificOutput: {hookEventName: "PreToolUse", updatedInput: (.tool_input + {command: $c})}}'
else
  echo '{}'
fi
