"""Camera and terrain frames for offline evaluation.

The camera looks along +Z with +X right and +Y down. Positive yaw turns
right. A terrain plane satisfies normal · position = height. None of the
projections establishes clearance or permission to move.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from math import atan2, cos, degrees, hypot, isfinite, radians, sin, tan
from sys import float_info

import numpy as np


WIDTH, HEIGHT = 384, 224
CENTER = ((WIDTH - 1) / 2, (HEIGHT - 1) / 2)
FOCAL = WIDTH / (2 * tan(radians(35)))
EPS = 1e-12
Triple = tuple[float, float, float]


@dataclass(frozen=True, slots=True)
class Bearing:
    yaw: float
    span: float
    first_xyz: Triple
    forward: Triple


def _scalar(value) -> bool:
    if type(value) not in (float, int) and not isinstance(value, (np.integer, np.floating)):
        return False
    try:
        return isfinite(float(value))
    except OverflowError:
        return False


def _vector(value, size: int) -> bool:
    if isinstance(value, np.ndarray):
        if value.shape != (size,) or value.dtype.kind not in "iuf":
            return False
    elif (not isinstance(value, Sequence) or isinstance(value, (bytes, str, bytearray))
          or len(value) != size):
        return False
    return all(_scalar(v) for v in value)


def _unit(vector):
    length = np.linalg.norm(vector)
    return vector / length if length > EPS else None


def _axes(n, mode, pitch_deg, roll_deg):
    """Return the yaw basis and the unit direction of travel on the surface."""
    if mode == "gravity":
        if not (_scalar(pitch_deg) and _scalar(roll_deg)
                and -90 < pitch_deg < 90 and -180 <= roll_deg <= 180):
            return None
        p, r = radians(pitch_deg), radians(roll_deg)
        cp, sp, cr, sr = cos(p), sin(p), cos(r), sin(r)
        right = np.array([cr, sr, 0.])
        down = np.array([-sr * cp, cr * cp, sp])
        horizontal = np.array([sr * sp, -cr * sp, cp])
        dot = n @ down
        if dot <= .04:
            return None
        tangent = _unit(horizontal - down * ((n @ horizontal) / dot))
        return right, horizontal, tangent
    if pitch_deg is not None or roll_deg is not None:
        return None
    if mode == "axis":
        forward = _unit(np.array([0., -n[2], n[1]]))
        return np.array([1., 0., 0.]), forward, forward
    if mode == "surface":
        forward = _unit(np.array([0., 0., 1.]) - n[2] * n)
        if forward is not None:
            return np.cross(n, forward), forward, forward
    return None


def project(first, point, normal, height, mode, *, pitch_deg=None, roll_deg=None) -> Bearing | None:
    """Project an already chosen segment. The caller supplies its actual aim point.

    Surface uses the fitted plane for both axes. Axis assumes no camera roll
    and estimates pitch from the fore-aft plane section. Gravity requires
    independently supplied pitch and roll. All three intersect the same plane.
    Span is signed distance in camera heights along the terrain tangent.
    """
    if not (_vector(first, 2) and _vector(point, 2) and _vector(normal, 3)
            and _scalar(height) and type(mode) is str):
        return None
    if not all(0 <= x < WIDTH and 0 <= y < HEIGHT for x, y in (first, point)):
        return None
    height = float(height)
    if height <= .03 or normal[1] < .25 or abs(hypot(*normal) - 1) > 1e-6:
        return None
    n = np.asarray(normal, dtype=np.float64)
    bases = _axes(n, mode, pitch_deg, roll_deg)
    if bases is None or bases[2] is None:
        return None
    right, horizontal, forward = bases
    rays = np.ones((2, 3), dtype=np.float64)
    rays[:, :2] = (np.asarray([first, point], dtype=np.float64) - CENTER) / FOCAL
    denominators = rays @ n
    if min(denominators) <= .04 or height > float_info.max / 50:
        return None
    xyz = rays * (height / denominators[:, None])
    delta = (xyz[1] - xyz[0]) / height
    lateral, ahead = float(delta @ right), float(delta @ horizontal)
    if hypot(lateral, ahead) <= EPS:
        return None
    return Bearing(degrees(atan2(lateral, ahead)), float(delta @ forward),
                   tuple(map(float, xyz[0])), tuple(map(float, forward)))
