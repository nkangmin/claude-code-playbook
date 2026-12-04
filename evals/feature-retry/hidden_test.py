import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from netutil import retry, fetch_with_retry


class Hidden(unittest.TestCase):
    def test_retries_then_succeeds(self):
        calls, waits = [], []

        @retry(times=3, exceptions=(TimeoutError,), delay=1, sleep=waits.append)
        def flaky(x):
            calls.append(x)
            if len(calls) < 3:
                raise TimeoutError
            return x * 2
        self.assertEqual(flaky(21), 42)
        self.assertEqual(waits, [1, 2])
        self.assertEqual(flaky.__name__, "flaky")

    def test_gives_up_and_ignores_other_errors(self):
        waits = []

        @retry(times=2, sleep=waits.append)
        def down():
            raise ConnectionError
        with self.assertRaises(ConnectionError):
            down()
        self.assertEqual(len(waits), 1)

        @retry(times=5, sleep=waits.append)
        def bad():
            raise KeyError
        with self.assertRaises(KeyError):
            bad()
        self.assertEqual(len(waits), 1)
        with self.assertRaises(ValueError):
            retry(times=0)

    def test_old_helper_still_works(self):
        self.assertEqual(fetch_with_retry(lambda: 5), 5)
