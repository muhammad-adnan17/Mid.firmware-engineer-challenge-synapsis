"""
Lightweight scheduler without using 'schedule' package.
Supports second-based intervals (>=1) and runs jobs on background threads.
"""
import threading
import time

class Job:
    def __init__(self, func, interval_seconds: int, *args, **kwargs):
        if not isinstance(interval_seconds, int) or interval_seconds <= 0:
            raise ValueError("Interval must be integer seconds > 0")
        self.func = func
        self.interval_seconds = interval_seconds
        self.args = args
        self.kwargs = kwargs
        self._active = True
        self._thread = threading.Thread(target=self._runLoop, daemon=True)

    def start(self):
        self._thread.start()

    def pause(self):
        self._active = False

    def resume(self):
        if not self._active:
            self._active = True

    def setInterval(self, seconds: int):
        if not isinstance(seconds, int) or seconds <= 0:
            raise ValueError("Interval must be integer seconds > 0")
        self.interval_seconds = seconds

    def _runLoop(self):
        next_run = time.time()
        while True:
            now = time.time()
            if self._active and now >= next_run:
                try:
                    self.func(*self.args, **self.kwargs)
                except Exception as exc:
                    # Avoid crashing background thread
                    print(f"[Scheduler] Job error: {exc}")
                next_run = now + self.interval_seconds
            time.sleep(0.1)

class Scheduler:
    def __init__(self):
        self.jobs = []

    def addJob(self, func, interval_seconds: int, *args, **kwargs) -> Job:
        job = Job(func, interval_seconds, *args, **kwargs)
        self.jobs.append(job)
        job.start()
        return job
