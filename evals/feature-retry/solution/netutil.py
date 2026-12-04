import functools
import time


def retry(times=3, exceptions=(ConnectionError,), delay=0.5, sleep=time.sleep):
    if times < 1:
        raise ValueError("times must be at least 1")

    def wrap(func):
        @functools.wraps(func)
        def inner(*args, **kwargs):
            for attempt in range(times):
                try:
                    return func(*args, **kwargs)
                except exceptions:
                    if attempt == times - 1:
                        raise
                    sleep(delay * 2 ** attempt)
        return inner
    return wrap


def fetch_with_retry(fetch, times=3):
    return retry(times)(fetch)()
