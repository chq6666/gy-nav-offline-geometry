"""Clock-explicit replay accounting for offline, synthetic experiments."""
from collections import Counter
from math import ceil


class ReplayMeter:
    """All clocks are integer nanoseconds in the same monotonic domain.

    Each observation is recorded once; unavailable results are explicit.
    Adjacent repeated payloads and results arriving out of source order
    cannot count as fresh evidence.
    """

    def __init__(self, freshness_ms=250, deadline_ms=80):
        if freshness_ms <= 0 or deadline_ms <= 0:
            raise ValueError("positive thresholds required")
        self.ttl = int(freshness_ms * 1e6)
        self.deadline = int(deadline_ms * 1e6)
        self.frames = {}
        self.seen = set()
        self.last_frame = None
        self.last_digest = None
        self.counts = Counter()
        self.ready_latencies = []
        self.source_ages = []

    def source(self, frame_id, digest, captured_ns, ready_ns):
        if frame_id in self.frames or captured_ns > ready_ns:
            raise ValueError("duplicate identifier or invalid clock")
        self.frames[frame_id] = (digest, captured_ns, ready_ns)
        self.counts["source"] += 1

    def result(self, frame_id, digest, returned_ns):
        if frame_id not in self.frames or frame_id in self.seen:
            raise ValueError("unknown or repeated result")
        expected, captured, ready = self.frames[frame_id]
        if digest != expected or returned_ns < ready:
            raise ValueError("wrong identity or clock")
        self.seen.add(frame_id)
        self.counts["returned"] += 1
        self.ready_latencies.append(returned_ns-ready)
        self.source_ages.append(returned_ns-captured)
        if returned_ns-ready > self.deadline:
            self.counts["deadline_miss"] += 1
        stale = returned_ns-captured > self.ttl
        out_of_order = self.last_frame is not None and frame_id <= self.last_frame
        duplicate = self.last_digest == digest
        self.counts["stale"] += int(stale)
        self.counts["out_of_order"] += int(out_of_order)
        self.counts["duplicate_payload"] += int(duplicate)
        if not out_of_order:
            self.last_frame = frame_id
            self.last_digest = digest
        return not (stale or out_of_order or duplicate)

    @staticmethod
    def _stats(values):
        if not values:
            return {"p95_ms": None, "max_ms": None}
        ordered = sorted(values)
        return {"p95_ms": ordered[ceil(len(ordered)*.95)-1]/1e6,
                "max_ms": ordered[-1]/1e6}

    def report(self):
        return {"counts": dict(self.counts, missing=len(self.frames)-len(self.seen)),
                "ready_to_return": self._stats(self.ready_latencies),
                "capture_to_return": self._stats(self.source_ages)}
