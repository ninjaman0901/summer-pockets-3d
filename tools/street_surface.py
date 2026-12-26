"""Street profiles in (east, south, elevation), matching Port4 grid diagonals."""

import math, json
import island_grid
from lowlands import widths
from pathlib import Path
import build_island_port4 as base

plan = json.loads(Path("assets/village/harbor.json").read_text())
lanes = [base.segments(line) for line in plan["lanes"]]


def grade(x, z, h):
    if not (-24 < x < 32 and -18 < z < 21):
        return h
    # The existing stair collision slot and waiting plaza keep their original height.
    if -8 <= x <= 20 and 3 <= z <= 7:
        return h
    if x >= 21 and z >= 3:
        return h
    if x <= -9 and z >= 13:
        return h
    ring, _ = base.nearest(x, z, base.RING_SEGS)
    preserve = base.smooth(1.65, 3.1, ring)
    if not preserve:
        return h
    dist, y = min(base.nearest(x, z, s) for s in lanes)
    target = base.lerp(h, y, 1 - base.smooth(1.65, 4.6, dist))
    near, level = min(
        (
            base.rect_dist(x, z, a, c, 2.86, 2.37)
            if not row["yaw"] == 90
            else base.rect_dist(x, z, a, c, 2.37, 2.86),
            b,
        )
        for row in plan["lots"]
        for a, b, c in [row["p"]]
    )
    blend = (1 - base.smooth(0.12, 3.6, near)) * base.smooth(0.45, 1.7, dist)
    return base.lerp(h, base.lerp(target, level, blend), preserve)


def paving(ground, mat, trails):
    # Sample the actual triangles instead of the continuous hill function.
    heights = {(round(v.co.x), round(-v.co.y)): v.co.z for v in ground.data.vertices}

    roads = [
        ("IslandRingRoad", base.RING_CURVE, 3.85, True),
        ("HeadlandFootpath", base.SPUR_CURVE, 2.65, False),
        ("PortRingConnector", base.CONNECT_CURVE, 2.02, False),
    ]
    for i, line in enumerate(plan["lanes"]):
        roads.append(("HarborLane" + str(i), line, 1.29, False))
    roads.extend((key, path, widths[key] / 2, False) for key, path in trails.items())
    junctions = [
        p for _, line, _, closed in roads if not closed for p in (line[0], line[-1])
    ]
    junctions.extend([(-231, 3), (-108, 15), (-131, -42), (-263, 4), (-45, -135)])
    for idx, (name, path, width, loop) in enumerate(roads):
        if idx in (3, 4):
            # Stop at the flat concrete apron rather than painting over the stairs.
            path = [p[:] for p in path]
            path[0][1] = 2.75 if idx == 3 else 7.25
        if 3 <= idx < 6:
            # Round tight corners so inner kerbs do not fold over themselves.
            for _ in range(3):
                rounded = [path[0]]
                for left, right in zip(path, path[1:]):
                    for t in (0.25, 0.75):
                        rounded.append(
                            [base.lerp(a, b, t) for a, b in zip(left, right)]
                        )
                path = rounded + [path[-1]]
        pts = base.dense(path, 0.78 if idx not in (2, 3, 4, 5) else 0.32)
        if loop:
            pts = pts[:-1]
        verts = []
        faces = []
        cols = []
        paved = idx in (0, 1, 2) or width >= 2.3
        asphalt = (0.225, 0.244, 0.25) if paved else (0.36, 0.334, 0.285)
        travel = 0
        gutter = (0.37, 0.385, 0.37)
        line = (0.81, 0.80, 0.69) if paved else (0.54, 0.52, 0.46)
        seam = (0.085, 0.105, 0.119)
        for i, (x, z, _) in enumerate(pts):
            a = pts[i - 1] if i or loop else pts[0]
            b = pts[(i + 1) % len(pts)] if loop else pts[min(i + 1, len(pts) - 1)]
            nx, nz = b[1] - a[1], a[0] - b[0]
            length = math.hypot(nx, nz)
            if length < 1e-6:
                continue
            nx /= length
            nz /= length
            travel += math.dist((x, z), a[:2])
            gap = any(math.hypot(x - p[0], z - p[1]) < 4.85 for p in junctions)
            w = width
            if idx == 0:
                w = base.lerp(
                    1.78, width, base.smooth(15, 32, math.hypot(x + 8, z - 5))
                )
                # Complete the widening a few metres later through the north cut.
                # This keeps the verge on dry support without raising the tide edge.
                if x > 2 and -23 < z < -5:
                    rocky = base.lerp(
                        1.78, width, base.smooth(15, 35, math.hypot(x + 8, z - 5))
                    )
                    w = base.lerp(w, rocky, base.smooth(-23, -19, z))
            if idx == 1:
                w = base.lerp(width, 1.55, base.smooth(247, 302, z))
            stripe = w >= 3.1 and not gap and travel % 8 < 3.6
            bands = (
                [
                    (0, line if stripe else asphalt),
                    (0.058, line if stripe else asphalt),
                    (0.077, asphalt),
                ]
                + [((w - 0.42) * j / 6, asphalt) for j in range(1, 7)]
                + [
                    (w - 0.39, line),
                    (w - 0.31, line),
                    (w - 0.29, asphalt),
                    (w - 0.235, asphalt),
                    (w - 0.22, seam),
                    (w - 0.17, seam),
                    (w - 0.155, gutter),
                    (w, gutter),
                ]
            )
            bands = [(-r, c) for r, c in bands[:0:-1]] + bands
            n = len(bands)
            k = len(verts)
            noise = 0.96 + 0.045 * base.band(x * 3, z * 3)
            for r, color in bands:
                xx, zz = x + r * nx, z + r * nz
                y = (
                    island_grid.sample(heights, xx, zz)
                    + [0.079, 0.064, 0.048, 0.052, 0.053, 0.054, 0.039 + idx * 0.001][
                        min(idx, 6)
                    ]
                )
                if idx >= 6 and not paved:
                    color = base.mix(
                        (0.46, 0.394, 0.26),
                        (0.19, 0.25, 0.093),
                        base.smooth(0.64, 1.03, abs(r)),
                    )
                verts.append((xx, -zz, y))
                c = asphalt if gap else color
                if idx in (3, 4) and x > 18:
                    c = base.mix(
                        (0.49, 0.47, 0.405), c, base.smooth(2.25, 3.85, abs(z - 5))
                    )
                cols.append(tuple(v * noise for v in c) + (1,))
            if k:
                for j in range(k, k + n - 1):
                    faces.extend([(j - n, j, j - n + 1), (j - n + 1, j, j + 1)])
        if loop:
            k = len(verts) - n
            for j in range(n - 1):
                faces.extend([(k + j, j, k + j + 1), (k + j + 1, j, j + 1)])
        obj = base.mesh(name, verts, faces, cols, mat)
        if obj.data.polygons[0].normal.z < 0:
            obj.data.flip_normals()
