"""Accept requests, queue them, and let worker threads calculate the risk."""
import queue
import random
import threading
import time
import uuid

from clinic.check import check
from clinic.logs import JsonLog
from clinic.model import predict
from clinic.store import Store


class ClinicService:
    def __init__(self, weights, db_path="jobs.db", log_path="events.log", workers=4,
                 queue_size=200, drop_rate=0.0, max_tries=20, safe=True):
        self.weights = weights
        self.drop_rate = drop_rate
        self.max_tries = max_tries
        self.store = Store(db_path, safe)
        self.log = JsonLog(log_path)
        self.queue = queue.Queue(maxsize=queue_size)
        self.lock = threading.Lock()
        self.latencies = []
        self.retries = 0
        self.errors = 0
        self.workers = [threading.Thread(target=self._run) for _ in range(workers)]
        for worker in self.workers:
            worker.start()

    def submit(self, job_id, request):
        """Returns "accepted", "duplicate" or "rejected"."""
        start = time.perf_counter()
        trace_id = str(uuid.uuid4())
        try:
            data = check(request)
        except ValueError:
            self._record(trace_id, 400, start)
            return "rejected"
        if not self.store.add(job_id, data):  # saved before any work is done
            self._record(trace_id, 409, start)
            return "duplicate"
        self.queue.put((job_id, data, trace_id, start))  # waits when full
        return "accepted"

    def recover(self):
        """Queue the requests that were saved but never finished."""
        waiting = self.store.unfinished()
        for job_id, data in waiting:
            self.queue.put((job_id, data, str(uuid.uuid4()), time.perf_counter()))
        return len(waiting)

    def close(self):
        for _ in self.workers:
            self.queue.put(None)
        for worker in self.workers:
            worker.join()
        self.store.close()
        self.log.close()

    def _calculate(self, data):
        if random.random() < self.drop_rate:  # pretend the message was lost
            raise ConnectionError("dropped")
        return predict(self.weights, data)

    def _run(self):
        while (job := self.queue.get()) is not None:
            try:
                self._process(*job)
            except Exception:  # the request stays saved; the worker stays alive
                with self.lock:
                    self.errors += 1
                self._record(job[2], 500, job[3])

    def _process(self, job_id, data, trace_id, start):
        for attempt in range(self.max_tries):
            try:
                risk = self._calculate(data)
            except ConnectionError:
                with self.lock:
                    self.retries += 1
                self._record(trace_id, 503, start)
                time.sleep(random.uniform(0, min(0.05, 0.001 * 2 ** attempt)))
                continue
            self.store.finish(job_id, risk)
            latency = self._record(trace_id, 200, start)
            with self.lock:
                self.latencies.append(latency)
            return
        raise RuntimeError("all tries failed")

    def _record(self, trace_id, status, start):
        latency = int((time.perf_counter() - start) * 1_000_000)
        self.log.write(trace_id, status, latency)
        return latency