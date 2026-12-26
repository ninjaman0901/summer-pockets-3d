"""S-Tier Anime-Faithful Secret Base / Hideout (伙伴的秘密基地) for C07_Hideout site.
Grounded in Summer Pockets Anime EP16 (03:50, 04:00, 07:12, 07:16, 07:25).
Placed via village.gd OPEN_SITES at places.json C07_Hideout: p=[-175, 12, 92], yaw=180.
With yaw=180: world = (-175 - local_x, 12 + local_y, 92 - local_z).
Features:
- True polygonal nojura-zumi fieldstone retaining terrace + sloped earth/flagstone trail from ForestPass
- True 3-segment fluted corrugated metal (totan) walls & roof visible on BOTH inside and outside
- Full interior timber frame (hashira, nuki, dobuchi, knee braces, king-post trusses, loft shelf)
- Tournament ping-pong table (paddles, balls, mesh net, folding caster legs), sculpted floor cushions,
  60+ manga bookshelf, red paint bucket with bail handle, taped island-map poster, copper folding ladder,
  peeled log column with stone footing, tatami lounge + chabudai (mugi-cha pitcher & glasses) + blue basket
  + retro cyan table fan, plus an island bicycle & crates parked outside!
Run from project root: python3 tools/build_hideout.py
"""
from math import cos, floor, pi, sin, sqrt, tau
from pathlib import Path
import json
import struct
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from anime_mesh_lib import MeshBuilder, shade

BASE = Path(__file__).resolve().parents[1]
M = MeshBuilder(seed=202617, col_name="HideoutSolids-colonly")

W = "TimberWood"
R = "KawaraRoof"
S = "Stonework"
MT = "MetalTrim"
GL = "WindowGlass"
LG = "LampGlow"
PL = "PlasterWall"
CL = "PaintedCloth"

TOTAN_PALE = "b8bdb3"
TOTAN_ROOF = "768084"
TIMBER = "6a4b33"
TIMBER_DARK = "483121"
DOOR_WOOD = "895a36"
LOG_COL = "926e49"
FLOOR_CONC = "a09380"
PINGPONG_GREEN = "2c6a58"
PINGPONG_LINE = "eff2ee"
STEEL_DARK = "34383c"
TATAMI_STRAW = "c2c184"
TATAMI_EDGE = "38563a"
CHABUDAI = "786d60"
BUCKET_RED = "be3430"
LADDER_COPPER = "a85b35"
DIRT_PATH = "b09d7c"


def load_ground_sampler():
    raw = (BASE / "assets/village/ground.glb").read_bytes()
    n = struct.unpack_from("<I", raw, 12)[0]
    meta = json.loads(raw[20 : n + 20])
    ground = next(m for m in meta["meshes"] if m["name"] == "IslandGround-col")
    acc = meta["accessors"][ground["primitives"][0]["attributes"]["POSITION"]]
    view = meta["bufferViews"][acc["bufferView"]]
    offset = n + 28 + view.get("byteOffset", 0) + acc.get("byteOffset", 0)
    hmap = {}
    for x, y, z in struct.iter_unpack("<3f", raw[offset : offset + 12 * acc["count"]]):
        if -126 <= x <= -92 and 122 <= z <= 150:
            hmap[(round(x), round(z))] = y

    def world_y(wx, wz):
        a, c = floor(wx * 0.5) * 2, floor(wz * 0.5) * 2
        s, t = (wx - a) * 0.5, (wz - c) * 0.5
        p00 = hmap.get((a, c), 34.0)
        p10 = hmap.get((a + 2, c), p00)
        p01 = hmap.get((a, c + 2), p00)
        p11 = hmap.get((a + 2, c + 2), p00)
        return (1 - s) * (1 - t) * p00 + s * (1 - t) * p10 + (1 - s) * t * p01 + s * t * p11

    def local_ground(lx, lz):
        # Placed at world (-101.0, 35.2, 135.8), yaw = +90 deg -> world = (-101.0 + lz, 35.2 + ly, 135.8 - lx)
        return world_y(-101.0 + lz, 135.8 - lx) - 35.2

    return local_ground


GROUND = load_ground_sampler()
FLOOR_Y = 0.85  # World Y = 36.05m — high up the mountain ridge off MountainTrail Hairpin #1 (+32m above town!)

X0, X1 = -3.4, 3.4
Z0, Z1 = -7.6, -2.0
WALL_H = 3.08
DOOR_X0, DOOR_X1 = -0.82, 0.58


def build_terrace_and_approach(sprays):
    """Organic mossy hillside embankment + low weathered fieldstone curb + lush enclosing mountain forest
    (OBLITERATES the jarring 10m bright-white rectangular brick cube so Secret Base nestles INTO the mountain!)."""
    tx0, tx1, tz0, tz1 = -4.05, 4.05, -9.85, -1.55
    # Top concrete/earth deck with weathered moss-stone edge coping
    M.box(S, FLOOR_CONC, (0.0, FLOOR_Y - 0.10, (tz0 + tz1) * 0.5), (tx1 - tx0, 0.20, tz1 - tz0), hit=True, bot_ao=0.82)
    M.box(S, "7d7a6c", (0.0, FLOOR_Y + 0.015, tz1 - 0.14), (tx1 - tx0 + 0.08, 0.04, 0.28))
    M.box(S, "7d7a6c", (tx0 + 0.14, FLOOR_Y + 0.015, (tz0 + tz1) * 0.5), (0.28, 0.04, tz1 - tz0))
    M.box(S, "7d7a6c", (tx1 - 0.14, FLOOR_Y + 0.015, (tz0 + tz1) * 0.5), (0.28, 0.04, tz1 - tz0))

    # Low weathered dark-moss fieldstone foundation course (ONLY 1.35m tall, dark earthy stone!)
    # transitioning into broad SLOPED GRASSY-EARTH HILLSIDE BERMS (土手) & mossy boulders blending naturally into the hill!
    min_g = min(GROUND(x, z) for x in (-4, -2, 0, 2, 4) for z in (-10, -8, -6, -4, -2))
    ledge_y = FLOOR_Y - 1.35
    M.box(S, "575548", (0.0, (FLOOR_Y + ledge_y) * 0.5, (tz0 + tz1) * 0.5), (tx1 - tx0 - 0.06, 1.35, tz1 - tz0 - 0.06), hit=True, bot_ao=0.72)
    # Natural sloped grassy-earth hillside embankments flaring 5.2m outward into the mountain slope on all 4 sides!
    berm_r = 5.4
    # Build 4 organic multi-segment sloped turf skirts from terrace rim down to GROUND - 1.8m
    earth_top = "4f6b3a"
    earth_bot = "3d542d"
    edges = [
        # (edge points along rim, outward normal (ox, oz))
        ([(tx0 + (tx1 - tx0) * k / 6.0, tz1) for k in range(7)], (0.0, 1.0)),
        ([(tx1, tz1 - (tz1 - tz0) * k / 6.0) for k in range(7)], (1.0, 0.0)),
        ([(tx0, tz0 + (tz1 - tz0) * k / 6.0) for k in range(7)], (-1.0, 0.0)),
        ([(-4.05 + k * 0.65, tz0) for k in range(5)], (0.0, -1.0)),
        ([(1.30 + k * 0.68, tz0) for k in range(5)], (0.0, -1.0)),
    ]
    for pts_e, (ox, oz) in edges:
        for k in range(len(pts_e) - 1):
            ax, az = pts_e[k]
            bx, bz = pts_e[k + 1]
            # Upper rim at ledge_y -> deep toe buried 5.8m into mountain ground (ZERO hillside gap!)
            a_out = (ax + ox * (berm_r + 1.4), min(GROUND(ax + ox * (berm_r + 1.4), az + oz * (berm_r + 1.4)) - 2.6, ledge_y - 6.2), az + oz * (berm_r + 1.4))
            b_out = (bx + ox * (berm_r + 1.4), min(GROUND(bx + ox * (berm_r + 1.4), bz + oz * (berm_r + 1.4)) - 2.6, ledge_y - 6.2), bz + oz * (berm_r + 1.4))
            a_top = (ax + ox * 0.06, ledge_y + 0.16, az + oz * 0.06)
            b_top = (bx + ox * 0.06, ledge_y + 0.16, bz + oz * 0.06)
            M.face(CL, earth_top, [a_top, b_top, b_out, a_out], vcols=[earth_top, earth_top, earth_bot, earth_bot])
            M.face(CL, earth_top, [b_top, a_top, a_out, b_out], vcols=[earth_top, earth_top, earth_bot, earth_bot])
            # Scatter mossy dark-granite hillside boulders & dense lush mountain shrubs right across the embankment!
            mx, mz = 0.5 * (ax + bx) + ox * 1.7, 0.5 * (az + bz) + oz * 1.7
            my = max(GROUND(mx, mz), ledge_y - 1.8)
            sprays.append([round(mx + ox * 0.8, 2), round(my + 1.4, 2), round(mz + oz * 0.8, 2), 2.9, 2.3, 2.9, round(k * 1.3, 2)])
            if k % 2 == 0:
                M.fieldstone_boulder(S, M.tint("5b5e4f", 0.08), (mx, my + 0.35, mz), 1.85, 1.35, 1.75, yaw=k * 0.9, sides=8)
                sprays.append([round(mx + ox * 2.0, 2), round(my + 0.2, 2), round(mz + oz * 2.0, 2), 3.4, 2.7, 3.4, round(k * 2.0, 2)])

    # Winding mossy mountain woodland spur trail branching EAST off MountainTrail Hairpin #1!
    waypoints = [
        (-0.80, 0.34, -18.25),
        (-0.68, 0.39, -16.60),
        (-0.48, 0.48, -14.80),
        (-0.30, 0.60, -13.10),
        (-0.18, 0.72, -11.40),
        (-0.10, FLOOR_Y, -9.70),
    ]
    for idx_s, (sx_s, sz_s) in enumerate(((-0.88, -18.85), (-0.84, -18.35))):
        M.box(S, M.tint("a19a8c", 0.06), (sx_s, 0.345, sz_s), (0.64, 0.024, 0.44), yaw=0.10 * idx_s)
    half_w = 1.18
    berm_w = 2.65
    for i in range(len(waypoints) - 1):
        a, b = waypoints[i], waypoints[i + 1]
        p0 = (a[0] - half_w, a[1] + 0.02, a[2])
        p1 = (a[0] + half_w, a[1] + 0.02, a[2])
        p2 = (b[0] + half_w, b[1] + 0.02, b[2])
        p3 = (b[0] - half_w, b[1] + 0.02, b[2])
        M.face(S, M.tint(DIRT_PATH, 0.05), [p0, p3, p2, p1])
        ga_l, gb_l = GROUND(a[0] - berm_w, a[2]) - 0.85, GROUND(b[0] - berm_w, b[2]) - 0.85
        ga_r, gb_r = GROUND(a[0] + berm_w, a[2]) - 0.85, GROUND(b[0] + berm_w, b[2]) - 0.85
        M.face(CL, "4d6838", [(a[0] - berm_w, ga_l, a[2]), (b[0] - berm_w, gb_l, b[2]), p3, p0])
        M.face(CL, "4d6838", [p1, p2, (b[0] + berm_w, gb_r, b[2]), (a[0] + berm_w, ga_r, a[2])])
        bot = min(a[1], b[1]) - 1.60
        vs = [
            (a[0] - half_w, bot, a[2]),
            (a[0] + half_w, bot, a[2]),
            (a[0] + half_w, a[1] + 0.015, a[2]),
            (a[0] - half_w, a[1] + 0.015, a[2]),
            (b[0] - half_w, bot, b[2]),
            (b[0] + half_w, bot, b[2]),
            (b[0] + half_w, b[1] + 0.015, b[2]),
            (b[0] - half_w, b[1] + 0.015, b[2]),
        ]
        M.solid(M.col_name, "808080", vs)
        mx, my, mz = (a[0] + b[0]) * 0.5, (a[1] + b[1]) * 0.5 + 0.026, (a[2] + b[2]) * 0.5
        M.box(S, M.tint("a19a8c", 0.06), (mx + (0.14 if i % 2 else -0.14), my, mz), (0.68, 0.032, 0.46), yaw=0.14 * i)

    # Rustic hand-nailed wooden trailhead signpost + utility pole with slack power wire into shack eaves!
    M.box(W, TIMBER_DARK, (0.92, 1.05, -16.85), (0.10, 1.85, 0.10), hit=True)
    M.box(W, "98724a", (0.92, 1.72, -16.75), (0.04, 0.24, 0.72), yaw=0.05)
    M.tube(W, "4c3b2e", (3.65, FLOOR_Y - 1.2, -10.8), (3.65, FLOOR_Y + 5.8, -10.8), 0.14, sides=8, r2=0.10, hit=True)
    M.box(MT, "585e64", (3.65, FLOOR_Y + 5.35, -10.8), (0.92, 0.08, 0.08))
    M.beam(MT, "2a2e32", (3.65, FLOOR_Y + 5.30, -10.8), (3.15, FLOOR_Y + 3.05, -7.65), 0.016)
    # Climbing summer vines hugging shack exterior corners & gable
    for vx, vy, vz in ((-3.55, 2.2, -7.7), (-3.55, 3.3, -6.2), (3.55, 2.4, -2.2), (3.55, 3.5, -4.4)):
        sprays.append([vx, vy, vz, 1.25, 1.35, 1.25, round(vx + vz, 2)])

    # DENSE ENVELOPING MOUNTAIN WOODLAND (22 deeply-rooted cedar/oak trees + lush layered sprays hugging the base!)
    trees = [
        (-6.2, 5.2, -8.5, 0.30), (-6.6, 6.0, -4.0, 0.32), (-5.4, 5.6, 0.8, 0.30), (-2.2, 6.4, 2.6, 0.34),
        ( 6.2, 5.0, -8.6, 0.30), ( 6.5, 5.8, -3.8, 0.32), ( 5.5, 5.4, 1.0, 0.30), ( 2.2, 6.2, 2.4, 0.34),
        ( 0.0, 6.8, 3.2, 0.36), (-3.8, 4.4, -13.5, 0.26), ( 3.6, 4.6, -13.8, 0.28),
        (-4.4, 4.2, -16.8, 0.25), ( 3.8, 4.4, -17.0, 0.25),
        # Downhill foreground mountain trees framing Secret Base naturally from Image 3 camera angle!
        (-8.8, 4.2, -6.0, 0.32), (-8.5, 4.6, -0.5, 0.34), (-5.8, 3.8, 4.5, 0.32),
        ( 8.6, 4.0, -6.2, 0.32), ( 8.4, 4.4, -0.6, 0.34), ( 5.8, 3.6, 4.4, 0.32),
        (-1.5, 3.4, 5.8, 0.32), ( 2.5, 3.6, 5.6, 0.32), (-6.4, 3.2, -11.5, 0.28),
    ]
    for idx_t, (tx, ty_c, tz, rb) in enumerate(trees):
        g_b = min(GROUND(tx, tz) - 2.2, FLOOR_Y - 5.0)
        bark = M.tint("50392a", 0.08)
        M.tube(W, bark, (tx, g_b, tz), (tx, ty_c + 0.6, tz), rb, sides=9, r2=rb * 0.38, hit=True)
        for bang in (idx_t * 1.2, idx_t * 1.2 + 2.4):
            M.tube(W, bark, (tx, ty_c - 1.1, tz), (tx + cos(bang) * 1.15, ty_c + 0.1, tz + sin(bang) * 1.15), rb * 0.34, sides=6, r2=rb * 0.14)
        rad = 2.8 + (idx_t % 3) * 0.55
        sprays.append([round(tx, 2), round(ty_c + 0.8, 2), round(tz, 2), round(rad, 2), round(rad * 0.84, 2), round(rad, 2), round(idx_t * 0.8, 2)])
        sprays.append([round(tx + cos(idx_t) * 1.0, 2), round(ty_c - 1.2, 2), round(tz + sin(idx_t) * 1.0, 2), round(rad * 0.88, 2), round(rad * 0.74, 2), round(rad * 0.88, 2), round(idx_t * 1.7, 2)])

    # Flat dressed granite entry threshold slab outside shack doorway
    M.box(S, "a8a194", (-0.12, FLOOR_Y + 0.022, Z0 - 0.44), (1.72, 0.044, 0.78))


def build_shack_shell():
    """True fluted corrugated-metal (totan) hillside shack with exposed interior timber structure,
    beveled hinged door, woodland glass windows, roof trusses, gutters, and porch hood."""
    y0 = FLOOR_Y
    y1 = y0 + WALL_H

    # Concrete curb foundation rim beneath corrugated walls (anchors totan cleanly to concrete floor!)
    M.box(S, "8e897e", (X0, y0 + 0.08, (Z0 + Z1) * 0.5), (0.16, 0.16, Z1 - Z0 + 0.12))
    M.box(S, "8e897e", (X1, y0 + 0.08, (Z0 + Z1) * 0.5), (0.16, 0.16, Z1 - Z0 + 0.12))
    M.box(S, "8e897e", (0.0, y0 + 0.08, Z1), (X1 - X0 + 0.12, 0.16, 0.16))
    M.box(S, "8e897e", ((X0 + DOOR_X0) * 0.5, y0 + 0.08, Z0), (DOOR_X0 - X0, 0.16, 0.16))
    M.box(S, "8e897e", ((DOOR_X1 + X1) * 0.5, y0 + 0.08, Z0), (X1 - DOOR_X1, 0.16, 0.16))

    # 1. Left wall (x = X0 = -3.4) — TRUE 3-segment fluted corrugated totan + full interior timber framing (EP16 07:16!)
    M.fluted_corrugated_wall(MT, X0, Z0, X0, Z1, y0 + 0.10, y1, col=TOTAN_PALE, pitch=0.085, amp=0.015, hit=True)
    for zz in (Z0 + 0.10, -5.75, -3.90, Z1 - 0.10):
        M.box(W, TIMBER, (X0 + 0.095, y0 + WALL_H * 0.5, zz), (0.13, WALL_H, 0.13), hit=True, bot_ao=0.78)
    for yy in (y0 + 0.10, y0 + 1.56, y1 - 0.08):
        M.box(W, TIMBER, (X0 + 0.095, yy, (Z0 + Z1) * 0.5), (0.11, 0.11, Z1 - Z0))
    for zz in (-5.75, -3.90):
        M.beam(W, TIMBER, (X0 + 0.10, y1 - 0.64, zz), (X0 + 0.10, y1 - 0.10, zz + 0.54), 0.085)
        M.beam(W, TIMBER, (X0 + 0.10, y1 - 0.64, zz), (X0 + 0.10, y1 - 0.10, zz - 0.54), 0.085)
    # High wooden wall shelf on upper left
    M.box(W, shade(TIMBER, 1.08), (X0 + 0.34, y1 - 0.12, -3.55), (0.58, 0.06, 2.88))

    # 2. Front / Door wall (z = Z0 = -7.6) — fluted corrugated totan + open doorway
    M.fluted_corrugated_wall(MT, X0, Z0, DOOR_X0, Z0, y0 + 0.10, y1, col=TOTAN_PALE, pitch=0.085, amp=0.015, hit=True)
    M.fluted_corrugated_wall(MT, DOOR_X1, Z0, X1, Z0, y0 + 0.10, y1, col=TOTAN_PALE, pitch=0.085, amp=0.015, hit=True)
    M.fluted_corrugated_wall(MT, DOOR_X0, Z0, DOOR_X1, Z0, y0 + 2.24, y1, col=TOTAN_PALE, pitch=0.085, amp=0.015, hit=True)
    # Interior girts & baseboards on front wall
    for xa, xb in ((X0, DOOR_X0), (DOOR_X1, X1)):
        M.box(W, TIMBER_DARK, ((xa + xb) * 0.5, y0 + 0.10, Z0 + 0.08), (xb - xa, 0.15, 0.10))
        M.box(W, TIMBER, ((xa + xb) * 0.5, y0 + 1.56, Z0 + 0.09), (xb - xa, 0.10, 0.10))
    # Dark-brown wooden door frame & header trim
    M.box(W, TIMBER_DARK, (DOOR_X0, y0 + 1.12, Z0), (0.12, 2.28, 0.17), hit=True)
    M.box(W, TIMBER_DARK, (DOOR_X1, y0 + 1.12, Z0), (0.12, 2.28, 0.17), hit=True)
    M.box(W, TIMBER_DARK, ((DOOR_X0 + DOOR_X1) * 0.5, y0 + 2.25, Z0), (DOOR_X1 - DOOR_X0 + 0.22, 0.13, 0.17))

    # Flush medium-brown wooden hinged door swung cleanly OUTWARD & right (~77° into -Z, leaving doorway 100% open!)
    dw, dh = 1.24, 2.16
    hinge_x, hinge_z = DOOR_X1 - 0.04, Z0 - 0.09
    door_yaw = -1.35
    co_d, si_d = cos(door_yaw), sin(door_yaw)
    dcx = hinge_x + co_d * (dw * 0.5)
    dcz = hinge_z + si_d * (dw * 0.5)
    M.box(W, DOOR_WOOD, (dcx, y0 + dh * 0.5 + 0.01, dcz), (dw, dh, 0.052), yaw=door_yaw, hit=True, bot_ao=0.84)
    # Brass hinges + single clean doorknob on front & back along EXACT door normal (-si_d, co_d)!
    for hy in (y0 + 0.42, y0 + 1.82):
        M.tube(MT, "8e784c", (hinge_x, hy - 0.05, hinge_z), (hinge_x, hy + 0.05, hinge_z), 0.016, sides=7)
    kx = hinge_x + co_d * (dw - 0.12)
    kz = hinge_z + si_d * (dw - 0.12)
    nx_d, nz_d = -si_d, co_d
    for side in (-1, 1):
        M.tube(MT, "9ba2a8", (kx + nx_d * side * 0.025, y0 + 0.98, kz + nz_d * side * 0.025), (kx + nx_d * side * 0.056, y0 + 0.98, kz + nz_d * side * 0.056), 0.022, sides=8)
        M.sphere(MT, "cfd5da", (kx + nx_d * side * 0.068, y0 + 0.98, kz + nz_d * side * 0.068), 0.030, 0.030, 0.026, seg=9, rings=6)

    # Fluted corrugated porch canopy hood over entrance door — starts cleanly OUTSIDE outer wall corrugation (Z0 - 0.045, zero interior bleed!)
    M.fluted_sloped_sheet(MT, (DOOR_X0 - 0.42, y0 + 2.62, Z0 - 0.045), (DOOR_X1 + 0.42, y0 + 2.62, Z0 - 0.045), (DOOR_X0 - 0.42, y0 + 2.34, Z0 - 0.98), (DOOR_X1 + 0.42, y0 + 2.34, Z0 - 0.98), col=TOTAN_ROOF, pitch=0.09, amp=0.012)
    M.box(W, TIMBER_DARK, ((DOOR_X0 + DOOR_X1) * 0.5, y0 + 2.31, Z0 - 0.96), (DOOR_X1 - DOOR_X0 + 0.86, 0.08, 0.08))
    for sx in (DOOR_X0 - 0.28, DOOR_X1 + 0.28):
        M.beam(W, TIMBER_DARK, (sx, y0 + 2.02, Z0 - 0.06), (sx, y0 + 2.34, Z0 - 0.84), 0.065)
        M.beam(W, TIMBER_DARK, (sx, y0 + 2.58, Z0 - 0.05), (sx, y0 + 2.32, Z0 - 0.94), 0.055)

    # High timber storage loft shelf with front lip above the copper step-ladder on front-right corner!
    M.box(W, shade(TIMBER, 1.04), (2.05, y1 - 0.36, Z0 + 0.44), (2.48, 0.065, 0.76))
    M.box(W, TIMBER_DARK, (2.05, y1 - 0.31, Z0 + 0.80), (2.48, 0.08, 0.045))
    for sx in (0.95, 2.05, 3.15):
        M.beam(W, TIMBER, (sx, y1 - 0.72, Z0 + 0.10), (sx, y1 - 0.38, Z0 + 0.72), 0.055)
    # Props on loft shelf: cardboard moving boxes + coiled rope + retro box
    M.box(W, "b99567", (2.55, y1 - 0.15, Z0 + 0.42), (0.50, 0.36, 0.40), yaw=0.08)
    M.box(W, "a88459", (1.92, y1 - 0.18, Z0 + 0.46), (0.42, 0.30, 0.34), yaw=-0.12)
    M.tube(W, "c4aa7c", (1.35, y1 - 0.32, Z0 + 0.44), (1.35, y1 - 0.20, Z0 + 0.44), 0.18, sides=12)

    # 3. Right wall (x = X1 = +3.4) — fluted corrugated totan + interior timber posts & girts
    M.fluted_corrugated_wall(MT, X1, Z0, X1, Z1, y0 + 0.10, y1, col=TOTAN_PALE, pitch=0.085, amp=0.015, hit=True)
    for zz in (Z0 + 0.10, -5.75, -3.90, Z1 - 0.10):
        M.box(W, TIMBER, (X1 - 0.095, y0 + WALL_H * 0.5, zz), (0.13, WALL_H, 0.13), hit=True, bot_ao=0.78)
    M.box(W, TIMBER_DARK, (X1 - 0.08, y0 + 0.10, (Z0 + Z1) * 0.5), (0.10, 0.15, Z1 - Z0))
    M.box(W, TIMBER, (X1 - 0.09, y0 + 1.56, (Z0 + Z1) * 0.5), (0.10, 0.10, Z1 - Z0))

    # 4. Back / North Woodland Wall (z = Z1 = -2.0) — tall wooden-framed sliding windows (EP16 04:00 & 07:25!)
    M.fluted_corrugated_wall(MT, X0, Z1, X1, Z1, y0 + 0.10, y0 + 0.94, col=TOTAN_PALE, pitch=0.085, amp=0.015, hit=True)
    M.fluted_corrugated_wall(MT, X0, Z1, -2.15, Z1, y0 + 0.94, y1, col=TOTAN_PALE, pitch=0.085, amp=0.015, hit=True)
    M.fluted_corrugated_wall(MT, 2.15, Z1, X1, Z1, y0 + 0.94, y1, col=TOTAN_PALE, pitch=0.085, amp=0.015, hit=True)
    M.fluted_corrugated_wall(MT, -2.15, Z1, 2.15, Z1, y0 + 2.54, y1, col=TOTAN_PALE, pitch=0.085, amp=0.015, hit=True)
    # Interior wood sill, dado rail, upper transom beam & sliding window frames
    M.box(W, TIMBER, (0.0, y0 + 0.94, Z1 - 0.04), (X1 - X0, 0.12, 0.16))
    M.box(W, TIMBER, (0.0, y0 + 2.54, Z1 - 0.04), (4.42, 0.12, 0.16))
    for wx in (-2.15, -1.08, 0.0, 1.08, 2.15):
        M.box(W, TIMBER, (wx, y0 + 1.74, Z1 - 0.02), (0.075 if abs(wx) > 2 else 0.055, 1.62, 0.09))
    M.box(W, TIMBER, (0.0, y0 + 1.74, Z1 - 0.02), (4.30, 0.036, 0.04))
    # Exterior wooden rain hood over north window
    M.fluted_sloped_sheet(MT, (-2.30, y0 + 2.74, Z1 + 0.02), (2.30, y0 + 2.74, Z1 + 0.02), (-2.30, y0 + 2.54, Z1 + 0.45), (2.30, y0 + 2.54, Z1 + 0.45), col=TOTAN_ROOF, pitch=0.09, amp=0.010)
    M.colbox((0.0, y0 + 1.74, Z1), (4.35, 1.60, 0.14))

    # 5. Corner exterior timber trim boards (clean weatherproof edges!)
    for cx_e in (X0, X1):
        for cz_e in (Z0, Z1):
            M.box(W, TIMBER_DARK, (cx_e, y0 + WALL_H * 0.5, cz_e), (0.14, WALL_H + 0.06, 0.14))

    # 6. Exposed king-post timber roof trusses + TRUE fluted corrugated gable roof + gutters & downspout!
    ridge_h = 1.42
    cx, cz = (X0 + X1) * 0.5, (Z0 + Z1) * 0.5
    for end_z, sgn in ((Z0, -1), (Z1, 1)):
        pts = [(X0, y1, end_z), (X1, y1, end_z), (cx, y1 + ridge_h, end_z)]
        M.face(MT, shade(TOTAN_PALE, 0.90), pts if sgn > 0 else pts[::-1])
    M.box(W, TIMBER, (cx, y1 + ridge_h - 0.12, cz), (0.16, 0.22, Z1 - Z0))
    for zz in (-6.6, -4.8, -3.0):
        M.box(W, TIMBER, (cx, y1 - 0.05, zz), (X1 - X0 - 0.2, 0.14, 0.12))
        M.box(W, TIMBER, (cx, y1 + ridge_h * 0.48, zz), (0.12, ridge_h - 0.18, 0.10))  # king post
        M.beam(W, TIMBER, (X0 + 0.1, y1, zz), (cx, y1 + ridge_h - 0.1, zz), 0.11)
        M.beam(W, TIMBER, (X1 - 0.1, y1, zz), (cx, y1 + ridge_h - 0.1, zz), 0.11)

    over_x, over_z = 0.56, 0.50
    half_x = (X1 - X0) * 0.5 + over_x
    half_z = (Z1 - Z0) * 0.5 + over_z
    # Fluted corrugated metal roof slopes (both sides!) + dark timber eaves & exposed rafter tails!
    M.fluted_sloped_sheet(MT, (cx, y1 + ridge_h, cz - half_z), (cx, y1 + ridge_h, cz + half_z), (cx - half_x, y1 - 0.16, cz - half_z), (cx - half_x, y1 - 0.16, cz + half_z), col=TOTAN_ROOF, pitch=0.10, amp=0.015)
    M.fluted_sloped_sheet(MT, (cx, y1 + ridge_h, cz + half_z), (cx, y1 + ridge_h, cz - half_z), (cx + half_x, y1 - 0.16, cz + half_z), (cx + half_x, y1 - 0.16, cz - half_z), col=TOTAN_ROOF, pitch=0.10, amp=0.015)
    # Exposed wooden roof rafters & bargeboards
    for i in range(15):
        zz = cz - half_z + 0.08 + i * ((half_z * 2.0 - 0.16) / 14.0)
        for side in (-1, 1):
            M.beam(W, TIMBER_DARK, (cx, y1 + ridge_h - 0.09, zz), (cx + side * (half_x - 0.02), y1 - 0.22, zz), 0.055, 0.07)
    for side in (-1, 1):
        M.box(W, TIMBER_DARK, (cx + side * half_x, y1 - 0.19, cz), (0.085, 0.15, half_z * 2.0))
        M.tube(MT, "5d646b", (cx + side * (half_x + 0.06), y1 - 0.24, cz - half_z), (cx + side * (half_x + 0.06), y1 - 0.24, cz + half_z), 0.040, sides=7)
    # Gable metal verge flashing & ridge cap
    M.box(MT, shade(TOTAN_ROOF, 1.15), (cx, y1 + ridge_h + 0.07, cz), (0.30, 0.09, half_z * 2.0 + 0.08))
    for end_z in (cz - half_z, cz + half_z):
        for side in (-1, 1):
            M.beam(MT, shade(TOTAN_ROOF, 1.06), (cx, y1 + ridge_h + 0.04, end_z), (cx + side * half_x, y1 - 0.12, end_z), 0.09, 0.08)


def build_interior_and_exterior_props():
    """S-tier EP16 03:50 & 07:16 interior storytelling props + island bicycle outside."""
    y0 = FLOOR_Y

    # 1. Regulation Tournament Ping-Pong Table (center-left: x = -0.82, z = -4.85)
    px, pz = -0.82, -4.85
    tw, td, th = 1.525, 2.74, 0.76
    M.box(MT, STEEL_DARK, (px, y0 + th - 0.032, pz), (tw + 0.05, 0.056, td + 0.05))
    M.box(CL, PINGPONG_GREEN, (px, y0 + th, pz), (tw, 0.024, td))
    # Crisp white outer border lines & lengthwise center line
    M.box(CL, PINGPONG_LINE, (px - tw * 0.5 + 0.024, y0 + th + 0.013, pz), (0.022, 0.004, td - 0.02))
    M.box(CL, PINGPONG_LINE, (px + tw * 0.5 - 0.024, y0 + th + 0.013, pz), (0.022, 0.004, td - 0.02))
    M.box(CL, PINGPONG_LINE, (px, y0 + th + 0.013, pz - td * 0.5 + 0.024), (tw - 0.02, 0.004, 0.022))
    M.box(CL, PINGPONG_LINE, (px, y0 + th + 0.013, pz + td * 0.5 - 0.024), (tw - 0.02, 0.004, 0.022))
    M.box(CL, PINGPONG_LINE, (px, y0 + th + 0.013, pz), (0.012, 0.004, td - 0.04))
    # Fine tensioned mesh net with clamp brackets & white top tape
    net_h = 0.155
    for sx in (-1, 1):
        nx = px + sx * (tw * 0.5 + 0.09)
        M.box(MT, STEEL_DARK, (nx, y0 + th + 0.04, pz), (0.042, 0.18, 0.042))
        M.box(MT, STEEL_DARK, (px + sx * (tw * 0.5 + 0.04), y0 + th - 0.02, pz), (0.12, 0.042, 0.042))
    M.box(CL, PINGPONG_LINE, (px, y0 + th + net_h, pz), (tw + 0.18, 0.018, 0.014))
    for i in range(27):
        xx = px - tw * 0.5 - 0.06 + i * ((tw + 0.12) / 26.0)
        M.box(MT, "c4cec9", (xx, y0 + th + net_h * 0.5, pz), (0.005, net_h - 0.01, 0.005))
    for j in range(1, 5):
        yy = y0 + th + j * (net_h / 5.0)
        M.box(MT, "c4cec9", (px, yy, pz), (tw + 0.12, 0.005, 0.005))
    # Folding tubular steel frame with crossbars, locking diagonal struts & dual swivel casters
    for dz in (-1.08, -0.26, 0.26, 1.08):
        for sx in (-0.54, 0.54):
            M.box(MT, STEEL_DARK, (px + sx, y0 + th * 0.5, pz + dz), (0.04, th - 0.08, 0.04))
            M.box(MT, "242629", (px + sx, y0 + 0.055, pz + dz), (0.052, 0.09, 0.082))
            M.tube(MT, "1d1f22", (px + sx - 0.026, y0 + 0.032, pz + dz), (px + sx + 0.026, y0 + 0.032, pz + dz), 0.032, sides=9)
        M.box(MT, STEEL_DARK, (px, y0 + 0.18, pz + dz), (1.10, 0.035, 0.035))
    for sx in (-0.54, 0.54):
        M.beam(MT, STEEL_DARK, (px + sx, y0 + 0.22, pz - 1.08), (px + sx, y0 + th - 0.06, pz - 0.28), 0.03)
        M.beam(MT, STEEL_DARK, (px + sx, y0 + 0.22, pz + 1.08), (px + sx, y0 + th - 0.06, pz + 0.28), 0.03)
    M.colbox((px, y0 + th * 0.5, pz), (tw + 0.08, th + 0.04, td + 0.08))

    # 2 Ping-pong paddles (red & black rubber + flared wood handles) + 3 white ping-pong balls!
    for padd_x, padd_z, padd_yaw, padd_col in ((px - 0.34, pz + 0.85, 0.45, "c23832"), (px + 0.38, pz - 0.88, -0.65, "282c30")):
        M.tube(CL, padd_col, (padd_x, y0 + th + 0.014, padd_z), (padd_x, y0 + th + 0.026, padd_z), 0.085, sides=12)
        M.box(W, "b98e5b", (padd_x + sin(padd_yaw) * 0.11, y0 + th + 0.020, padd_z + cos(padd_yaw) * 0.11), (0.032, 0.018, 0.11), yaw=padd_yaw)
    for bx_p, bz_p in ((px - 0.12, pz + 0.72), (px - 0.22, pz + 0.62), (px + 0.18, pz - 0.74)):
        M.sphere(CL, "f6f4ec", (bx_p, y0 + th + 0.032, bz_p), 0.022, 0.022, 0.022, seg=8, rings=5)

    # Sculpted rounded terracotta-orange & dark-navy character cushions tucked cleanly inside center bay
    M.sphere(CL, "ba4d2c", (px - 0.06, y0 + 0.19, pz + 0.62), 0.20, 0.17, 0.20, seg=12, rings=7)
    M.sphere(CL, "242f44", (px + 0.12, y0 + 0.18, pz + 0.90), 0.21, 0.16, 0.20, seg=12, rings=7)
    M.box(CL, "8fb5d4", (px + 0.12, y0 + 0.21, pz + 1.10), (0.12, 0.05, 0.014))

    # 2. Thick Cylindrical Peeled Wooden Log Support Column joining cleanly into z=-4.80 roof truss beam!
    lx, lz = 1.48, -4.80
    M.tube(S, "53575a", (lx, y0, lz), (lx, y0 + 0.16, lz), 0.23, sides=14, r2=0.20, hit=True)
    M.tube(S, "676b6e", (lx, y0 + 0.16, lz), (lx, y0 + 0.24, lz), 0.20, sides=14, r2=0.17)
    M.tube(W, LOG_COL, (lx, y0 + 0.22, lz), (lx, y0 + WALL_H - 0.04, lz), 0.145, sides=14, r2=0.132, hit=True, c2=shade(LOG_COL, 0.90))
    M.box(W, TIMBER, (lx, y0 + WALL_H - 0.07, lz), (0.34, 0.12, 0.30))

    # 3. Right Lounge Corner: Woven-border Tatami Mats + Low Chabudai (mugi-cha pitcher, glasses, manga) + Blue Basket + Cyan Fan!
    for tz_c in (-6.18, -4.42):
        M.box(CL, TATAMI_STRAW, (2.40, y0 + 0.022, tz_c), (1.68, 0.042, 1.72))
        M.box(CL, TATAMI_EDGE, (2.40, y0 + 0.025, tz_c - 0.84), (1.70, 0.044, 0.055))
        M.box(CL, TATAMI_EDGE, (2.40, y0 + 0.025, tz_c + 0.84), (1.70, 0.044, 0.055))
    cx, cz = 2.42, -5.55
    M.box(W, CHABUDAI, (cx, y0 + 0.36, cz), (0.88, 0.042, 1.28), hit=True)
    for ox in (-0.36, 0.36):
        for oz in (-0.54, 0.54):
            M.box(W, shade(CHABUDAI, 0.62), (cx + ox, y0 + 0.19, cz + oz), (0.045, 0.34, 0.045))
    # Cold mugi-cha barley tea pitcher, 2 glasses & open manga volume on chabudai!
    M.tube(GL, "6b482c", (cx + 0.12, y0 + 0.38, cz - 0.24), (cx + 0.12, y0 + 0.58, cz - 0.24), 0.062, sides=10, r2=0.052)
    M.tube(CL, "e2e0d4", (cx + 0.12, y0 + 0.58, cz - 0.24), (cx + 0.12, y0 + 0.61, cz - 0.24), 0.056, sides=10)
    for gx_m, gz_m in ((cx - 0.10, cz - 0.16), (cx + 0.06, cz + 0.04)):
        M.tube(GL, "7d5535", (gx_m, y0 + 0.38, gz_m), (gx_m, y0 + 0.48, gz_m), 0.032, sides=9, r2=0.036)
    M.box(CL, "e4d862", (cx - 0.14, y0 + 0.395, cz + 0.30), (0.20, 0.028, 0.26), yaw=0.22)  # manga volume
    # Open-frame slatted light-blue plastic mesh basket (real hollow rim + vertical slats!)
    bkx, bkz = 1.66, -4.25
    M.box(MT, "4685a6", (bkx, y0 + 0.04, bkz), (0.42, 0.04, 0.34), hit=True)
    for ox in (-0.19, 0.19):
        for oz in (-0.15, 0.15):
            M.box(MT, "5295b6", (bkx + ox, y0 + 0.17, bkz + oz), (0.032, 0.28, 0.032))
    for yy_b in (0.12, 0.22, 0.31):
        M.box(MT, "5ca2c4", (bkx, y0 + yy_b, bkz - 0.16), (0.42, 0.028, 0.022))
        M.box(MT, "5ca2c4", (bkx, y0 + yy_b, bkz + 0.16), (0.42, 0.028, 0.022))
        M.box(MT, "5ca2c4", (bkx - 0.20, y0 + yy_b, bkz), (0.022, 0.028, 0.34))
        M.box(MT, "5ca2c4", (bkx + 0.20, y0 + yy_b, bkz), (0.022, 0.028, 0.34))
    M.sphere(CL, "e2dfd6", (bkx + 0.02, y0 + 0.18, bkz), 0.11, 0.11, 0.11, seg=10, rings=6)
    # Retro cyan-blue oscillating table fan proudly placed at lounge tatami corner facing chabudai (clearly visible in lounge view!)
    fx, fz = 2.28, -4.10
    M.tube(MT, "3e8ea8", (fx, y0 + 0.04, fz), (fx, y0 + 0.11, fz), 0.155, sides=12)
    M.tube(MT, "5db2cc", (fx, y0 + 0.11, fz), (fx, y0 + 0.56, fz), 0.028, sides=8)
    M.tube(MT, "387c96", (fx, y0 + 0.60, fz - 0.06), (fx, y0 + 0.60, fz + 0.06), 0.062, sides=10)
    for k in range(14):
        a = tau * k / 14.0
        a2 = tau * (k + 1) / 14.0
        M.tube(MT, "dce4e8", (fx + cos(a) * 0.22, y0 + 0.60 + sin(a) * 0.22, fz - 0.06), (fx + cos(a2) * 0.22, y0 + 0.60 + sin(a2) * 0.22, fz - 0.06), 0.009, sides=5)
        if k % 2 == 0:
            M.tube(MT, "cfd8dc", (fx, y0 + 0.60, fz - 0.06), (fx + cos(a) * 0.22, y0 + 0.60 + sin(a) * 0.22, fz - 0.06), 0.007, sides=5)
    for b_ang in (0.3, 2.4, 4.5):
        M.box(CL, "34b4de", (fx + cos(b_ang) * 0.095, y0 + 0.60 + sin(b_ang) * 0.095, fz - 0.05), (0.075, 0.14, 0.014), yaw=0.0)
    M.sphere(MT, "eef4f6", (fx, y0 + 0.60, fz - 0.06), 0.042, 0.042, 0.024, seg=8, rings=5)

    # 4. Left Wall Props: Open-Front 2-Column 3-Tier Manga Bookshelf (60+ colorful volumes proudly visible!) + Red Paint Bucket + Hand-Drawn Island Map!
    bx, bz = X0 + 0.30, -3.75
    # Hollow open-front wooden bookcase carcass (back panel, left/right sides, top/bottom, center divider & 2 interior shelves!)
    M.box(W, "5a3e28", (bx - 0.145, y0 + 0.57, bz), (0.04, 1.14, 1.22), hit=True)         # recessed back panel
    M.box(W, "9a6a40", (bx, y0 + 0.57, bz - 0.59), (0.34, 1.14, 0.045), bot_ao=0.80)      # south side panel
    M.box(W, "9a6a40", (bx, y0 + 0.57, bz + 0.59), (0.34, 1.14, 0.045), bot_ao=0.80)      # north side panel
    M.box(W, "8a5e38", (bx, y0 + 0.57, bz), (0.32, 1.10, 0.035))                          # center vertical divider
    for sy_sh in (0.025, 0.38, 0.74, 1.12):
        M.box(W, "9a6a40", (bx, y0 + sy_sh, bz), (0.34, 0.042, 1.22))
    M.colbox((bx, y0 + 0.57, bz), (0.35, 1.14, 1.22))
    book_cols = ["3b5f8a", "c44b42", "e2c652", "ece9de", "4e8258", "6c4e7c", "d47d3d", "5294a8"]
    for tier in range(3):
        shelf_floor = y0 + 0.048 + tier * 0.355
        for col_idx in range(2):
            z_start = bz - 0.555 + col_idx * 0.575
            for b in range(8):
                bh = M.rng.uniform(0.20, 0.27)
                M.box(CL, M.rng.choice(book_cols), (bx + 0.03, shelf_floor + bh * 0.5, z_start + 0.035 + b * 0.064), (0.24, bh, 0.052))
    # Stacked books on top of bookshelf
    for k in range(3):
        M.box(CL, book_cols[k], (bx + 0.02, y0 + 1.16 + k * 0.032, bz - 0.22), (0.20, 0.028, 0.26), yaw=0.06 * k)
    # Bright red cylindrical metal paint bucket with green inner rim & curved arched wire bail handle (clearly visible beside bookshelf!)
    rkx, rkz = X0 + 0.46, -4.65
    M.tube(MT, BUCKET_RED, (rkx, y0, rkz), (rkx, y0 + 0.44, rkz), 0.175, sides=14, r2=0.195, hit=True)
    M.tube(MT, "528840", (rkx, y0 + 0.41, rkz), (rkx, y0 + 0.45, rkz), 0.170, sides=14)
    # Curved 4-segment wire bail handle arching cleanly above the bucket rim!
    bh_pts = [
        (rkx, y0 + 0.40, rkz - 0.20),
        (rkx + 0.03, y0 + 0.57, rkz - 0.13),
        (rkx + 0.04, y0 + 0.63, rkz),
        (rkx + 0.03, y0 + 0.57, rkz + 0.13),
        (rkx, y0 + 0.40, rkz + 0.20),
    ]
    for hi in range(len(bh_pts) - 1):
        M.tube(MT, "cfd5da", bh_pts[hi], bh_pts[hi + 1], 0.015, sides=6)
    # Leaning weathered plywood boards against left wall
    M.box(W, "8a6242", (X0 + 0.24, y0 + 0.62, -6.15), (0.04, 1.28, 0.72), yaw=0.06)
    M.box(W, "785436", (X0 + 0.30, y0 + 0.52, -5.98), (0.035, 1.06, 0.62), yaw=-0.05)
    # Hand-drawn Torishirojima island map poster cleanly centered in open bay (z=-4.82, 100% clear of -3.90 & -5.75 studs!)
    mz_map = -4.82
    M.box(CL, "e2d9c0", (X0 + 0.048, y0 + 2.08, mz_map), (0.014, 0.84, 0.78))
    # Procedural coastal blue sea border, green Torishirojima island silhouette, dashed trail & red X secret-base mark!
    M.box(CL, "8cb8cc", (X0 + 0.057, y0 + 2.08, mz_map), (0.006, 0.72, 0.66))
    M.box(CL, "6d9c58", (X0 + 0.062, y0 + 2.10, mz_map - 0.02), (0.006, 0.44, 0.42), yaw=0.0)
    M.box(CL, "83ad67", (X0 + 0.064, y0 + 2.18, mz_map + 0.08), (0.006, 0.24, 0.28))
    M.box(CL, "5c8848", (X0 + 0.064, y0 + 1.98, mz_map - 0.14), (0.006, 0.20, 0.22))
    # Red X treasure/secret-base marker & brown corner masking tape strips
    M.beam(CL, "c8362e", (X0 + 0.069, y0 + 2.14, mz_map - 0.08), (X0 + 0.069, y0 + 2.26, mz_map + 0.04), 0.018)
    M.beam(CL, "c8362e", (X0 + 0.069, y0 + 2.26, mz_map - 0.08), (X0 + 0.069, y0 + 2.14, mz_map + 0.04), 0.018)
    for ty, tz_o in ((2.48, mz_map - 0.36), (2.48, mz_map + 0.36), (1.68, mz_map - 0.36), (1.68, mz_map + 0.36)):
        M.box(CL, "a67d4e", (X0 + 0.062, y0 + ty, tz_o), (0.010, 0.045, 0.11), yaw=0.35)

    # 5. Detailed Copper-Brown Metal Folding Step-Ladder leaning under loft shelf right of doorway (EP16 07:16!)
    ldx, ldz = 1.08, Z0 + 0.26
    for ox in (-0.28, 0.28):
        M.beam(MT, LADDER_COPPER, (ldx + ox, y0 + 0.02, ldz + 0.26), (ldx + ox * 0.86, y0 + 1.58, ldz - 0.12), 0.034)
        M.beam(MT, shade(LADDER_COPPER, 0.82), (ldx + ox, y0 + 0.02, ldz - 0.06), (ldx + ox * 0.86, y0 + 1.56, ldz - 0.12), 0.026)  # rear folding rail
    for r in range(5):
        t = (r + 1) / 6.0
        yy = y0 + 0.04 + t * 1.50
        zz = ldz + 0.26 * (1.0 - t) - 0.12 * t
        M.box(MT, LADDER_COPPER, (ldx, yy, zz), (0.56 - 0.07 * t, 0.032, 0.065))
    M.box(MT, LADDER_COPPER, (ldx, y0 + 1.58, ldz - 0.12), (0.50, 0.040, 0.08))

    # 6. Overhead hanging enamel shade ceiling lamp (cozy warm glow at sunset/night!)
    M.tube(MT, "2b2d30", (0.25, y0 + WALL_H + 1.15, -5.05), (0.25, y0 + WALL_H - 0.18, -5.05), 0.012, sides=6)
    M.tube(MT, "4e565a", (0.25, y0 + WALL_H - 0.14, -5.05), (0.25, y0 + WALL_H - 0.24, -5.05), 0.045, sides=10, r2=0.16)
    M.sphere(LG, "fff1c9", (0.25, y0 + WALL_H - 0.28, -5.05), 0.078, 0.086, 0.078, seg=10, rings=6)

    # 7. Open-slatted beverage milk crates (left of open door, 100% on flat concrete) + spoked bicycle (wide-open right concrete pad!)
    for cr_x, cr_z, cr_col in ((1.32, Z0 - 0.44, "c89438"), (1.78, Z0 - 0.46, "3e7296")):
        M.box(CL, shade(cr_col, 0.72), (cr_x, y0 + 0.03, cr_z), (0.42, 0.04, 0.34), hit=True)
        for ox in (-0.19, 0.19):
            for oz in (-0.15, 0.15):
                M.box(CL, cr_col, (cr_x + ox, y0 + 0.16, cr_z + oz), (0.036, 0.28, 0.036))
        for yy_c in (0.10, 0.20, 0.29):
            M.box(CL, cr_col, (cr_x, y0 + yy_c, cr_z - 0.16), (0.42, 0.034, 0.024))
            M.box(CL, cr_col, (cr_x, y0 + yy_c, cr_z + 0.16), (0.42, 0.034, 0.024))
            M.box(CL, cr_col, (cr_x - 0.20, y0 + yy_c, cr_z), (0.024, 0.034, 0.34))
            M.box(CL, cr_col, (cr_x + 0.20, y0 + yy_c, cr_z), (0.024, 0.034, 0.34))
        # 6 readable emerald-green glass bottles with necks & cream caps peeking cleanly above the 0.30m crate rim!
        for bx_bt in (-0.10, 0.0, 0.10):
            for bz_bt in (-0.065, 0.065):
                M.tube(CL, "3d9450", (cr_x + bx_bt, y0 + 0.05, cr_z + bz_bt), (cr_x + bx_bt, y0 + 0.27, cr_z + bz_bt), 0.030, sides=8, r2=0.026)
                M.tube(CL, "47a85c", (cr_x + bx_bt, y0 + 0.27, cr_z + bz_bt), (cr_x + bx_bt, y0 + 0.355, cr_z + bz_bt), 0.020, sides=8, r2=0.014)
                M.tube(CL, "ede8da", (cr_x + bx_bt, y0 + 0.355, cr_z + bz_bt), (cr_x + bx_bt, y0 + 0.375, cr_z + bz_bt), 0.017, sides=8)
    # Bicycle parked squarely on wide-open screen-RIGHT (-X) flat concrete pad (x=-2.99..-1.31):
    # 100% clear of open door (+X), 100% clear of left green mountain hillside, framing the turquoise sea behind it!
    bx_b, bz_b = -2.15, Z0 - 0.62
    for ox in (-0.54, 0.54):
        for k in range(16):
            a0, a1 = tau * k / 16.0, tau * (k + 1) / 16.0
            M.tube(MT, "242629", (bx_b + ox + cos(a0) * 0.30, y0 + 0.32 + sin(a0) * 0.30, bz_b), (bx_b + ox + cos(a1) * 0.30, y0 + 0.32 + sin(a1) * 0.30, bz_b), 0.022, sides=6)
            M.tube(MT, "bec4ca", (bx_b + ox + cos(a0) * 0.275, y0 + 0.32 + sin(a0) * 0.275, bz_b), (bx_b + ox + cos(a1) * 0.275, y0 + 0.32 + sin(a1) * 0.275, bz_b), 0.010, sides=5)
        for k in range(6):
            a = tau * k / 6.0
            M.tube(MT, "c8ced4", (bx_b + ox - cos(a) * 0.27, y0 + 0.32 - sin(a) * 0.27, bz_b), (bx_b + ox + cos(a) * 0.27, y0 + 0.32 + sin(a) * 0.27, bz_b), 0.005, sides=4)
        M.tube(MT, "8e949a", (bx_b + ox, y0 + 0.32, bz_b - 0.045), (bx_b + ox, y0 + 0.32, bz_b + 0.045), 0.026, sides=8)
    M.beam(MT, "427a72", (bx_b - 0.54, y0 + 0.32, bz_b), (bx_b - 0.08, y0 + 0.32, bz_b), 0.028)
    M.beam(MT, "427a72", (bx_b - 0.08, y0 + 0.32, bz_b), (bx_b - 0.22, y0 + 0.78, bz_b), 0.032)
    M.beam(MT, "427a72", (bx_b - 0.08, y0 + 0.32, bz_b), (bx_b + 0.40, y0 + 0.74, bz_b), 0.032)
    M.beam(MT, "427a72", (bx_b + 0.54, y0 + 0.32, bz_b), (bx_b + 0.36, y0 + 0.96, bz_b), 0.028)
    M.beam(MT, "383c40", (bx_b - 0.52, y0 + 0.30, bz_b), (bx_b - 0.62, y0 + 0.02, bz_b - 0.16), 0.016)
    M.beam(MT, "b8bec4", (bx_b + 0.34, y0 + 0.96, bz_b - 0.24), (bx_b + 0.34, y0 + 0.96, bz_b + 0.24), 0.022)
    M.box(CL, "4a3428", (bx_b - 0.24, y0 + 0.84, bz_b), (0.24, 0.07, 0.17))
    M.box(MT, "8e949a", (bx_b + 0.56, y0 + 0.78, bz_b), (0.24, 0.20, 0.30))
    M.colbox((bx_b, y0 + 0.52, bz_b), (1.72, 1.04, 0.56))


def main():
    sprays = []
    build_terrace_and_approach(sprays)
    build_shack_shell()
    build_interior_and_exterior_props()
    out = BASE / "assets/village/C07_Hideout.glb"
    M.export(out)
    (BASE / "assets/village/hideout_sprays.json").write_text(json.dumps(sprays))
    print(f"Saved {len(sprays)} hideout hillside sprays to assets/village/hideout_sprays.json")


if __name__ == "__main__":
    main()
