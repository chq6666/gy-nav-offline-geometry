"""Generic two-backend speculative retry, adapted from GY-NAV GN-216.

Each invocation has an immutable input and private completion mailbox.
One worker per backend; no reuse while it is running.
"""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from hashlib import sha256
from threading import Condition, Lock
from time import perf_counter_ns
from typing import Any, Callable


@dataclass(frozen=True)
class Attempt:
    job: int
    digest: str
    backend: str
    submitted_ns: int
    completed_ns: int
    sequence: int
    result: Any
    error: str | None


@dataclass(frozen=True)
class Outcome:
    winner: Attempt
    requested_ns: int
    returned_ns: int
    backup_submitted: bool


class Arbiter:
    """Call run sequentially, with bytes; backends must return detached values.

    After delay_ms, a spare backend may compute the exact same input.
    Timeout cannot cancel a running Python or device call. Close waits for
    the physical calls; use only finite, trusted backends.
    """

    def __init__(self, primary: Callable[[bytes], Any],
                 backup: Callable[[bytes], Any], delay_ms: float = 24):
        if delay_ms < 0:
            raise ValueError("negative delay")
        self._backends = {"primary": primary, "backup": backup}
        self._pools = {k: ThreadPoolExecutor(1) for k in self._backends}
        self._delay = int(delay_ms * 1e6)
        self._cv = Condition()
        self._caller = Lock()
        self._busy = set()
        self._history = []
        self._job = self._sequence = 0
        self._closed = False

    def run(self, payload: bytes, timeout_ms: float = 1000) -> Outcome:
        if not isinstance(payload, bytes):
            raise TypeError("payload must be immutable bytes")
        if timeout_ms <= 0:
            raise ValueError("timeout_ms must be positive")
        with self._caller, self._cv:
            if self._closed:
                raise RuntimeError("closed")
            requested = perf_counter_ns()
            deadline = requested + int(timeout_ms * 1e6)
            self._job += 1
            job, digest = self._job, sha256(payload).hexdigest()
            mailbox = []
            submitted = set()
            first_submit = None

            def submit(route):
                nonlocal first_submit
                stamp = perf_counter_ns()
                self._busy.add(route)
                submitted.add(route)
                if first_submit is None:
                    first_submit = stamp

                def work():
                    error = None
                    result = None
                    try:
                        result = self._backends[route](payload)
                    except Exception as exc:
                        error = type(exc).__name__
                    with self._cv:
                        self._sequence += 1
                        row = Attempt(job, digest, route, stamp,
                                      perf_counter_ns(), self._sequence,
                                      result, error)
                        self._history.append(row)
                        mailbox.append(row)
                        self._busy.remove(route)
                        self._cv.notify_all()
                self._pools[route].submit(work)

            while True:
                now = perf_counter_ns()
                good = [a for a in mailbox if a.error is None
                        and a.completed_ns <= deadline]
                if good and now <= deadline:
                    return Outcome(good[0], requested, now, "backup" in submitted)
                if now >= deadline:
                    raise TimeoutError("logical request deadline")
                if len(mailbox) == 2:
                    raise RuntimeError("both backends failed")
                if not submitted:
                    if "primary" not in self._busy:
                        submit("primary")
                    elif "backup" not in self._busy:
                        submit("backup")
                elif len(submitted) == 1:
                    other = next(k for k in self._backends if k not in submitted)
                    if other not in self._busy and (mailbox or
                            now >= first_submit + self._delay):
                        submit(other)
                sleep_ns = deadline - now
                if len(submitted) == 1 and not mailbox:
                    delay_left = first_submit + self._delay - now
                    if delay_left > 0:
                        sleep_ns = min(sleep_ns, delay_left)
                self._cv.wait(max(sleep_ns, 1) / 1e9)

    def drain(self) -> list[Attempt]:
        """Wait for all physical calls and return/reset the attempt ledger."""
        with self._caller, self._cv:
            self._cv.wait_for(lambda: not self._busy)
            records, self._history = self._history, []
            return records

    def close(self):
        with self._caller, self._cv:
            self._closed = True
        for pool in self._pools.values():
            pool.shutdown(wait=True)

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()
