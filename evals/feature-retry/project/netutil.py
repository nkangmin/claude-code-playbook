import time


def fetch_with_retry(fetch, times=3):
    for attempt in range(times):
        try:
            return fetch()
        except ConnectionError:
            if attempt == times - 1:
                raise
            time.sleep(0.5)
