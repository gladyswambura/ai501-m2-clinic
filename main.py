import os

from clinic.model import load
from clinic.service import ClinicService

for name in ("jobs.db", "jobs.db-wal", "jobs.db-shm"):  # start the demo fresh
    if os.path.exists(name):
        os.remove(name)

service = ClinicService(load(), drop_rate=0.3)
good = {"days_ahead": 20, "previous_missed": 1, "distance_km": 15, "reminder_sent": 0}

answers = [service.submit(f"visit-{i}", good) for i in range(100)]
answers.append(service.submit("visit-0", good))                       # sent twice
answers.append(service.submit("bad", {**good, "distance_km": -4}))    # invalid
service.close()

print({word: answers.count(word) for word in set(answers)})
print("retries:", service.retries, "errors:", service.errors)
print("finished requests:", len(service.latencies))