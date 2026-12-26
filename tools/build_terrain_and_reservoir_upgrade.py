"""Anime-Faithful Torishirojima Mountain, Reservoir & Rural Terrain Naturalizer.

Generates:
  1) assets/village/AnimeTerrainDressing.glb (world-space origin (0,0,0)):
     - EP03 weathered concrete spillway bridge, piers, trapezoidal baffle blocks,
       iron pipe railings & twin sluice handwheels beside C02_Dam (-247, 6.65, -98)
     - Fractured mossy dark-granite boulders & 360-degree Pond0 encircling forest
     - Continuous, smoothly undulating lush-green 270-degree wooded hillside skirt (hit=False)
       wrapping West, SW, South, SE (preserving Reservoir green slope), and East of B03_School
       + 200+ multi-tier broadleaf forest sprays & deeply-rooted trunks
     - 22 organic multi-lobe sculpted rolling green wooded foothill spurs & gentle knolls (hit=False)
       smoothing the central MountainTrail foothills & breaking up flat central village squares
       (strictly >= 6.0m clear of ALL roads, >= 8.0m clear of ALL house/site footprints, ponds & landmarks!)
     - Overarching broadleaf woodland corridors along interior grid roads (CountryRoad, ValleyRoad,
       SchoolRoad, SchoolLane, WestRoad, MarketStreet, VillageStreet, ForestPass, ReservoirWalk)
       with trunks >= 4.2m from centerlines & >= 6.5m from house doors and canopies arching over lanes
     - Enriched slope-grounded emerald terraced rice paddies (with irrigation water-glint strips &
       cedar farm sheds), vivid golden sunflower meadows, low mossy stone field walls & hedges
     - Preserved LaneGrade south wall & bastion foliage, LowerPoolLane north bluff foliage,
       and MountainTrail rugged mountain trees/boulders.
  2) assets/village/anime_terrain_sprays.json:
     - 1,150-1,450 GPU-instanced painterly leaf-spray canopies rendered via lane_sprays.gdshader.

Run from project root: python3 tools/build_terrain_and_reservoir_upgrade.py
"""
import json
import math
import random
import struct
import sys
from math import atan2, cos, pi, sin, sqrt, tau
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from anime_mesh_lib import MeshBuilder, mix_rgb, rgb, shade

BASE = Path(__file__).resolve().parents[1]
ASSETS = BASE / "assets/village"
M = MeshBuilder(seed=202603, col_name="TerrainDressingSolids-colonly")
RNG = random.Random(202603)

W = "TimberWood"
S = "Stonework"
MT = "MetalTrim"
CL = "PaintedCloth"
GR = "GrassTerrain"

CONC_WEATH = "b2aea2"
CONC_DARK = "8b887e"
ROCK_MOSS = "717768"
ROCK_GRAN = "89887c"
IRON_PIPE = "4c5258"
WHEEL_RED = "9c3d35"


def smoothstep_f(e0, e1, x):
    if e1 == e0:
        return 0.0 if x < e0 else 1.0
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0)))
    return t * t * (3.0 - 2.0 * t)


def hypot_dist(ax, az, bx, bz):
    return math.hypot(ax - bx, az - bz)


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
        hmap[(round(x), round(z))] = y

    def sample(wx, wz):
        a = math.floor(wx * 0.5) * 2
        c = math.floor(wz * 0.5) * 2
        s = (wx - a) * 0.5
        t = (wz - c) * 0.5
        p00 = hmap.get((a, c), -99.0)
        p10 = hmap.get((a + 2, c), p00)
        p01 = hmap.get((a, c + 2), p00)
        p11 = hmap.get((a + 2, c + 2), p00)
        return (1 - s) * (1 - t) * p00 + s * (1 - t) * p10 + (1 - s) * t * p01 + s * t * p11

    return sample


def load_school_bank_sampler():
    """Sample max elevation of SchoolBank-col on a 2m grid so the 270-deg wooded skirt
    always wraps cleanly OUTSIDE SchoolBank-col with zero poke-through or z-fighting."""
    raw = (ASSETS / "SchoolBanks.glb").read_bytes()
    n = struct.unpack_from("<I", raw, 12)[0]
    doc = json.loads(raw[20 : 20 + n])
    bin_off = 28 + n
    sb = next(m for m in doc["meshes"] if m["name"] == "SchoolBank-col")
    pa = doc["accessors"][sb["primitives"][0]["attributes"]["POSITION"]]
    pbv = doc["bufferViews"][pa["bufferView"]]
    poff = bin_off + pbv.get("byteOffset", 0) + pa.get("byteOffset", 0)
    pts = np.frombuffer(raw, dtype="<f4", count=pa["count"] * 3, offset=poff).reshape(-1, 3)

    smap = {}
    for x, y, z in pts:
        k = (round(float(x) * 0.5) * 2, round(float(z) * 0.5) * 2)
        fy = float(y)
        if k not in smap or fy > smap[k]:
            smap[k] = fy

    def sample(wx, wz):
        a = math.floor(wx * 0.5) * 2
        c = math.floor(wz * 0.5) * 2
        vals = [
            smap.get((a, c), -99.0),
            smap.get((a + 2, c), -99.0),
            smap.get((a, c + 2), -99.0),
            smap.get((a + 2, c + 2), -99.0),
        ]
        # Take conservative local max across cell corners so skirt never dips under a steep cliff edge
        return max(vals)

    return sample


class SpatialGuard:
    """Fast vectorized clearance guard over EVERY road, trail, house lot, site, pond & landmark."""

    def __init__(self, sample_g):
        self.sample_g = sample_g
        segs = []
        self.named_roads = {}

        def add_line(pts, pad=4.0, name=None):
            if name is not None:
                self.named_roads[name] = [(float(p[0]), float(p[-1])) for p in pts]
            for i in range(len(pts) - 1):
                a, b = pts[i], pts[i + 1]
                segs.append((float(a[0]), float(a[-1]), float(b[0]), float(b[-1]), pad))

        tc = json.loads((ASSETS / "terrain_contract.json").read_text())
        add_line(tc["ring_centerline_xyz"], 4.4, "IslandRingRoad")
        add_line(tc["lighthouse_spur_xyz"], 4.0)
        add_line(tc["port_connector_xyz"], 4.4)
        for k, pts in tc["trails"].items():
            add_line(pts, 4.2, k)
        for fn in ("lane_walk.json", "shop_route.json"):
            data = json.loads((ASSETS / fn).read_text())
            for pts in data["routes"].values():
                add_line(pts, 4.4)
        sg = json.loads((ASSETS / "school_grade.json").read_text())
        add_line(sg["route"], 4.2)
        add_line(sg["climb"], 4.2)
        add_line(sg["branch"], 4.2)
        add_line(json.loads((ASSETS / "mountain_route.json").read_text())["centerline"], 4.2, "MountainTrail")
        coast = json.loads((ASSETS / "coast_walk.json").read_text())
        for leg in coast["loop"] + coast["spurs"]:
            add_line(leg["points"], 3.8)

        arr = np.array(segs, dtype=np.float32)
        self.ax = arr[:, 0]
        self.az = arr[:, 1]
        self.bx = arr[:, 2]
        self.bz = arr[:, 3]
        self.dx = self.bx - self.ax
        self.dz = self.bz - self.az
        self.l2 = np.maximum(self.dx * self.dx + self.dz * self.dz, 1e-6)
        self.pad = arr[:, 4]

        # All house/building footprints (cx, cz, footprint_radius)
        # Note: dist_house returns signed distance OUTSIDE footprint_radius!
        houses = []
        for h in json.loads((ASSETS / "hamlets.json").read_text()):
            houses.append((float(h["p"][0]), float(h["p"][2]), 4.2))
        for pl in json.loads((ASSETS / "places.json").read_text()):
            houses.append((float(pl["p"][0]), float(pl["p"][2]), float(max(pl["half"])) + 2.0))
        for s in json.loads((ASSETS / "sites.json").read_text()):
            houses.append((float(s["p"][0]), float(s["p"][2]), float(max(s["half"])) + 2.0))
        for dh in json.loads((ASSETS / "dock_homes.json").read_text()):
            houses.append((float(dh[0]), float(dh[2]), max(float(dh[3]), float(dh[5])) * 0.5 + 2.0))
        for st in json.loads((ASSETS / "settled.json").read_text()):
            a = st["anchor"]
            houses.append((float(a[0]), float(a[2]), 4.5))
        # Special landmarks & protected clearings
        houses.extend([
            (-329.0, 44.0, 11.5),    # A02_Kato
            (-391.0, -43.0, 14.5),   # NaruseCourt
            (-121.0, 155.0, 18.0),   # MountainGrove summit clearing
            (-106.0, 136.0, 16.0),   # C07_Hideout
            (-101.0, 135.8, 16.0),   # C07_Hideout place
            (-475.0, -305.0, 22.0),  # LittleShop forecourt
        ])
        harr = np.array(houses, dtype=np.float32)
        self.hx = harr[:, 0]
        self.hz = harr[:, 1]
        self.hr = harr[:, 2]

        # Ponds from groves.json: [cx, cz, rx, rz, rot, water_y]
        self.ponds = json.loads((ASSETS / "groves.json").read_text())["pools"]

    def dist_road(self, wx, wz):
        t = np.clip(((wx - self.ax) * self.dx + (wz - self.az) * self.dz) / self.l2, 0.0, 1.0)
        px = self.ax + t * self.dx
        pz = self.az + t * self.dz
        return float(np.sqrt(np.min((wx - px) ** 2 + (wz - pz) ** 2)))

    def clear_of_roads(self, wx, wz, extra_pad=0.0):
        t = np.clip(((wx - self.ax) * self.dx + (wz - self.az) * self.dz) / self.l2, 0.0, 1.0)
        px = self.ax + t * self.dx
        pz = self.az + t * self.dz
        d2 = (wx - px) ** 2 + (wz - pz) ** 2
        req = self.pad + extra_pad
        return bool(np.all(d2 >= req * req))

    def dist_house(self, wx, wz):
        return float(np.min(np.hypot(wx - self.hx, wz - self.hz) - self.hr))

    def dist_pond(self, wx, wz):
        best = 999.0
        for cx, cz, rx, rz, ang, wy in self.ponds:
            co, si = cos(-ang), sin(-ang)
            lx = (wx - cx) * co - (wz - cz) * si
            lz = (wx - cx) * si + (wz - cz) * co
            # Approximate outward distance from rotated ellipse
            norm = math.hypot(lx / max(rx, 1.0), lz / max(rz, 1.0))
            d_est = (norm - 1.0) * min(rx, rz)
            if d_est < best:
                best = d_est
        # Extra water-level safety inside Pond0 basin
        if -315.0 <= wx <= -174.0 and -152.0 <= wz <= -96.0:
            if self.sample_g(wx, wz) < 5.95:
                best = min(best, -2.0)
        return best

    def dist_box_outside(self, wx, wz, x0, x1, z0, z1):
        """Signed distance outside axis-aligned box (negative inside, positive outside)."""
        dx = max(x0 - wx, 0.0, wx - x1)
        dz = max(z0 - wz, 0.0, wz - z1)
        if dx > 0.0 or dz > 0.0:
            return math.hypot(dx, dz)
        return -min(wx - x0, x1 - wx, wz - z0, z1 - wz)

    def dist_exclusions(self, wx, wz):
        # B03_School plateau + climb/pool apron
        d_school = self.dist_box_outside(wx, wz, -346.0, -242.0, -178.0, -114.0)
        # KamomeCove protected cove & abandoned railway zone
        d_cove = self.dist_box_outside(wx, wz, -330.0, -225.0, 112.0, 225.0)
        # Dry land coast guard (keep strictly above shoreline)
        gy = self.sample_g(wx, wz)
        d_sea = (gy - 2.0) * 3.0 if gy < 2.2 else 99.0
        return min(d_school, d_cove, d_sea)

    def safe_hill_margin(self, wx, wz, paddy_boxes):
        """Signed clearance margin for sculpted foothill knolls:
        <= 0 means within 6m of a road, 8m of a house footprint, 4m of a pond,
        inside an exclusion zone, or within 3.5m of a farm bed."""
        d_r = self.dist_road(wx, wz) - 6.0
        if d_r <= 0.0:
            return d_r
        d_h = self.dist_house(wx, wz) - 8.0
        if d_h <= 0.0:
            return d_h
        d_p = self.dist_pond(wx, wz) - 4.0
        if d_p <= 0.0:
            return d_p
        d_e = self.dist_exclusions(wx, wz) - 2.0
        if d_e <= 0.0:
            return d_e
        d_f = 999.0
        for bx0, bx1, bz0, bz1 in paddy_boxes:
            df = self.dist_box_outside(wx, wz, bx0, bx1, bz0, bz1) - 3.5
            if df < d_f:
                d_f = df
        return min(d_r, d_h, d_p, d_e, d_f)

    def clear_for_road_trunk(self, wx, wz, paddy_boxes):
        if self.dist_road(wx, wz) < 4.2:
            return False
        if self.dist_house(wx, wz) < 6.2:
            return False
        if self.dist_pond(wx, wz) < 3.0:
            return False
        if self.dist_exclusions(wx, wz) < 1.5:
            return False
        for bx0, bx1, bz0, bz1 in paddy_boxes:
            if self.dist_box_outside(wx, wz, bx0, bx1, bz0, bz1) < 1.8:
                return False
        gy = self.sample_g(wx, wz)
        return 2.0 <= gy <= 38.0


def add_smooth_grid(group, pts_grid, cols_grid, quad_active=None):
    """Append a shared-vertex smooth-normal single-sided surface grid (hit=False) to M.groups[group].
    `pts_grid` is [rows][cols] of (x, y, z); `cols_grid` is [rows][cols] of hex/linear RGB."""
    nrows = len(pts_grid)
    ncols = len(pts_grid[0])
    # Compute smooth per-vertex normals from adjacent finite differences
    norms = [[(0.0, 1.0, 0.0)] * ncols for _ in range(nrows)]
    for r in range(nrows):
        r0 = max(0, r - 1)
        r1 = min(nrows - 1, r + 1)
        for c in range(ncols):
            c0 = max(0, c - 1)
            c1 = min(ncols - 1, c + 1)
            pr0, pr1 = pts_grid[r0][c], pts_grid[r1][c]
            pc0, pc1 = pts_grid[r][c0], pts_grid[r][c1]
            tr = (pr1[0] - pr0[0], pr1[1] - pr0[1], pr1[2] - pr0[2])
            tc = (pc1[0] - pc0[0], pc1[1] - pc0[1], pc1[2] - pc0[2])
            # Cross product tc x tr; ensure upward-biased normal (ny >= 0 if flat-ish)
            nx = tc[1] * tr[2] - tc[2] * tr[1]
            ny = tc[2] * tr[0] - tc[0] * tr[2]
            nz = tc[0] * tr[1] - tc[1] * tr[0]
            ln = sqrt(nx * nx + ny * ny + nz * nz)
            if ln < 1e-7:
                norms[r][c] = (0.0, 1.0, 0.0)
            else:
                if ny < 0.0:
                    nx, ny, nz = -nx, -ny, -nz
                norms[r][c] = (nx / ln, ny / ln, nz / ln)

    v, n_arr, col_arr, idx = M.groups[group]
    vid = [[-1] * ncols for _ in range(nrows)]

    def ensure_v(r, c):
        if vid[r][c] < 0:
            vid[r][c] = len(v)
            v.append(pts_grid[r][c])
            n_arr.append(norms[r][c])
            col_arr.append(rgb(cols_grid[r][c]))
        return vid[r][c]

    tris = 0
    for r in range(nrows - 1):
        for c in range(ncols - 1):
            if quad_active is not None and not quad_active(r, c):
                continue
            i00 = ensure_v(r, c)
            i10 = ensure_v(r + 1, c)
            i11 = ensure_v(r + 1, c + 1)
            i01 = ensure_v(r, c + 1)
            idx.extend((i00, i10, i11, i00, i11, i01))
            tris += 2
    return tris


def build_ep03_reservoir_spillway_and_shore(sample_g, sprays):
    """Anime EP03 (04:15-06:25) Reservoir Spillway Bridge + Trapezoidal Baffle Blocks +
    Fractured Granite Shore Ledges + Dense 360-degree Mountain Forest Wrapping Pond0!"""
    bx0, bx1 = -230.0, -219.0
    bcx = (bx0 + bx1) * 0.5
    bz = -103.2
    deck_y = 6.72
    water_y = 5.50

    M.box(S, CONC_WEATH, (bcx, deck_y - 0.18, bz), (bx1 - bx0, 0.36, 2.85), hit=True, bot_ao=0.80)
    M.box(S, CONC_DARK, (bcx, deck_y + 0.04, bz - 1.32), (bx1 - bx0, 0.16, 0.22))
    M.box(S, CONC_DARK, (bcx, deck_y + 0.04, bz + 1.32), (bx1 - bx0, 0.16, 0.22))
    for px in (bx0 + 0.8, bcx, bx1 - 0.8):
        M.box(S, CONC_DARK, (px, water_y - 0.35, bz), (0.85, 3.15, 2.95), hit=True, bot_ao=0.72)
        M.box(S, CONC_WEATH, (px, water_y + 0.60, bz - 1.58), (0.62, 1.55, 0.42))
    for k in range(4):
        tx = bx0 + 2.2 + k * 2.25
        M.box(S, CONC_WEATH, (tx, water_y + 0.28, bz - 2.35), (0.62, 0.92, 0.88), hit=True)
        M.box(S, CONC_DARK, (tx, water_y + 0.78, bz - 2.35), (0.48, 0.16, 0.72))
    for rz in (bz - 1.32, bz + 1.32):
        for k in range(6):
            px = bx0 + 0.4 + k * ((bx1 - bx0 - 0.8) / 5.0)
            M.tube(MT, IRON_PIPE, (px, deck_y + 0.08, rz), (px, deck_y + 1.06, rz), 0.032, sides=8)
        for ry in (0.58, 1.02):
            M.tube(MT, IRON_PIPE, (bx0 + 0.35, deck_y + ry, rz), (bx1 - 0.35, deck_y + ry, rz), 0.028, sides=8)
    for wx_w in (bcx - 1.65, bcx + 1.65):
        M.box(MT, IRON_PIPE, (wx_w, deck_y + 0.62, bz - 1.12), (0.28, 1.18, 0.28), hit=True)
        M.tube(MT, "7c8288", (wx_w, deck_y + 1.18, bz - 1.12), (wx_w, deck_y + 1.64, bz - 1.12), 0.032, sides=8)
        for k in range(12):
            a0, a1 = tau * k / 12.0, tau * (k + 1) / 12.0
            M.tube(
                MT,
                WHEEL_RED,
                (wx_w + cos(a0) * 0.34, deck_y + 1.24, bz - 1.12 + sin(a0) * 0.34),
                (wx_w + cos(a1) * 0.34, deck_y + 1.24, bz - 1.12 + sin(a1) * 0.34),
                0.024,
                sides=6,
            )

    boulders = [
        (-266, -104, 2.2, 1.1, 1.8), (-274, -108, 2.6, 1.3, 2.0), (-282, -114, 2.4, 1.4, 1.9),
        (-236, -112, 2.1, 1.0, 1.7), (-228, -110, 2.4, 1.2, 1.8), (-214, -110, 2.5, 1.3, 2.0),
        (-200, -112, 2.6, 1.4, 2.1), (-188, -120, 2.8, 1.6, 2.2), (-186, -134, 2.6, 1.5, 2.0),
        (-202, -145, 2.8, 1.5, 2.2), (-222, -147, 2.6, 1.4, 2.0), (-242, -146, 2.4, 1.3, 1.9),
    ]
    for bx, bz_b, sx, sy, sz in boulders:
        gy = max(sample_g(bx, bz_b), water_y - 0.35)
        M.fieldstone_boulder(S, RNG.choice([ROCK_MOSS, ROCK_GRAN, "7d8072"]), (bx, gy + sy * 0.25, bz_b), sx, sy, sz, yaw=RNG.uniform(0, tau), sides=7)

    pond_trees = [
        (-268, -116, 8.8, 4.4), (-260, -115, 9.2, 4.6), (-252, -115, 9.6, 4.8),
        (-246, -118, 9.4, 4.8), (-242, -124, 9.8, 5.0), (-244, -132, 9.6, 4.8),
        (-248, -140, 10.2, 5.2), (-240, -146, 9.5, 4.8), (-232, -149, 9.2, 4.6),
        (-222, -150, 9.0, 4.5), (-212, -149, 9.4, 4.7), (-202, -148, 9.2, 4.6),
        (-192, -144, 8.8, 4.4), (-182, -138, 8.6, 4.2), (-178, -128, 8.8, 4.3),
        (-180, -118, 8.6, 4.2), (-188, -110, 8.4, 4.1), (-198, -106, 8.2, 4.0),
        (-208, -104, 8.0, 3.9), (-216, -105, 7.6, 3.8),
        (-278, -118, 10.8, 5.4), (-270, -120, 11.4, 5.6), (-262, -120, 11.8, 5.8),
        (-254, -121, 11.6, 5.8), (-247, -126, 11.2, 5.5), (-245, -136, 11.4, 5.6),
        (-236, -154, 10.6, 5.2), (-224, -156, 10.4, 5.0), (-210, -155, 10.6, 5.2),
        (-196, -152, 10.2, 5.0), (-184, -148, 9.8, 4.8), (-172, -136, 9.6, 4.6),
        (-270, -102, 7.8, 3.8), (-280, -106, 8.4, 4.2), (-290, -110, 8.8, 4.4),
        (-298, -116, 9.0, 4.5), (-286, -118, 9.6, 4.8), (-276, -112, 8.6, 4.2),
        (-226, -98, 7.4, 3.6), (-216, -96, 7.8, 3.8), (-204, -98, 8.0, 4.0),
        (-194, -102, 8.2, 4.1), (-235, -93, 7.2, 3.5), (-262, -93, 7.4, 3.6),
    ]
    for idx, (tx, tz, h_tree, rad) in enumerate(pond_trees):
        gy = sample_g(tx, tz)
        if gy < 6.15:
            continue
        slope = math.hypot((sample_g(tx + 2, tz) - sample_g(tx - 2, tz)) * 0.25, (sample_g(tx, tz + 2) - sample_g(tx, tz - 2)) * 0.25)
        if slope > 0.72:
            continue
        if tx < -246 and tz < -118:
            continue
        rb = 0.24 + 0.015 * h_tree
        bark = M.tint("503a2b", 0.09)
        top_y = gy + h_tree
        M.tube(W, bark, (tx, gy - 1.2, tz), (tx, top_y - rad * 0.25, tz), rb, sides=8, r2=rb * 0.40)
        for k in range(2):
            ang = idx * 1.37 + k * 2.7
            ox, oz = cos(ang) * rad * 0.42, sin(ang) * rad * 0.42
            cy = top_y - k * rad * 0.28
            M.tube(W, bark, (tx, top_y - rad * 0.55, tz), (tx + ox * 0.8, cy, tz + oz * 0.8), rb * 0.34, sides=6, r2=rb * 0.14)
            sprays.append([round(tx + ox, 2), round(cy, 2), round(tz + oz, 2), round(rad * 1.15, 2), round(rad * 0.92, 2), round(rad * 1.15, 2), round(ang, 2)])
        sprays.append([round(tx, 2), round(top_y + rad * 0.12, 2), round(tz, 2), round(rad * 1.05, 2), round(rad * 0.88, 2), round(rad * 1.05, 2), round(idx * 0.7, 2)])


def build_school_270_wooded_hillside(sample_g, sample_sb, guard, sprays):
    """Drape a CONTINUOUS, SMOOTHLY UNDULATING, LUSH-GREEN WOODED HILLSIDE SKIRT (hit=False)
    wrapping ALL 270 degrees of the B03_School hill:
      - West flank (x=-358..-334, z=-161..-121)
      - Southwest rounded spur (x=-354..-314, z=-121..-109)
      - South-West & South-East Reservoir slope (x=-314..-238, z=-120.4..-114.2)
      - East flank facing Pond0 (x=-252.2..-244.5, z=-121..-159)
    Strictly clear of z < -162 (SchoolClimb / CampusEntryGround / verify_seal.gd),
    IslandRingRoad, WestRoad, SchoolLane, ReservoirWalk, and Pond0 open water!
    Blankets ALL 270 degrees in 200+ multi-tier broadleaf forest sprays & rooted trunks."""
    stations = []  # list of (cx, cz, tx, tz, crest_y, toe_y, zone_tag)

    def march_toe(cx, cz, ux, uz, max_dist, min_road_pad=5.0, stop_pond=False):
        """March outward from crest until max_dist or road/pond clearance boundary."""
        best_d = 3.0
        steps = int(max_dist * 2)
        for s_i in range(6, steps + 1):
            d = s_i * 0.5
            px = cx + ux * d
            pz = cz + uz * d
            if guard.dist_road(px, pz) < min_road_pad:
                break
            if stop_pond and (-312.0 <= px <= -176.0 and -150.0 <= pz <= -98.0):
                # Keep Pond0 shoreline cleanly at dry edge
                if pz > -114.2 and px > -311.0:
                    break
                if px > -244.8 and pz < -118.0:
                    break
            best_d = d
        return cx + ux * best_d, cz + uz * best_d

    # 1) WEST FLANK: z = -166.2 -> -122.0 (strictly south of SchoolClimb z <= -167.7!)
    west_zs = np.linspace(-166.2, -122.0, 15)
    for i, z in enumerate(west_zs):
        cx, cz = -334.2, float(z)
        # Organic hillside rib reach modulation
        reach = 21.5 + 2.2 * sin(i * 0.72 + 0.4)
        tx, tz = march_toe(cx, cz, -1.0, 0.0, reach, min_road_pad=5.1, stop_pond=False)
        # Smoothly taper north start (z = -166.2..-160.5) into natural bank so zero vertical edge
        t_north = smoothstep_f(-166.2, -160.5, cz)
        gy_toe = sample_g(tx, tz)
        sb_c = max(sample_sb(cx, cz), sample_g(cx, cz))
        crest_y = sb_c * (1.0 - t_north) + 26.25 * t_north
        stations.append((cx, cz, tx, tz, crest_y, gy_toe - 0.55, "west"))

    # 2) SOUTHWEST ROUNDED SPUR: smooth 90-deg curve wrapping (-334.2, -121.5) -> (-320.0, -120.4)
    # Corner pivot inside plateau rim at (-331.5, -123.0)
    sw_angles = np.linspace(pi, pi * 0.5, 8)[1:]  # skip duplicate pi
    for j, ang in enumerate(sw_angles):
        ux, uz = cos(ang), sin(ang)  # rotates (-1,0) -> (-0.7, +0.7) -> (0, +1)
        cx = -331.5 + ux * 2.7
        cz = -123.0 + uz * 2.6
        # Extend SW crest smoothly eastward as angle approaches south
        frac = (pi - ang) / (pi * 0.5)
        if frac > 0.55:
            cx += (frac - 0.55) / 0.45 * 10.5
        reach = 17.5 + 2.0 * sin(j * 0.85)
        tx, tz = march_toe(cx, cz, ux, uz, reach, min_road_pad=5.2, stop_pond=True)
        gy_toe = sample_g(tx, tz)
        stations.append((cx, cz, tx, tz, 26.35, gy_toe - 0.55, "sw"))

    # 3) SOUTH-WEST & SOUTH-EAST RESERVOIR FLANK: x = -317.0 -> -248.0 (continuous into Pond0 shoreline!)
    south_xs = np.linspace(-317.0, -248.0, 19)
    for k, x in enumerate(south_xs):
        cx, cz = float(x), -120.4
        if cx < -309.5:
            # Dry SW hillock apron between SW corner & Pond0 west shore
            reach = 11.0 + 1.5 * sin(k * 0.7)
            tx, tz = march_toe(cx, cz, 0.0, 1.0, reach, min_road_pad=5.5, stop_pond=True)
            gy_toe = sample_g(tx, tz)
            toe_y = min(gy_toe - 0.45, 5.55) if tz > -114.6 else gy_toe - 0.50
            stations.append((cx, cz, tx, tz, 26.40, toe_y, "south_w"))
        else:
            # Preserved Reservoir green slope along Pond0 dry shore (z=-114.2, y=5.55)!
            tx = cx
            tz = -114.2 + 0.50 * sin(cx * 0.23)
            stations.append((cx, cz, tx, tz, 26.55, 5.45, "reservoir"))

    # 4) SOUTHEAST SHOULDER & EAST FLANK FACING POND0: wraps (-248,-120.4) -> East (-252.2, -122..-159)
    se_shoulder = [
        (-246.5, -120.6, -242.5, -114.8, 22.0, 5.42),
        (-249.2, -121.2, -243.5, -116.5, 24.5, 5.42),
        (-251.4, -122.0, -244.2, -119.5, 25.8, 5.42),
    ]
    for cx, cz, tx, tz, cy, ty in se_shoulder:
        stations.append((cx, cz, tx, tz, cy, ty, "se_corner"))

    east_zs = np.linspace(-124.5, -159.0, 10)
    for m, z in enumerate(east_zs):
        cx, cz = -252.2, float(z)
        reach = 7.4 + 0.6 * sin(m * 0.8)
        tx, tz = march_toe(cx, cz, 1.0, 0.0, reach, min_road_pad=5.0, stop_pond=True)
        # Keep toe cleanly at or inside x = -244.6 so Pond0 stays wide open!
        tx = min(tx, -244.6)
        t_ne = 1.0 - smoothstep_f(-159.0, -153.5, cz)
        gy_toe = sample_g(tx, tz)
        sb_c = max(sample_sb(cx, cz), sample_g(cx, cz))
        crest_y = 26.20 * (1.0 - t_ne) + min(26.20, sb_c) * t_ne
        toe_y = max(gy_toe - 0.55, 5.38) if gy_toe < 6.0 else gy_toe - 0.55
        stations.append((cx, cz, tx, tz, crest_y, toe_y, "east"))

    # Build continuous 7-ring smooth undulating surface grid [n_stations][7]
    # True linear-matched IslandGround summer hillside palette (rendered via island_hill_grass.gdshader!)
    tier_s = [0.0, 0.16, 0.34, 0.54, 0.72, 0.88, 1.0]
    tier_hex = ["72944c", "698c47", "608444", "597d42", "567a41", "5a7e43", "5e8245"]

    pts_grid = []
    cols_grid = []
    for u_i, (cx, cz, tx, tz, crest_y, toe_y, zone) in enumerate(stations):
        row_p = []
        row_c = []
        dx_out = tx - cx
        dz_out = tz - cz
        d_len = max(hypot_dist(tx, tz, cx, cz), 1e-4)
        ux, uz = dx_out / d_len, dz_out / d_len
        for t_i, s in enumerate(tier_s):
            # Organic hillside profile (slightly fuller convex shoulder -> soft natural foot)
            w_h = s * 0.62 + (s * s * (3.0 - 2.0 * s)) * 0.38
            # Lateral rib undulation strictly zero at crest (s=1) and toe (s=0)
            rib = sin(pi * s) * (0.48 * sin(u_i * 0.68 + t_i * 0.75) + 0.24 * cos(u_i * 1.21 - t_i * 0.5))
            if zone in ("reservoir", "east", "se_corner"):
                rib *= 0.65
            px = tx * (1.0 - s) + cx * s + ux * rib
            pz = tz * (1.0 - s) + cz * s + uz * rib
            py = toe_y * (1.0 - w_h) + crest_y * w_h
            # Anti-poke-through guard against SchoolBank-col & ground.glb on interior rings
            if 0 < t_i < len(tier_s) - 1:
                sb_y = sample_sb(px, pz)
                g_y = sample_g(px, pz)
                base_surf = max(sb_y, g_y)
                if base_surf > -50.0:
                    lift = 0.58 * sin(pi * s)
                    py = max(py, min(crest_y - 0.12, base_surf + lift))
            row_p.append((px, py, pz))
            # Subtle mossy mottling per vertex
            m_f = 0.94 + 0.11 * (0.5 + 0.5 * sin(px * 0.18 + pz * 0.21 + t_i * 0.6))
            row_c.append(shade(tier_hex[t_i], m_f))
        pts_grid.append(row_p)
        cols_grid.append(row_c)

    skirt_tris = add_smooth_grid(GR, pts_grid, cols_grid)

    # Blanket ALL 270 degrees of the School hillside skirt in 200+ multi-tier broadleaf forest sprays & rooted trunks!
    school_sprays = 0
    school_trunks = 0
    for u_i, (cx, cz, tx, tz, crest_y, toe_y, zone) in enumerate(stations):
        row = pts_grid[u_i]
        # Mossy shoreline pebbles along Pond0 dry shore (preserving Reservoir shore detail!)
        if zone == "reservoir" and u_i % 2 == 0:
            p_toe = row[0]
            M.fieldstone_boulder(
                S,
                RNG.choice([ROCK_MOSS, "5e6b4a", "6f7362"]),
                (p_toe[0] + RNG.uniform(-0.8, 0.8), 5.95, p_toe[2] - 0.3),
                1.5,
                0.82,
                1.35,
                yaw=RNG.uniform(0, tau),
                sides=7,
            )

        # Pick 3-4 elevation rings along EVERY station around all 270 degrees (180+ lush broadleaf sprays!)
        if zone == "west":
            ring_specs = [(1, 4.5), (2, 5.2), (4, 5.7), (5, 5.5)]
            do_spray = True
        elif zone == "sw":
            ring_specs = [(1, 4.6), (2, 5.2), (4, 5.6), (5, 5.6)]
            do_spray = True
        elif zone == "south_w":
            ring_specs = [(1, 4.6), (2, 5.2), (4, 5.5), (5, 5.6)]
            do_spray = True
        elif zone == "reservoir":
            ring_specs = [(1, 4.4), (2, 5.1), (4, 5.6), (5, 5.7)]
            do_spray = True
        elif zone == "se_corner":
            ring_specs = [(1, 4.8), (3, 5.2), (5, 4.8)]
            do_spray = True
        else:  # east
            ring_specs = [(1, 4.4), (3, 5.0), (5, 4.8)]
            do_spray = True

        if do_spray:
            for r_idx, sc_base in ring_specs:
                px, py, pz = row[r_idx]
                # Keep strictly clear of North approach (z < -161.5) & B03_School building interior
                if pz < -161.2:
                    continue
                if zone == "west" and px > -334.6:
                    continue
                if zone == "east" and px < -251.8:
                    continue
                # Ensure canopy crown floats naturally above the hillside surface
                sx = round(px + RNG.uniform(-1.3, 1.3), 2)
                sy = round(py + RNG.uniform(1.6, 3.0), 2)
                sz = round(pz + RNG.uniform(-1.3, 1.3), 2)
                # Keep road clearance for low-tier West/SW canopies (high canopies stay well above 5.5m)
                if sy < sample_g(sx, sz) + 4.2 and guard.dist_road(sx, sz) < 4.4:
                    continue
                sc_xy = round(sc_base + RNG.uniform(-0.5, 0.8), 2)
                sc_y = round(sc_xy * RNG.uniform(0.78, 0.88), 2)
                sprays.append([sx, sy, sz, sc_xy, sc_y, sc_xy, round(RNG.uniform(0.0, 6.2), 2)])
                school_sprays += 1

        # Deeply-rooted hillside woodland trunks (hit=False!) anchoring the 270-deg forest visually
        if (zone in ("west", "sw", "south_w", "reservoir") and u_i % 2 == 0) or (zone in ("se_corner", "east") and u_i % 2 == 1):
            for r_idx in (1, 3, 5):
                if zone == "reservoir" and r_idx == 3:
                    continue
                px, py, pz = row[r_idx]
                if pz < -160.5:
                    continue
                if guard.dist_road(px, pz) < 4.5:
                    continue
                h_t = RNG.uniform(6.2, 9.2)
                # Lean slightly outward downslope like real cliffside Japanese island trees!
                dx_o = tx - cx
                dz_o = tz - cz
                dl = max(hypot_dist(tx, tz, cx, cz), 1e-4)
                lx = (dx_o / dl) * RNG.uniform(0.35, 0.85)
                lz = (dz_o / dl) * RNG.uniform(0.35, 0.85)
                M.tube(
                    W,
                    M.tint("4e3828", 0.09),
                    (px, py - 2.0, pz),
                    (px + lx, py + h_t, pz + lz),
                    0.29,
                    sides=7,
                    r2=0.11,
                    hit=False,
                )
                school_trunks += 1

    # Extra lush screening foliage at the dry SE shoulder facing Pond0 (shot 13!) AND far NW West-corner screening (clear of SchoolClimb z<=-167.7!)
    for wx_s, wy_s, wz_s, sc_s in (
        (-252.0, 13.5, -118.2, 4.8), (-252.8, 17.5, -119.2, 5.0), (-254.2, 10.5, -116.8, 4.4),
        (-250.8, 9.8, -119.5, 4.5), (-253.5, 14.8, -120.5, 4.8), (-256.5, 12.0, -116.5, 4.6),
        (-339.5, 12.5, -165.5, 5.2), (-338.2, 17.5, -165.0, 5.4), (-337.0, 22.8, -164.8, 5.2),
        (-342.0, 14.8, -163.0, 5.0), (-341.0, 20.5, -162.5, 5.2), (-336.5, 25.0, -166.2, 4.8),
    ):
        sprays.append([wx_s, wy_s, wz_s, sc_s, round(sc_s * 0.85, 2), sc_s, round(RNG.uniform(0.0, 6.2), 2)])
        school_sprays += 1

    print(f"Built 270-deg School wooded hillside skirt: {skirt_tris} tris, {school_sprays} sprays, {school_trunks} trunks")
    return school_sprays, school_trunks


def build_rolling_wooded_foothills(sample_g, guard, paddy_boxes, sprays):
    """Sculpt 22 organic, multi-lobe rolling green wooded foothill spurs & gentle knolls (hit=False)
    conforming seamlessly to sample_g(x, z) at their perimeters (ZERO seams!) and strictly respecting
    >= 6.0m road clearance, >= 8.0m house/site footprint clearance, ponds, & landmark exclusions."""
    # Each spec: (name, peak_h, grid_step, [(lx, lz, rx, rz, yaw, weight), ...])
    hill_specs = [
        # (a) Northern & Western foothill spurs smoothing the base of the central MountainTrail mountain
        ("mt_west_foot", 6.2, 3.0, [(-231, 103, 15.5, 11.5, 0.35, 1.0), (-223, 98, 11.0, 9.0, -0.4, 0.72)]),
        ("mt_nw_spur", 6.8, 3.0, [(-211, 88, 14.5, 10.5, 0.20, 1.0), (-202, 92, 11.0, 9.5, -0.3, 0.75)]),
        ("mt_n_west_lobe", 7.8, 3.0, [(-183, 88, 16.5, 11.5, -0.18, 1.0), (-174, 92, 12.5, 10.0, 0.4, 0.78)]),
        ("mt_n_center_ridge", 10.2, 3.2, [(-135, 92, 18.5, 13.0, 0.15, 1.0), (-125, 95, 14.0, 11.5, -0.25, 0.82), (-144, 94, 12.0, 10.0, 0.5, 0.65)]),
        ("mt_ne_spur", 9.5, 3.2, [(-108, 92, 16.5, 12.5, -0.22, 1.0), (-99, 95, 13.0, 10.5, 0.35, 0.76)]),
        ("mt_east_spur", 8.6, 3.0, [(-84, 92, 16.0, 12.5, 0.28, 1.0), (-76, 96, 12.0, 10.5, -0.35, 0.72)]),
        ("south_mid_knoll", 6.4, 3.0, [(-214, 35, 15.5, 12.5, 0.42, 1.0), (-206, 42, 11.5, 9.5, -0.2, 0.72)]),
        ("east_mid_knoll", 6.8, 3.0, [(-82, 0, 14.5, 12.0, -0.35, 1.0), (-74, -6, 11.5, 9.5, 0.25, 0.74)]),

        # (b1) Rolling wooded knolls breaking up the flat central blocks (x=-260..-155, z=-75..+56)
        ("west_square_breaker", 5.8, 2.8, [(-256, 52, 15.0, 11.0, 0.25, 1.0), (-248, 48, 11.0, 9.0, -0.4, 0.68)]),
        ("central_w_ridge", 10.4, 3.4, [(-224, -52, 21.5, 16.5, 0.32, 1.0), (-212, -56, 16.5, 13.5, -0.2, 0.82), (-234, -48, 13.0, 11.5, 0.6, 0.65)]),
        ("central_n_hillock", 9.4, 3.2, [(-196, -64, 19.5, 15.0, -0.28, 1.0), (-186, -68, 15.0, 12.5, 0.3, 0.78)]),
        ("central_mid_knoll", 8.5, 3.2, [(-168, -70, 19.5, 15.5, 0.22, 1.0), (-159, -66, 14.0, 11.5, -0.35, 0.72)]),
        ("grand_central_hill", 11.2, 3.5, [(-172, -12, 25.0, 19.5, -0.22, 1.0), (-158, -16, 17.5, 14.5, 0.35, 0.80), (-184, -8, 15.5, 13.5, 0.5, 0.70)]),
        ("west_central_knoll", 7.4, 3.0, [(-202, -8, 16.0, 13.0, 0.40, 1.0), (-194, -14, 12.0, 10.5, -0.25, 0.72)]),

        # (b2) Rolling wooded hills breaking up east-central & north-east blocks (x=-145..-55, z=-132..-20)
        ("ne_central_ridge", 10.6, 3.5, [(-110, -80, 23.5, 18.5, 0.30, 1.0), (-98, -84, 17.5, 14.5, -0.2, 0.80), (-120, -76, 14.5, 12.0, 0.55, 0.68)]),
        ("grand_ne_shoulder", 11.5, 3.8, [(-98, -124, 30.0, 23.0, -0.25, 1.0), (-82, -118, 22.0, 18.0, 0.35, 0.85), (-112, -116, 18.0, 15.0, 0.4, 0.72)]),
        ("east_ne_ridge", 10.0, 3.6, [(-62, -96, 25.0, 19.5, 0.20, 1.0), (-74, -88, 17.0, 14.0, -0.35, 0.75)]),
        ("east_central_hill", 9.4, 3.4, [(-92, -24, 21.5, 16.5, -0.30, 1.0), (-82, -14, 16.0, 13.0, 0.28, 0.78)]),
        ("pond0_east_bluff", 7.8, 3.4, [(-174, -130, 21.0, 15.5, 0.35, 1.0), (-164, -124, 15.5, 12.5, -0.25, 0.75)]),

        # (b3) Rolling wooded knolls breaking up west-central blocks (x=-305..-245, z=-76..-14)
        ("west_mid_hill", 8.4, 3.4, [(-294, -18, 21.5, 16.0, 0.25, 1.0), (-286, -26, 15.5, 13.0, -0.3, 0.75)]),
        ("south_dam_ridge", 8.2, 3.2, [(-258, -54, 18.0, 14.0, -0.35, 1.0), (-248, -50, 13.5, 11.5, 0.3, 0.72)]),
        ("west_dam_knoll", 5.6, 3.0, [(-282, -65, 16.5, 12.0, 0.18, 1.0), (-276, -58, 12.5, 10.5, -0.25, 0.78)]),
    ]

    hill_tris = 0
    hill_sprays = 0
    hill_trunks = 0
    hills_built = 0

    for h_idx, (hname, peak_h, step, lobes) in enumerate(hill_specs):
        # Compute bounding box covering all lobes
        x0 = min(l[0] - l[2] * 1.18 for l in lobes)
        x1 = max(l[0] + l[2] * 1.18 for l in lobes)
        z0 = min(l[1] - l[3] * 1.18 for l in lobes)
        z1 = max(l[1] + l[3] * 1.18 for l in lobes)

        nx = max(6, int(math.ceil((x1 - x0) / step)) + 1)
        nz = max(6, int(math.ceil((z1 - z0) / step)) + 1)
        xs = np.linspace(x0, x1, nx)
        zs = np.linspace(z0, z1, nz)

        ph1 = h_idx * 1.37
        ph2 = h_idx * 2.19
        pts_grid = []
        cols_grid = []
        dh_grid = []
        max_dh = 0.0

        for rz_i, wz in enumerate(zs):
            row_p = []
            row_c = []
            row_dh = []
            for rx_i, wx in enumerate(xs):
                fwx, fwz = float(wx), float(wz)
                # Multi-lobe organic bell sum
                val = 0.0
                for lx, lz, r_x, r_z, yaw, w_lobe in lobes:
                    co, si = cos(-yaw), sin(-yaw)
                    dx_l = (fwx - lx) * co - (fwz - lz) * si
                    dz_l = (fwx - lx) * si + (fwz - lz) * co
                    th = atan2(dz_l, dx_l)
                    warp = 1.0 + 0.13 * sin(2.0 * th + ph1) + 0.08 * cos(3.0 * th + ph2)
                    rn = hypot_dist(dx_l / r_x, dz_l / r_z, 0.0, 0.0) / warp
                    if rn < 1.0:
                        bell = (0.5 + 0.5 * cos(pi * rn)) ** 1.55
                        val += w_lobe * bell
                # Smooth saturation so overlapping lobes blend naturally without sharp spikes
                raw_norm = 1.0 - math.exp(-val * 1.25) if val > 0.0 else 0.0
                raw_h = peak_h * raw_norm

                margin = guard.safe_hill_margin(fwx, fwz, paddy_boxes)
                env = smoothstep_f(0.0, 6.2, margin)
                dh = raw_h * env
                if dh > max_dh:
                    max_dh = dh

                gy = sample_g(fwx, fwz)
                # Seamlessly tuck fringe below ground.glb -> ZERO floating edges or seams!
                py = gy + dh if dh > 0.08 else gy - 0.38
                row_p.append((fwx, py, fwz))
                row_dh.append(dh)

                # Harmonious meadow-to-woodland hillside palette (true linear match to IslandGround-col via island_hill_grass.gdshader!)
                t_up = min(1.0, dh / max(peak_h * 0.85, 1.0))
                base_c = mix_rgb("7e9e57", "5e8246", t_up)
                mottle = 0.94 + 0.12 * (0.5 + 0.5 * sin(fwx * 0.16 + fwz * 0.19 + h_idx))
                row_c.append(shade(base_c, mottle))

            pts_grid.append(row_p)
            cols_grid.append(row_c)
            dh_grid.append(row_dh)

        if max_dh < 1.5:
            continue

        def quad_ok(r, c):
            return max(dh_grid[r][c], dh_grid[r + 1][c], dh_grid[r + 1][c + 1], dh_grid[r][c + 1]) > 0.06

        t_added = add_smooth_grid(GR, pts_grid, cols_grid, quad_active=quad_ok)
        if t_added == 0:
            continue
        hill_tris += t_added
        hills_built += 1

        # Crown every sculpted hillock with deeply-rooted woodland trunks (hit=False) & lush broadleaf canopies!
        candidates = []
        for r in range(1, nz - 1):
            for c in range(1, nx - 1):
                if dh_grid[r][c] >= max(1.1, max_dh * 0.28):
                    candidates.append((dh_grid[r][c], pts_grid[r][c]))
        RNG.shuffle(candidates)
        candidates.sort(key=lambda item: item[0] + RNG.uniform(-0.8, 0.8), reverse=True)

        placed_pts = []
        target_trees = 4 if peak_h < 7.0 else (5 if peak_h < 9.5 else 6)
        for dh_v, (tx, ty, tz) in candidates:
            if len(placed_pts) >= target_trees:
                break
            if any(hypot_dist(tx, tz, px, pz) < 6.4 for px, pz in placed_pts):
                continue
            if guard.dist_road(tx, tz) < 5.5 or guard.dist_house(tx, tz) < 7.5:
                continue
            placed_pts.append((tx, tz))
            h_tree = RNG.uniform(6.4, 9.8)
            rad = RNG.uniform(3.6, 5.0)
            rb = 0.22 + 0.014 * h_tree
            bark = M.tint("4f392a", 0.09)
            M.tube(W, bark, (tx, ty - 2.0, tz), (tx, ty + h_tree - rad * 0.2, tz), rb, sides=6, r2=rb * 0.36, hit=False)
            hill_trunks += 1
            # 2 lush canopy tiers per hillock tree
            ang = RNG.uniform(0.0, tau)
            sprays.append([
                round(tx, 2),
                round(ty + h_tree + 0.2, 2),
                round(tz, 2),
                round(rad * 1.12, 2),
                round(rad * 0.86, 2),
                round(rad * 1.12, 2),
                round(ang, 2),
            ])
            sprays.append([
                round(tx + cos(ang) * rad * 0.42, 2),
                round(ty + h_tree * 0.72, 2),
                round(tz + sin(ang) * rad * 0.42, 2),
                round(rad * 0.96, 2),
                round(rad * 0.78, 2),
                round(rad * 0.96, 2),
                round(ang + 2.1, 2),
            ])
            hill_sprays += 2

    print(f"Built {hills_built} sculpted multi-lobe wooded foothill knolls: {hill_tris} tris, {hill_sprays} sprays, {hill_trunks} trunks")
    return hills_built, hill_sprays, hill_trunks


def build_overarching_road_corridors(sample_g, guard, paddy_boxes, sprays):
    """Plant irregular staggered lush broadleaf woodland groves along BOTH sides of the interior
    grid roads so green canopies (y = gy + 5.6..11.8m) arch organically OVER the lanes,
    dissolving the straight square road grid from aerial & ground views!
    Trunks stay strictly hit=False, >= 4.2m clear of ALL road centerlines, and >= 6.2m clear of every house footprint."""
    corridor_roads = [
        ("CountryRoad", 15.5),
        ("ValleyRoad", 15.0),
        ("SchoolRoad", 15.5),
        ("SchoolLane", 14.5),
        ("WestRoad", 16.5),
        ("MarketStreet", 11.0),
        ("VillageStreet", 11.5),
        ("ForestPass", 16.0),
        ("ReservoirWalk", 16.0),
    ]

    placed_trunks = []  # (tx, tz) to prevent stacked duplicates
    corr_trunks = 0
    corr_sprays = 0

    for r_idx, (rname, base_step) in enumerate(corridor_roads):
        pts = guard.named_roads.get(rname)
        if not pts or len(pts) < 2:
            continue
        is_street = rname in ("MarketStreet", "VillageStreet")
        # Walk along polyline accumulating arc length
        dist_acc = RNG.uniform(2.0, base_step * 0.55)
        next_mark = dist_acc
        seg_len_total = 0.0
        for i in range(len(pts) - 1):
            ax, az = pts[i]
            bx, bz = pts[i + 1]
            sl = hypot_dist(bx, bz, ax, az)
            if sl < 1e-4:
                continue
            ux, uz = (bx - ax) / sl, (bz - az) / sl
            nx, nz = -uz, ux  # left perpendicular

            while seg_len_total + sl >= next_mark:
                frac = (next_mark - seg_len_total) / sl
                rx = ax + ux * (frac * sl)
                rz = az + uz * (frac * sl)

                # Decide organically: single left, single right, or paired tunnel arch (28% chance!)
                roll = RNG.random()
                if is_street:
                    sides = (-1, 1)
                else:
                    sides = (-1, 1) if roll < 0.28 else ((-1,) if roll < 0.64 else (1,))
                for side in sides:
                    # For tightly-built MarketStreet & VillageStreet, search 4.8..9.6m offset so trees tuck cleanly behind/between lots!
                    cand_offs = (5.0, 6.8, 8.6, 9.6) if is_street else (RNG.uniform(4.7, 6.8),)
                    chosen = None
                    for off in cand_offs:
                        tx = rx + nx * side * off + RNG.uniform(-0.8, 0.8)
                        tz = rz + nz * side * off + RNG.uniform(-0.8, 0.8)
                        if not guard.clear_for_road_trunk(tx, tz, paddy_boxes):
                            continue
                        if any(hypot_dist(tx, tz, px, pz) < 6.4 for px, pz in placed_trunks):
                            continue
                        chosen = (tx, tz, off)
                        break
                    if chosen is None:
                        continue
                    tx, tz, used_off = chosen

                    gy = sample_g(tx, tz)
                    h_tree = RNG.uniform(7.2, 10.6)
                    rad = RNG.uniform(3.6, 4.9)
                    rb = 0.22 + 0.013 * h_tree
                    bark = M.tint("513b2c", 0.09)
                    # Subtle lean inward toward the road centerline so canopy arches naturally over the lane!
                    in_x = -nx * side
                    in_z = -nz * side
                    lean = RNG.uniform(0.55, 1.15)
                    top_x = tx + in_x * lean
                    top_z = tz + in_z * lean
                    top_y = gy + h_tree

                    M.tube(W, bark, (tx, gy - 1.8, tz), (top_x, top_y - rad * 0.22, top_z), rb, sides=6, r2=rb * 0.36, hit=False)
                    # Graceful overhanging limb reaching toward the lane well above head height!
                    limb_y = gy + max(5.6, h_tree * 0.76)
                    limb_x = tx + in_x * RNG.uniform(2.2, 3.5)
                    limb_z = tz + in_z * RNG.uniform(2.2, 3.5)
                    M.tube(W, bark, (tx + in_x * lean * 0.55, gy + h_tree * 0.56, tz + in_z * lean * 0.55), (limb_x, limb_y, limb_z), rb * 0.36, sides=5, r2=rb * 0.14, hit=False)

                    ang = RNG.uniform(0.0, tau)
                    # 1) Upper main woodland crown (y = gy + 7.2..11.4m)
                    sprays.append([
                        round(top_x, 2),
                        round(min(gy + 11.6, top_y + 0.25), 2),
                        round(top_z, 2),
                        round(rad * 1.12, 2),
                        round(rad * 0.85, 2),
                        round(rad * 1.12, 2),
                        round(ang, 2),
                    ])
                    # 2) Overarching canopy mass bridging over the road centerline (y = gy + 6.0..10.2m!)
                    arch_y = max(gy + 6.0, min(gy + 10.6, limb_y + 0.55))
                    sprays.append([
                        round(limb_x + in_x * 0.55, 2),
                        round(arch_y, 2),
                        round(limb_z + in_z * 0.55, 2),
                        round(rad * 1.18, 2),
                        round(rad * 0.80, 2),
                        round(rad * 1.18, 2),
                        round(ang + 1.85, 2),
                    ])
                    corr_sprays += 2
                    # 3) Occasional outer-flank understory shrub behind the trunk (strictly away from road!)
                    if corr_trunks % 3 == 0:
                        ux_b = tx - in_x * 1.6
                        uz_b = tz - in_z * 1.6
                        if guard.dist_road(ux_b, uz_b) >= 5.4 and guard.dist_house(ux_b, uz_b) >= 6.0:
                            sprays.append([
                                round(ux_b, 2),
                                round(sample_g(ux_b, uz_b) + 1.75, 2),
                                round(uz_b, 2),
                                round(RNG.uniform(2.4, 3.3), 2),
                                round(RNG.uniform(1.8, 2.5), 2),
                                round(RNG.uniform(2.4, 3.3), 2),
                                round(ang + 3.4, 2),
                            ])
                            corr_sprays += 1

                    placed_trunks.append((tx, tz))
                    corr_trunks += 1

                next_mark += base_step * RNG.uniform(0.74, 1.32)
            seg_len_total += sl

    print(f"Built overarching road-corridor forest groves: {corr_trunks} trunks, {corr_sprays} sprays")
    return corr_trunks, corr_sprays


def build_kamome_slope_and_island_naturalization(sample_g, guard, paddy_boxes, sprays):
    """Preserve & enrich:
    - Kamome LaneGrade hillside trees + south wall & bastion cascading foliage
    - CapeRoad verges & foothill woodland transitions
    - MountainTrail rugged mountain trees/boulders (strictly clear of MountainGrove & C07_Hideout!)
    - Slope-grounded emerald terraced rice paddies (with water-glint strips & cedar farm sheds),
      vivid golden sunflower meadows, low mossy stone field walls & cedar/bamboo hedges
    - LowerPoolLane north bluff foliage & SchoolApproach ridge shrubs."""
    candidates = []

    # 1. South & North slopes of the Kamome residential ridge (LaneGrade cliff cut, x = -655..-435)
    for x in range(-650, -434, 9):
        for dz_off in (-306, -296, -286, -262, -252, -242):
            wx = x + RNG.uniform(-2.8, 2.8)
            wz = dz_off + RNG.uniform(-2.6, 2.6)
            candidates.append((wx, wz, RNG.uniform(5.8, 9.2), RNG.uniform(3.0, 4.6), True))

    # 2. Barren CapeRoad verges & central-west bald meadow transitions (x = -430..-260, z = -238..-186)
    for x in range(-424, -262, 13):
        for z in (-232, -216, -198):
            wx = x + RNG.uniform(-3.5, 3.5)
            wz = z + RNG.uniform(-3.5, 3.5)
            candidates.append((wx, wz, RNG.uniform(6.4, 9.6), RNG.uniform(3.2, 4.8), False))

    # 3. Foothill woodland softening between C06_Fields, C02_Dam & ForestPass
    for x in range(-285, -155, 16):
        for z in (-80, -62, -42, 72, 88):
            wx = x + RNG.uniform(-4.5, 4.5)
            wz = z + RNG.uniform(-4.5, 4.5)
            candidates.append((wx, wz, RNG.uniform(6.8, 10.0), RNG.uniform(3.4, 5.0), False))

    placed = 0
    for idx, (tx, tz, h_tree, rad, add_boulder) in enumerate(candidates):
        gy = sample_g(tx, tz)
        if gy < 1.8 or gy > 42.0:
            continue
        if not guard.clear_of_roads(tx, tz):
            continue
        if -338 <= tx <= -250 and -178 <= tz <= -116:
            continue
        if -312 <= tx <= -176 and -148 <= tz <= -98 and gy < 6.4:
            continue
        if -496 <= tx <= -454 and -322 <= tz <= -288:
            continue
        if guard.dist_house(tx, tz) < 4.5:
            continue

        rb = 0.22 + 0.014 * h_tree
        bark = M.tint("533d2e", 0.10)
        top_y = gy + h_tree
        M.tube(W, bark, (tx, gy - 2.2, tz), (tx, top_y - rad * 0.25, tz), rb, sides=7, r2=rb * 0.38, hit=False)
        for k in range(2):
            ang = idx * 1.61 + k * 2.8
            ox, oz = cos(ang) * rad * 0.38, sin(ang) * rad * 0.38
            cy = top_y - k * rad * 0.28
            sprays.append([round(tx + ox, 2), round(cy, 2), round(tz + oz, 2), round(rad * 1.12, 2), round(rad * 0.88, 2), round(rad * 1.12, 2), round(ang, 2)])
        if add_boulder and idx % 3 == 0:
            M.fieldstone_boulder(S, RNG.choice([ROCK_MOSS, ROCK_GRAN, "8f8b7d"]), (tx + 1.2, gy + 0.3, tz + 0.8), RNG.uniform(1.3, 2.3), RNG.uniform(0.9, 1.6), RNG.uniform(1.2, 2.0), yaw=RNG.uniform(0, tau), sides=7)
        placed += 1

    # Preserved Kamome LaneGrade south wall & protruding stone bastion cascading foliage
    for gx_k in range(-628, -486, 6):
        for gz_k, y_off, sc_xy, sc_y in (
            (-262.8, 20.6, 4.4, 3.3),
            (-259.6, 15.8, 4.8, 3.8),
            (-256.4, 10.6, 4.6, 3.4),
        ):
            sprays.append([
                round(gx_k + RNG.uniform(-1.8, 1.8), 2),
                round(y_off + RNG.uniform(-1.1, 1.1), 2),
                round(gz_k + RNG.uniform(-1.0, 1.0), 2),
                round(sc_xy + RNG.uniform(-0.6, 0.8), 2),
                round(sc_y + RNG.uniform(-0.5, 0.7), 2),
                round(sc_xy + RNG.uniform(-0.6, 0.8), 2),
                round(RNG.uniform(0.0, 6.2), 2),
            ])
    for bx_k, bz_k, by_k, bs_k in (
        (-564.5, -252.5, 19.8, 4.8), (-558.5, -252.5, 19.6, 4.8), (-561.5, -250.2, 16.5, 5.2),
        (-565.5, -251.0, 14.5, 4.6), (-557.5, -251.0, 14.2, 4.6), (-561.5, -249.2, 11.4, 5.0),
        (-565.8, -255.0, 12.2, 4.4), (-557.0, -255.0, 12.0, 4.4), (-561.5, -248.4, 7.8, 4.8),
        (-566.5, -249.5, 8.2, 4.2), (-556.5, -249.5, 8.0, 4.2),
    ):
        sprays.append([bx_k, by_k, bz_k, bs_k, round(bs_k * 0.82, 2), bs_k, round(RNG.uniform(0.0, 6.2), 2)])

    # Preserved MountainTrail rugged mountain naturalization (-196..-72, z=84..192)
    mt_placed = 0
    for mx in range(-196, -72, 9):
        for mz in range(84, 192, 9):
            tx = mx + RNG.uniform(-3.0, 3.0)
            tz = mz + RNG.uniform(-3.0, 3.0)
            gy = sample_g(tx, tz)
            if gy < 11.5 or gy > 43.2:
                continue
            if hypot_dist(tx, tz, -121.0, 155.0) < 18.0:
                continue
            if hypot_dist(tx, tz, -106.0, 135.8) < 16.0:
                continue
            if hypot_dist(tx, tz, -101.0, 135.8) < 16.0:
                continue
            if not guard.clear_of_roads(tx, tz):
                continue
            th = RNG.uniform(7.5, 14.2)
            rad = RNG.uniform(3.4, 5.2)
            rb = 0.24 + 0.015 * th
            bark = M.tint("4d3829", 0.09)
            M.tube(W, bark, (tx, gy - 2.6, tz), (tx, gy + th - rad * 0.2, tz), rb, sides=7, r2=rb * 0.36, hit=False)
            sprays.append([round(tx, 2), round(gy + th + 0.3, 2), round(tz, 2), round(rad * 1.15, 2), round(rad * 0.90, 2), round(rad * 1.15, 2), round(RNG.uniform(0, 6.2), 2)])
            sprays.append([round(tx + RNG.uniform(-1.2, 1.2), 2), round(gy + th * 0.65, 2), round(tz + RNG.uniform(-1.2, 1.2), 2), round(rad * 0.95, 2), round(rad * 0.78, 2), round(rad * 0.95, 2), round(RNG.uniform(0, 6.2), 2)])
            if mt_placed % 2 == 0:
                sprays.append([round(tx + RNG.uniform(-1.8, 1.8), 2), round(gy + 1.1, 2), round(tz + RNG.uniform(-1.8, 1.8), 2), 2.8, 1.9, 2.8, round(RNG.uniform(0, 6.2), 2)])
            if mt_placed % 3 == 0:
                M.fieldstone_boulder(S, RNG.choice([ROCK_MOSS, "626856", "7c7b6e"]), (tx + 1.6, gy + 0.4, tz + 1.4), RNG.uniform(1.8, 3.2), RNG.uniform(1.2, 2.2), RNG.uniform(1.6, 2.8), yaw=RNG.uniform(0, tau), sides=7)
            mt_placed += 1

    # =========================================================================
    # ENRICHED RURAL FARMLAND: Slope-Grounded Emerald Rice Paddies, Water-Glint Strips,
    # Rustic Cedar Farm Sheds, Golden Sunflower Meadows, Low Mossy Stone Walls & Hedges!
    # =========================================================================
    def add_grounded_pad(cx, cz, pw, pd, top_col, border_col):
        hw, hd = pw * 0.5, pd * 0.5
        c00 = sample_g(cx - hw, cz - hd)
        c10 = sample_g(cx + hw, cz - hd)
        c11 = sample_g(cx + hw, cz + hd)
        c01 = sample_g(cx - hw, cz + hd)
        y_top = max(c00, c10, c11, c01) + 0.14
        y_bot = min(c00, c10, c11, c01) - 0.85
        M.box(S, border_col, (cx, (y_top + y_bot) * 0.5, cz), (pw, y_top - y_bot, pd), hit=False)
        M.box(CL, top_col, (cx, y_top + 0.02, cz), (pw - 1.3, 0.06, pd - 1.3), hit=False)
        return y_top

    def add_mossy_field_wall(x0, z0, x1, z1, h=0.82):
        """Compact low mossy Japanese fieldstone wall (石垣, hit=False) hugging terrain elevation."""
        L = hypot_dist(x1, z1, x0, z0)
        segs_w = max(2, int(round(L / 3.4)))
        yaw = atan2(z1 - z0, x1 - x0)
        for i in range(segs_w):
            t0 = i / segs_w
            t1 = (i + 1) / segs_w
            mx = x0 + (x1 - x0) * (0.5 * (t0 + t1))
            mz = z0 + (z1 - z0) * (0.5 * (t0 + t1))
            if guard.dist_road(mx, mz) < 6.2 or guard.dist_house(mx, mz) < 7.5:
                continue
            gy = sample_g(mx, mz)
            sl = L / segs_w + 0.12
            M.box(S, RNG.choice(["7e8070", "8a8878", "6f7664"]), (mx, gy + h * 0.35, mz), (sl, h + 0.55, 0.62), yaw=-yaw, hit=False, bot_ao=0.76)
            M.fieldstone_boulder(S, RNG.choice([ROCK_MOSS, "6a7658", "8b897a"]), (mx, gy + h * 0.72, mz), sl * 0.34, 0.32, 0.36, yaw=-yaw + RNG.uniform(-0.2, 0.2), sides=6)

    def add_cedar_bamboo_hedge(x0, z0, x1, z1, sprays_out):
        """Lush rural cedar/bamboo hedgerow (hit=False) softening field & clearing edges."""
        L = hypot_dist(x1, z1, x0, z0)
        cnt = max(2, int(round(L / 4.2)))
        for i in range(cnt):
            t = (i + 0.5) / cnt
            hx = x0 + (x1 - x0) * t + RNG.uniform(-0.4, 0.4)
            hz = z0 + (z1 - z0) * t + RNG.uniform(-0.4, 0.4)
            if guard.dist_road(hx, hz) < 6.2 or guard.dist_house(hx, hz) < 7.5:
                continue
            gy = sample_g(hx, hz)
            # Pair of slender bamboo/cedar stalks + lush low bush spray
            for k in range(2):
                ox, oz = RNG.uniform(-0.35, 0.35), RNG.uniform(-0.35, 0.35)
                M.tube(CL, "4d7832", (hx + ox, gy - 0.3, hz + oz), (hx + ox * 1.3, gy + RNG.uniform(2.2, 3.3), hz + oz * 1.3), 0.055, sides=5, r2=0.03, hit=False)
            sprays_out.append([
                round(hx, 2),
                round(gy + RNG.uniform(1.45, 2.15), 2),
                round(hz, 2),
                round(RNG.uniform(2.1, 2.8), 2),
                round(RNG.uniform(1.5, 2.2), 2),
                round(RNG.uniform(2.1, 2.8), 2),
                round(RNG.uniform(0.0, 6.2), 2),
            ])

    # Verified flat/gentle, 100% road-clear & house-clear village clearings for emerald terraced rice paddies!
    paddy_specs = [
        (-250.0, 24.5, 16.0, 11.0, True),   # Flat central-west square (gy=4.2m, min_dr=9m, dh=32m) + cedar shed!
        (-304.0, -68.5, 16.0, 11.0, True),  # Gentle west clearing south of Reservoir (gy=6.8m, min_dr=13.9m) + cedar shed!
        (-84.0, 38.5, 15.0, 11.0, False),   # Gentle SE village clearing (gy=10.2m, min_dr=13.1m, dh=12.9m)
        (-68.0, 42.5, 13.0, 10.0, False),   # Adjacent terraced step (gy=10.7m, min_dr=13.2m, dh=8.8m)
    ]
    paddies_placed = 0
    for pcx, pcz, pw, pd, has_shed in paddy_specs:
        min_dr = min(guard.dist_road(pcx + sx * pw * 0.5, pcz + sz * pd * 0.5) for sx in (-1, 1) for sz in (-1, 1))
        min_dh = min(guard.dist_house(pcx + sx * pw * 0.5, pcz + sz * pd * 0.5) for sx in (-1, 1) for sz in (-1, 1))
        if min_dr < 6.0 or min_dh < 6.5:
            continue
        pgy = sample_g(pcx, pcz)
        if pgy < 2.2 or pgy > 12.5:
            continue
        y_top = add_grounded_pad(pcx, pcz, pw, pd, "447d34", "84785b")
        paddies_placed += 1
        # Subtle shimmering irrigation water-glint strips alternating with lush emerald rice rows!
        for r_i in range(6):
            rz_p = pcz - (pd - 2.4) * 0.5 + r_i * ((pd - 2.4) / 5.0)
            M.box(CL, M.tint("5ba542", 0.07), (pcx, y_top + 0.16, rz_p), (pw - 2.2, 0.25, 0.48), hit=False)
            if r_i < 5 and r_i % 2 == 0:
                rz_w = rz_p + ((pd - 2.4) / 10.0)
                M.box(CL, "6d9ba6", (pcx, y_top + 0.06, rz_w), (pw - 2.4, 0.04, 0.36), hit=False)
        # Mossy stone field border along south rim & rural bamboo/cedar hedgerow along north rim
        add_mossy_field_wall(pcx - pw * 0.46, pcz + pd * 0.55, pcx + pw * 0.46, pcz + pd * 0.55, h=0.78)
        add_cedar_bamboo_hedge(pcx - pw * 0.42, pcz - pd * 0.60, pcx + pw * 0.42, pcz - pd * 0.60, sprays)
        # Rustic cedar farm tool sheds (hit=True, strictly well inside empty fields >= 10m from roads/houses!)
        if has_shed:
            sx_s, sz_s = pcx + pw * 0.5 - 2.4, pcz - pd * 0.5 + 2.4
            if guard.dist_road(sx_s, sz_s) >= 10.0 and guard.dist_house(sx_s, sz_s) >= 10.0:
                M.box(W, "6a4d38", (sx_s, y_top + 1.12, sz_s), (3.3, 2.25, 2.65), hit=True, bot_ao=0.80)
                M.box(MT, "5d6a70", (sx_s, y_top + 2.34, sz_s), (3.85, 0.20, 3.20), hit=False)
                # Wooden irrigation sluice board & timber stack beside shed
                M.box(W, "87694d", (sx_s - 2.0, y_top + 0.34, sz_s + 0.3), (0.8, 0.55, 1.4), hit=False)

    # Extra rustic mossy stone walls & cedar/bamboo hedges breaking up central village clearing corners
    extra_walls = [
        (-261.0, 31.2, -242.0, 31.6),
        (-310.0, -61.5, -295.0, -61.0),
        (-92.0, 45.0, -76.0, 46.0),
        (-216.0, 48.0, -200.0, 49.0),
    ]
    for wx0, wz0, wx1, wz1 in extra_walls:
        add_mossy_field_wall(wx0, wz0, wx1, wz1, h=0.84)

    extra_hedges = [
        (-261.0, 44.5, -242.0, 45.0),
        (-312.0, -75.5, -296.0, -75.0),
        (-92.0, 31.5, -76.0, 32.0),
        (-218.0, 26.0, -202.0, 26.5),
    ]
    for hx0, hz0, hx1, hz1 in extra_hedges:
        add_cedar_bamboo_hedge(hx0, hz0, hx1, hz1, sprays)

    # 1) Preserved slope-grounded golden sunflower patch at (-132, -2)
    sf_cx, sf_cz = -132.0, -2.0
    if guard.clear_of_roads(sf_cx, sf_cz):
        for ix in range(11):
            for iz in range(8):
                fx = sf_cx - 8.2 + ix * 1.64 + RNG.uniform(-0.30, 0.30)
                fz = sf_cz - 5.6 + iz * 1.60 + RNG.uniform(-0.30, 0.30)
                if not guard.clear_of_roads(fx, fz):
                    continue
                fy = sample_g(fx, fz)
                h_sf = RNG.uniform(1.40, 1.95)
                M.tube(CL, "427a30", (fx, fy - 0.15, fz), (fx, fy + h_sf, fz), 0.050, sides=5, hit=False)
                M.sphere(CL, "4f8e38", (fx, fy + h_sf * 0.55, fz), 0.34, 0.22, 0.34, seg=6, rings=3)
                M.sphere(CL, "f5c924", (fx, fy + h_sf + 0.10, fz), 0.28, 0.28, 0.12, seg=7, rings=3)
                M.sphere(CL, "5c3c20", (fx, fy + h_sf + 0.10, fz + 0.07), 0.12, 0.12, 0.06, seg=5, rings=2)

    # 2) NEW lush flat-meadow golden sunflower field (ひまわり畑!) at (-252, 37.5) in the sunny village clearing!
    sf2_cx, sf2_cz = -252.0, 37.5
    if guard.dist_road(sf2_cx, sf2_cz) >= 12.0:
        for ix in range(10):
            for iz in range(7):
                fx = sf2_cx - 7.6 + ix * 1.68 + RNG.uniform(-0.32, 0.32)
                fz = sf2_cz - 4.5 + iz * 1.50 + RNG.uniform(-0.30, 0.30)
                if guard.dist_road(fx, fz) < 6.0 or guard.dist_house(fx, fz) < 8.0:
                    continue
                fy = sample_g(fx, fz)
                h_sf = RNG.uniform(1.45, 2.05)
                M.tube(CL, "3f782e", (fx, fy - 0.15, fz), (fx, fy + h_sf, fz), 0.052, sides=5, hit=False)
                M.sphere(CL, "4f9038", (fx, fy + h_sf * 0.55, fz), 0.36, 0.22, 0.36, seg=6, rings=3)
                M.sphere(CL, "f7ce22", (fx, fy + h_sf + 0.10, fz), 0.30, 0.30, 0.12, seg=7, rings=3)
                M.sphere(CL, "5c3c20", (fx, fy + h_sf + 0.10, fz + 0.08), 0.13, 0.13, 0.06, seg=5, rings=2)
        # Rustic wooden post-and-rail fence bordering south edge of the sunflower meadow (hit=False)
        for px_f in np.linspace(sf2_cx - 8.2, sf2_cx + 8.2, 7):
            fy_f = sample_g(float(px_f), sf2_cz + 5.4)
            M.tube(W, "7d5d40", (float(px_f), fy_f - 0.3, sf2_cz + 5.4), (float(px_f), fy_f + 0.92, sf2_cz + 5.4), 0.065, sides=6, hit=False)
        fy_l = sample_g(sf2_cx - 8.2, sf2_cz + 5.4)
        fy_r = sample_g(sf2_cx + 8.2, sf2_cz + 5.4)
        for ry_f in (0.45, 0.80):
            M.tube(W, "8c6a4a", (sf2_cx - 8.2, fy_l + ry_f, sf2_cz + 5.4), (sf2_cx + 8.2, fy_r + ry_f, sf2_cz + 5.4), 0.042, sides=5, hit=False)

    # Preserved LowerPoolLane North-Facing bluff foliage (x = -282..-236, z = -207..-203, y = 6..18)
    for cx_h in range(-282, -236, 5):
        for cz_h, cy_h, sc_h in ((-206.4, 15.6, 4.2), (-205.8, 11.4, 4.6), (-205.2, 7.6, 4.2)):
            sprays.append([
                round(cx_h + RNG.uniform(-1.2, 1.2), 2),
                round(cy_h + RNG.uniform(-0.7, 0.8), 2),
                round(cz_h + RNG.uniform(-0.6, 0.6), 2),
                round(sc_h + RNG.uniform(-0.4, 0.6), 2),
                round(sc_h * 0.85 + RNG.uniform(-0.4, 0.6), 2),
                round(sc_h + RNG.uniform(-0.4, 0.6), 2),
                round(RNG.uniform(0.0, 6.2), 2),
            ])
    for cx_s in range(-312, -258, 9):
        sprays.append([round(cx_s, 2), 11.2, -220.2, 3.6, 2.8, 3.6, round(cx_s * 0.5, 2)])

    print(f"Placed {placed} hillside/LaneGrade trees + {mt_placed} rugged mountain trees + {paddies_placed} terraced rice paddies, 2 sunflower meadows, walls & hedges!")


def main():
    sample_g = load_ground_sampler()
    sample_sb = load_school_bank_sampler()
    guard = SpatialGuard(sample_g)
    sprays = []

    # Farm/meadow footprints protected from overlapping hillocks & road trunks
    paddy_boxes = [
        (-258.5, -241.5, 18.5, 30.5),    # paddy 1 (flat central-west clearing)
        (-312.5, -295.5, -74.5, -62.5),  # paddy 2 (west clearing south of Reservoir)
        (-92.0, -76.0, 32.5, 44.5),      # paddy 3 (SE village clearing)
        (-75.0, -61.0, 37.0, 48.0),      # paddy 4 (SE stepped terrace)
        (-141.5, -122.5, -8.5, 5.0),     # hillside sunflower patch
        (-261.0, -243.0, 31.5, 43.5),    # new flat sunflower meadow
    ]

    build_ep03_reservoir_spillway_and_shore(sample_g, sprays)
    build_school_270_wooded_hillside(sample_g, sample_sb, guard, sprays)
    build_rolling_wooded_foothills(sample_g, guard, paddy_boxes, sprays)
    build_overarching_road_corridors(sample_g, guard, paddy_boxes, sprays)
    build_kamome_slope_and_island_naturalization(sample_g, guard, paddy_boxes, sprays)

    M.export(ASSETS / "AnimeTerrainDressing.glb")
    (ASSETS / "anime_terrain_sprays.json").write_text(json.dumps(sprays))
    print(f"Saved {len(sprays)} painterly foliage sprays to assets/village/anime_terrain_sprays.json")


if __name__ == "__main__":
    main()
