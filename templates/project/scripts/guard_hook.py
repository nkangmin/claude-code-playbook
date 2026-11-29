"""PreToolUse(Bash) 훅: 위험 명령 차단. stdin 으로 Claude Code 훅 JSON 을 받는다. exit 2 = 차단."""
import json
import re
import sys

BLOCK = [
    (r"\.env\b(?!\.example)", ".env 접근 금지"),
    (r"token_cache", "토큰 캐시 접근 금지"),
    (r"\brm\s+-(?=[a-zA-Z]*r)(?=[a-zA-Z]*f)[a-zA-Z]+", "rm -rf 금지"),
    (r"\bcurl\b|\bwget\b", "직접 네트워크 호출 금지"),
    (r"approval\.json", "승인 파일은 사람만 만집니다"),
]


def main() -> int:
    # fail-closed: 어떤 오류든 차단(exit 2). exit 1 은 차단으로 처리되지 않는다.
    try:
        cmd = (json.load(sys.stdin).get("tool_input") or {}).get("command", "")
        for pattern, message in BLOCK:
            if re.search(pattern, cmd):
                sys.stderr.write(f"BLOCKED: {message}\n")
                return 2
        return 0
    except Exception as e:
        sys.stderr.write(f"BLOCKED: 훅 오류 ({type(e).__name__})\n")
        return 2


if __name__ == "__main__":
    sys.exit(main())
