import math
import os
import time

from clinic.model import load
from clinic.service import ClinicService

SECONDS = 2
REQUEST = {"days_ahead": 20, "previous_missed": 1, "distance_km": 15, "reminder_sent": 0}


def percentile(values, p):
    ordered = sorted(values)
    return ordered[max(0, math.ceil(len(ordered) * p / 100) - 1)]


def run(rate, drop_rate, safe):
    for name in ("load.db", "load.db-wal", "load.db-shm", "load.log"):
        if os.path.exists(name):
            os.remove(name)
    service = ClinicService(load(), db_path="load.db", log_path="load.log", workers=8,
                            drop_rate=drop_rate, safe=safe)
    total = rate * SECONDS
    begin = time.perf_counter()
    for i in range(total):
        wait = begin + i / rate - time.perf_counter()
        if wait > 0:
            time.sleep(wait)
        service.submit(f"visit-{i}", REQUEST)
    # wait for the workers, then count what the database holds
    while len(service.latencies) + service.errors < total:
        time.sleep(0.01)
    elapsed = time.perf_counter() - begin
    finished = service.store.count_finished()
    service.close()

    print(f"safe={safe} drop={drop_rate:.0%} target={rate}/s sent={total} "
          f"lost={total - finished} retries={service.retries} errors={service.errors}")
    print(f"   achieved={total / elapsed:.0f}/s  " + "  ".join(
        f"P{p}={percentile(service.latencies, p) / 1000:.2f}ms" for p in (50, 90, 99, 99.9)),
        flush=True)


if __name__ == "__main__":
    for safe in (True, False):
        for drop_rate in (0.0, 0.3):
            for rate in (1000, 10000):
                run(rate, drop_rate, safe)