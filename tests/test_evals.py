"""Each eval task must be fair: the starting project fails its hidden test, the reference solution passes."""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

EVALS = Path(__file__).resolve().parent.parent / "evals"


def passes(task_dir, with_solution):
    with tempfile.TemporaryDirectory() as temp:
        work = Path(temp) / "work"
        shutil.copytree(task_dir / "project", work)
        if with_solution:
            shutil.copytree(task_dir / "solution", work, dirs_exist_ok=True)
        shutil.copy(task_dir / "hidden_test.py", work / "tests" / "test_hidden.py")
        return subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests"], cwd=work,
                              capture_output=True).returncode == 0


class EvalTasks(unittest.TestCase):
    def test_tasks_are_fair(self):
        tasks = [json.loads(line) for line in (EVALS / "tasks.jsonl").read_text(encoding="utf-8").splitlines()]
        self.assertGreaterEqual(len(tasks), 4)
        for task in tasks:
            folder = EVALS / task["id"]
            self.assertEqual(task["dir"], task["id"] + "/project")
            self.assertFalse(passes(folder, False), task["id"] + " already passes")
            self.assertTrue(passes(folder, True), task["id"] + " solution fails")
