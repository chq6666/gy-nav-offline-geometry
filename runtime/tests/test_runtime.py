import unittest
from threading import Event
from gy_nav_runtime import Arbiter, ReplayMeter


class HedgeTests(unittest.TestCase):
    def test_fast_primary(self):
        with Arbiter(lambda b: b, lambda b: b, delay_ms=100) as a:
            r = a.run(b"sample")
            self.assertEqual(r.winner.backend, "primary")
            self.assertFalse(r.backup_submitted)
            self.assertEqual(len(a.drain()), 1)

    def test_late_primary_isolated(self):
        unblock = Event()
        def primary(b):
            if not unblock.wait(2):
                raise TimeoutError
            return b
        with Arbiter(primary, lambda b: b, delay_ms=5) as a:
            try:
                first = a.run(b"first")
                second = a.run(b"second")
                self.assertEqual(first.winner.result, b"first")
                self.assertEqual(second.winner.result, b"second")
                self.assertEqual(first.winner.backend, "backup")
                self.assertEqual(second.winner.backend, "backup")
            finally:
                unblock.set()
            ledger = a.drain()
            self.assertEqual(len(ledger), 3)
            self.assertEqual(ledger[-1].job, first.winner.job)
            self.assertEqual(ledger[-1].digest, first.winner.digest)
            self.assertEqual(ledger[-1].result, b"first")

    def test_failure_and_timeout(self):
        def fail(_):
            raise ValueError
        with Arbiter(fail, lambda b: b, delay_ms=500) as a:
            self.assertEqual(a.run(b"x").winner.backend, "backup")
            self.assertTrue(any(x.error == "ValueError" for x in a.drain()))
        with Arbiter(fail, fail, delay_ms=0) as a:
            with self.assertRaises(RuntimeError):
                a.run(b"x")
        block = Event()
        def hang(_):
            block.wait(2)
        with Arbiter(hang, hang, delay_ms=0) as a:
            try:
                with self.assertRaises(TimeoutError):
                    a.run(b"x", timeout_ms=20)
            finally:
                block.set()
            self.assertEqual(len(a.drain()), 2)


class ReplayTests(unittest.TestCase):
    def test_idle_stale_out_of_order_duplicate_missing(self):
        m = ReplayMeter()
        for i, digest in enumerate(("a", "a", "b", "c", "d")):
            m.source(i, digest, i*100_000_000, i*100_000_000+10_000_000)
        self.assertTrue(m.result(0, "a", 50_000_000))
        self.assertFalse(m.result(1, "a", 150_000_000))
        self.assertFalse(m.result(3, "c", 600_000_000))
        self.assertFalse(m.result(2, "b", 610_000_000))
        self.assertEqual(m.report()["counts"]["missing"], 1)
        self.assertEqual(m.report()["counts"]["duplicate_payload"], 1)
        self.assertEqual(m.report()["counts"]["out_of_order"], 1)
        self.assertEqual(m.report()["counts"]["stale"], 2)
        self.assertEqual(m.report()["counts"]["deadline_miss"], 2)

    def test_wrong_identity_is_rejected(self):
        m = ReplayMeter()
        m.source(0, "a", 0, 1)
        with self.assertRaises(ValueError):
            m.result(0, "b", 2)
        self.assertTrue(m.result(0, "a", 2))
        with self.assertRaises(ValueError):
            m.result(0, "a", 3)
