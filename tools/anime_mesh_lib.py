"""S-tier procedural GLB mesh toolkit matching Torishirojima's mastercraft pipeline
(LittleShop / CampusRebuild / NaruseCourt).
Features:
- Per-vertex baked ambient occlusion (ground contact, eave shadow, crevices)
- True irregular polygonal dry-stacked Japanese fieldstone walls (nojura-zumi ishigaki)
- True 3-segment fluted corrugated metal sheets (totan) visible on both faces
- S-tier glazed kawara roofs with exposed wooden rafter tails (taruki), stamped eave end-caps,
  tiered mune ridges, and multi-part carved onigawara ornaments
- Zero external image/model/font dependencies; deterministic Godot-ready GLB with -colonly proxies.
"""
from collections import defaultdict
from functools import lru_cache
from math import atan2, cos, pi, sin, sqrt, tau
from pathlib import Path
import json
import random
import struct
import numpy as np

UP = (0.0, 1.0, 0.0)


@lru_cache(None)
def rgb(c):
    if isinstance(c, tuple):
        return c
    return tuple(((int(c[i : i + 2], 16) / 255.0 + 0.055) / 1.055) ** 2.4 for i in (0, 2, 4))


def shade(c, f):
    return tuple(min(1.0, max(0.0, v * f)) for v in rgb(c))


def mix_rgb(a, b, t):
    ra, rb = rgb(a), rgb(b)
    return tuple(ra[i] * (1.0 - t) + rb[i] * t for i in range(3))


def add(a, b):
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def dif(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def mul(a, s):
    return (a[0] * s, a[1] * s, a[2] * s)


def cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def unit(a):
    l = sqrt(a[0] * a[0] + a[1] * a[1] + a[2] * a[2])
    if l < 1e-8:
        return (0.0, 0.0, 0.0)
    return (a[0] / l, a[1] / l, a[2] / l)


class MeshBuilder:
    def __init__(self, seed=101, col_name="Solids-colonly"):
        self.rng = random.Random(seed)
        self.col_name = col_name
        self.groups = defaultdict(lambda: [[], [], [], []])

    def tint(self, c, fuzz=0.07):
        return shade(c, self.rng.uniform(1.0 - fuzz, 1.0 + fuzz))

    def face(self, g, c, pts, n=None, vcols=None):
        if len(pts) < 3:
            return
        if n is None:
            n = unit(cross(dif(pts[1], pts[0]), dif(pts[2], pts[0])))
        if n == (0.0, 0.0, 0.0):
            return
        v, norm, col, idx = self.groups[g]
        o = len(v)
        v.extend(pts)
        norm.extend([n] * len(pts))
        if vcols is not None:
            col.extend([rgb(vc) for vc in vcols])
        else:
            cc = rgb(c)
            col.extend([cc] * len(pts))
        for j in range(1, len(pts) - 1):
            idx.extend((o, o + j, o + j + 1))

    def solid(self, g, c, vs, bot_ao=1.0, top_ao=1.0):
        c_bot = shade(c, bot_ao)
        c_top = shade(c, top_ao)
        # Vertices 0,1,4,5 are bottom; 2,3,6,7 are top
        vmap = [c_bot, c_bot, c_top, c_top, c_bot, c_bot, c_top, c_top]
        for inds in (
            (3, 2, 1, 0),
            (4, 5, 6, 7),
            (0, 4, 7, 3),
            (5, 1, 2, 6),
            (0, 1, 5, 4),
            (3, 7, 6, 2),
        ):
            self.face(g, c, [vs[k] for k in inds], vcols=[vmap[k] for k in inds] if (bot_ao != 1.0 or top_ao != 1.0) else None)

    def box(self, g, c, center, size, yaw=0.0, hit=False, bot_ao=1.0, top_ao=1.0):
        x, y, z = center
        w, h, d = size[0] * 0.5, size[1] * 0.5, size[2] * 0.5
        co, si = cos(yaw), sin(yaw)
        vs = [
            (x + i * co - k * si, y + j, z + i * si + k * co)
            for i, j, k in (
                (-w, -h, -d),
                (w, -h, -d),
                (w, h, -d),
                (-w, h, -d),
                (-w, -h, d),
                (w, -h, d),
                (w, h, d),
                (-w, h, d),
            )
        ]
        if g:
            self.solid(g, c, vs, bot_ao=bot_ao, top_ao=top_ao)
        if hit:
            self.solid(self.col_name, "808080", vs)

    def colbox(self, center, size, yaw=0.0):
        self.box(None, "808080", center, size, yaw=yaw, hit=True)

    def beam(self, g, c, a, b, w, d=None, hit=False):
        if a == b:
            return
        f = unit(dif(b, a))
        ref = UP if abs(f[1]) < 0.98 else (1.0, 0.0, 0.0)
        u = mul(unit(cross(f, ref)), 0.5 * (d if d is not None else w))
        v = mul(unit(cross(f, u)), 0.5 * w)
        vs = [add(p, add(mul(u, i), mul(v, j))) for p in (a, b) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        if g:
            self.solid(g, c, vs)
        if hit:
            self.solid(self.col_name, "808080", vs)

    def tube(self, g, c, a, b, r, sides=10, r2=None, caps=True, hit=False, c2=None):
        f = unit(dif(b, a))
        if f == (0.0, 0.0, 0.0):
            return
        ref = UP if abs(f[1]) < 0.98 else (1.0, 0.0, 0.0)
        u = unit(cross(f, ref))
        v = cross(f, u)
        rr2 = r if r2 is None else r2
        c_end = c if c2 is None else c2
        rings = [
            [add(p, add(mul(u, rad * cos(tau * i / sides)), mul(v, rad * sin(tau * i / sides)))) for i in range(sides)]
            for p, rad in ((a, r), (b, rr2))
        ]
        if g:
            if caps:
                self.face(g, shade(c, 0.88), rings[0][::-1])
                self.face(g, shade(c_end, 1.04), rings[1])
            for i in range(sides):
                vc = [c, c, c_end, c_end] if c2 is not None else None
                self.face(g, c, [rings[0][i - 1], rings[0][i], rings[1][i], rings[1][i - 1]], vcols=vc)
        if hit:
            self.face(self.col_name, "808080", rings[0][::-1])
            self.face(self.col_name, "808080", rings[1])
            for i in range(sides):
                self.face(self.col_name, "808080", [rings[0][i - 1], rings[0][i], rings[1][i], rings[1][i - 1]])

    def sphere(self, g, c, center, rx, ry=None, rz=None, seg=12, rings=8, fuzz=0.0):
        ry = rx if ry is None else ry
        rz = rx if rz is None else rz
        cx, cy, cz = center
        grid = []
        for k in range(rings + 1):
            phi = -pi * 0.5 + pi * k / rings
            ring = []
            for j in range(seg):
                th = tau * j / seg + (0.18 if fuzz > 0 else 0.0) * k
                jit = self.rng.uniform(1.0 - fuzz, 1.0 + fuzz) if fuzz > 0 else 1.0
                ring.append((cx + cos(phi) * cos(th) * rx * jit, cy + sin(phi) * ry * jit, cz + cos(phi) * sin(th) * rz * jit))
            grid.append(ring)
        for k in range(rings):
            shade_k = 0.78 + 0.28 * (k / max(1, rings - 1))
            for j in range(seg):
                col = shade(c, shade_k * (self.rng.uniform(0.94, 1.06) if fuzz > 0 else 1.0))
                a, b, d, e = grid[k][j - 1], grid[k][j], grid[k + 1][j], grid[k + 1][j - 1]
                if k > 0:
                    self.face(g, col, [a, d, b])
                if k < rings - 1:
                    self.face(g, col, [a, e, d])

    def fieldstone_boulder(self, g, c, center, rx, ry, rz, yaw=0.0, sides=7):
        """Chamfered irregular polygonal fieldstone boulder for authentic Japanese nojura-zumi ishigaki."""
        cx, cy, cz = center
        co, si = cos(yaw), sin(yaw)
        ang0 = self.rng.uniform(0.0, tau)
        verts_2d = []
        for i in range(sides):
            a = ang0 + tau * i / sides + self.rng.uniform(-0.18, 0.18)
            r_jit = self.rng.uniform(0.80, 1.15)
            verts_2d.append((cos(a) * rx * r_jit, sin(a) * ry * r_jit))

        def p3(lx, ly, lz):
            return (cx + lx * co - lz * si, cy + ly, cz + lx * si + lz * co)

        # 3 depth rings: recessed back (-rz), bulging shoulder (+0.55*rz), chamfered front (+rz)
        ring_back = [p3(vx * 0.96, vy * 0.96, -rz) for vx, vy in verts_2d]
        ring_mid = [p3(vx * 1.02, vy * 1.02, rz * 0.52) for vx, vy in verts_2d]
        ring_front = [p3(vx * 0.78, vy * 0.76, rz) for vx, vy in verts_2d]

        # Front face — ensure normal points OUTWARD (+Z in boulder local space = +co*Z - si*X)
        # verts_2d goes CCW in XY (normal +Z when viewed from +Z): confirm dot with outward dir!
        out_dir = (-sin(yaw), 0.0, cos(yaw))
        n_f = unit(cross(dif(ring_front[1], ring_front[0]), dif(ring_front[2], ring_front[0])))
        if n_f[0] * out_dir[0] + n_f[2] * out_dir[2] < 0.0:
            ring_back = ring_back[::-1]
            ring_mid = ring_mid[::-1]
            ring_front = ring_front[::-1]
            verts_2d = verts_2d[::-1]

        self.face(g, shade(c, 1.04), ring_front)
        # Beveled rim facets: top facets brighter (sun catch), lower facets cooler/darker (crevice AO)
        for i in range(sides):
            j = (i + 1) % sides
            mid_y = (verts_2d[i][1] + verts_2d[j][1]) * 0.5 / max(ry, 1e-4)
            f_lit = 1.12 if mid_y > 0.2 else (0.76 if mid_y < -0.2 else 0.94)
            self.face(g, shade(c, f_lit), [ring_mid[i], ring_mid[j], ring_front[j], ring_front[i]])
            self.face(g, shade(c, f_lit * 0.80), [ring_back[i], ring_back[j], ring_mid[j], ring_mid[i]])

    def nojura_ishigaki(self, g_stone, x0, z0, x1, z1, base_y, height, thickness=0.50, hit=True, one_side=0):
        """Authentic irregular polygonal dry-stacked Japanese stone retaining wall (EP01 04:30!).
        one_side: 0 = both faces, +1 = +normal side only, -1 = -normal side only."""
        dx, dz = x1 - x0, z1 - z0
        length = sqrt(dx * dx + dz * dz)
        if length < 0.12:
            return
        ux, uz = dx / length, dz / length
        nx, nz = -uz, ux
        yaw = atan2(dz, dx)
        # Deep shadowed crevice core so dark shadow lines appear cleanly between every boulder!
        self.box(
            g_stone,
            "4c463b",
            ((x0 + x1) * 0.5, base_y + height * 0.5, (z0 + z1) * 0.5),
            (length, height, thickness * 0.62),
            yaw=yaw,
            hit=hit,
            bot_ao=0.72,
            top_ao=0.96,
        )
        pal = ["c4b69a", "b7a98d", "a89b80", "cec2a8", "968a73", "b0a58d", "8c826d"]
        n_rows = max(3, int(round(height / 0.34)))
        row_h = height / n_rows
        sides_list = (-1, 1) if one_side == 0 else (one_side,)
        for side in sides_list:
            # Normal faces `side * (nx, nz)` -> boulder local +Z aligns with that normal
            b_yaw = yaw if side > 0 else yaw + pi
            for r in range(n_rows):
                y_frac = (r + 0.5) / n_rows
                ao_row = 0.80 + 0.24 * y_frac
                s = self.rng.uniform(0.0, 0.14) if r % 2 else 0.0
                while s < length - 0.10:
                    bw = min(length - s, self.rng.uniform(0.34, 0.64))
                    bh = row_h * self.rng.uniform(0.92, 1.16)
                    cx = x0 + ux * (s + bw * 0.5) + nx * side * (thickness * 0.24)
                    cz = z0 + uz * (s + bw * 0.5) + nz * side * (thickness * 0.24)
                    cy = base_y + (r + 0.5) * row_h + self.rng.uniform(-0.030, 0.030)
                    protrude = self.rng.uniform(0.12, 0.19)
                    col = shade(self.rng.choice(pal), ao_row)
                    self.fieldstone_boulder(
                        g_stone,
                        col,
                        (cx, cy, cz),
                        rx=bw * 0.48,
                        ry=bh * 0.49,
                        rz=protrude,
                        yaw=b_yaw,
                        sides=self.rng.choice((6, 7, 8)),
                    )
                    # Occasional small wedge stone (kaino-ishi) tucked at joints
                    if self.rng.random() < 0.35 and s + bw < length - 0.14:
                        wx = x0 + ux * (s + bw) + nx * side * (thickness * 0.25)
                        wz = z0 + uz * (s + bw) + nz * side * (thickness * 0.25)
                        self.fieldstone_boulder(
                            g_stone,
                            shade(self.rng.choice(pal), ao_row * 0.88),
                            (wx, cy + self.rng.uniform(-0.08, 0.08), wz),
                            rx=0.095,
                            ry=0.072,
                            rz=0.11,
                            yaw=b_yaw,
                            sides=6,
                        )
                    s += bw * self.rng.uniform(0.92, 1.00)

    def fluted_corrugated_wall(self, g_metal, x0, z0, x1, z1, y0, y1, col="b7bcb2", pitch=0.085, amp=0.014, hit=True):
        """True 3-segment trapezoidal corrugated metal (totan) wall visible from BOTH interior and exterior!
        Zero boxy flat planes — every 8.5 cm wave flute catches sunlit ridges and recessed shadow valleys."""
        dx, dz = x1 - x0, z1 - z0
        length = sqrt(dx * dx + dz * dz)
        if length < 0.04:
            return
        ux, uz = dx / length, dz / length
        nx, nz = -uz, ux
        yaw = atan2(dz, dx)
        if hit:
            self.colbox(((x0 + x1) * 0.5, (y0 + y1) * 0.5, (z0 + z1) * 0.5), (length, y1 - y0, 0.07), yaw=yaw)

        n_waves = max(2, int(round(length / pitch)))
        step = length / n_waves
        # Subtle vertical AO: darker near baseboard (y0), slightly darkened right under eaves (y1)
        for i in range(n_waves):
            s0 = i * step
            # 4 sub-strips per full corrugation cycle: valley -> rise -> crest -> fall
            sub = [
                (0.00, -amp, 0.84),
                (0.25, +amp, 1.06),
                (0.55, +amp, 1.09),
                (0.80, -amp, 0.86),
                (1.00, -amp, 0.84),
            ]
            c_wave = self.tint(col, 0.035)
            for k in range(4):
                sa, oa, fa = sub[k]
                sb, ob, fb = sub[k + 1]
                ax, az = x0 + ux * (s0 + sa * step) + nx * oa, z0 + uz * (s0 + sa * step) + nz * oa
                bx, bz = x0 + ux * (s0 + sb * step) + nx * ob, z0 + uz * (s0 + sb * step) + nz * ob
                f_mid = 0.5 * (fa + fb)
                c_lo = shade(c_wave, f_mid * 0.82)  # contact AO near floor
                c_hi = shade(c_wave, f_mid * 0.96)
                self.face(g_metal, c_wave, [(ax, y0, az), (bx, y0, bz), (bx, y1, bz), (ax, y1, az)], vcols=[c_lo, c_lo, c_hi, c_hi])

    def fluted_sloped_sheet(self, g_metal, p_start_a, p_start_b, p_end_a, p_end_b, col="798286", pitch=0.09, amp=0.014):
        """True 3-segment fluted corrugated metal sloped roof/awning sheet (like LittleShop sheet())."""
        span = sqrt(sum((p_start_b[k] - p_start_a[k]) ** 2 for k in range(3)))
        n_waves = max(4, int(round(span / pitch)))
        # Approximate surface normal for wave displacement
        t_u = unit(dif(p_start_b, p_start_a))
        t_v = unit(dif(p_end_a, p_start_a))
        sn = unit(cross(t_u, t_v))
        if sn[1] < 0:
            sn = mul(sn, -1.0)
        sub = [(0.0, 0.0, 0.85), (0.33, amp, 1.08), (0.67, amp, 1.02), (1.0, 0.0, 0.85)]
        for i in range(n_waves):
            t0 = i / n_waves
            t1 = (i + 1) / n_waves
            c_w = self.tint(col, 0.045)
            for k in range(3):
                u0 = t0 + (t1 - t0) * sub[k][0]
                u1 = t0 + (t1 - t0) * sub[k + 1][0]
                d0, d1 = sub[k][1], sub[k + 1][1]
                f_c = 0.5 * (sub[k][2] + sub[k + 1][2])
                a0 = add(add(mul(p_start_a, 1 - u0), mul(p_start_b, u0)), mul(sn, d0))
                b0 = add(add(mul(p_start_a, 1 - u1), mul(p_start_b, u1)), mul(sn, d1))
                b1 = add(add(mul(p_end_a, 1 - u1), mul(p_end_b, u1)), mul(sn, d1))
                a1 = add(add(mul(p_end_a, 1 - u0), mul(p_end_b, u0)), mul(sn, d0))
                self.face(g_metal, shade(c_w, f_c), [a0, b0, b1, a1])

    def wood_planks(self, g_wood, x0, z0, x1, z1, y0, y1, base_col="674530", step=0.145, thick=0.048, bot_ao=0.80, top_ao=0.94):
        """Narrow individual cedar siding planks (14 cm pitch, ±11% jitter, baked ground & eave AO)."""
        dx, dz = x1 - x0, z1 - z0
        length = sqrt(dx * dx + dz * dz)
        if length < 0.05:
            return
        ux, uz = dx / length, dz / length
        yaw = atan2(dz, dx)
        n = max(2, int(round(length / step)))
        pw = length / n
        for i in range(n):
            cx = x0 + ux * (i + 0.5) * pw
            cz = z0 + uz * (i + 0.5) * pw
            c = self.tint(base_col, 0.11)
            self.box(g_wood, c, (cx, (y0 + y1) * 0.5, cz), (pw * 0.91, y1 - y0, thick), yaw=yaw, bot_ao=bot_ao, top_ao=top_ao)

    def kawara_roof_stier(
        self,
        g_tile,
        g_wood,
        cx,
        eave_y,
        cz,
        span_along_ridge,
        span_across,
        rise,
        ridge_axis="z",
        tile_color="8c96a1",
        ridge_color="b4bcc4",
        eave_wood="463125",
        pitch_overhang=0.52,
        gable_overhang=0.40,
        tile_pitch=0.21,
        rafter_pitch=0.42,
        hip=0.0,
    ):
        """S-tier Japanese glazed kawara roof with:
        - Exposed wooden rafter tails (taruki) + horizontal purlins (moya) + soffit boards
        - Sculpted concave tile troughs, marugawara cover ribs, circular stamped nokimarugawara end-caps
        - Multi-tiered mune ridge (3 courses) + multi-part carved onigawara ornaments + verge tiles."""
        half_r = span_along_ridge * 0.5 + gable_overhang
        half_r_top = half_r * (1.0 - hip)
        half_a = span_across * 0.5 + pitch_overhang

        def pt(along, y_off, across):
            if ridge_axis == "z":
                return (cx + across, eave_y + y_off, cz + along)
            return (cx + along, eave_y + y_off, cz + across)

        thick = 0.085
        for side in (-1, 1):
            p0 = pt(-half_r, 0.0, side * half_a)
            p1 = pt(half_r, 0.0, side * half_a)
            p2 = pt(half_r_top, rise, 0.0)
            p3 = pt(-half_r_top, rise, 0.0)
            b0 = pt(-half_r, -thick, side * half_a)
            b1 = pt(half_r, -thick, side * half_a)
            b2 = pt(half_r_top, rise - thick, 0.0)
            b3 = pt(-half_r_top, rise - thick, 0.0)
            # Tile slope deck (slightly darkened near ridge & eave for depth)
            c_eave = shade(tile_color, 0.94)
            c_peak = shade(tile_color, 1.02)
            self.face(
                g_tile,
                tile_color,
                [p0, p1, p2, p3] if side > 0 else [p3, p2, p1, p0],
                vcols=[c_eave, c_eave, c_peak, c_peak] if side > 0 else [c_peak, c_peak, c_eave, c_eave],
            )
            # Dark wooden underside soffit + eave fascia board
            self.face(g_wood, shade(eave_wood, 0.78), [b3, b2, b1, b0] if side > 0 else [b0, b1, b2, b3])
            self.beam(g_wood, shade(eave_wood, 0.88), pt(-half_r, -0.04, side * half_a), pt(half_r, -0.04, side * half_a), 0.11, 0.09)
            # Exposed wooden rafter tails (taruki) projecting cleanly beneath eave overhang!
            n_raf = max(6, int(round((half_r * 2.0) / rafter_pitch)))
            for i in range(n_raf + 1):
                u = -half_r + (2.0 * half_r) * i / n_raf
                u_in = u * (half_r_top / max(half_r, 0.01))
                in_a = max(0.25, span_across * 0.5 - 0.12)
                t_in = 1.0 - in_a / half_a
                self.beam(
                    g_wood,
                    self.tint(eave_wood, 0.08),
                    pt(u, -0.105, side * (half_a - 0.02)),
                    pt(u * (1 - t_in) + u_in * t_in, rise * t_in - 0.105, side * in_a),
                    0.052,
                    0.064,
                )
            # Horizontal eave purlin (keta) supporting rafters
            self.beam(g_wood, shade(eave_wood, 0.82), pt(-half_r + 0.06, -0.15, side * (half_a - 0.24)), pt(half_r - 0.06, -0.15, side * (half_a - 0.24)), 0.09, 0.10)

            # Individual vertical kawara cover ribs (marugawara) + round stamped eave end-caps (nokimarugawara)
            n_cols = max(8, int(round((half_r * 2.0) / tile_pitch)))
            for i in range(n_cols + 1):
                u = -half_r + (2.0 * half_r) * i / n_cols
                u_top = -half_r_top + (2.0 * half_r_top) * i / n_cols
                col_rib = self.tint(tile_color, 0.06)
                self.tube(g_tile, col_rib, pt(u, 0.036, side * (half_a - 0.01)), pt(u_top, rise + 0.036, side * 0.07), 0.033, sides=6)
                # Eave round end-cap tile with pale rim highlight
                self.tube(
                    g_tile,
                    shade(ridge_color, 0.96),
                    pt(u, 0.030, side * (half_a + 0.04)),
                    pt(u, 0.044, side * (half_a - 0.06)),
                    0.042,
                    sides=7,
                )

            # Stepped horizontal tile lap rows (casting micro-shadow bands)
            slope_len = sqrt(half_a * half_a + rise * rise)
            n_rows = max(5, int(round(slope_len / 0.29)))
            for r in range(1, n_rows):
                t = r / n_rows
                ac = side * half_a * (1.0 - t)
                hr_row = half_r * (1.0 - t) + half_r_top * t
                yy = rise * t + 0.015
                self.beam(g_tile, shade(tile_color, 0.80), pt(-hr_row + 0.03, yy, ac), pt(hr_row - 0.03, yy, ac), 0.022, 0.030)

            # Gable bargeboards + verge tile trim
            for end in (-1, 1):
                q0 = pt(end * half_r, -0.05, side * half_a)
                q1 = pt(end * half_r_top, rise - 0.04, 0.0)
                self.beam(g_wood, shade(eave_wood, 0.84), q0, q1, 0.11, 0.16)
                self.beam(g_tile, shade(ridge_color, 0.96), add(q0, (0, 0.10, 0)), add(q1, (0, 0.11, 0)), 0.085, 0.12)
                if hip > 0.01:
                    # Corner hip ridge tile + corner oni ornament
                    self.tube(g_tile, ridge_color, pt(end * half_r, 0.06, side * half_a), pt(end * half_r_top, rise + 0.08, 0.0), 0.055, sides=6)
                    self.box(g_tile, shade(ridge_color, 1.04), pt(end * (half_r + 0.04), 0.12, side * (half_a + 0.04)), (0.16, 0.16, 0.16))

        if hip > 0.01:
            # Hip end triangular tile slopes
            for end in (-1, 1):
                poly = [pt(end * half_r, 0.0, -half_a), pt(end * half_r_top, rise, 0.0), pt(end * half_r, 0.0, half_a)]
                self.face(g_tile, shade(tile_color, 0.96), poly if end > 0 else poly[::-1])

        # Multi-tiered central ridge (mune): base mortar -> stepped noshi tile courses -> round ridge cap
        self.beam(g_tile, shade(tile_color, 0.72), pt(-half_r_top - 0.04, rise + 0.05, 0.0), pt(half_r_top + 0.04, rise + 0.05, 0.0), 0.11, 0.25)
        self.beam(g_tile, shade(tile_color, 0.88), pt(-half_r_top - 0.05, rise + 0.13, 0.0), pt(half_r_top + 0.05, rise + 0.13, 0.0), 0.09, 0.20)
        self.tube(g_tile, ridge_color, pt(-half_r_top - 0.08, rise + 0.21, 0.0), pt(half_r_top + 0.08, rise + 0.21, 0.0), 0.085, sides=8)

        # Multi-part carved onigawara ridge end-caps (layered scroll silhouette, not a plain white box!)
        for end in (-1, 1):
            ep = pt(end * (half_r_top + 0.06), rise + 0.20, 0.0)
            sz_main = (0.30, 0.26, 0.12) if ridge_axis == "z" else (0.12, 0.26, 0.30)
            sz_crest = (0.18, 0.16, 0.10) if ridge_axis == "z" else (0.10, 0.16, 0.18)
            sz_horn = (0.36, 0.08, 0.09) if ridge_axis == "z" else (0.09, 0.08, 0.36)
            self.box(g_tile, shade(ridge_color, 0.96), ep, sz_main)
            self.box(g_tile, shade(ridge_color, 1.04), add(ep, (0, 0.17, 0)), sz_crest)
            self.box(g_tile, shade(tile_color, 0.90), add(ep, (0, -0.06, 0)), sz_horn)

    def export(self, path, origin=(0.0, 0.0, 0.0)):
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        ox, oy, oz = origin
        blob = bytearray()
        doc = {
            "asset": {"version": "2.0", "generator": "Torishirojima S-Tier Anime Builder"},
            "scene": 0,
            "scenes": [{"nodes": []}],
            "nodes": [],
            "meshes": [],
            "materials": [],
            "buffers": [{}],
            "bufferViews": [],
            "accessors": [],
        }

        def attr(ar, typ, comp, xyz=False):
            while len(blob) % 4:
                blob.append(0)
            av = {"buffer": 0, "byteOffset": len(blob), "byteLength": ar.nbytes}
            x = {"bufferView": len(doc["bufferViews"]), "componentType": comp, "type": typ, "count": len(ar)}
            if comp == 5121:
                x["normalized"] = True
            if xyz:
                x.update(min=ar.min(axis=0).tolist(), max=ar.max(axis=0).tolist())
            doc["bufferViews"].append(av)
            doc["accessors"].append(x)
            blob.extend(ar.tobytes())
            return len(doc["accessors"]) - 1

        for g, (v, n, c, i) in self.groups.items():
            if not i:
                continue
            pos = np.array(v, dtype="<f4") + np.array([ox, oy, oz], dtype="<f4")
            norm = np.array(n, dtype="<f4")
            positions = attr(pos.astype("<f4"), "VEC3", 5126, True)
            normals = attr(norm.astype("<f4"), "VEC3", 5126)
            pigments = np.c_[np.array(c, dtype="<f4") * 255.0, np.full(len(c), 255.0, dtype="<f4")]
            colors = attr(np.rint(pigments).clip(0, 255).astype("u1"), "VEC4", 5121)
            indices = attr(np.array(i, dtype="<u4"), "SCALAR", 5125)
            mat = {
                "name": g + "Mat",
                "pbrMetallicRoughness": {"metallicFactor": 0.0, "roughnessFactor": 0.94},
                "doubleSided": True,
            }
            doc["materials"].append(mat)
            prim = {
                "material": len(doc["materials"]) - 1,
                "attributes": {"POSITION": positions, "NORMAL": normals, "COLOR_0": colors},
                "indices": indices,
                "mode": 4,
            }
            doc["nodes"].append({"mesh": len(doc["meshes"]), "name": g})
            doc["scenes"][0]["nodes"].append(len(doc["nodes"]) - 1)
            doc["meshes"].append({"name": g, "primitives": [prim]})

        doc["buffers"][0]["byteLength"] = len(blob)
        info = json.dumps(doc, separators=(",", ":")).encode("utf-8")
        info += b" " * (-len(info) % 4)
        data = (
            struct.pack("<4sIII4s", b"glTF", 2, 28 + len(info) + len(blob), len(info), b"JSON")
            + info
            + struct.pack("<I4s", len(blob), b"BIN\0")
            + blob
        )
        path.write_bytes(data)
        total_tris = sum(len(a[3]) // 3 for a in self.groups.values())
        print(f"Exported {path} ({len(data)} bytes, {total_tris} tris across {len(doc['meshes'])} meshes)")
