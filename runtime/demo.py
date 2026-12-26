"""No hardware, images, or dependencies; deterministic simulated slow primary."""
from threading import Event
from gy_nav_runtime import Arbiter

release = Event()
def slow(payload):
    if not release.wait(2):
        raise TimeoutError
    return payload.decode().upper()

with Arbiter(slow, lambda b: b.decode().upper(), delay_ms=24) as scheduler:
    try:
        for raw in (b"sample one", b"sample two"):
            outcome = scheduler.run(raw)
            print(outcome.winner.backend, outcome.winner.result)
    finally:
        release.set()
    for row in scheduler.drain():
        print(row.job, row.backend, row.error)
