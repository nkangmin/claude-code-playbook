#!/bin/bash
# 테스트 명령의 출력은 마지막 100줄만 Claude 에게 보낸다. 그 밖의 명령은 건드리지 않는다.
input=$(cat)
cmd=$(printf '%s' "$input" | jq -r '.tool_input.command')
pattern='^(npm test|pytest|go test)( [^;&|<>`$#\\[:cntrl:]]*)?$'
if [[ "$cmd" =~ $pattern ]]; then
  printf '%s' "$input" | jq --arg c "set -o pipefail; $cmd 2>&1 | tail -n 100" \
    '{hookSpecificOutput: {hookEventName: "PreToolUse", updatedInput: (.tool_input + {command: $c})}}'
else
  echo '{}'
fi
