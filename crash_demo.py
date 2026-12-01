import os
import sys

from clinic.model import load
from clinic.service import ClinicService

good = {"days_ahead": 5, "previous_missed": 0, "distance_km": 3, "reminder_sent": 1}

if sys.argv[1] == "crash":
    for name in ("crash.db", "crash.db-wal", "crash.db-shm"):
        if os.path.exists(name):
            os.remove(name)
    service = ClinicService(load(), db_path="crash.db", workers=0)
    for i in range(25):
        service.submit(f"visit-{i}", good)
    print("saved 25 requests, stopping suddenly", flush=True)
    os._exit(1)

service = ClinicService(load(), db_path="crash.db")
print("recovered:", service.recover())
service.close()
print("finished:", len(service.latencies))