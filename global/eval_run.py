#!/usr/bin/env python3
"""Runs an eval set k times per task and reports pass@k and pass^k.

  python3 global/eval_run.py TASKS.jsonl            show what would run (spends nothing)
  python3 global/eval_run.py TASKS.jsonl --run -k 3 run it (uses your Claude usage)

One task per line: {"id": "...", "prompt": "...", "dir": "project folder", "check": "shell command"}
Each trial runs `claude -p` in a fresh copy of "dir" (the original is never touched),
then runs "check" in that copy: exit code 0 is a pass. pass^k (all k trials pass)
measures consistency; pass@k (any passes) measures capability.
"""
import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

IGNORE = shutil.ignore_patterns(".git", "node_modules", ".venv", "__pycache__")


def scores(results):
    """{task id: [bool per trial]} -> (pass@k, pass^k) as fractions of tasks."""
    if not results:
        return 0.0, 0.0
    return (sum(any(r) for r in results.values()) / len(results),
            sum(all(r) and bool(r) for r in results.values()) / len(results))


def trial(task, model, timeout):
    with tempfile.TemporaryDirectory() as temp:
        work = Path(temp) / "work"
        shutil.copytree(Path(task["dir"]).expanduser(), work, ignore=IGNORE, symlinks=True)
        command = ["claude", "-p", task["prompt"], "--permission-mode", "acceptEdits", "--permission-prompts", "none",
                   "--no-session-persistence", "--output-format", "json"] + (["--model", model] if model else [])
        try:
            subprocess.run(command, cwd=work, stdin=subprocess.DEVNULL, capture_output=True, timeout=timeout)
        except subprocess.TimeoutExpired:
            return False
        return subprocess.run(task["check"], shell=True, cwd=work, capture_output=True).returncode == 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("tasks")
    ap.add_argument("-k", type=int, default=3)
    ap.add_argument("--run", action="store_true")
    ap.add_argument("--model")
    ap.add_argument("--timeout", type=float, default=900, help="seconds per trial")
    args = ap.parse_args(argv)
    tasks = [json.loads(line) for line in open(args.tasks, encoding="utf-8") if line.strip()]
    for task in tasks:
        missing = {"id", "prompt", "dir", "check"} - set(task)
        if missing:
            raise SystemExit("task %s lacks %s" % (task.get("id", "?"), sorted(missing)))
    if not args.run:
        print("%d tasks x %d trials = %d claude runs. Add --run to start." % (len(tasks), args.k, len(tasks) * args.k))
        return 0
    results = {}
    for task in tasks:
        results[task["id"]] = [trial(task, args.model, args.timeout) for _ in range(args.k)]
        print("%-30s %s" % (task["id"], "".join("P" if r else "." for r in results[task["id"]])), flush=True)
    capable, consistent = scores(results)
    print("pass@%d %.0f%%   pass^%d %.0f%%" % (args.k, 100 * capable, args.k, 100 * consistent))
    return 0


if __name__ == "__main__":
    sys.exit(main())
