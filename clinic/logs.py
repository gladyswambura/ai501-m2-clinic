"""One JSON line for every event."""
import json
import threading
from datetime import datetime, timezone


class JsonLog:
    def __init__(self, path):
        self.lock = threading.Lock()
        self.file = open(path, "a", encoding="utf-8")

    def write(self, trace_id, status, latency_us):
        line = json.dumps({"time": datetime.now(timezone.utc).isoformat(),
                           "trace_id": trace_id, "status": status,
                           "latency_us": latency_us})
        with self.lock:
            self.file.write(line + "\n")

    def close(self):
        self.file.close()