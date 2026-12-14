"""Pure geometry for estimates in the two frames defined by camera_bearing.

A common integer heading is a diagnostic of compatible first segments.
It does not predict camera motion, support at the foot, or physical travel.
"""

from __future__ import annotations

from math import cos, hypot, isfinite, radians, sin
from typing import Iterable

import numpy as np

from . import camera_bearing as camera


def direction(normal, basis: str, degrees: int) -> camera.Triple | None:
    """Construct a unit ground-tangent with the requested yaw in the chosen frame."""
    if (type(degrees) is not int or not -60 <= degrees <= 60 or type(basis) is not str
            or basis not in ("axis", "surface") or not camera._vector(normal, 3)
            or abs(hypot(*normal)-1.) > 1e-12 or normal[1] < .25):
        return None
    n = np.asarray(normal, dtype=np.float64)
    t = radians(degrees)
    if basis == "surface":
        forward = np.array([0., 0., 1.])-n[2]*n
        forward /= np.linalg.norm(forward)
        right = np.cross(n, forward)
        v = cos(t)*forward + sin(t)*right
    else:
        # No roll. Keep the horizontal components of the desired heading.
        # Add the unique vertical component that places the ray in the plane.
        forward = np.array([0., -n[2], n[1]])
        forward /= np.linalg.norm(forward)
        vertical = np.array([0., forward[2], -forward[1]])
        v = cos(t)*forward + np.array([sin(t), 0., 0.])
        v -= vertical*((v@n)/(vertical@n))
    if degrees == 0:
        # Exactly the same normalization order as camera_bearing.
        return tuple(map(float, forward))
    length = float(np.linalg.norm(v))
    if not isfinite(length) or length <= camera.EPS:
        return None
    return tuple(map(float, v/length))


def candidates(yaw: float) -> tuple[int, ...]:
    """Only integer, camera-relative alternatives inside the original 8 degree allowance."""
    if not camera._scalar(yaw) or not -180. <= yaw <= 180.:
        return ()
    # Compare against exact integer endpoints. Subtracting yaw from a
    # candidate first can round a value just outside the window back to 8.
    return tuple(a for a in range(-60, 61) if a-8 <= yaw <= a+8)


def shared(groups: Iterable[Iterable[int]], radius: int = 0) -> list[int]:
    """Require each integer in the radius, with no extrapolation past the search range."""
    if type(radius) is not int or not 0 <= radius <= 60:
        return []
    common = None
    for values in groups:
        current = set()
        for a in values:
            if type(a) is not int or not -60 <= a <= 60:
                return []
            current.add(a)
        common = current if common is None else common & current
        if not common:
            return []
    if not common:
        return []
    return sorted(a for a in common if all(k in common for k in range(a-radius, a+radius+1)))
