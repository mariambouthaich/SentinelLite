"""Limitation des essais de connexion, en mémoire (valable pour un seul processus)."""
import threading
import time
from collections import defaultdict, deque


class FailureLimiter:
    def __init__(self) -> None:
        self._hits: dict[str, deque[float]] = defaultdict(deque)
        self._lock = threading.Lock()

    def blocked(self, key: str, limit: int, window: int) -> bool:
        with self._lock:
            hits = self._hits[key]
            cutoff = time.monotonic() - window
            while hits and hits[0] < cutoff:
                hits.popleft()
            return len(hits) >= limit

    def add(self, key: str) -> None:
        with self._lock:
            self._hits[key].append(time.monotonic())

    def reset(self, key: str | None = None) -> None:
        with self._lock:
            if key is None:
                self._hits.clear()
            else:
                self._hits.pop(key, None)


login_limiter = FailureLimiter()
