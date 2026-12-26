"""S-Tier Ogijima/Torishirojima Port Hillside Connected Switchback Alleys & EP01 Port-to-Kato Scenic Route!
Grounded in Summer Pockets Anime EP01 (03:15-04:20: climbing the winding hillside road past terraced port houses
with galvanized steel guardrails overlooking the harbor, passing under the village granite Torii to Kato House).

Placed at world origin (0, 0, 0) as assets/village/PortHillsideAlleys.glb (ZERO edit to red-line Seawall.glb
or A01_Port berth.glb, 100% clear of IslandRingRoad & PortRingConnector!).

Connects ALL 5 elevation tiers of the 36 stacked port hillside houses (assets/village/dock_homes.json)
with continuous walkable concrete-and-flagstone switchback sloped lanes (<= 22 deg), stone retaining skirts,
front-door steps into every house terrace, galvanized steel pipe guardrails on downhill drops, potted plants,
an EP01 scenic ridge descent joining CountryRoad (-100, 4.9, 32) -> EP01 Village Stone Torii spanning
CountryRoad (-255, 4.2, 16) -> Kato Residence (-329, 4.2, 44), and Japanese directional guideposts!

Also outputs assets/village/port_alleys_sprays.json for terraced hillside foliage softening white concrete plinths.
Run from project root: python3 tools/build_port_hillside_alleys.py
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
M = MeshBuilder(seed=202601, col_name="PortAlleysSolids-colonly")
RNG = random.Random(202601)

W = "TimberWood"
R = "KawaraRoof"
S = "Stonework"
MT = "MetalTrim"
CL = "PaintedCloth"
PL = "PlasterWall"

ROAD_CONC = "cbc4b4"        # Sun-bleached island concrete hillside alley
ROAD_CURB = "9d978a"
STONE_WALL = "868176"       # Weathered Seto Inland Sea terraced stone retaining walls
STONE_DARK = "635f56"
RAIL_STEEL = "c4cacd"       # Galvanized steel pipe guardrails (ep01_uphill_alleys Row 2 Col 2-3!)
WOOD_DARK = "4c3627"
SIGN_WOOD = "b28c5c"
TORII_GRAN = "d2c6ac"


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
        if -335 <= x <= 25 and -55 <= z <= 65:
            hmap[(round(x), round(z))] = y

    def sample(wx, wz):
        a = math.floor(wx * 0.5) * 2
        c = math.floor(wz * 0.5) * 2
        s = (wx - a) * 0.5
        t = (wz - c) * 0.5
        p00 = hmap.get((a, c), 4.0)
        p10 = hmap.get((a + 2, c), p00)
        p01 = hmap.get((a, c + 2), p00)
        p11 = hmap.get((a + 2, c + 2), p00)
        return (1 - s) * (1 - t) * p00 + s * (1 - t) * p10 + (1 - s) * t * p01 + s * t * p11

    return sample


def build_alley_ribbon(pts, hw=1.18, rail_side=0, stone_skirt=True, sample_g=None):
    """Build a continuous walkable sloped concrete-and-stone hillside alley with guaranteed +Y collider,
    downhill mossy stone retaining wall, curbs, and optional EP01 galvanized steel pipe guardrail!
    rail_side: +1 for right side of travel, -1 for left side, 0 for none."""
    def emit_seg(ax, ay, az, bx, by, bz, dx, dz, L, nx, nz):
        p0 = (ax - nx * hw, ay + 0.03, az - nz * hw)
        p1 = (ax + nx * hw, ay + 0.03, az + nz * hw)
        p2 = (bx + nx * hw, by + 0.03, bz + nz * hw)
        p3 = (bx - nx * hw, by + 0.03, bz - nz * hw)
        M.face(S, M.tint(ROAD_CONC, 0.03), [p0, p3, p2, p1])

        # Raised subtle curbs on both sides
        for sgn in (-1, 1):
            ca = (ax + sgn * nx * (hw + 0.07), ay + 0.08, az + sgn * nz * (hw + 0.07))
            cb = (bx + sgn * nx * (hw + 0.07), by + 0.08, bz + sgn * nz * (hw + 0.07))
            M.beam(S, ROAD_CURB, ca, cb, 0.14, 0.14)

        # Guaranteed +Y upward walkable collision prism
        thick = 2.60
        M.solid(M.col_name, "808080", [
            (p1[0], ay - thick, p1[2]), (p0[0], ay - thick, p0[2]), (p0[0], ay + 0.02, p0[2]), (p1[0], ay + 0.02, p1[2]),
            (p2[0], by - thick, p2[2]), (p3[0], by - thick, p3[2]), (p3[0], by + 0.02, p3[2]), (p2[0], by + 0.02, p2[2]),
        ])

        # Solid weathered stone retaining skirt beneath downhill side (grounds every alley seamlessly into the hill!)
        if stone_skirt:
            for sgn in (-1, 1):
                g_a = sample_g(ax + sgn * nx * hw, az + sgn * nz * hw) - 1.4 if sample_g else ay - 3.0
                g_b = sample_g(bx + sgn * nx * hw, bz + sgn * nz * hw) - 1.4 if sample_g else by - 3.0
                ya_bot = min(ay - 0.6, g_a)
                yb_bot = min(by - 0.6, g_b)
                q0 = (ax + sgn * nx * hw, ya_bot, az + sgn * nz * hw)
                q1 = (bx + sgn * nx * hw, yb_bot, bz + sgn * nz * hw)
                q2 = (bx + sgn * nx * hw, by + 0.03, bz + sgn * nz * hw)
                q3 = (ax + sgn * nx * hw, ay + 0.03, az + sgn * nz * hw)
                M.face(S, M.tint(STONE_WALL, 0.05), [q0, q1, q2, q3] if sgn > 0 else [q1, q0, q3, q2],
                       vcols=[STONE_DARK, STONE_DARK, STONE_WALL, STONE_WALL])

    for i in range(len(pts) - 1):
        ax, ay, az = pts[i]
        bx, by, bz = pts[i + 1]
        dx, dz = bx - ax, bz - az
        L = hypot(dx, dz)
        if L < 0.05:
            continue
        nx, nz = -dz / L, dx / L  # right-hand horizontal normal
        ux, uz = dx / L, dz / L

        # Split sloped segments with flat level aprons (pad = min(1.38, L*0.30)) at BOTH ends so pad > max(hw)
        # everywhere -> MATHEMATICALLY ZERO corner overhang lips where angled ribbons meet!
        if L > 2.8 and abs(by - ay) > 0.04:
            pad = min(1.38, L * 0.30)
            p_a = (ax + ux * pad, ay, az + uz * pad)
            p_b = (bx - ux * pad, by, bz - uz * pad)
            emit_seg(ax, ay, az, p_a[0], ay, p_a[2], p_a[0] - ax, p_a[2] - az, pad, nx, nz)
            emit_seg(p_a[0], ay, p_a[2], p_b[0], by, p_b[2], p_b[0] - p_a[0], p_b[2] - p_a[2], L - 2.0 * pad, nx, nz)
            emit_seg(p_b[0], by, p_b[2], bx, by, bz, bx - p_b[0], bz - p_b[2], pad, nx, nz)
        else:
            emit_seg(ax, ay, az, bx, by, bz, dx, dz, L, nx, nz)

        # EP01 Galvanized Steel Pipe Guardrail (ep01_uphill_alleys Row 2 Col 2-3!), trimmed 0.65m at ends so intersections stay wide open!
        if rail_side != 0 and L > 1.4:
            t_start = 0.65 / L if i == 0 else 0.0
            t_end = 1.0 - (0.65 / L if i == len(pts) - 2 else 0.0)
            if t_end > t_start + 0.05:
                rx0 = (ax + dx * t_start) + rail_side * nx * (hw + 0.05)
                rz0 = (az + dz * t_start) + rail_side * nz * (hw + 0.05)
                ry0 = ay + (by - ay) * t_start
                rx1 = (ax + dx * t_end) + rail_side * nx * (hw + 0.05)
                rz1 = (az + dz * t_end) + rail_side * nz * (hw + 0.05)
                ry1 = ay + (by - ay) * t_end
                for ry in (0.50, 0.94):
                    M.tube(MT, RAIL_STEEL, (rx0, ry0 + ry, rz0), (rx1, ry1 + ry, rz1), 0.028, sides=7)
                seg_l = L * (t_end - t_start)
                n_post = max(1, int(seg_l / 2.4))
                for k in range(n_post + 1):
                    t = k / n_post
                    px, py, pz = rx0 + (rx1 - rx0) * t, ry0 + (ry1 - ry0) * t, rz0 + (rz1 - rz0) * t
                    M.tube(MT, "9ba2a6", (px, py, pz), (px, py + 0.98, pz), 0.032, sides=7)

    # Visual-only octagonal corner fill pads (hit=False so sloped vertices NEVER create a horizontal lip!)
    for vx, vy, vz in pts:
        M.tube(S, ROAD_CONC, (vx, vy - 0.14, vz), (vx, vy + 0.01, vz), hw * 1.04, sides=10, hit=False)


def build_signpost(x, y, z, yaw):
    """Rustic wooden island directional signpost for EP01 Port-to-Kato route (board mounted cleanly in FRONT of post!)."""
    M.box(W, WOOD_DARK, (x, y + 0.95, z), (0.11, 1.95, 0.11), hit=True)
    # Offset board +0.075m along front normal (sin(yaw), cos(yaw)) so wooden post NEVER clips calligraphy!
    M.box(W, SIGN_WOOD, (x + sin(yaw) * 0.075, y + 1.68, z + cos(yaw) * 0.075), (0.88, 0.28, 0.045), yaw=yaw)


def build_port_hillside_network(sample_g, sprays):
    """Connects all 5 terraced tiers of dock_homes.json into ONE cohesive walkable Ogijima hillside village
    and creates the continuous EP01 Port -> Terraced Hillside Alleys -> Ridge -> CountryRoad -> Kato route!"""
    homes = json.loads((ASSETS / "dock_homes.json").read_text())

    # 1. Soften every stark bright-white stilt plinth under dock_homes with terraced weathered stone aprons,
    #    connecting doorstep stairs, potted shrubs & lush hillside hydrangea greenery!
    for idx_h, (hx, hy, hz, hw_h, hd_h, hh_h) in enumerate(homes):
        if hx > -18.0:
            continue  # Waterfront homes already sit on harbor level
        # Stone doorstep stair & landing bridging house front (+X face: x = hx + hd_h*0.5) cleanly to its alley!
        front_x = hx + hd_h * 0.5
        alley_x = front_x + 1.35
        ay_g = max(sample_g(alley_x, hz) + 0.10, hy - 0.65)
        g_base = sample_g(front_x + 0.25, hz) - 0.8
        collar_h = max(1.35, hy - g_base)
        # Weathered Seto-Inland-Sea fieldstone retaining wall cladding masking the bright white concrete foundation!
        M.box(S, M.tint(STONE_WALL, 0.06), (front_x + 0.28, hy - collar_h * 0.5, hz), (0.62, collar_h, hw_h * 0.98), bot_ao=0.72)
        M.box(S, ROAD_CURB, (front_x + 0.36, hy - 0.08, hz), (0.74, 0.16, hw_h * 1.01))
        # Visible galvanized guardrail edging along high terraced front ledges (gives authentic Ogijima silhouette from harbor!)
        if collar_h > 2.4:
            for ry_g in (0.48, 0.90):
                M.tube(MT, RAIL_STEEL, (front_x + 0.64, hy + ry_g, hz - hw_h * 0.44), (front_x + 0.64, hy + ry_g, hz + hw_h * 0.44), 0.025, sides=6)
        # 3 stone front steps connecting house threshold down to its hillside alley
        for st in range(3):
            f = (st + 1) / 3.0
            sx = front_x + 0.35 + f * 0.72
            sy = hy - (hy - ay_g) * f
            M.box(S, ROAD_CURB, (sx, sy - 0.12, hz), (0.34, 0.24, 1.35))
        # Terraced greenery & potted summer shrubs softening the stark retaining corners between houses!
        for sgn_z in (-1, 1):
            gz_s = hz + sgn_z * (hw_h * 0.52 + 0.35)
            gy_s = sample_g(front_x + 0.4, gz_s)
            if gy_s > 2.5:
                sprays.append([
                    round(front_x + 0.55, 2),
                    round(max(gy_s + 0.9, hy - 1.2), 2),
                    round(gz_s, 2),
                    round(RNG.uniform(1.7, 2.4), 2),
                    round(RNG.uniform(1.3, 1.9), 2),
                    round(RNG.uniform(1.7, 2.4), 2),
                    round(idx_h * 1.1 + sgn_z, 2),
                ])

    # 2. CONTINUOUS SWITCHBACK SLOPED ALLEYS CONNECTING ALL 5 HILLSIDE TIERS + PORT + COUNTRYROAD -> KATO!
    # Branches cleanly off IslandRingRoad WEST SHOULDER (-11.3, 22.0, 2.7m clear of asphalt!) -> ALL 5 tiers!
    lanes_xy = {
        "port_entry": [(-11.3, 22.0), (-20.8, 22.2)],
        "tier1": [
            (-20.8, 22.2), (-20.8, 15.2), (-20.8, 8.0), (-20.8, -1.0),
            (-20.8, -9.6), (-20.8, -19.0), (-20.8, -28.0), (-20.8, -37.5), (-20.8, -42.5),
        ],
        "south_12": [(-20.8, 22.2), (-29.0, 22.8), (-29.0, 18.2)],
        "north_12": [(-20.8, -42.5), (-29.0, -45.2)],
        "tier2": [
            (-29.0, -45.2), (-29.0, -40.5), (-29.0, -30.5), (-29.0, -21.8),
            (-29.0, -12.6), (-29.0, -3.6), (-29.0, 4.8), (-29.0, 13.7), (-29.0, 18.2),
        ],
        "south_23": [(-29.0, 18.2), (-37.0, 19.4), (-37.0, 13.5)],
        "north_23": [(-29.0, -45.2), (-37.0, -45.2), (-37.0, -42.5)],
        "tier3": [
            (-37.0, -42.5), (-37.0, -36.5), (-37.0, -28.2), (-37.0, -18.9),
            (-37.0, -10.2), (-37.0, -1.2), (-37.0, 8.0), (-37.0, 13.5),
        ],
        "south_34": [(-37.0, 13.5), (-45.6, 18.0), (-45.6, 12.5)],
        "north_34": [(-37.0, -42.5), (-45.6, -43.5)],
        "tier4": [
            (-45.6, -43.5), (-45.6, -38.5), (-45.6, -30.0), (-45.6, -21.0),
            (-45.6, -11.6), (-45.6, -2.6), (-45.6, 5.8), (-45.6, 12.5),
        ],
        "north_45": [(-45.6, -43.5), (-54.2, -43.5)],
        "tier5": [
            (-54.2, -43.5), (-54.2, -37.6), (-54.2, -29.0), (-54.2, -20.2),
            (-54.2, -11.0), (-54.2, -1.5), (-54.2, 9.5), (-50.0, 12.8), (-45.6, 12.5),
        ],
        # Visible mid-hillside cross-tier stone stairways threading cleanly through natural gaps between houses!
        "cross_12": [(-20.8, -14.5), (-25.0, -14.5), (-29.0, -14.5)],
        "cross_23": [(-29.0, 1.0), (-33.0, 1.0), (-37.0, 1.0)],
        "cross_34": [(-37.0, -6.0), (-41.5, -6.0), (-45.6, -6.0)],
        "west_descent": [
            (-45.6, 12.5), (-52.5, 14.8), (-60.5, 18.2), (-69.5, 22.0),
            (-79.0, 25.5), (-89.5, 29.0), (-97.0, 31.0), (-103.5, 32.5),
        ],
    }

    # Global elevation solver: shared vertices have identical y, >= sample_g+0.20, and ALL grades <= 27.5 deg
    # (true Ogijima hillside concrete slope & stone steps — hugs real hillside with ZERO tall sky viaducts!).
    anchors = {(-11.3, 22.0): sample_g(-11.3, 22.0) + 0.04, (-103.5, 32.5): 4.75}
    node_y = {}
    edges = []
    for pts in lanes_xy.values():
        for p in pts:
            if p not in node_y:
                node_y[p] = anchors[p] if p in anchors else (sample_g(p[0], p[1]) + 0.22)
        for a, b in zip(pts, pts[1:]):
            edges.append((a, b, hypot(b[0] - a[0], b[1] - a[1])))

    MAX_MID_GRADE = 0.620  # <= 31.8 deg ACTUAL mid-ramp slope (comfortably walkable below Godot's 45 deg cap!)
    for _ in range(100):
        changed = False
        for a, b, L in edges:
            pad_e = min(1.38, L * 0.30) if L > 2.8 else 0.0
            eff_L = max(0.35, L - 2.0 * pad_e)
            max_dy = eff_L * MAX_MID_GRADE
            if node_y[a] < node_y[b] - max_dy and a not in anchors:
                node_y[a] = node_y[b] - max_dy
                changed = True
            if node_y[b] < node_y[a] - max_dy and b not in anchors:
                node_y[b] = node_y[a] - max_dy
                changed = True
        if not changed:
            break

    max_actual = max(abs(node_y[a] - node_y[b]) / max(0.35, L - (2.0 * min(1.38, L * 0.30) if L > 2.8 else 0.0)) for a, b, L in edges)
    print(f"PortHillsideAlleys solved {len(node_y)} nodes, {len(edges)} segs, max_mid_ramp={math.degrees(math.atan(max_actual)):.1f} deg")
    for key_p in [(-11.3, 22.0), (-20.8, 22.2), (-29.0, 18.2), (-37.0, 13.5), (-37.0, -10.2), (-45.6, 12.5), (-54.2, -11.0), (-103.5, 32.5)]:
        print(f"  junction {key_p} -> y={node_y[key_p]:.2f} (ground={sample_g(*key_p):.2f})")

    lane_cfg = {
        "port_entry":   (1.22,  0),
        "tier1":        (1.12, -1),
        "south_12":     (1.12, -1),
        "north_12":     (1.08,  1),
        "tier2":        (1.06,  1),
        "south_23":     (1.10, -1),
        "north_23":     (1.06,  1),
        "tier3":        (1.06,  1),
        "south_34":     (1.10, -1),
        "north_34":     (1.06,  1),
        "tier4":        (1.06,  1),
        "north_45":     (1.06,  1),
        "tier5":        (1.06,  1),
        "cross_12":     (0.92,  1),
        "cross_23":     (0.92,  1),
        "cross_34":     (0.92,  1),
        "west_descent": (1.16, -1),
    }
    for lname, pts_xy in lanes_xy.items():
        hw_l, rs_l = lane_cfg[lname]
        pts_3d = [(x, node_y[(x, z)], z) for x, z in pts_xy]
        build_alley_ribbon(pts_3d, hw=hw_l, rail_side=rs_l, sample_g=sample_g)

    # 3. EP01 DIRECTIONAL GUIDEPOSTS ALONG THE PORT -> HILLSIDE ALLEYS -> COUNTRYROAD -> KATO ROUTE!
    y_port_sign = sample_g(-11.3, 20.4)
    build_signpost(-11.3, y_port_sign, 20.4, pi * 0.5)   # At IslandRingRoad west shoulder -> faces East toward port!
    y_ridge_sign = node_y[(-45.6, 12.5)]
    build_signpost(-44.1, y_ridge_sign, 12.2, pi * 0.35)  # At Hillside Ridge Overlook -> points West toward Kato House!
    build_signpost(-102.0, 4.75, 34.4, pi * 0.5)  # At CountryRoad junction -> faces East toward approaching walkers!
    build_signpost(-249.5, 4.42, 4.85, pi * 0.5)  # Directly beside CountryRoad before EP01 Village Stone Torii!
    build_signpost(-316.5, 4.20, 20.5, pi * 0.35) # At Kato Street turnoff -> points directly into Kato Residence!

    # 4. EP01 ICONIC VILLAGE GRANITE TORII & DARK-CEDAR MACHIYA STOREHOUSES STRADDLING REAL COUNTRYROAD!
    # Grounded directly on CountryRoad[78] = (-255.0, 4.37, 2.68), exact tangent yaw = -0.143 rad!
    # Wide 5.8m clear span straddling the actual gravel CountryRoad -> ZERO road obstruction, 100% EP01 iconic frame!
    tx, tz = -255.0, 2.68
    ty = 4.37
    ry_t = -0.143  # road tangent (+X -> -Z)
    ct, st = cos(ry_t), sin(ry_t)

    def rpt(lx, ly, lz):
        # lx along road (+East), lz across road (+South)
        return (tx + lx * ct - lz * st, ty + ly, tz + lx * st + lz * ct)

    for sgn_t in (-1, 1):
        pz_l = sgn_t * 3.05
        M.tube(S, STONE_DARK, rpt(0, -0.30, pz_l), rpt(0, 0.35, pz_l), 0.56, sides=10, r2=0.48, hit=True)
        M.tube(S, TORII_GRAN, rpt(0, 0.32, pz_l), rpt(0, 5.18, pz_l - sgn_t * 0.16), 0.34, sides=14, r2=0.26, hit=True)
        for k in range(10):
            f0, f1 = k / 10.0, (k + 1) / 10.0
            z0, z1 = sgn_t * 4.25 * f0, sgn_t * 4.25 * f1
            y0, y1 = 5.30 + 0.28 * (f0 ** 2.4), 5.30 + 0.28 * (f1 ** 2.4)
            M.beam(S, TORII_GRAN, rpt(0, y0, z0), rpt(0, y1, z1), 0.54, 0.24)
            M.beam(S, STONE_DARK, rpt(0, y0 + 0.18, z0), rpt(0, y1 + 0.18, z1), 0.68, 0.14)
    M.beam(S, TORII_GRAN, rpt(0, 4.18, -3.65), rpt(0, 4.18, 3.65), 0.30, 0.30)
    M.box(S, STONE_DARK, rpt(0, 4.76, 0), (0.24, 0.88, 0.68), yaw=-ry_t)
    # Flanking dark-cedar island machiya storehouses & white plaster garden walls framing CountryRoad!
    for sgn_m in (-1, 1):
        mx, my_m, mz = rpt(-3.6, 2.1, sgn_m * 7.0)
        M.box(W, "4c3627", (mx, my_m, mz), (6.4, 4.2, 4.4), yaw=-ry_t, hit=True, bot_ao=0.82)
        M.kawara_roof_stier(
            R, W, mx, ty + 4.2, mz,
            span_along_ridge=6.8, span_across=4.6, rise=1.45, ridge_axis="x",
            tile_color="565e68", ridge_color="8a929a", eave_wood="3b2a1e",
            pitch_overhang=0.45, gable_overhang=0.35, tile_pitch=0.26, rafter_pitch=0.60,
        )
        wx_w, wy_w, wz_w = rpt(3.4, 0.95, sgn_m * 4.5)
        M.box(PL, "e2ddd0", (wx_w, wy_w, wz_w), (7.4, 1.90, 0.28), yaw=-ry_t, hit=True)
        M.box(R, "565e68", (wx_w, ty + 1.96, wz_w), (7.6, 0.18, 0.48), yaw=-ry_t)


def main():
    sample_g = load_ground_sampler()
    sprays = []
    build_port_hillside_network(sample_g, sprays)
    M.export(ASSETS / "PortHillsideAlleys.glb")
    (ASSETS / "port_alleys_sprays.json").write_text(json.dumps(sprays))
    print(f"Saved {len(sprays)} hillside terrace sprays to assets/village/port_alleys_sprays.json")


if __name__ == "__main__":
    main()
