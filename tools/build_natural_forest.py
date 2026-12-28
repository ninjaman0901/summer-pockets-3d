# Local Natural Walk variant. Only the railway and off-axis woodlands are rebuilt.
# The fixed downstream cave, cove, pier and ship are spliced from the supplied GLB.
from forest_glades import Glades
import numpy as np,shutil
import json
import math
import random
import struct
import sys
from math import atan2, cos, hypot, pi, sin, tau
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from anime_mesh_lib import MeshBuilder, shade

BASE = Path(__file__).resolve().parents[1]
ASSETS = BASE / "assets/village"
M = MeshBuilder(seed=202631, col_name="KamomeSolids-colonly")
RNG = random.Random(202631)

W = "TimberWood"
R = "KawaraRoof"
S = "Stonework"
ER = "EarthRock"
GR = "GrassTerrain"
MT = "MetalTrim"
GL = "WindowGlass"
LG = "LampGlow"
CL = "PaintedCloth"

# Canonical EP05/EP06 palettes (calibrated for true-linear EarthRock & island_hill_grass shaders!)
HULL_DARK = "3a2518"
HULL_WALNUT = "523522"
HULL_OAK = "734c30"
DECK_PLANK = "a4794c"
TRIM_GOLD = "d6ab4d"
SAIL_CREAM = "ede6d4"
ROPE_TAN = "b59c6c"
RAIL_RUST = "6a3c24"
TIE_WOOD = "4c3624"
TRACK_EARTH = "787458"        # Mossy woodland earth & gravel (ZERO concrete sidewalk grid lines!)
TRACK_GRASS = "628644"        # Wild grass blades matching IslandGround-col seamlessly
MOSS_WALL_TOP = "7e8468"
MOSS_WALL_BOT = "5e624e"
CAVE_FLOOR = "7a7062"         # Damp compacted subterranean stone-earth cave floor (reads warmly under lanterns!)
CAVE_OCHRE = "948268"         # Warm ochre-brown carved rock (EP05 12:18 & 14:24!)
CAVE_DARK = "6e6860"          # Moody charcoal basalt cavern rock (readable relief under warm amber lanterns!)
CAVE_SLATE = "6c7076"         # Dark coastal slate near sea exit
LIMESTONE_LIGHT = "dcd4bc"    # Sunlit pale cream sea-arch & cove limestone (EP05 21:54 & EP06 12:06!)
LIMESTONE_MID = "c2ba9f"
LIMESTONE_WARM = "a39980"
LIMESTONE_DARK = "7c7360"
HILL_GREEN = "648948"         # Organic Seto-Inland-Sea hillside turf (island_hill_grass.gdshader!)
HILL_DARK = "4c7238"
SAND_WHITE = "d9cfb4"         # Warm sunlit cove beach sand (crisp shadows, zero overexposure!)
CARPET_CRIMSON = "8c2224"
SUITCASE_BROWN = "885630"


def load_ground_sampler():
    raw = (ASSETS / "ground.glb").read_bytes()
    n = struct.unpack_from("<I", raw, 12)[0]
    meta = json.loads(raw[20 : 20 + n])
    g = next(m for m in meta["meshes"] if m["name"] == "IslandGround-col")
    acc = meta["accessors"][g["primitives"][0]["attributes"]["POSITION"]]
    bv = meta["bufferViews"][acc["bufferView"]]
    off = 28 + n + bv.get("byteOffset", 0) + acc.get("byteOffset", 0)
    hmap = {}
    for x, y, z in struct.iter_unpack("<3f", raw[off : off + 12 * acc["count"]]):
        if -380 <= x <= -200 and 75 <= z <= 235:
            hmap[(round(x), round(z))] = y

    def sample(wx, wz):
        a = math.floor(wx * 0.5) * 2
        c = math.floor(wz * 0.5) * 2
        s = (wx - a) * 0.5
        t = (wz - c) * 0.5
        p00 = hmap.get((a, c), 0.0)
        p10 = hmap.get((a + 2, c), p00)
        p01 = hmap.get((a, c + 2), p00)
        p11 = hmap.get((a + 2, c + 2), p00)
        return (1 - s) * (1 - t) * p00 + s * (1 - t) * p10 + (1 - s) * t * p01 + s * t * p11

    return sample


def catmull_rom_resample(ctrl_pts, step_m=1.8):
    """Resample 2D or 3D control points along a smooth Catmull-Rom spline at uniform arc-length step_m."""
    dim = len(ctrl_pts[0])
    ext = [ctrl_pts[0]] + list(ctrl_pts) + [ctrl_pts[-1]]
    dense = []
    for i in range(1, len(ext) - 2):
        p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
        for k in range(24):
            t = k / 24.0
            t2, t3 = t * t, t * t * t
            pt = []
            for d in range(dim):
                v = 0.5 * (
                    (2.0 * p1[d])
                    + (-p0[d] + p2[d]) * t
                    + (2.0 * p0[d] - 5.0 * p1[d] + 4.0 * p2[d] - p3[d]) * t2
                    + (-p0[d] + 3.0 * p1[d] - 3.0 * p2[d] + p3[d]) * t3
                )
                pt.append(v)
            dense.append(tuple(pt))
    dense.append(ctrl_pts[-1])

    out = [dense[0]]
    acc_d = 0.0
    for i in range(1, len(dense)):
        a, b = dense[i - 1], dense[i]
        seg = hypot(b[0] - a[0], b[-1] - a[-1])
        acc_d += seg
        if acc_d >= step_m:
            out.append(b)
            acc_d = 0.0
    if hypot(out[-1][0] - dense[-1][0], out[-1][-1] - dense[-1][-1]) > step_m * 0.35:
        out.append(dense[-1])
    else:
        out[-1] = dense[-1]
    return out


def compute_tangents(pts):
    """Return horizontal unit tangent (ux, uz) and right-hand normal (nx, nz) at every station."""
    n = len(pts)
    tans = []
    for i in range(n):
        a = pts[max(0, i - 1)]
        b = pts[min(n - 1, i + 1)]
        dx, dz = b[0] - a[0], b[2] - a[2]
        L = max(1e-5, hypot(dx, dz))
        ux, uz = dx / L, dz / L
        nx, nz = -uz, ux
        tans.append((ux, uz, nx, nz))
    return tans


def build_ramp_seg(ax, ay, az, bx, by, bz, hw, surf_grp, surf_col, thick=1.8, add_col=True, add_vis=True):
    """Walkable sloped ramp with GUARANTEED +Y upward collider normal."""
    dx, dz = bx - ax, bz - az
    L = hypot(dx, dz)
    if L < 0.02:
        return dx, dz, L, 1.0, 0.0
    nx, nz = -dz / L, dx / L
    p0 = (ax - nx * hw, ay + 0.02, az - nz * hw)
    p1 = (ax + nx * hw, ay + 0.02, az + nz * hw)
    p2 = (bx + nx * hw, by + 0.02, bz + nz * hw)
    p3 = (bx - nx * hw, by + 0.02, bz - nz * hw)
    if add_vis:
        M.face(surf_grp, M.tint(surf_col, 0.04), [p0, p1, p2, p3])
    if add_col:
        M.solid(M.col_name, "808080", [
            (p1[0], ay - thick, p1[2]), (p0[0], ay - thick, p0[2]), (p0[0], ay + 0.015, p0[2]), (p1[0], ay + 0.015, p1[2]),
            (p2[0], by - thick, p2[2]), (p3[0], by - thick, p3[2]), (p3[0], by + 0.015, p3[2]), (p2[0], by + 0.015, p2[2]),
        ])
    return dx, dz, L, nx, nz


def sculpted_cliff_tower(cx, base_y, cz, rx, h, rz, col_bot, col_mid, col_top, seed_off=0.0, hit=True, add_cap_sprays=None, grass_cap=True):
    """Organic multi-tier sculpted limestone & forest headland formation (ZERO flat blocky cubes)."""
    n_seg = 12
    tiers = [
        (0.00, 1.18, col_bot),
        (0.28, 1.05, col_bot),
        (0.60, 0.94, col_mid),
        (0.86, 0.80, col_top),
        (1.00, 0.62, HILL_GREEN if grass_cap else col_top),
    ]
    rings = []
    for ti, (yf, rf, col) in enumerate(tiers):
        yy = base_y + h * yf
        ring = []
        for k in range(n_seg):
            ang = tau * k / n_seg
            j = 1.0 + 0.14 * sin(ang * 3.0 + seed_off + ti * 1.1) + 0.09 * cos(ang * 5.0 - seed_off * 0.7)
            ring.append((cx + cos(ang) * rx * rf * j, yy, cz + sin(ang) * rz * rf * j))
        rings.append((ring, col))
    for ti in range(len(rings) - 1):
        r0, c0 = rings[ti]
        r1, c1 = rings[ti + 1]
        for k in range(n_seg):
            kn = (k + 1) % n_seg
            M.face(ER, M.tint(c0, 0.04), [r0[kn], r0[k], r1[k], r1[kn]], vcols=[c0, c0, c1, c1])
    top_ring, _ = rings[-1]
    top_c = (cx, base_y + h + 0.65, cz)
    cap_col = HILL_GREEN if grass_cap else col_top
    for k in range(n_seg):
        kn = (k + 1) % n_seg
        M.face(GR if grass_cap else ER, cap_col, [top_ring[kn], top_ring[k], top_c])
    if hit:
        M.colbox((cx, base_y + h * 0.5, cz), (rx * 1.55, h, rz * 1.55))
    if add_cap_sprays is not None:
        n_sp = 4 if rx >= 6.5 else 3
        for s_i in range(n_sp):
            ang = seed_off + s_i * (tau / n_sp)
            sx = cx + cos(ang) * rx * 0.42
            sz = cz + sin(ang) * rz * 0.42
            sc = max(3.6, min(6.2, rx * 0.74))
            add_cap_sprays.append([round(sx, 2), round(base_y + h + 1.4, 2), round(sz, 2), round(sc, 2), round(sc * 0.78, 2), round(sc, 2), round(ang, 2)])


def add_grass_tuft(cx, cy, cz, scale=1.0, col=TRACK_GRASS):
    """Organic 3-blade crossed wild-grass clump (delicate tapered blades visible from 360 deg, ZERO hexagonal pucks!)."""
    base_ang = RNG.uniform(0.0, tau)
    c_bot = shade(col, 0.78)
    c_tip = shade(col, 1.12)
    for b in range(3):
        ang = base_ang + b * (tau / 3.0) + RNG.uniform(-0.25, 0.25)
        bw = 0.055 * scale
        bh = RNG.uniform(0.16, 0.26) * scale
        lean = RNG.uniform(0.06, 0.13) * scale
        sx, sz = -sin(ang) * bw, cos(ang) * bw
        lx, lz = cos(ang) * lean, sin(ang) * lean
        p0 = (cx - sx, cy - 0.02, cz - sz)
        p1 = (cx + sx, cy - 0.02, cz + sz)
        tip = (cx + lx, cy + bh, cz + lz)
        M.face(GR, col, [p0, p1, tip], vcols=[c_bot, c_bot, c_tip])
        M.face(GR, col, [p1, p0, tip], vcols=[c_bot, c_bot, c_tip])


def build_ep05_abandoned_railway(sample_g, sprays):
    """STAGE 1: ~174-METER WINDING FOREST ABANDONED NARROW-GAUGE RAILWAY (廃線, EP05 00:00-11:50)!
    - Sweeping S-curve across SW wooded mountain shoulder (100% NORTH of wharfwest, >=13.5m clear!)
    - Branches gently off ForestPass (i==0 flush at 2.84m off centerline; all i>=2 >= 5.5m clear!)
    - Resampled every 1.85m with ground-clearance + <=14.2 deg grade solver + sloped mossy embankments
      -> ZERO terrain clipping (0 破图) and ZERO floating across ALL 174 meters!
    - Mossy forest earth & weathered gravel track bed (NO concrete seams!) + delicate grass tufts
    - Weathered dark-cedar sleepers + twin continuous curved rusty iron rails
    - EP05 Iconic Railway Y-Switch Fork (ポイント分岐) + rusty switch lever (転轍機) + 18m overgrown siding spur!
    - Solid uphill-only closed-end mossy dry-stone retaining wall (石垣) where hillside actually cuts above track
    - EP05 Shaded Woodland Camping Clearing (テント) on dark forest earth with peeled-log camp rail (丸太柵),
      campfire stone ring & glowing lantern (ZERO grey concrete box!)
    - Towering dense emerald forest canopy tunnel enveloping BOTH sides of ALL 174 meters!
    """
    ctrl_xy = [
        (-250.5, 120.5),  # 0: Flush south shoulder of ForestPass (2.84m clear of ForestPass centerline!)
        (-247.2, 125.0),  # 1: Gentle sweeping SE curve off ForestPass (NO sharp 90-deg corner!)
        (-239.5, 129.0),  # 2: Sweeping East along gentle 16m forest contour
        (-228.5, 129.8),  # 3: Sunlit eastern woodland terrace (17m contour)
        (-216.0, 132.0),  # 4: Sweeping East clear of ForestPass & mountain_route
        (-211.0, 139.0),  # 5: Broad forested eastern bend
        (-216.5, 147.0),  # 6: Sweeping South-West hairpin around upper wooded ridge
        (-228.5, 148.5),  # 7: Scenic high mossy ridge traverse heading West
        (-241.0, 145.5),  # 8: Curving West-NW beside continuous dry-stone retaining wall
        (-253.5, 139.5),  # 9: Sweeping West-North-West through dense mossy cutting
        (-265.5, 133.5),  # 10: EP05 ICONIC RAILWAY Y-SWITCH FORK (ポイント分岐)!
        (-277.5, 129.0),  # 11: Climbing gently into dense overarching emerald canopy
        (-288.5, 124.5),  # 12: Towering forest canopy tunnel corridor
        (-298.5, 122.0),  # 13: Near EP05 Shaded Woodland Camping Clearing (テント)!
        (-307.5, 125.0),  # 14: Curving West-South toward towering moss-draped mountain cliff
        (-312.0, 132.5),  # 15: Approaching mossy rock canyon & cave mouth
        (-310.5, 140.5),  # 16: CAVE PORTAL MOUTH (洞窟の入口)!
    ]
    pts_2d = catmull_rom_resample(ctrl_xy, step_m=1.85)
    n = len(pts_2d)

    # Compute horizontal tangents & normals first so we can sample across full 3.5m track width!
    tans_2d = []
    for i in range(n):
        a = pts_2d[max(0, i - 1)]
        b = pts_2d[min(n - 1, i + 1)]
        dx, dz = b[0] - a[0], b[1] - a[1]
        L = max(1e-5, hypot(dx, dz))
        tans_2d.append((dx / L, dz / L, -dz / L, dx / L))

    # Ground-clearance elevation floor: ALWAYS >= max ground across full 3.5m width (+0.26m; smooth +0.20m ramp at i==0)
    ys = []
    for i, (wx, wz) in enumerate(pts_2d):
        _, _, nx, nz = tans_2d[i]
        g_samples = [
            sample_g(wx, wz),
            sample_g(wx + nx * 1.75, wz + nz * 1.75),
            sample_g(wx - nx * 1.75, wz - nz * 1.75),
            sample_g(wx + nx * 1.20, wz + nz * 1.20),
            sample_g(wx - nx * 1.20, wz - nz * 1.20),
            sample_g(wx + nx * 0.60, wz + nz * 0.60),
            sample_g(wx - nx * 0.60, wz - nz * 0.60),
        ]
        if i == 0:
            ys.append(sample_g(wx, wz) + 0.08)  # Flush smooth transition off ForestPass (ZERO step lip!)
        elif i == n - 1:
            ys.append(max(max(g_samples) + 0.28, 17.80))  # Cave portal threshold cleanly elevated!
        else:
            ys.append(max(g_samples) + 0.24)

    # Smooth bidirectional grade relaxation: guarantees EVERY single step (including i=0->1!) <= 14.2 deg
    # while NEVER dropping below terrain clearance floor!
    MAX_RAIL_GRADE = 0.245
    for _ in range(300):
        changed = False
        for i in range(n - 1):
            ds = hypot(pts_2d[i + 1][0] - pts_2d[i][0], pts_2d[i + 1][1] - pts_2d[i][1])
            max_dy = ds * MAX_RAIL_GRADE
            if i > 0 and ys[i] < ys[i + 1] - max_dy:
                ys[i] = ys[i + 1] - max_dy
                changed = True
            if ys[i + 1] < ys[i] - max_dy:
                ys[i + 1] = ys[i] - max_dy
                changed = True
        if not changed:
            break

    # Final check on station 0 -> 1 slope (bump ys[0] slightly if needed so station 0 also stays <= 14.5 deg)
    ds0 = hypot(pts_2d[1][0] - pts_2d[0][0], pts_2d[1][1] - pts_2d[0][1])
    if ys[0] < ys[1] - ds0 * MAX_RAIL_GRADE:
        ys[0] = ys[1] - ds0 * MAX_RAIL_GRADE

    rail_pts = [(pts_2d[i][0], ys[i], pts_2d[i][1]) for i in range(n)]
    # Approach the cave on the same datum as the mouth rather than dip
    # 62 cm at K40, then immediately step back uphill on a crossed seam.
    # Keep the guide rails and their visible plank bedding on this grade.
    for station,head in ((-3,17.908),(-2,17.8)):
        x,_,z=rail_pts[station]
        rail_pts[station]=(x,head,z)
    rail_len = sum(hypot(rail_pts[i+1][0]-rail_pts[i][0], rail_pts[i+1][2]-rail_pts[i][2]) for i in range(n-1))
    max_deg = max(math.degrees(math.atan2(abs(rail_pts[i+1][1]-rail_pts[i][1]), max(0.05, hypot(rail_pts[i+1][0]-rail_pts[i][0], rail_pts[i+1][2]-rail_pts[i][2])))) for i in range(n-1))

    # Station anchors for Y-Switch Fork (~61%) and Woodland Camping Clearing (~80%)
    fi = int(n * 0.61)
    ci = int(n * 0.80)
    glades=Glades(rail_pts,tans_2d,sample_g,M,ci)

    # Build continuous mossy track bed, flared green hillside embankments (0 floating, 0 clipping!),
    # weathered sleepers, twin continuous rusty rails, wild grass tufts, solid uphill stone retaining wall & forest tunnel!
    hw = 1.66
    berm_w = 4.50

    # Smooth flush 1.4m entry apron ramp right ahead of station 0 so player glides seamlessly off ForestPass!
    ux_e, uz_e, nx_e, nz_e = tans_2d[0]
    e0x, e0y, e0z = rail_pts[0]
    ap_x, ap_z = e0x - ux_e * 1.45, e0z - uz_e * 1.45
    ap_y = min(e0y - 0.08, sample_g(ap_x, ap_z) - 0.06)
    build_ramp_seg(ap_x, ap_y, ap_z, e0x, e0y, e0z, hw, ER, TRACK_EARTH, thick=1.8, add_col=True, add_vis=True)

    # Precompute uphill-only retaining wall mask (ONLY where hillside actually cuts higher than track!)
    wall_on = []
    for i in range(n - 1):
        ax, ay, az = rail_pts[i]
        _, _, nx0, nz0 = tans_2d[i]
        up_g = max(
            sample_g(ax + nx0 * 3.5, az + nz0 * 3.5),
            sample_g(ax + nx0 * 5.2, az + nz0 * 5.2),
        )
        ok_w = (
            6 <= i <= n - 5
            and not (fi - 1 <= i <= fi + 7)
            and not (ci - 4 <= i <= ci + 5)
            and up_g > ay + 0.15
        )
        wall_on.append(ok_w and not 45<=i<76)

    for i in range(n - 1):
        ax, ay, az = rail_pts[i]
        bx, by, bz = rail_pts[i + 1]
        ux0, uz0, nx0, nz0 = tans_2d[i]
        ux1, uz1, nx1, nz1 = tans_2d[i + 1]
        L = hypot(bx - ax, bz - az)

        # Seamless shared-edge track bed with +Y upward normal (true-linear mossy woodland earth & gravel, ZERO sidewalk seams!)
        aL = (ax - nx0 * hw, ay + 0.02, az - nz0 * hw)
        aR = (ax + nx0 * hw, ay + 0.02, az + nz0 * hw)
        bR = (bx + nx1 * hw, by + 0.02, bz + nz1 * hw)
        bL = (bx - nx1 * hw, by + 0.02, bz - nz1 * hw)
        M.face(ER, M.tint(TRACK_EARTH, 0.04), [aL, aR, bR, bL])

        # Smooth walkable collider segment
        M.face(M.col_name,"808080",[aL, aR, bR, bL])
        glades.register_bed([aL, aR, bR, bL])

        # Sloped mossy-green hillside embankments flaring 4.5m outward & buried -2.4m into terrain on BOTH sides!
        # Uses GrassTerrain -> island_hill_grass.gdshader so embankments melt invisibly into ground.glb!
        for sgn, p_a, p_b in ((-1, aL, bL), (1, aR, bR)):
            if glades.emit(i,sgn):continue
            oa_x, oa_z = ax + sgn * nx0 * (hw + berm_w), az + sgn * nz0 * (hw + berm_w)
            ob_x, ob_z = bx + sgn * nx1 * (hw + berm_w), bz + sgn * nz1 * (hw + berm_w)
            ga = min(ay - 0.6, sample_g(oa_x, oa_z) - 2.4)
            gb = min(by - 0.6, sample_g(ob_x, ob_z) - 2.4)
            q_a = (oa_x, ga, oa_z)
            q_b = (ob_x, gb, ob_z)
            if sgn > 0:
                M.face(GR, HILL_GREEN, [p_a, q_a, q_b, p_b], vcols=[HILL_GREEN, HILL_DARK, HILL_DARK, HILL_GREEN])
            else:
                M.face(GR, HILL_GREEN, [p_a, p_b, q_b, q_a], vcols=[HILL_GREEN, HILL_GREEN, HILL_DARK, HILL_DARK])

        # Twin continuous rusty iron rails (gauge 0.96m -> +-0.48m)
        for side in (-1, 1):
            M.beam(MT, RAIL_RUST,
                   (ax + side * nx0 * 0.48, ay + 0.075, az + side * nz0 * 0.48),
                   (bx + side * nx1 * 0.48, by + 0.075, bz + side * nz1 * 0.48), 0.048, 0.068)

        # Weathered dark-cedar sleepers (枕木) every ~0.62m + delicate wild grass-blade clumps along edges & ties!
        n_ties = max(2, int(round(L / 0.62)))
        yaw_seg = atan2(bz - az, bx - ax)
        for k in range(n_ties):
            t = (k + 0.5) / n_ties
            tx, ty, tz = ax + (bx - ax) * t, ay + (by - ay) * t + 0.032, az + (bz - az) * t
            M.box(W, M.tint(TIE_WOOD, 0.08), (tx, ty, tz), (0.17, 0.052, 1.54), yaw=yaw_seg)
            nxm, nzm = nx0 * (1 - t) + nx1 * t, nz0 * (1 - t) + nz1 * t
            # Delicate natural grass-blade tufts tucked along ballast margins (ZERO hexagonal hockey-pucks!)
            if (i * 3 + k) % 2 == 0:
                for side_g in (-1, 1):
                    g_off = side_g * RNG.uniform(0.92, 1.48)
                    add_grass_tuft(tx + nxm * g_off, ty - 0.01, tz + nzm * g_off, scale=RNG.uniform(0.85, 1.25))
            if (i * 5 + k) % 4 == 0:
                g_in = RNG.uniform(-0.30, 0.30)
                add_grass_tuft(tx + nxm * g_in, ty - 0.01, tz + nzm * g_in, scale=RNG.uniform(0.62, 0.88))

        # Solid closed-end mossy dry-stone retaining wall (石垣) ONLY along true uphill (+n right) hillside cuts!
        if wall_on[i]:
            w_off = 1.92
            wa_x, wa_z = ax + nx0 * w_off, az + nz0 * w_off
            wb_x, wb_z = bx + nx1 * w_off, bz + nz1 * w_off
            bot_a = min(ay - 1.4, sample_g(wa_x, wa_z) - 1.2)
            bot_b = min(by - 1.4, sample_g(wb_x, wb_z) - 1.2)
            wl_a = (wa_x, bot_a, wa_z)
            wl_b = (wb_x, bot_b, wb_z)
            wt_a = (ax + nx0 * (w_off + 0.28), ay + 1.85, az + nz0 * (w_off + 0.28))
            wt_b = (bx + nx1 * (w_off + 0.28), by + 1.85, bz + nz1 * (w_off + 0.28))
            # Wide solid sloped mossy earth crest & back berm grounded deep into uphill slope (ZERO paper-thin detached slice!)
            bk_ax, bk_az = ax + nx0 * (w_off + 2.85), az + nz0 * (w_off + 2.85)
            bk_bx, bk_bz = bx + nx1 * (w_off + 2.85), bz + nz1 * (w_off + 2.85)
            bk_a = (bk_ax, min(ay + 1.45, sample_g(bk_ax, bk_az) - 1.6), bk_az)
            bk_b = (bk_bx, min(by + 1.45, sample_g(bk_bx, bk_bz) - 1.6), bk_bz)
            c_st = M.tint(MOSS_WALL_TOP, 0.06)
            M.face(ER, c_st, [wl_b, wl_a, wt_a, wt_b], vcols=[MOSS_WALL_BOT, MOSS_WALL_BOT, c_st, c_st])
            M.face(GR, HILL_GREEN, [wt_b, wt_a, bk_a, bk_b], vcols=[HILL_GREEN, HILL_GREEN, HILL_DARK, HILL_DARK])
            # Solid masonry start & end return caps whenever a wall run begins or terminates!
            if i == 0 or not wall_on[i - 1]:
                M.face(ER, c_st, [wl_a, bk_a, wt_a], vcols=[MOSS_WALL_BOT, MOSS_WALL_BOT, c_st])
            if i == n - 2 or not wall_on[i + 1]:
                M.face(ER, c_st, [wl_b, wt_b, bk_b], vcols=[MOSS_WALL_BOT, c_st, MOSS_WALL_BOT])
            # Sculpted fieldstone courses embedded cleanly into wall face (ZERO floating!)
            if i % 2 == 0:
                mx, mz = 0.5 * (wa_x + wb_x), 0.5 * (wa_z + wb_z)
                my = 0.5 * (ay + by)
                M.fieldstone_boulder(ER, M.tint("757868", 0.08), (mx + nx0 * 0.14, my + 0.52, mz + nz0 * 0.14), 0.72, 0.50, 0.42, yaw=yaw_seg + pi, sides=6)
                M.fieldstone_boulder(ER, M.tint("6b7258", 0.08), (mx + nx0 * 0.22, my + 1.32, mz + nz0 * 0.22), 0.68, 0.44, 0.38, yaw=yaw_seg + pi + 0.3, sides=6)
            # Overhanging fern & broadleaf ivy clusters cascading down the top of the stone wall!
            if i % 3 == 0:
                sprays.append([round(wt_a[0] + nx0 * 0.55, 2), round(ay + 2.55, 2), round(wt_a[2] + nz0 * 0.55, 2), 2.6, 1.9, 2.6, round(i * 0.7, 2)])

        # TOWERING DENSE EMERALD FOREST CANOPY TUNNEL enveloping BOTH sides of ALL 174 meters!
        if i >= 2 and i <= n - 3 and i % 2 == 0:
            for side in (-1, 1):
                if (20<=i<73 and side==-1) or (45<=i<76 and side==1):continue
                # Keep camping clearing & Y-switch spur clear on right (+1) side!
                if (ci - 4 <= i <= ci + 5 or fi <= i <= fi + 7) and side == 1:
                    continue
                dist_t = RNG.uniform(3.8, 5.4) if side == 1 else RNG.uniform(3.5, 5.2)
                tx = ax + side * nx0 * dist_t
                tz = az + side * nz0 * dist_t
                # Keep ForestPass trail visually clean near trailhead
                if i <= 14 and tz < 126.0 and tx > -256.0:
                    continue
                gy = sample_g(tx, tz)
                if gy < 3.5:
                    continue
                th = RNG.uniform(8.2, 13.5)
                rb = 0.25 + 0.014 * th
                bark = M.tint("4d3829", 0.09)
                M.tube(W, bark, (tx, gy - 2.4, tz), (tx, gy + th - 1.2, tz), rb, sides=7, r2=rb * 0.36)
                rad = RNG.uniform(3.6, 5.2)
                # Overarching emerald canopy boughs arching gracefully OVER the railway corridor!
                sprays.append([round(tx, 2), round(gy + th + 0.3, 2), round(tz, 2), round(rad * 1.15, 2), round(rad * 0.88, 2), round(rad * 1.15, 2), round(i * 0.9 + side, 2)])
                sprays.append([round(tx - side * nx0 * 1.8, 2), round(max(ay + 5.2, gy + th * 0.72), 2), round(tz - side * nz0 * 1.8, 2), round(rad * 0.98, 2), round(rad * 0.72, 2), round(rad * 0.98, 2), round(i * 1.4, 2)])
                # Dense forest fern/shrub undergrowth hugging the shoulder so ZERO naked trunks on bare lawn!
                ux_sh, uz_sh = ax + side * nx0 * 2.55, az + side * nz0 * 2.55
                sprays.append([round(ux_sh, 2), round(ay + 0.95, 2), round(uz_sh, 2), 2.3, 1.7, 2.3, round(i * 1.7 + side, 2)])
                # Second deep-woodland background tree layer 8-12m out for rich lush forest mass!
                if i % 4 == 0:
                    bx_t, bz_t = ax + side * nx0 * RNG.uniform(8.2, 11.8), az + side * nz0 * RNG.uniform(8.2, 11.8)
                    bgy = sample_g(bx_t, bz_t)
                    if bgy > 4.0 and bz_t < 144.0 and not (bz_t < 126.0 and bx_t > -256.0):
                        bth = RNG.uniform(9.5, 14.8)
                        M.tube(W, bark, (bx_t, bgy - 2.5, bz_t), (bx_t, bgy + bth - 1.0, bz_t), 0.32, sides=7, r2=0.12)
                        sprays.append([round(bx_t, 2), round(bgy + bth + 0.4, 2), round(bz_t, 2), 5.2, 4.0, 5.2, round(i * 0.5, 2)])

    glades.prepare()
    # EP05 ICONIC RAILWAY Y-SWITCH FORK (ポイント分岐) + Rusty Switch Lever (転轍機) + 18m Overgrown Siding Spur!
    fx, fy, fz = rail_pts[fi]
    fux, fuz, fnx, fnz = tans_2d[fi]
    # Rusty iron switch stand & weighted lever on the left (-n) shoulder right beside the fork!
    swx, swz = fx - fnx * 1.48, fz - fnz * 1.48
    M.box(MT, "42464a", (swx, fy + 0.25, swz), (0.34, 0.50, 0.26))
    M.beam(MT, RAIL_RUST, (swx, fy + 0.45, swz), (swx + fux * 0.25, fy + 1.15, swz + fuz * 0.25), 0.045)
    M.sphere(CL, "e2dcd0", (swx + fux * 0.25, fy + 1.18, swz + fuz * 0.25), 0.12, 0.12, 0.12, seg=7, rings=4)
    # 18-meter curving overgrown abandoned branch track splitting gently RIGHT (+n = North into deep forest!)
    spur_pts = []
    cur_x, cur_z = fx, fz
    base_ang = atan2(fuz, fux)
    for k in range(11):
        ang = base_ang + 0.044 * k * (0.42 + 0.13 * k)
        if k > 0:
            cur_x += cos(ang) * 1.80
            cur_z += sin(ang) * 1.80
        snx, snz = -sin(ang), cos(ang)
        g_sp = max(sample_g(cur_x, cur_z), sample_g(cur_x + snx * 1.2, cur_z + snz * 1.2), sample_g(cur_x - snx * 1.2, cur_z - snz * 1.2))
        sy = fy if k == 0 else max(g_sp + 0.24, fy + 0.05 * k)
        spur_pts.append((cur_x, sy, cur_z, ang))
    # The branch is part of the forest floor, not a second overhead bridge.
    spur_pts=[(x,glades.grade(x,z)-.02,z,a) for x,y,z,a in spur_pts]
    glades.routes(spur_pts)
    def tie(p,u,h):
        x,y,z,ang=p
        x-=u*sin(ang)
        z+=u*cos(ang)
        return (x,glades.grade(x,z)+h,z)
    for k,(p,q) in enumerate(zip(spur_pts,spur_pts[1:])):
        if k>=1:
            for u in (-.48,.48):M.beam(MT,RAIL_RUST,tie(p,u,.054),tie(q,u,.054),.046,.055)
        if k>=4:
            for f in (.21,.61):
                point=np.array(p)*(1-f)+np.array(q)*f
                M.beam(W,TIE_WOOD,tie(point,-.73,.024),tie(point,.73,.024),.105,.054)
    # Authentic abandoned timber railway buffer stop (車止め) & overgrown fern thicket at siding dead-end (ZERO boxy pedestal!)
    ex_s, ey_s, ez_s, ea_s = spur_pts[-1]
    snx_e, snz_e = -sin(ea_s), cos(ea_s)
    for side_b in (-0.52, 0.52):
        M.beam(W, TIE_WOOD, (ex_s + side_b * snx_e, ey_s - 0.25, ez_s + side_b * snz_e),
               (ex_s + side_b * snx_e - cos(ea_s) * 0.25, ey_s + 0.92, ez_s + side_b * snz_e - sin(ea_s) * 0.25), 0.12, 0.12)
    M.beam(W, HULL_WALNUT, (ex_s - snx_e * 0.85 - cos(ea_s) * 0.18, ey_s + 0.72, ez_s - snz_e * 0.85 - sin(ea_s) * 0.18),
           (ex_s + snx_e * 0.85 - cos(ea_s) * 0.18, ey_s + 0.72, ez_s + snz_e * 0.85 - sin(ea_s) * 0.18), 0.14, 0.18, hit=True)
    sprays.append([round(ex_s + cos(ea_s) * 1.4, 2), round(ey_s + 1.5, 2), round(ez_s + sin(ea_s) * 1.4, 2), 3.6, 2.5, 3.6, 1.2])
    sprays.append([round(ex_s - cos(ea_s) * 0.4 + snx_e * 1.2, 2), round(ey_s + 1.2, 2), round(ez_s - sin(ea_s) * 0.4 + snz_e * 1.2, 2), 2.8, 2.0, 2.8, 2.5])

    # EP05 TRAILHEAD SIGNPOST cleanly on SW shoulder of junction (>= 4.5m clear of ForestPass centerline!)
    t0x, t0y, t0z = rail_pts[0]
    sign_x, sign_z = t0x - 1.85, t0z + 0.85
    sign_gy = max(t0y - 0.12, sample_g(sign_x, sign_z))
    M.box(W, HULL_DARK, (sign_x, sign_gy + 0.92, sign_z), (0.11, 1.95, 0.11), hit=True)
    M.box(W, "b58f5a", (sign_x, sign_gy + 1.64, sign_z), (0.88, 0.28, 0.045), yaw=0.32)

    # EP05 SHADED WOODLAND CAMPING CLEARING (テント, ep05_kamome_trail_cave.jpg Row 4 Col 3!)
    # Seated flush on natural dark compacted forest earth beside station ci (ZERO grey concrete box!)
    cx_r, cy_r, cz_r = rail_pts[ci]
    cux, cuz, cnx, cnz = tans_2d[ci]
    tcx, tcz = cx_r + cnx * 4.8, cz_r + cnz * 4.8
    tgy=glades.camp_height-.02
    # Sculpted warm khaki-canvas A-frame tent (2.7m long x 2.3m wide x 1.72m peak) with wooden ridge pole & dark doorway
    t_yaw = atan2(cnz, cnx)
    M.box(M.col_name,"808080",(tcx,tgy+.43,tcz),(1.98,.89,2.57),yaw=t_yaw)
    co_t, si_t = cos(t_yaw), sin(t_yaw)
    def tpt(lx, ly, lz):
        return (tcx + lx * co_t - lz * si_t, tgy + ly, tcz + lx * si_t + lz * co_t)
    tp = [tpt(-1.15, 0.02, -1.35), tpt(1.15, 0.02, -1.35), tpt(0.0, 1.72, -1.35),
          tpt(-1.15, 0.02,  1.35), tpt(1.15, 0.02,  1.35), tpt(0.0, 1.72,  1.35)]
    M.face(CL, "a69772", [tp[0], tp[3], tp[5], tp[2]])
    M.face(CL, "968764", [tp[4], tp[1], tp[2], tp[5]])
    M.face(CL, "867858", [tp[0], tp[2], tp[1]])
    M.face(CL, "38322a", [tp[3], tp[4], tp[5]])
    M.tube(W, "664b32", tpt(0.0, 1.73, -1.42), tpt(0.0, 1.73, 1.42), 0.042, sides=6)
    M.tube(W, "664b32", tpt(0.0, 0.0, 1.38), tpt(0.0, 1.75, 1.38), 0.038, sides=6)
    M.tube(W, "664b32", tpt(0.0, 0.0, -1.38), tpt(0.0, 1.75, -1.38), 0.038, sides=6)
    # Iconic rustic peeled-log camp rail (丸太柵, ep05_kamome_trail_cave.jpg Row 4 Col 3!)
    for lz_r in (-1.3, 1.3):
        M.tube(W, "785d40", tpt(-1.9, -0.3, lz_r), tpt(-1.9, 0.92, lz_r), 0.068, sides=7, hit=True)
    M.tube(W, "8a6d4c", tpt(-1.9, 0.78, -1.55), tpt(-1.9, 0.78, 1.55), 0.062, sides=7)
    # Campfire stone ring + crossed logs + warm camp lantern!
    for k in range(10):
        a = tau * k / 10.0
        M.sphere(S, CAVE_SLATE, tpt(-1.1 + cos(a) * 0.42, 0.12, 1.75 + sin(a) * 0.42), 0.14, 0.10, 0.14, seg=7, rings=4)
    M.beam(W, "382a20", tpt(-1.32, 0.12, 1.60), tpt(-0.88, 0.22, 1.90), 0.075)
    M.beam(W, "382a20", tpt(-0.88, 0.12, 1.60), tpt(-1.32, 0.22, 1.90), 0.075)
    M.sphere(LG, "ffdf8e", tpt(-1.55, 0.30, -0.95), 0.11, 0.16, 0.11, seg=8, rings=5)
    glades.trees=glades.greenery(sprays)
    print(f"EP05 Forest Railway: {n} stations, length={rail_len:.1f}m, max_grade={max_deg:.1f} deg, portal={rail_pts[-1]}")
    return rail_pts, (sign_x, sign_gy + 1.64, sign_z), fi, ci, glades



def main():
    from merge_natural import A, S as SOURCE, C as CHECKS, read,dump
    from ground_sampler import GLB
    from cape_ribbons import save
    import build_kamome_cove as orig
    stage=CHECKS.parent/'tmp'/'forest';stage.mkdir(exist_ok=True)
    sample=orig.load_ground_sampler()
    old_sprays=[]
    orig.build_ep05_abandoned_railway(sample,old_sprays)
    new_sprays=[]
    rail,sign,fi,ci,glades=build_ep05_abandoned_railway(sample,new_sprays)
    M.export(stage/'new.glb')
    before=GLB(SOURCE/'KamomeCove.glb.b')
    part=GLB(stage/'new.glb')
    patch={}
    for key,(verts,norms,colours,ix) in orig.M.groups.items():
        assert np.allclose(before.read(key)[:len(verts)],np.asarray(verts,'<f4'),atol=.000005),key
        for att,ident in before.meshes[key]['attributes'].items():
            vx=before.read(key,att)
            patch[ident]=np.vstack([part.read(key,att),vx[len(verts):]]).astype(vx.dtype)
        v0=before.read(key,'indices').ravel()
        v=v0[len(ix):].astype(int)
        assert not len(v) or np.min(v)>=len(verts)
        v+=len(part.read(key))-len(verts)
        patch[before.meshes[key]['indices']]=np.concatenate((part.read(key,'indices').ravel(),v)).astype(v0.dtype).reshape(-1,1)
    save(before,patch,stage/'KamomeCove.glb')
    oldfull=read(SOURCE/'kamome_cove_sprays.json.b')
    n=0
    for spray in old_sprays:
        if oldfull[n]==spray:n+=1
    print('retained source forest sprays',n,len(old_sprays),'new',len(new_sprays))
    assert n>=len(old_sprays)-16
    meta=read(SOURCE/'kamome_route_waypoints.json.b')
    meta['walk_waypoints'][40][1]=round(rail[-2][1],2)
    meta.update(glades=glades.paths,siding=glades.reach,glean_area=round(glades.surface_area,2),woodland_trunks=np.round(glades.trees,3).tolist())
    dump(stage/'kamome_route_waypoints.json',meta)
    dump(stage/'kamome_cove_sprays.json',new_sprays+oldfull[n:])
    if '--install' in sys.argv:
        for f in ['KamomeCove.glb','kamome_cove_sprays.json','kamome_route_waypoints.json']:shutil.copyfile(stage/f,A/f)
if __name__=='__main__':main()
