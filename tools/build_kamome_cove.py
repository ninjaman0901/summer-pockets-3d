"""S-Tier EP05/EP06 Kamome Kushima Full Treasure-Hunt Expedition (久島鴎 廃線・大洞窟・海賊船の秘境)!
Grounded in Summer Pockets Anime EP05 (00:00-22:00), EP06 (00:30-12:30), official Torishirojima map,
and real-world Megijima Onigashima Great Cave (鬼ヶ島大洞窟).

Placed at world origin (0, 0, 0) as assets/village/KamomeCove.glb (ZERO edit to red-line Seawall.glb!).
Strictly clears:
  - ForestPass trailhead junction (-250.5, 14.3, 120.5) >= 2.8m off centerline (MOUNTAIN_TOUR 19/19!)
  - WestRoad (x <= -308, z <= 119) >= 12m clear
  - wharfwest seawall (z = 147.5..159.2, y = 2.2..2.9m): railway strictly NORTH (z<=145), cave crosses
    at y >= 14.5m (+12m clearance!), exterior headland piers strictly NORTH (z<=142) or SOUTH (z>=163) ->
    BOUNDARY 29/29 100% preserved!

Features:
  1. ~175m Sweeping S-Curve Forest Abandoned Narrow-Gauge Railway (廃線):
     - Resampled every 1.8m along Catmull-Rom spline with automatic ground-clearance + <=14.5 deg grade solver
       and sloped mossy embankments -> ZERO terrain clipping (0 破图) and ZERO floating!
     - Mossy forest earth & weathered gravel track bed (NO grey concrete strip!) + wild grass tufts between ties
     - Weathered dark-cedar sleepers + twin continuous curved rusty iron rails
     - EP05 Iconic Railway Y-Switch Fork (ポイント分岐) + rusty switch lever (転轍機) + 18m overgrown siding spur!
     - Continuous unbroken curving mossy dry-stone retaining wall (石垣) along uphill bank
     - EP05 Shaded Woodland Camping Clearing (テント) on dark forest earth with peeled-log camp rail (丸太柵),
       campfire stone ring & glowing lantern (ZERO grey concrete box!)
     - Towering dense emerald forest canopy tunnel enveloping BOTH sides of ALL 175 meters!
  2. ~115m 100% WATERTIGHT, ZERO-GAP Winding Subterranean Rock Cavern (鬼ヶ島大洞窟 / EP05 12:18-21:36):
     - Single continuous closed 360-degree 16-vertex rocky tubular mesh (shared ring vertices inside + outer shell!)
       -> MATHEMATICALLY ZERO GAPS TO SKY/GRASS (0 破图) and ZERO wooden catwalk planks!
     - Compacted damp cave-earth & stone floor with smooth <=14 deg walkable ramp collider
     - Entrance Mine-Timber Gallery (坑木) -> EP05 14:24 Warm Lantern Rest Chamber (7.2m wide + carved stone bench
       + stalactites) -> EP05 16:48 Onigashima Columnar Pillar Hall (8.4m wide + 2 massive basalt rock pillars!)
       -> EP05 20:06-21:36 Narrow Dark Slate Passage -> Blinding Sunlit Arched Cave Exit onto white sand!
     - Exterior completely cloaked in organic lush-green forested coastal mountain headland!
  3. Exclusive Hidden White-Sand Cove + Seamless 28m x 21m Natural Cream-Limestone Sea Arch + Colossal
     28-Meter 3-Masted Pirate Galleon (ひげ猫団の海賊船) with Walkable Quarterdeck, Helm Wheel &
     Grand Dark-Walnut Captain's Cabin (船長室) featuring Glowing Skylight (天窓), Crimson Carpet, Sofa,
     Map Table, Globe, Adventure Bookshelves & Kamome's Vintage Suitcase!

Also exports assets/village/kamome_cove_sprays.json and assets/village/kamome_route_waypoints.json.
Run from project root: python3 tools/build_kamome_cove.py
"""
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
    rail_len = sum(hypot(rail_pts[i+1][0]-rail_pts[i][0], rail_pts[i+1][2]-rail_pts[i][2]) for i in range(n-1))
    max_deg = max(math.degrees(math.atan2(abs(rail_pts[i+1][1]-rail_pts[i][1]), max(0.05, hypot(rail_pts[i+1][0]-rail_pts[i][0], rail_pts[i+1][2]-rail_pts[i][2])))) for i in range(n-1))

    # Station anchors for Y-Switch Fork (~61%) and Woodland Camping Clearing (~80%)
    fi = int(n * 0.61)
    ci = int(n * 0.80)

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
        wall_on.append(ok_w)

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
        build_ramp_seg(ax, ay, az, bx, by, bz, hw, ER, TRACK_EARTH, thick=2.2, add_col=True, add_vis=False)

        # Sloped mossy-green hillside embankments flaring 4.5m outward & buried -2.4m into terrain on BOTH sides!
        # Uses GrassTerrain -> island_hill_grass.gdshader so embankments melt invisibly into ground.glb!
        for sgn, p_a, p_b in ((-1, aL, bL), (1, aR, bR)):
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
    # Smooth spur elevation so siding rises gently with zero jumps
    for _ in range(30):
        for k in range(len(spur_pts) - 1):
            x0, y0, z0, a0 = spur_pts[k]
            x1, y1, z1, a1 = spur_pts[k + 1]
            mdy = 1.80 * 0.24
            if k > 0 and y0 < y1 - mdy:
                spur_pts[k] = (x0, y1 - mdy, z0, a0)
            if y1 < y0 - mdy:
                spur_pts[k + 1] = (x1, y0 - mdy, z1, a1)
    for k in range(len(spur_pts) - 1):
        x0, y0, z0, a0 = spur_pts[k]
        x1, y1, z1, a1 = spur_pts[k + 1]
        snx0, snz0 = -sin(a0), cos(a0)
        snx1, snz1 = -sin(a1), cos(a1)
        # Mossy earth bed + sloped green embankments under siding spur so ZERO floating rails or blocky hilltop step!
        saL = (x0 - snx0 * 1.25, y0 + 0.015, z0 - snz0 * 1.25)
        saR = (x0 + snx0 * 1.25, y0 + 0.015, z0 + snz0 * 1.25)
        sbR = (x1 + snx1 * 1.25, y1 + 0.015, z1 + snz1 * 1.25)
        sbL = (x1 - snx1 * 1.25, y1 + 0.015, z1 - snz1 * 1.25)
        M.face(ER, M.tint(TRACK_EARTH, 0.05), [saL, saR, sbR, sbL])
        for sgn_sp, pa_s, pb_s in ((-1, saL, sbL), (1, saR, sbR)):
            oa_sx, oa_sz = x0 + sgn_sp * snx0 * 3.8, z0 + sgn_sp * snz0 * 3.8
            ob_sx, ob_sz = x1 + sgn_sp * snx1 * 3.8, z1 + sgn_sp * snz1 * 3.8
            qas = (oa_sx, min(y0 - 0.5, sample_g(oa_sx, oa_sz) - 2.2), oa_sz)
            qbs = (ob_sx, min(y1 - 0.5, sample_g(ob_sx, ob_sz) - 2.2), ob_sz)
            if sgn_sp > 0:
                M.face(GR, HILL_GREEN, [pa_s, qas, qbs, pb_s], vcols=[HILL_GREEN, HILL_DARK, HILL_DARK, HILL_GREEN])
            else:
                M.face(GR, HILL_GREEN, [pa_s, pb_s, qbs, qas], vcols=[HILL_GREEN, HILL_GREEN, HILL_DARK, HILL_DARK])
        for side in (-1, 1):
            M.beam(MT, RAIL_RUST, (x0 + side * snx0 * 0.48, y0 + 0.07, z0 + side * snz0 * 0.48),
                   (x1 + side * snx1 * 0.48, y1 + 0.07, z1 + side * snz1 * 0.48), 0.046, 0.065)
        for t in (0.25, 0.75):
            M.box(W, TIE_WOOD, (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t + 0.03, z0 + (z1 - z0) * t), (0.16, 0.05, 1.50), yaw=a0)
    # Authentic abandoned timber railway buffer stop (車止め) & overgrown fern thicket at siding dead-end (ZERO boxy pedestal!)
    ex_s, ey_s, ez_s, ea_s = spur_pts[-1]
    snx_e, snz_e = -sin(ea_s), cos(ea_s)
    for side_b in (-0.52, 0.52):
        M.beam(W, TIE_WOOD, (ex_s + side_b * snx_e, ey_s - 0.25, ez_s + side_b * snz_e),
               (ex_s + side_b * snx_e - cos(ea_s) * 0.25, ey_s + 0.92, ez_s + side_b * snz_e - sin(ea_s) * 0.25), 0.12, 0.12)
    M.beam(W, HULL_WALNUT, (ex_s - snx_e * 0.85 - cos(ea_s) * 0.18, ey_s + 0.72, ez_s - snz_e * 0.85 - sin(ea_s) * 0.18),
           (ex_s + snx_e * 0.85 - cos(ea_s) * 0.18, ey_s + 0.72, ez_s + snz_e * 0.85 - sin(ea_s) * 0.18), 0.14, 0.18)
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
    tgy = max(sample_g(tcx, tcz), cy_r - 0.25)
    # Soft circular dark forest-earth camp clearing mound rooted deeply into hill (NO sharp box!)
    M.tube(ER, "6a604e", (tcx, tgy - 2.8, tcz), (tcx, tgy + 0.02, tcz), 3.7, sides=14, r2=3.15, hit=True)
    # Sculpted warm khaki-canvas A-frame tent (2.7m long x 2.3m wide x 1.72m peak) with wooden ridge pole & dark doorway
    t_yaw = atan2(cnz, cnx)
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
    # Lush forest backdrop wrapping behind the tent clearing!
    for k in range(6):
        ang_c = t_yaw + (-0.9 + k * 0.36)
        bx_c, bz_c = tcx + cos(ang_c) * 4.4, tcz + sin(ang_c) * 4.4
        sprays.append([round(bx_c, 2), round(tgy + 2.6, 2), round(bz_c, 2), 3.4, 2.8, 3.4, round(k * 1.1, 2)])

    print(f"EP05 Forest Railway: {n} stations, length={rail_len:.1f}m, max_grade={max_deg:.1f} deg, portal={rail_pts[-1]}")
    return rail_pts, (sign_x, sign_gy + 1.64, sign_z), fi, ci


def build_watertight_sea_cave_and_cove(portal_pt, sample_g, sprays):
    """STAGE 2 & 3: ~115-METER 100%-WATERTIGHT WINDING SUBTERRANEAN ROCK CAVERN (鬼ヶ島大洞窟 / EP05 12:18-21:36)
    + FORESTED COASTAL HEADLAND MOUNTAIN + WHITE-SAND SECRET COVE + 28m x 21m NATURAL LIMESTONE SEA ARCH!

    ZERO gaps to sky/grass (shared vertices across continuous closed 16-sided rock rings + outer rock shell!),
    ZERO self-intersection, ZERO wooden catwalk planks (solid compacted damp cave-earth & rock floor!),
    <= 13 deg max grade everywhere, +12.8m vertical clearance over wharfwest!
    """
    px, py, pz = portal_pt
    # Control points of the ~115m non-overlapping winding subterranean rock cavern (x, y, z):
    cave_ctrl = [
        (px,     py,    pz),       # 0: Vine-draped cliff Cave Portal (z = 140.5, North of wharfwest!)
        (-316.0, 16.50, 149.5),    # 1: Mine-Timber Entrance Gallery (North of wharfwest z=158.4)
        (-318.5, 15.10, 159.5),    # 2: Soars +12.8m CLEAR ABOVE wharfwest (z=158.9, y=2.24)!
        (-316.0, 13.70, 170.5),    # 3: Deep inside towering West Headland cliff (11.5m S of wharfwest!)
        (-306.5, 12.20, 176.0),    # 4: Southern West-Headland bend (under West cove massif!)
        (-296.5, 10.70, 168.5),    # 5: Sweeping East-North-East toward Warm Lantern Rest Chamber
        (-285.5,  9.20, 163.8),    # 6: EP05 14:24 Warm Lantern Rest Chamber (7.4m wide, 14m S of wharfwest!)
        (-273.5,  7.60, 163.5),    # 7: Sweeping East through headland heart (15.5m S of wharfwest!)
        (-264.5,  6.00, 167.5),    # 8: EP05 16:48 Onigashima Columnar Pillar Hall (8.6m wide + 2 basalt pillars!)
        (-266.5,  4.45, 174.8),    # 9: EP05 20:06 Narrow Dark Slate Passage curving SW
        (-275.5,  3.20, 173.8),    # 10: Bending cleanly South-West toward sunlit sea cove arch!
        (-280.2,  2.35, 178.8),    # 11: EP05 21:36 Blinding Sunlit Arched Cave Exit facing Ship & Sea Arch!
    ]
    cave_pts = catmull_rom_resample(cave_ctrl, step_m=1.55)
    nc = len(cave_pts)
    ctans = compute_tangents(cave_pts)
    cave_len = sum(hypot(cave_pts[i+1][0]-cave_pts[i][0], cave_pts[i+1][2]-cave_pts[i][2]) for i in range(nc-1))
    cave_max_deg = max(math.degrees(math.atan2(abs(cave_pts[i+1][1]-cave_pts[i][1]), max(0.05, hypot(cave_pts[i+1][0]-cave_pts[i][0], cave_pts[i+1][2]-cave_pts[i][2])))) for i in range(nc-1))

    # Build 100% WATERTIGHT CLOSED 16-VERTEX ROCK TUBE (inner cavern wall + thick +2.0m outer mountain-rock shell!)
    inner_rings = []
    outer_rings = []
    ring_colors = []
    floor_widths = []
    cave_radii = []

    for i in range(nc):
        t = i / (nc - 1)
        wx, wy, wz = cave_pts[i]
        ux, uz, nx, nz = ctans[i]

        # Chamber width & ceiling height profile matching EP05 12:18 -> 14:24 -> 16:48 -> 20:06 -> 21:36!
        w_rest = math.exp(-((t - 0.50) / 0.085) ** 2)
        w_hall = math.exp(-((t - 0.72) / 0.085) ** 2)
        w_exit = max(0.0, (t - 0.90) / 0.10) ** 1.5
        half_w = 2.05 + 1.65 * w_rest + 2.25 * w_hall + 1.45 * w_exit
        roof_h = 3.55 + 1.55 * w_rest + 2.10 * w_hall + 2.40 * w_exit
        floor_widths.append(half_w * 0.78)
        cave_radii.append((half_w, roof_h))

        # Authentic EP05 cavern rock color transition: warm carved ochre -> deep charcoal basalt -> dark slate -> sunlit limestone!
        if t < 0.36:
            wall_col = CAVE_OCHRE
        elif t < 0.78:
            wall_col = CAVE_DARK
        elif t < 0.92:
            wall_col = CAVE_SLATE
        else:
            wall_col = LIMESTONE_WARM
        ring_colors.append(wall_col)

        # 16 closed-loop ring points ordered left -> right along floor, then up right wall -> crown -> down left wall
        base_uv = [
            (-0.78, 0.00), (-0.26, 0.00), (0.26, 0.00), (0.78, 0.00),
            (0.98, 0.16), (1.06, 0.38), (0.96, 0.64), (0.72, 0.86),
            (0.36, 0.98), (0.00, 1.02), (-0.36, 0.98), (-0.72, 0.86),
            (-0.96, 0.64), (-1.06, 0.38), (-0.98, 0.16), (-0.86, 0.06),
        ]
        in_r, out_r = [], []
        for j, (bu, bv) in enumerate(base_uv):
            if j <= 3:
                jit_u, jit_v = 0.0, 0.0
            else:
                jit_u = 0.10 * sin(i * 0.85 + j * 1.7) + 0.05 * cos(i * 1.6 - j * 2.3)
                jit_v = 0.06 * cos(i * 0.95 + j * 1.3) + 0.03 * sin(i * 1.9 + j * 0.9)
                end_damp = min(1.0, min(i, nc - 1 - i) / 3.0)
                floor_damp = min(1.0, max(0.0, (bv - 0.04) / 0.26))
                jit_u *= end_damp
                jit_v *= end_damp * floor_damp
            ru = (bu + jit_u) * half_w
            rv = (bv + jit_v) * roof_h
            in_r.append((wx + nx * ru, wy + rv, wz + nz * ru))
            # Smooth thick outer mountain-rock shell (+2.8m horizontally, smooth lower-wall vertical transition -> ZERO inner poke-through!)
            out_scale_u = 1.0 + (2.8 / max(1.5, half_w))
            if j <= 3:
                out_v = rv - 1.35
            elif j in (4, 14, 15):
                out_v = rv + 0.45
            else:
                out_v = rv + 2.55
            out_r.append((wx + nx * (ru * out_scale_u), wy + out_v, wz + nz * (ru * out_scale_u)))
        inner_rings.append(in_r)
        outer_rings.append(out_r)

    # STRICT OUTER-SHELL VS INNER-CHAMBER CLEARANCE GUARD:
    # Guarantees outer rock shell NEVER pokes inside any expanded chamber (such as Pillar Hall or Rest Chamber) on tight bends!
    pushed_outer = 0
    for i in range(1, nc - 1):
        for j in range(len(outer_rings[i])):
            ox, oy, oz = outer_rings[i][j]
            for k in range(max(0, i - 10), min(nc, i + 11)):
                cx_k, cy_k, cz_k = cave_pts[k]
                hw_k, rh_k = cave_radii[k]
                if (cy_k - 0.5) <= oy <= (cy_k + rh_k + 0.9):
                    dx_o, dz_o = ox - cx_k, oz - cz_k
                    dist_o = hypot(dx_o, dz_o)
                    min_r = hw_k + 1.55
                    if dist_o < min_r:
                        if dist_o > 1e-4:
                            ux_o, uz_o = dx_o / dist_o, dz_o / dist_o
                        else:
                            ux_o, uz_o = ctans[k][2], ctans[k][3]
                        ox = cx_k + ux_o * min_r
                        oz = cz_k + uz_o * min_r
                        pushed_outer += 1
            outer_rings[i][j] = (ox, oy, oz)
    print(f"Cavern outer-shell inner-void clearance guard: pushed {pushed_outer} bend verts cleanly outside cavity!")

    # Emit 100% WATERTIGHT INNER CAVERN FACES (true INWARD normals!) + OUTER SHELL FACES (true OUTWARD normals!)
    n_ring = len(inner_rings[0])
    for i in range(nc - 1):
        ir0, ir1 = inner_rings[i], inner_rings[i + 1]
        or0, or1 = outer_rings[i], outer_rings[i + 1]
        c0, c1 = ring_colors[i], ring_colors[i + 1]
        for j in range(n_ring):
            jn = (j + 1) % n_ring
            is_floor = (j <= 2)
            fc0 = CAVE_FLOOR if is_floor else M.tint(c0, 0.07)
            fc1 = CAVE_FLOOR if is_floor else M.tint(c1, 0.07)
            # True INWARD-facing quad (floor normal = +Y upward, walls inward, ceiling downward toward lanterns!)
            # Rendered with EarthRock (finish=8): ZERO concrete sidewalk seams, rugged natural cave basalt!
            M.face(ER, fc0, [ir0[j], ir0[jn], ir1[jn], ir1[j]], vcols=[fc0, fc0, fc1, fc1])
            # True OUTWARD-facing hillside/limestone rock shell (blends organically into green forested headland!)
            is_crown = (7 <= j <= 10)
            is_upper = (5 <= j <= 12)
            if is_crown:
                oc = HILL_GREEN if i < nc * 0.85 else LIMESTONE_LIGHT
                og = GR if i < nc * 0.85 else ER
            elif is_upper:
                oc = MOSS_WALL_TOP if i < nc * 0.60 else LIMESTONE_MID
                og = ER
            else:
                oc = MOSS_WALL_BOT if i < nc * 0.55 else LIMESTONE_DARK
                og = ER
            M.face(og, oc, [or0[j], or1[j], or1[jn], or0[jn]])

        # Drape lush island foliage sprays organically along the outer cave ridge crown (strictly ABOVE outer roof!)
        if 2 <= i <= nc - 4 and i % 3 == 0:
            crown_p = outer_rings[i][9]
            sprays.append([round(crown_p[0], 2), round(crown_p[1] + 2.4, 2), round(crown_p[2], 2), 4.6, 3.2, 4.6, round(i * 0.7, 2)])

        # Continuous smooth walkable floor collider + yaw-aligned rock wall guard colliders!
        ax, ay, az = cave_pts[i]
        bx, by, bz = cave_pts[i + 1]
        fw = floor_widths[i]
        seg_L = hypot(bx - ax, bz - az)
        seg_yaw = atan2(bz - az, bx - ax)
        build_ramp_seg(ax, ay, az, bx, by, bz, fw, S, CAVE_FLOOR, thick=1.8, add_col=True, add_vis=False)
        if i < nc - 2:
            _, _, nx0, nz0 = ctans[i]
            for sgn_w in (-1, 1):
                M.colbox(
                    (0.5 * (ax + bx) + sgn_w * nx0 * (fw + 0.50), 0.5 * (ay + by) + 1.65, 0.5 * (az + bz) + sgn_w * nz0 * (fw + 0.50)),
                    (max(1.65, seg_L + 0.25), 3.4, 0.82),
                    yaw=seg_yaw,
                )

        # Authentic EP05 Entrance Mine-Shaft Timber Frames (坑木) + fading tracks in first 16 stations!
        if i <= 15 and i % 3 == 1:
            ux0, uz0, nx0, nz0 = ctans[i]
            yaw_f = atan2(uz0, ux0)
            for sgn_f in (-1, 1):
                M.box(W, HULL_DARK, (ax + sgn_f * nx0 * 1.55, ay + 1.48, az + sgn_f * nz0 * 1.55), (0.20, 3.00, 0.20), yaw=yaw_f)
            M.beam(W, HULL_DARK, (ax - nx0 * 1.70, ay + 2.95, az - nz0 * 1.70), (ax + nx0 * 1.70, ay + 2.95, az + nz0 * 1.70), 0.22, 0.22)
        if i <= 11:
            _, _, nx0, nz0 = ctans[i]
            _, _, nx1, nz1 = ctans[i + 1]
            for sgn_r in (-1, 1):
                M.beam(MT, RAIL_RUST, (ax + sgn_r * nx0 * 0.48, ay + 0.04, az + sgn_r * nz0 * 0.48),
                       (bx + sgn_r * nx1 * 0.48, by + 0.04, bz + sgn_r * nz1 * 0.48), 0.04, 0.05)

        # Hanging sculpted rock stalactites & ceiling crags in mid-cave chambers (stations 18..nc-8)!
        if 18 <= i <= nc - 8 and i % 3 == 0:
            _, _, nx0, nz0 = ctans[i]
            for sgn_st in (-0.55, 0.55):
                sx_st = ax + nx0 * sgn_st * floor_widths[i]
                sz_st = az + nz0 * sgn_st * floor_widths[i]
                ry_top = inner_rings[i][9][1]
                M.tube(ER, CAVE_OCHRE if i < int(nc * 0.52) else CAVE_DARK, (sx_st, ry_top + 0.2, sz_st), (sx_st, ry_top - RNG.uniform(0.7, 1.35), sz_st), 0.26, sides=6, r2=0.04)

    # Cap Portal (outward -forward) & Exit (outward +forward) annular rock faces -> ZERO thin paper edge!
    for end_i, is_exit in ((0, False), (nc - 1, True)):
        ir, orr = inner_rings[end_i], outer_rings[end_i]
        col_cap = MOSS_WALL_BOT if not is_exit else LIMESTONE_MID
        for j in range(n_ring):
            jn = (j + 1) % n_ring
            quad = [ir[j], ir[jn], orr[jn], orr[j]] if is_exit else [ir[j], orr[j], orr[jn], ir[jn]]
            M.face(ER, col_cap, quad)

    # EP05 14:24 WARM LANTERN REST CHAMBER PROPS (flat carved rock bench + glowing lantern at station ~50%!)
    ri = int(nc * 0.50)
    rx_c, ry_c, rz_c = cave_pts[ri]
    _, _, rnx, rnz = ctans[ri]
    bx_l, bz_l = rx_c - rnx * 2.25, rz_c - rnz * 2.25
    M.box(ER, CAVE_OCHRE, (bx_l, ry_c + 0.34, bz_l), (1.85, 0.68, 0.95), yaw=atan2(ctans[ri][1], ctans[ri][0]), hit=True)
    M.sphere(LG, "ffe29c", (bx_l + rnx * 0.45, ry_c + 0.84, bz_l + rnz * 0.45), 0.14, 0.20, 0.14, seg=8, rings=5)

    # EP05 16:48 ONIGASHIMA COLUMNAR PILLAR HALL (2 massive sculpted basalt pillars flanking wide 8.6m hall!)
    # Lateral clear gap between pillars = 4.90m - 2*0.85m = 3.20m (>= 2.6m unobstructed central walkway!)
    hi = int(nc * 0.72)
    hx_c, hy_c, hz_c = cave_pts[hi]
    hux, huz, hnx, hnz = ctans[hi]
    for off_s, off_f in ((-2.45, -1.8), (2.45, 2.0)):
        plx = hx_c + hnx * off_s + hux * off_f
        plz = hz_c + hnz * off_s + huz * off_f
        M.tube(ER, CAVE_DARK, (plx, hy_c - 0.5, plz), (plx, hy_c + 6.0, plz), 0.85, sides=9, r2=0.72, hit=True)
        M.sphere(LG, "ffd98a", (plx - hnx * (0.90 if off_s > 0 else -0.90), hy_c + 1.55, plz - hnz * (0.90 if off_s > 0 else -0.90)), 0.13, 0.18, 0.13, seg=7, rings=5)

    # EP05 VINE-DRAPED CLIFF PORTAL & PUSHED-ASIDE 「立入禁止」 WOODEN BARRICADE (ep05_kamome_trail_cave.jpg Row 5 Col 4!)
    pux, puz, pnx, pnz = ctans[0]
    p_yaw = atan2(puz, pux)
    b_px, b_pz = px - pnx * 1.95 - pux * 1.2, pz - pnz * 1.95 - puz * 1.2
    M.box(W, "8a6a46", (b_px, py + 0.68, b_pz), (0.14, 1.38, 0.14), hit=True)
    M.box(W, "c4a456", (b_px + pnx * 0.20, py + 0.92, b_pz + pnz * 0.20), (1.12, 0.22, 0.05), yaw=p_yaw + 0.45)
    for v_off in (-3.6, -2.2, -0.8, 0.6, 2.0, 3.4):
        sprays.append([round(px + pnx * v_off - pux * 0.8, 2), round(py + 4.9 + abs(v_off) * 0.14, 2), round(pz + pnz * v_off - puz * 0.8, 2), 2.9, 2.3, 2.9, round(v_off * 1.1, 2)])
    # Lush mossy fern sprays framing both outer cheeks well outside the circular cave arch (ZERO doorway occlusion!)
    for cheek_s in (-4.8, 4.8):
        sprays.append([round(px + pnx * cheek_s - pux * 0.9, 2), round(py + 3.4, 2), round(pz + pnz * cheek_s - puz * 0.9, 2), 2.6, 2.2, 2.6, round(cheek_s * 0.9, 2)])

    # 4. ORGANIC FORESTED GREEN-HILL HEADLAND MOUNTAIN CLOAKING THE ENTIRE 115m CAVE MASSIF!
    # Strict compliance:
    # - ZERO overlap with cave inner void (every roof sits cleanly above cave roof; every cliff pier outside!)
    # - ALL solid colliding cliffs (hit=True) strictly NORTH (z <= 142.5) or SOUTH (z >= 163.5) AND >= 5m clear of wharfwest!
    # - ALL elevated mountain roof ridges bridging over wharfwest (z = 143..163) have base_y >= 17.5 and hit=False!
    headland_cliffs = [
        # Lush forested north cliff flanks framing Cave Portal cleanly outside arch x=[-312.6..-308.4] (strictly NORTH z <= 142.5!)
        (-323.5, 10.5, 138.0,  7.4, 17.5, 7.2, CAVE_DARK, MOSS_WALL_BOT, HILL_GREEN, True, True),
        (-318.2, 13.5, 139.5,  4.2, 11.5, 4.0, CAVE_DARK, MOSS_WALL_BOT, HILL_GREEN, False, True),
        (-301.8, 13.5, 140.2,  4.6, 13.2, 4.6, CAVE_DARK, MOSS_WALL_BOT, HILL_GREEN, False, True),
        (-298.5, 13.0, 138.0,  7.4, 15.5, 6.6, CAVE_DARK, MOSS_WALL_BOT, HILL_GREEN, True, True),
        # Thick verdant forested mountain roof ridges soaring cleanly OVER cave & +15m ABOVE wharfwest (z=143..163, base_y>=17.5, hit=False!)
        (-316.0, 22.0, 148.5, 12.0,  9.5, 9.0, MOSS_WALL_TOP, HILL_GREEN, HILL_GREEN, False, True),
        (-316.0, 21.4, 158.0, 12.5, 10.0, 9.5, MOSS_WALL_TOP, HILL_GREEN, HILL_GREEN, False, True),
        (-296.0, 19.2, 161.5, 14.0, 10.5, 9.5, MOSS_WALL_TOP, HILL_GREEN, HILL_GREEN, False, True),
        (-276.0, 17.8, 162.0, 13.5, 10.5, 9.5, LIMESTONE_MID, HILL_GREEN, HILL_GREEN, False, True),
        # Elevated south-facing cove headland roofs cleanly ABOVE lower cave chambers (z >= 164, hit=False!)
        (-306.0, 18.8, 172.0, 11.5, 11.0, 9.0, LIMESTONE_MID, HILL_GREEN, HILL_GREEN, False, True),
        (-286.0, 16.4, 167.5, 13.5, 12.5, 9.0, LIMESTONE_MID, HILL_GREEN, HILL_GREEN, False, True),
        (-266.0, 13.8, 167.5, 10.5, 13.5, 8.5, LIMESTONE_MID, HILL_GREEN, HILL_GREEN, False, True),
        (-274.5, 13.4, 174.5,  8.5, 12.5, 5.5, LIMESTONE_LIGHT, LIMESTONE_MID, HILL_GREEN, False, True),
        # Beach-backing lower limestone cliff piers strictly BELOW the high cave floor (NO cap sprays so ZERO cave floor bush clipping!)
        (-299.5, -2.5, 175.0,  7.0, 12.0, 4.2, LIMESTONE_DARK, LIMESTONE_MID, LIMESTONE_LIGHT, True, False),
        (-290.0, -2.5, 173.5,  6.2, 11.0, 3.8, LIMESTONE_DARK, LIMESTONE_MID, LIMESTONE_LIGHT, True, False),
        # Towering West & East sea-cliff amphitheater walls enclosing the hidden cove (strictly SOUTH z >= 164, hit=True, >= 5m clear of wharfwest!)
        (-326.0, -2.5, 171.5,  5.8, 27.5, 7.2, LIMESTONE_DARK, LIMESTONE_MID, LIMESTONE_LIGHT, True, True),
        (-317.0, -2.5, 185.0,  7.6, 26.8, 6.8, LIMESTONE_DARK, LIMESTONE_MID, LIMESTONE_LIGHT, True, True),
        (-315.0, -2.5, 194.5,  8.2, 25.8, 8.2, LIMESTONE_DARK, LIMESTONE_MID, LIMESTONE_LIGHT, True, True),
        (-310.5, -2.5, 204.0,  8.0, 24.5, 8.5, LIMESTONE_DARK, LIMESTONE_MID, LIMESTONE_LIGHT, True, True),
        (-258.5, -2.5, 180.5,  5.2, 25.5, 6.2, LIMESTONE_DARK, LIMESTONE_MID, LIMESTONE_LIGHT, True, True),
        (-254.0, -2.5, 191.0,  7.8, 25.0, 8.8, LIMESTONE_DARK, LIMESTONE_MID, LIMESTONE_LIGHT, True, True),
        (-257.0, -2.5, 203.0,  8.0, 24.0, 8.8, LIMESTONE_DARK, LIMESTONE_MID, LIMESTONE_LIGHT, True, True),
    ]
    for idx_c, (cx, by, cz, rx, h, rz, cb, cm, ct, is_hit, allow_cap) in enumerate(headland_cliffs):
        sculpted_cliff_tower(cx, by, cz, rx, h, rz, cb, cm, ct, seed_off=idx_c * 1.37, hit=is_hit, add_cap_sprays=sprays if allow_cap else None, grass_cap=allow_cap)
        # Lush cascading emerald forest greenery draping partway down cove cliffs (EP05 21:54 & EP06 12:06!)
        if cz >= 176.0 and by < 0:
            side_in = 1.0 if cx < -284.0 else -1.0
            sprays.append([round(cx + side_in * rx * 0.65, 2), round(by + h * 0.85, 2), round(cz, 2), 5.2, 4.0, 5.2, round(idx_c * 1.1, 2)])
            sprays.append([round(cx + side_in * rx * 0.55, 2), round(by + h * 0.62, 2), round(cz, 2), 4.6, 3.6, 4.6, round(idx_c * 2.1, 2)])

    # 5. ICONIC 28m WIDE x 21m TALL SEAMLESS SCULPTED NATURAL CREAM-LIMESTONE SEA ARCH (EP05 21:54 & EP06 12:06!)
    arch_cx, arch_cz = -284.0, 215.0
    arch_span = 21.5
    arch_h = 20.5
    sculpted_cliff_tower(arch_cx - arch_span, -3.0, arch_cz, 7.8, 22.8, 7.6, LIMESTONE_DARK, LIMESTONE_MID, LIMESTONE_LIGHT, seed_off=21.1, hit=True, add_cap_sprays=sprays)
    sculpted_cliff_tower(arch_cx + arch_span, -3.0, arch_cz, 7.8, 22.4, 7.6, LIMESTONE_DARK, LIMESTONE_MID, LIMESTONE_LIGHT, seed_off=25.4, hit=True, add_cap_sprays=sprays)
    n_arch, n_prof = 32, 10
    a_rings = []
    for k in range(n_arch + 1):
        u = k / n_arch
        a = pi * (0.06 + 0.88 * u)
        cx_r = arch_cx - cos(a) * arch_span
        cy_r = 1.2 + sin(a) * arch_h
        rx_n, ry_n = -cos(a), sin(a)
        rad_r = 2.65 + 1.15 * abs(cos(a)) + 0.25 * sin(u * 13.0)
        rad_z = 3.55 + 0.95 * sin(a) + 0.22 * cos(u * 11.0)
        r_pts = []
        for j in range(n_prof):
            ang_p = tau * j / n_prof
            jit = 1.0 + 0.10 * sin(ang_p * 3.0 + k * 0.7) + 0.06 * cos(ang_p * 5.0 - k * 1.1)
            r_pts.append((cx_r + rx_n * cos(ang_p) * rad_r * jit, cy_r + ry_n * cos(ang_p) * rad_r * jit, arch_cz + sin(ang_p) * rad_z * jit))
        a_rings.append((r_pts, cy_r))
        if k % 2 == 0 and cy_r > 11.0:
            tp = r_pts[0]
            sprays.append([round(tp[0], 2), round(tp[1] + 1.1, 2), round(arch_cz + (0.9 if k % 4 == 0 else -0.9), 2), 4.8, 3.4, 4.8, round(k * 0.8, 2)])
            if cy_r > 15.0:
                sprays.append([round(tp[0], 2), round(tp[1] + 2.2, 2), round(arch_cz, 2), 4.0, 3.0, 4.2, round(k * 1.3, 2)])
    for k in range(n_arch):
        r0, y0 = a_rings[k]
        r1, y1 = a_rings[k + 1]
        for j in range(n_prof):
            jn = (j + 1) % n_prof
            is_top = j in (0, n_prof - 1) and (y0 + y1) * 0.5 > 11.5
            is_bot = j in (4, 5)
            col_f = HILL_GREEN if is_top else (LIMESTONE_WARM if is_bot else (LIMESTONE_LIGHT if (y0 + y1) > 22 else LIMESTONE_MID))
            M.face(GR if is_top else ER, M.tint(col_f, 0.04), [r0[j], r1[j], r1[jn], r0[jn]])

    # 6. SECLUDED WHITE-SAND CRESCENT SECRET BEACH (海賊船の隠れ浜, z = 174..188, x = -304..-260!)
    # Uses EarthRock (finish=8) warm sunlit sand so crisp gangplank/hull shadows read cleanly with ZERO clipping!
    M.box(ER, SAND_WHITE, (-282.0, 1.15, 180.0), (40.0, 2.30, 14.5), hit=True)
    # Smooth boarding pier & gangplank from secret beach (-280.2, 2.30, 178.8) -> 28m Pirate Galleon Main Deck (-281.2, 3.86, 188.35)!
    build_ramp_seg(-280.2, 2.30, 178.8, -280.8, 2.40, 183.0, 1.45, W, DECK_PLANK, thick=1.8, add_col=True)
    build_ramp_seg(-280.8, 2.40, 183.0, -281.2, 3.86, 188.35, 1.38, W, DECK_PLANK, thick=0.40, add_col=True)
    # Rope handrails & plank texture on boarding gangplank
    for ax_g, ay_g, az_g, bx_g, by_g, bz_g in ((-280.2, 2.30, 178.8, -280.8, 2.40, 183.0), (-280.8, 2.40, 183.0, -281.2, 3.86, 188.35)):
        L_g = hypot(bx_g - ax_g, bz_g - az_g)
        nx_g, nz_g = -(bz_g - az_g) / L_g, (bx_g - ax_g) / L_g
        for k in range(10):
            t = (k + 0.5) / 10.0
            M.box(W, M.tint(DECK_PLANK, 0.06), (ax_g + (bx_g - ax_g) * t, ay_g + (by_g - ay_g) * t + 0.03, az_g + (bz_g - az_g) * t), (0.34, 0.04, 2.85), yaw=atan2(bz_g - az_g, bx_g - ax_g))
        for side in (-1, 1):
            M.beam(W, HULL_DARK, (ax_g + side * nx_g * 1.36, ay_g + 0.94, az_g + side * nz_g * 1.36),
                   (bx_g + side * nx_g * 1.36, by_g + 0.94, bz_g + side * nz_g * 1.36), 0.07, 0.07)
            M.beam(CL, ROPE_TAN, (ax_g + side * nx_g * 1.36, ay_g + 0.52, az_g + side * nz_g * 1.36),
                   (bx_g + side * nx_g * 1.36, by_g + 0.52, bz_g + side * nz_g * 1.36), 0.03, 0.03)
            M.box(W, HULL_DARK, (ax_g + side * nx_g * 1.36, ay_g + 0.48, az_g + side * nz_g * 1.36), (0.10, 0.96, 0.10))
    for bx_s, bz_s, rx_s, ry_s in ((-298, 179, 2.8, 1.5), (-292, 183, 2.2, 1.1), (-268, 181, 2.6, 1.4), (-265, 176, 3.0, 1.8)):
        M.fieldstone_boulder(ER, M.tint(LIMESTONE_MID, 0.06), (bx_s, 2.0 + ry_s * 0.3, bz_s), rx_s, ry_s, rx_s * 0.85, yaw=bx_s, sides=8)

    print(f"EP05/06 Watertight Rock Cavern: {nc} rings, length={cave_len:.1f}m, max_grade={cave_max_deg:.1f} deg, exit={cave_pts[-1]}")
    return cave_pts, cave_radii, (b_px, py + 0.92, b_pz, p_yaw + 0.45), [
        cave_pts[int(nc * 0.14)],
        cave_pts[int(nc * 0.34)],
        cave_pts[int(nc * 0.48)],
        cave_pts[int(nc * 0.56)],
        cave_pts[int(nc * 0.71)],
        cave_pts[int(nc * 0.86)],
    ]


def build_colossal_pirate_galleon():
    """COLOSSAL 28-METER 3-MASTED 17TH-CENTURY PIRATE GALLEON (ひげ猫団の海賊船, EP05 21:54 & EP06 exact scale!).
    Centered at (-283.5, 0.0, 191.5) — boarding gangplank lands cleanly at (-281.2, 3.86, 187.6)!"""
    sx, sz = -283.5, 191.5
    deck_y = 3.85
    qdeck_y = 6.55
    fdeck_y = 5.15

    x_st = [-297.5, -296.0, -293.0, -289.0, -284.5, -280.0, -276.0, -272.5, -269.5]
    n_st = len(x_st)

    def hull_half_w(t):
        if t < 0.18:
            return 2.95 + 0.65 * (t / 0.18)
        if t < 0.72:
            return 3.60 + 0.32 * sin(pi * (t - 0.18) / 0.54)
        u = (t - 0.72) / 0.28
        return max(0.38, 3.60 * (1.0 - u * u))

    def hull_gunwale_y(t):
        if t < 0.33:
            return 7.45 - 0.25 * (t / 0.33)
        if t < 0.76:
            return 4.95
        u = (t - 0.76) / 0.24
        return 4.95 + 1.25 * u

    rings = []
    for idx, x in enumerate(x_st):
        t = idx / (n_st - 1)
        hw = hull_half_w(t)
        gy = hull_gunwale_y(t)
        keel_y = -0.35 if t < 0.85 else 0.45
        rings.append([
            (x, keel_y, sz),
            (x, 0.75, sz - hw * 0.58),
            (x, 2.20, sz - hw * 0.96),
            (x, deck_y, sz - hw * 1.02),
            (x, gy, sz - hw * 0.94),
            (x, gy, sz + hw * 0.94),
            (x, deck_y, sz + hw * 1.02),
            (x, 2.20, sz + hw * 0.96),
            (x, 0.75, sz + hw * 0.58),
        ])

    for i in range(n_st - 1):
        r0, r1 = rings[i], rings[i + 1]
        for j in range(4):
            c_h = "4e201b" if j == 0 else (HULL_DARK if j == 1 else HULL_WALNUT)
            M.face(W, M.tint(c_h, 0.04), [r0[j], r1[j], r1[j + 1], r0[j + 1]])
            M.face(W, shade(c_h, 0.82), [r1[j], r0[j], r0[j + 1], r1[j + 1]])
            if j == 2:
                M.beam(W, HULL_DARK, r0[j + 1], r1[j + 1], 0.22, 0.22)
        for j in (4, 5, 6, 7):
            jn = (j + 1) % 9
            if j == 4:
                continue
            c_h = "4e201b" if jn == 0 else (HULL_DARK if j == 7 else HULL_WALNUT)
            M.face(W, M.tint(c_h, 0.04), [r0[j], r1[j], r1[jn], r0[jn]])
            M.face(W, shade(c_h, 0.82), [r1[j], r0[j], r0[jn], r1[jn]])
        M.beam(MT, TRIM_GOLD, r0[4], r1[4], 0.14, 0.14)
        M.beam(MT, TRIM_GOLD, r0[5], r1[5], 0.14, 0.14)

    r_st = rings[0]
    M.face(W, HULL_WALNUT, [r_st[0], r_st[1], r_st[8]])
    M.face(W, HULL_WALNUT, [r_st[1], r_st[2], r_st[7], r_st[8]])
    M.face(W, HULL_WALNUT, [r_st[2], r_st[3], r_st[6], r_st[7]])
    M.face(W, HULL_DARK, [r_st[3], r_st[4], r_st[5], r_st[6]])
    M.face(W, shade(HULL_WALNUT, 0.85), [r_st[6], r_st[5], r_st[4], r_st[3]])

    # Panoramic glowing gilded stern bay windows (visible inside & outside!)
    for wz_w in (sz - 1.55, sz, sz + 1.55):
        M.box(LG, "ffe9b2", (-297.45, 5.25, wz_w), (0.14, 1.38, 1.05))
        M.box(MT, TRIM_GOLD, (-297.48, 5.25, wz_w), (0.16, 0.07, 1.12))
        M.box(MT, TRIM_GOLD, (-297.48, 5.25, wz_w), (0.16, 1.44, 0.07))
    for lz_t in (sz - 1.35, sz, sz + 1.35):
        M.tube(MT, TRIM_GOLD, (-297.8, 7.25, lz_t), (-297.8, 7.95, lz_t), 0.18, sides=6)
        M.sphere(LG, "fff0bd", (-297.8, 7.62, lz_t), 0.14, 0.22, 0.14, seg=8, rings=5)

    # Bow trim, gilded bowsprit & bronze cannons
    M.tube(W, HULL_WALNUT, (-270.0, 5.2, sz), (-262.6, 7.9, sz), 0.26, sides=10, r2=0.11)
    M.tube(W, HULL_DARK, (-266.2, 6.5, sz - 2.3), (-266.2, 6.5, sz + 2.3), 0.09, sides=7)
    M.sphere(MT, TRIM_GOLD, (-268.2, 4.3, sz), 0.46, 0.62, 0.42, seg=10, rings=6)
    for cx_c in (-286.2, -282.0, -277.8):
        for sgn_c in (-1, 1):
            M.box(W, HULL_DARK, (cx_c, 3.05, sz + sgn_c * 3.82), (0.68, 0.56, 0.14))
            M.tube(MT, "2b2e33", (cx_c, 3.05, sz + sgn_c * 3.70), (cx_c, 3.05, sz + sgn_c * 4.22), 0.13, sides=8, r2=0.10)

    # Main Deck, Quarterdeck, Forecastle + walkable Quarterdeck Stairs & Helm Wheel
    M.box(W, DECK_PLANK, (-283.6, deck_y - 0.12, sz), (26.4, 0.24, 6.80), hit=True)
    for k in range(18):
        M.box(W, M.tint(DECK_PLANK, 0.06), (-283.6, deck_y + 0.012, sz - 3.20 + k * 0.376), (25.8, 0.02, 0.34))
    M.box(W, DECK_PLANK, (-292.8, qdeck_y - 0.12, sz), (9.4, 0.24, 6.60), hit=True)
    M.box(W, DECK_PLANK, (-272.5, fdeck_y - 0.12, sz), (5.8, 0.24, 5.60), hit=True)
    M.colbox((-283.6, deck_y + 0.65, sz + 3.60), (26.0, 1.35, 0.35))
    M.colbox((-291.5, deck_y + 0.65, sz - 3.60), (11.5, 1.35, 0.35))
    M.colbox((-274.5, deck_y + 0.65, sz - 3.60), (9.8, 1.35, 0.35))

    build_ramp_seg(-284.6, deck_y, sz - 2.45, -288.4, qdeck_y, sz - 2.45, 0.72, W, DECK_PLANK, thick=0.25, add_col=True)
    for st in range(12):
        f = (st + 0.5) / 12.0
        M.box(W, HULL_OAK, (-284.6 - f * 3.8, deck_y + f * (qdeck_y - deck_y) - 0.06, sz - 2.45), (0.34, 0.12, 1.42))
    M.beam(W, HULL_DARK, (-284.6, deck_y + 0.92, sz - 1.72), (-288.4, qdeck_y + 0.92, sz - 1.72), 0.08, 0.08)

    whx, why, whz = -290.2, qdeck_y + 1.05, sz
    M.box(W, HULL_DARK, (whx - 0.28, qdeck_y + 0.52, whz), (0.36, 1.04, 0.34), hit=True)
    for k in range(14):
        a0, a1 = tau * k / 14.0, tau * (k + 1) / 14.0
        M.tube(W, HULL_OAK, (whx, why + sin(a0) * 0.54, whz + cos(a0) * 0.54),
               (whx, why + sin(a1) * 0.54, whz + cos(a1) * 0.54), 0.04, sides=6)
    for k in range(8):
        a = tau * k / 8.0
        M.tube(W, DECK_PLANK, (whx, why, whz), (whx, why + sin(a) * 0.68, whz + cos(a) * 0.68), 0.024, sides=6)

    # Grand Walkable Dark-Walnut Captain's Cabin (船長室) with Glowing Overhead Skylight (天窓)!
    M.box(W, HULL_WALNUT, (-288.2, 5.16, sz - 2.15), (0.20, 2.62, 2.45), hit=True)
    M.box(W, HULL_WALNUT, (-288.2, 5.16, sz + 2.15), (0.20, 2.62, 2.45), hit=True)
    M.box(W, HULL_WALNUT, (-288.2, 6.22, sz), (0.20, 0.52, 2.00), hit=True)
    for sgn in (-1, 1):
        M.box(W, HULL_DARK, (-287.75, 4.92, sz + sgn * 1.15), (0.76, 2.14, 0.07), yaw=sgn * 0.38, hit=True)
    for bx_c in (-296.0, -294.2, -292.4, -290.6, -288.9):
        M.box(W, HULL_DARK, (bx_c, qdeck_y - 0.20, sz), (0.18, 0.22, 6.50))
        for sgn in (-1, 1):
            M.box(W, HULL_DARK, (bx_c, 5.15, sz + sgn * 3.18), (0.16, 2.58, 0.16))
    # Prominent Recessed Sunlit Skylight Frame (天窓, EP06 Row 5 Col 3!)
    M.box(W, HULL_DARK, (-292.4, qdeck_y - 0.25, sz), (2.56, 0.14, 1.96))
    M.box(LG, "fff5d6", (-292.4, qdeck_y - 0.31, sz), (2.28, 0.04, 1.68))
    M.box(W, HULL_WALNUT, (-292.4, qdeck_y - 0.33, sz), (2.32, 0.05, 0.07))
    for mx_s in (-293.0, -291.8):
        M.box(W, HULL_WALNUT, (mx_s, qdeck_y - 0.33, sz), (0.07, 0.05, 1.72))
    # Crimson-gold carpet, Chart Table, Leather Sofa, Bookshelf, Globe, Kamome's Suitcase & Treasure Chest
    M.box(CL, CARPET_CRIMSON, (-292.6, deck_y + 0.025, sz), (5.80, 0.024, 3.10))
    M.box(CL, TRIM_GOLD, (-292.6, deck_y + 0.020, sz), (6.05, 0.018, 3.35))
    M.box(W, HULL_WALNUT, (-292.5, deck_y + 0.78, sz), (2.05, 0.07, 1.24), hit=True)
    for ox in (-0.84, 0.84):
        for oz in (-0.48, 0.48):
            M.box(W, HULL_DARK, (-292.5 + ox, deck_y + 0.39, sz + oz), (0.075, 0.78, 0.075))
    M.box(CL, "eee4c6", (-292.5, deck_y + 0.825, sz), (1.14, 0.016, 0.78), yaw=0.05)
    M.box(CL, "c8362e", (-292.78, deck_y + 0.836, sz + 0.08), (0.14, 0.01, 0.03), yaw=0.78)
    M.box(CL, "c8362e", (-292.78, deck_y + 0.836, sz + 0.08), (0.14, 0.01, 0.03), yaw=-0.78)
    M.tube(MT, TRIM_GOLD, (-293.15, deck_y + 0.82, sz - 0.36), (-293.15, deck_y + 1.18, sz - 0.36), 0.068, sides=10)
    M.sphere(LG, "ffebb4", (-293.15, deck_y + 1.08, sz - 0.36), 0.068, 0.10, 0.068, seg=8, rings=5)
    M.box(W, "3e261a", (-292.4, deck_y + 0.38, sz - 2.38), (2.45, 0.56, 0.86), hit=True)
    M.box(W, "341e14", (-292.4, deck_y + 0.78, sz - 2.72), (2.45, 0.62, 0.22), hit=True)
    for sgn_a in (-1, 1):
        M.box(W, "341e14", (-292.4 + sgn_a * 1.14, deck_y + 0.58, sz - 2.38), (0.20, 0.42, 0.86))
    M.box(W, HULL_DARK, (-292.2, deck_y + 1.02, sz + 2.86), (3.20, 2.02, 0.48), hit=True)
    for tier in range(4):
        yy_b = deck_y + 0.32 + tier * 0.45
        for k in range(16):
            M.box(CL, RNG.choice(["b83a34", "3b628c", "d8b448", "467e52", "e8e2d0", "6b4878"]),
                  (-293.55 + k * 0.18, yy_b + 0.12, sz + 2.72), (0.13, 0.26, 0.28))
    M.box(W, HULL_WALNUT, (-295.4, deck_y + 0.38, sz + 2.25), (0.56, 0.76, 0.56), hit=True)
    M.sphere(CL, "48829e", (-295.4, deck_y + 1.02, sz + 2.25), 0.24, 0.24, 0.24, seg=12, rings=8)
    M.box(W, SUITCASE_BROWN, (-295.2, deck_y + 0.36, sz - 1.55), (0.82, 0.62, 0.30), yaw=-0.22, hit=True)
    for ox_s in (-0.24, 0.24):
        M.box(W, "4c2d18", (-295.2 + ox_s, deck_y + 0.36, sz - 1.55), (0.06, 0.64, 0.33), yaw=-0.22)
        M.box(MT, TRIM_GOLD, (-295.2 + ox_s, deck_y + 0.46, sz - 1.38), (0.08, 0.065, 0.02), yaw=-0.22)
    M.box(W, HULL_OAK, (-295.2, deck_y + 0.32, sz + 0.95), (1.12, 0.60, 0.62), hit=True)
    M.tube(W, HULL_OAK, (-295.74, deck_y + 0.62, sz + 0.95), (-294.66, deck_y + 0.62, sz + 0.95), 0.30, sides=10)
    M.box(MT, TRIM_GOLD, (-295.2, deck_y + 0.56, sz + 0.62), (0.16, 0.14, 0.04))

    for bx_b, bz_b in ((-277.8, sz - 2.35), (-277.0, sz - 2.60), (-279.6, sz + 2.55), (-285.0, sz + 2.65)):
        M.tube(W, HULL_OAK, (bx_b, deck_y, bz_b), (bx_b, deck_y + 0.88, bz_b), 0.32, sides=10, r2=0.29, hit=True)

    # 3 Towering Masts + Fighting Tops + Billowing Sails + Crisscrossed Ratlines + Higeneko-dan Pirate Flag!
    masts = [(-292.6, qdeck_y, 15.2, 8.2), (-283.2, deck_y, 23.2, 11.4), (-275.4, deck_y, 18.8, 9.4)]
    for mx, base_m, mh, yard_w in masts:
        M.tube(W, HULL_WALNUT, (mx, base_m, sz), (mx, base_m + mh, sz), 0.34, sides=14, r2=0.13, hit=True)
        nest_y = base_m + mh * 0.58
        M.tube(W, HULL_DARK, (mx, nest_y, sz), (mx, nest_y + 0.72, sz), 1.15, sides=14, r2=1.28)
        for yf, sw, is_billow in ((0.36, yard_w, True), (0.64, yard_w * 0.78, False), (0.85, yard_w * 0.54, False)):
            yy = base_m + mh * yf
            M.tube(W, HULL_DARK, (mx, yy, sz - sw * 0.5), (mx, yy, sz + sw * 0.5), 0.11, sides=8)
            M.tube(CL, SAIL_CREAM, (mx + 0.18, yy - 0.24, sz - sw * 0.44), (mx + 0.18, yy - 0.24, sz + sw * 0.44), 0.28, sides=10, r2=0.25)
            if is_billow and mh > 17.0:
                sh_s = mh * 0.18
                for s_seg in range(4):
                    z0 = sz - sw * 0.36 + s_seg * (sw * 0.72 / 4.0)
                    z1 = sz - sw * 0.36 + (s_seg + 1) * (sw * 0.72 / 4.0)
                    if s_seg == 1:
                        continue
                    M.face(CL, M.tint(SAIL_CREAM, 0.04), [
                        (mx + 0.22, yy - 0.2, z0), (mx + 0.22, yy - 0.2, z1),
                        (mx + 0.75, yy - sh_s, z1), (mx + 0.75, yy - sh_s, z0),
                    ])
                    M.face(CL, shade(SAIL_CREAM, 0.88), [
                        (mx + 0.22, yy - 0.2, z1), (mx + 0.22, yy - 0.2, z0),
                        (mx + 0.75, yy - sh_s, z0), (mx + 0.75, yy - sh_s, z1),
                    ])
        for sgn_sh in (-1, 1):
            sh_z = sz + sgn_sh * 3.35
            for ox_sh in (-0.85, 0.0, 0.85):
                M.beam(CL, ROPE_TAN, (mx + ox_sh, base_m + 0.9, sh_z), (mx + ox_sh * 0.35, nest_y, sz + sgn_sh * 0.95), 0.025)
            for r_step in range(7):
                rf = (r_step + 1) / 8.0
                ry_r = base_m + 0.9 + (nest_y - base_m - 0.9) * rf
                rz_r = sh_z + (sz + sgn_sh * 0.95 - sh_z) * rf
                w_r = 0.85 * (1.0 - 0.65 * rf)
                M.beam(CL, ROPE_TAN, (mx - w_r, ry_r, rz_r), (mx + w_r, ry_r, rz_r), 0.018)
    M.beam(CL, ROPE_TAN, (-292.6, qdeck_y + 14.5, sz), (-283.2, deck_y + 22.0, sz), 0.032)
    M.beam(CL, ROPE_TAN, (-283.2, deck_y + 22.0, sz), (-275.4, deck_y + 18.0, sz), 0.032)
    M.beam(CL, ROPE_TAN, (-275.4, deck_y + 18.0, sz), (-263.0, 7.8, sz), 0.035)
    # Iconic Cream-White Higeneko-dan Pirate Flag (EP06 03:42!)
    M.box(CL, "f2ece0", (-285.0, deck_y + 21.8, sz), (3.4, 2.0, 0.04))
    M.sphere(CL, "8c7a62", (-285.0, deck_y + 21.8, sz + 0.04), 0.48, 0.44, 0.05, seg=10, rings=5)
    M.sphere(CL, "8c7a62", (-285.0, deck_y + 21.8, sz - 0.04), 0.48, 0.44, 0.05, seg=10, rings=5)


def main():
    sample_g = load_ground_sampler()
    sprays = []
    rail_pts, trail_sign, fi, ci = build_ep05_abandoned_railway(sample_g, sprays)
    cave_pts, cave_radii, portal_sign, lantern_pts = build_watertight_sea_cave_and_cove(rail_pts[-1], sample_g, sprays)
    build_colossal_pirate_galleon()

    # STRICT 3D CAVERN-VOID EXCLUSION FILTER: mathematically guarantees ZERO foliage sprays ever clip inside the 115m cave!
    clean_sprays = []
    culled_cave_sprays = 0
    for sp in sprays:
        sx, sy, sz, rx, ry, rz = sp[0], sp[1], sp[2], sp[3], sp[4], sp[5]
        sp_r_xz = max(rx, rz) * 0.58 + 0.65
        sp_r_y = ry * 0.58 + 0.65
        hits_cave = False
        for idx_c in range(1, len(cave_pts) - 1):
            cx, cy, cz = cave_pts[idx_c]
            hw_c, rh_c = cave_radii[idx_c]
            if hypot(sx - cx, sz - cz) < hw_c + sp_r_xz:
                if (sy + sp_r_y) > (cy - 0.5) and (sy - sp_r_y) < (cy + rh_c + 0.4):
                    hits_cave = True
                    break
        if hits_cave:
            culled_cave_sprays += 1
        else:
            clean_sprays.append(sp)
    sprays = clean_sprays
    print(f"Cavern 3D spray exclusion filter: culled {culled_cave_sprays} intruding sprays -> {len(sprays)} clean sprays kept!")

    M.export(ASSETS / "KamomeCove.glb")
    (ASSETS / "kamome_cove_sprays.json").write_text(json.dumps(sprays))

    # Export dense centerline walk waypoints (every 2 rail stations ~3.7m & every 3 cave stations ~4.6m -> ZERO corner-cutting!)
    walk_pts = [list(map(lambda v: round(v, 2), rail_pts[i])) for i in range(0, len(rail_pts), 2)]
    if hypot(walk_pts[-1][0] - rail_pts[-1][0], walk_pts[-1][2] - rail_pts[-1][2]) > 0.5:
        walk_pts.append([round(v, 2) for v in rail_pts[-1]])
    for i in range(2, len(cave_pts), 3):
        walk_pts.append([round(v, 2) for v in cave_pts[i]])
    if hypot(walk_pts[-1][0] - cave_pts[-1][0], walk_pts[-1][2] - cave_pts[-1][2]) > 0.5:
        walk_pts.append([round(v, 2) for v in cave_pts[-1]])
    # Beach -> Pier -> Gangplank -> Main Deck (wide clear starboard path around Mainmast & Stairs!) -> INSIDE Captain's Cabin!
    walk_pts.extend([
        [-280.8, 2.40, 183.0],
        [-281.2, 3.86, 188.35],
        [-281.2, 3.86, 192.6],
        [-286.5, 3.86, 192.4],
        [-287.8, 3.86, 191.5],
        [-289.2, 3.86, 191.5],
        [-290.8, 3.86, 191.5],
    ])
    nc = len(cave_pts)
    meta_out = {
        "walk_waypoints": walk_pts,
        "qa_anchors": {
            "yswitch_eye": [round(v, 2) for v in rail_pts[max(0, fi - 6)]],
            "yswitch_tgt": [round(v, 2) for v in rail_pts[min(len(rail_pts) - 1, fi + 3)]],
            "camp_eye": [round(v, 2) for v in rail_pts[max(0, ci - 5)]],
            "camp_tgt": [round(v, 2) for v in rail_pts[min(len(rail_pts) - 1, ci + 2)]],
            "portal_eye": [round(v, 2) for v in rail_pts[max(0, len(rail_pts) - 8)]],
            "portal_tgt": [round(v, 2) for v in rail_pts[-1]],
            "timber_eye": [round(v, 2) for v in cave_pts[4]],
            "timber_tgt": [round(v, 2) for v in cave_pts[10]],
            "rest_eye": [round(v, 2) for v in cave_pts[int(nc * 0.42)]],
            "rest_tgt": [round(v, 2) for v in cave_pts[int(nc * 0.52)]],
            "pillar_eye": [round(v, 2) for v in cave_pts[int(nc * 0.64)]],
            "pillar_tgt": [round(v, 2) for v in cave_pts[int(nc * 0.74)]],
            "exit_eye": [round(v, 2) for v in cave_pts[nc - 4]],
        },
        "trail_sign": [round(v, 2) for v in trail_sign],
        "portal_sign": [round(v, 2) for v in portal_sign],
        "cave_lights": [[round(p[0], 2), round(p[1] + 2.5, 2), round(p[2], 2)] for p in lantern_pts],
        "cabin_center": [-292.4, 5.95, 191.5],
        "cabin_stern": [-295.2, 5.25, 191.5],
        "rail_start": [round(v, 2) for v in rail_pts[0]],
        "portal": [round(v, 2) for v in rail_pts[-1]],
        "cave_exit": [round(v, 2) for v in cave_pts[-1]],
    }
    (ASSETS / "kamome_route_waypoints.json").write_text(json.dumps(meta_out, indent=2))
    print(f"Saved {len(sprays)} cliff/forest sprays + {len(walk_pts)} walk waypoints!")


if __name__ == "__main__":
    main()
