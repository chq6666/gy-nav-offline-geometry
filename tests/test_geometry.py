import math
import unittest

from gy_nav_geometry import camera_bearing as c, heading_window as h


class GeometryTests(unittest.TestCase):
    def test_flat_plane_and_scale(self):
        a = (c.CENTER[0], 194)
        b = (c.CENTER[0], 163)
        one = c.project(a, b, (0, 1, 0), 1, "surface")
        two = c.project(a, b, (0, 1, 0), 2, "surface")
        self.assertIsNotNone(one)
        self.assertIsNotNone(two)
        self.assertAlmostEqual(one.yaw, 0)
        self.assertGreater(one.span, 0)
        self.assertAlmostEqual(one.span, two.span)

    def test_mirror_and_bad_input(self):
        a = (c.CENTER[0], 194)
        right = c.project(a, (c.CENTER[0] + 20, 163), (0, 1, 0), 1, "axis")
        left = c.project(a, (c.CENTER[0] - 20, 163), (0, 1, 0), 1, "axis")
        self.assertGreater(right.yaw, 0)
        self.assertAlmostEqual(right.yaw, -left.yaw)
        self.assertIsNone(c.project(a, (-1, 163), (0, 1, 0), 1, "axis"))
        self.assertIsNone(c.project(a, a, (0, 1, 0), 1, "surface"))
        self.assertIsNone(c.project(a, (170, 163), (0, 1, 0), 1, "gravity"))

    def test_heading_vectors_are_unit_tangents(self):
        normal = (0.3, math.sqrt(0.87), 0.2)
        for basis in ("axis", "surface"):
            for heading in (-35, 0, 35):
                v = h.direction(normal, basis, heading)
                self.assertAlmostEqual(math.hypot(*v), 1)
                self.assertAlmostEqual(sum(a*b for a,b in zip(v, normal)), 0)

    def test_window_boundaries_and_gaps(self):
        self.assertEqual(h.candidates(0), tuple(range(-8, 9)))
        self.assertEqual(h.candidates(float("nan")), ())
        self.assertEqual(h.shared([[-1, 0, 1, 3], [-1, 0, 1, 2]], radius=1), [0])
        self.assertEqual(h.shared([[-1, 1], [-1, 0, 1]], radius=1), [])
