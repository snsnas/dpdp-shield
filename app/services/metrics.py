from collections import Counter, defaultdict
from threading import Lock

class Metrics:
    """Process-local, tenant-scoped operational counters (not a durable audit log)."""
    def __init__(self):
        self._lock = Lock()
        self._data = defaultdict(lambda: {"requests": 0, "blocked": 0, "redacted": 0, "categories": Counter()})
    def record(self, tenant: str, decision: str, categories: list[str]):
        with self._lock:
            bucket = self._data[tenant]
            bucket["requests"] += 1
            bucket["blocked"] += int(decision == "blocked")
            bucket["redacted"] += int(decision == "redacted")
            bucket["categories"].update(categories)
    def snapshot(self, tenant: str):
        with self._lock:
            bucket = self._data[tenant]
            return {"requests_scanned": bucket["requests"], "blocked_requests": bucket["blocked"], "redacted_requests": bucket["redacted"], "detections_by_category": dict(bucket["categories"])}
metrics = Metrics()
