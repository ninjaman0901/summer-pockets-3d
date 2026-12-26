"""1m cells in the port, 2m elsewhere. Preserve Port4's alternating diagonals."""

import numpy as np
from bisect import bisect_right
import math
import build_island_port4 as b

xs = list(range(-790, -38, 2)) + list(range(-38, 60)) + list(range(60, 147, 2))
zs = list(range(-344, -20, 2)) + list(range(-20, 32)) + list(range(32, 381, 2))


def grid(mat):
    # Vectorized winding and coast distances. Far inland only the sign matters.
    x, z = np.meshgrid(np.array(xs, dtype=float), np.array(zs, dtype=float))
    distances = np.full(x.shape, 50.0**2)
    inside = np.zeros(x.shape, dtype=bool)
    for (a, c), (u, v), dx, dz, inv in b.SHORE_SEGS:
        if dz:
            inside ^= ((c > z) != (v > z)) & (x < a + (z - c) * dx / dz)
        sl = np.s_[
            bisect_right(zs, min(c, v) - 51) : bisect_right(zs, max(c, v) + 51),
            bisect_right(xs, min(a, u) - 51) : bisect_right(xs, max(a, u) + 51),
        ]
        du, dv = x[sl] - a, z[sl] - c
        t = np.clip((du * dx + dv * dz) * inv, 0, 1)
        distances[sl] = np.minimum(
            distances[sl], (du - t * dx) ** 2 + (dv - t * dz) ** 2
        )
    signed = np.where(inside, 1.0, -1.0) * np.sqrt(distances)
    points = []
    colors = []
    faces = []
    ids = {}
    lut = {}
    for j, zz in enumerate(zs):
        for i, xx in enumerate(xs):
            w = b.port_amount(xx, zz)
            d = float(signed[j, i])
            if w > 0:
                d = b.lerp(d, b.harbor.shore_distance(b.ix(zz), b.iz(xx)), w)
            if d < -9:
                continue
            h, *rest = b.surf(xx, zz, d, w)
            ids[i, j] = len(points)
            lut[xx, zz] = d
            points.append((xx, -zz, h))
            colors.append(b.palette(xx, zz, h, *rest))
            if (i - 1, j - 1) in ids and (i, j - 1) in ids and (i - 1, j) in ids:
                a, f, g, k = ids[i - 1, j - 1], ids[i - 1, j], ids[i, j], ids[i, j - 1]
                faces.extend(
                    ((a, f, k), (f, g, k)) if (i + j) & 1 else ((a, f, g), (a, g, k))
                )
    return b.mesh("IslandGround-col", points, faces, colors, mat), lut


def contour(heights):
    coord = {
        (i, j): heights[a, c]
        for i, a in enumerate(xs)
        for j, c in enumerate(zs)
        if (a, c) in heights
    }
    b.LIMITS = (0, len(xs) - 1, 0, len(zs) - 1)

    def convert(v, axis):
        k = int(v)
        return round(b.lerp(axis[k], axis[k + 1], v - k), 4)

    return [[convert(i, xs), convert(j, zs)] for i, j in b.actual_zero_segments(coord)]


def sample(heights, x, z):
    i = bisect_right(xs, x) - 1
    j = bisect_right(zs, z) - 1
    u = (x - xs[i]) / (xs[i + 1] - xs[i])
    v = (z - zs[j]) / (zs[j + 1] - zs[j])
    if (i + j) & 1:
        if u + v > 1:
            i, j, u, v = i + 1, j + 1, u - 1, v - 1
    elif u > v:
        i, u = i + 1, u - 1
    else:
        j, v = j + 1, v - 1
    return (
        (1 - abs(u) - abs(v)) * heights[xs[i], zs[j]]
        + abs(u) * heights[xs[i + (1 if u >= 0 else -1)], zs[j]]
        + abs(v) * heights[xs[i], zs[j + (1 if v >= 0 else -1)]]
    )
