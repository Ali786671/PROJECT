def with_retry(fn, max_retries: int = 1):
    last_err = None
    for _ in range(max_retries + 1):
        try:
            return fn()
        except Exception as exc:
            last_err = exc
    raise last_err
