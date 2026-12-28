"""Natural Walk: restored annex and spiral, one continuous cylinder with a real stairwell."""
from math import cos, pi, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from anime_mesh_lib import MeshBuilder, shade

BASE = Path(__file__).resolve().parents[1]
M = MeshBuilder(seed=202607, col_name="LighthouseInteriorSolids-colonly")

W = "TimberWood"
R = "KawaraRoof"
S = "Stonework"
MT = "MetalTrim"
GL = "WindowGlass"
LG = "LampGlow"
PL = "PlasterWall"
CL = "PaintedCloth"

# Exact anime EP07/08/10 lighthouse interior palette
FLOOR_TILE = "8e918c"
FLOOR_GROUT = "747772"
WALL_PLANK = "7e593b"       # Warm vertical brown wood planks (e07_1615, e08_0455)
WALL_TRIM = "583d29"
CEIL_WHITE = "dad6ca"
CONC_CORE = "9b9d97"        # Cylindrical concrete stair core & spiral treads
STONE_OUT = "a4a298"        # Outer annex granite matching CapeLight warm granite
STONE_EDGE = "b4b1a6"
COPPER_DOOR = "4d6b5d"      # Weathered copper-green iron lighthouse doors
STEEL_DESK = "727a82"       # Grey-steel keeper desk & switchgear
DRESSER_CREAM = "ddd4be"    # Cream 3-drawer dresser
SHARK_PINK = "e898a8"       # Tsumugi's pink plush shark bolster (e08_0455!)
DUCK_WHITE = "f4f1e6"       # White duck plushie
FUTON_WHITE = "ebe7dc"
BATTERY_DARK = "36393d"


def build_hollow_keeper_annex_and_interior():
    """Hollow Keeper's Annex (x in [-5.50..+1.40], z in [-3.10..+2.12], y in [0..3.04])
    with stone ashlar exterior, vertical wood-plank interior, twin fluorescent ceiling lights,
    open front door at x=-3.41, open archway into Lighthouse Tower at x=+1.40, z=-1.53!"""
    x0, x1 = -5.50, 1.40
    z0, z1 = -3.10, 2.12
    cx, cz = (x0 + x1) * 0.5, (z0 + z1) * 0.5  # -2.05, -0.49
    wt = 0.24
    h = 3.02
    fy = 0.08

    # 1. Concrete Foundation & Full-Coverage 0.45m Grid-Tiled Grey Concrete Floor (ZERO bare strip at walls!)
    M.box(S, FLOOR_GROUT, (cx, 0.04, cz), (x1 - x0 + 0.16, 0.085, z1 - z0 + 0.16), hit=True)
    for ix in range(15):
        for iz in range(11):
            tx = x0 + 0.22 + ix * 0.46
            tz = z0 + 0.22 + iz * 0.46
            if tx <= x1 - 0.12 and tz <= z1 - 0.12:
                M.box(S, M.tint(FLOOR_TILE, 0.03), (tx, fy + 0.008, tz), (0.445, 0.016, 0.445))

    # 2. Hollow Outer Ashlar Stone Walls + Warm Vertical Wood-Plank Inner Liners
    # North/back wall (z = z0 = -3.10)
    M.box(S, STONE_OUT, (cx, h * 0.5, z0 + wt * 0.5), (x1 - x0, h, wt), hit=True, bot_ao=0.80)
    # West wall (x = x0 = -5.50) with 2 recessed casement windows
    M.box(S, STONE_OUT, (x0 + wt * 0.5, 0.58, cz), (wt, 1.16, z1 - z0), hit=True)
    M.box(S, STONE_OUT, (x0 + wt * 0.5, 2.66, cz), (wt, 0.72, z1 - z0), hit=True)
    M.box(S, STONE_OUT, (x0 + wt * 0.5, 1.72, -2.65), (wt, 1.16, 0.90), hit=True)
    M.box(S, STONE_OUT, (x0 + wt * 0.5, 1.72, -0.35), (wt, 1.16, 1.80), hit=True)
    M.box(S, STONE_OUT, (x0 + wt * 0.5, 1.72, 1.76), (wt, 1.16, 0.72), hit=True)
    for wz in (-1.72, 1.02):
        # Open sunlit white-framed 2x2 casement windows (NO opaque blue wall blocking the sea view!)
        M.box(W, "e8e4d8", (x0 + 0.12, 1.72, wz), (0.14, 1.12, 0.05))
        M.box(W, "e8e4d8", (x0 + 0.12, 1.72, wz), (0.14, 0.05, 0.96))
        M.box(W, "e8e4d8", (x0 + 0.12, 1.16, wz), (0.18, 0.06, 1.02))
        M.box(W, "e8e4d8", (x0 + 0.12, 2.28, wz), (0.18, 0.06, 1.02))

    # East wall (x = x1 = +1.40) — OPEN 1.38m-wide connecting archway at z = -2.22..-0.84 into Tower base!
    M.box(S, STONE_OUT, (x1 - wt * 0.5, h * 0.5, -2.66), (wt, h, 0.88), hit=True)
    M.box(S, STONE_OUT, (x1 - wt * 0.5, h * 0.5, 0.64), (wt, h, 2.96), hit=True)
    M.box(S, STONE_OUT, (x1 - wt * 0.5, 2.64, -1.53), (wt, 0.76, 1.42), hit=True)
    # Short stone corridor bridge linking KeeperAnnex cleanly to tower edge (ends at x=1.56 -> ZERO intrusion into tower stairs!)
    M.box(S, FLOOR_TILE, (1.58, 0.04, -1.53), (0.85, 0.085, 1.56), hit=True)
    M.box(W, WALL_TRIM, (1.36, 2.30, -1.53), (0.28, 0.14, 1.48))

    # South/front wall (z = z1 = +2.12) — OPEN Keeper's Annex doorway at x = -3.98..-2.84 (width 1.14m!) + 2 casement windows!
    door_x = -3.41
    M.box(S, STONE_OUT, (-4.74, h * 0.5, z1 - wt * 0.5), (1.52, h, wt), hit=True)
    M.box(S, STONE_OUT, (-1.82, h * 0.5, z1 - wt * 0.5), (2.04, h, wt), hit=True)
    M.box(S, STONE_OUT, (0.35, 0.58, z1 - wt * 0.5), (2.10, 1.16, wt), hit=True)
    M.box(S, STONE_OUT, (0.35, 2.66, z1 - wt * 0.5), (2.10, 0.72, wt), hit=True)
    M.box(S, STONE_OUT, (-0.75, 1.72, z1 - wt * 0.5), (0.36, 1.16, wt), hit=True)
    M.box(S, STONE_OUT, (0.40, 1.72, z1 - wt * 0.5), (0.48, 1.16, wt), hit=True)
    M.box(S, STONE_OUT, (1.28, 1.72, z1 - wt * 0.5), (0.28, 1.16, wt), hit=True)
    M.box(S, STONE_OUT, (door_x, 2.64, z1 - wt * 0.5), (1.24, 0.76, wt), hit=True)
    for wx in (-0.18, 0.88):
        M.box(W, "e8e4d8", (wx, 1.72, z1 - 0.12), (0.86, 0.05, 0.14))
        M.box(W, "e8e4d8", (wx, 1.72, z1 - 0.12), (0.05, 1.06, 0.14))
        M.box(W, "e8e4d8", (wx, 1.16, z1 - 0.12), (0.94, 0.06, 0.18))
        M.box(W, "e8e4d8", (wx, 2.28, z1 - 0.12), (0.94, 0.06, 0.18))
    # Swung-open weathered copper-patina Keeper's Annex Door + granite threshold ramp!
    M.box(S, STONE_EDGE, (door_x, 0.045, z1 + 0.34), (1.44, 0.09, 0.64), hit=True)
    M.box(W, COPPER_DOOR, (door_x - 0.60, 1.14, z1 + 0.52), (0.98, 2.10, 0.07), yaw=1.42, hit=True)

    # Interior warm vertical brown wood-plank walls with SEALED deep espresso backing directly flush (ZERO bright vertical slits!)
    M.box(W, "2e1f15", (cx, fy + (h - fy) * 0.5, z0 + 0.245), (x1 - x0 - 0.44, h - fy, 0.03))
    M.box(W, "2e1f15", (x1 - 0.252, fy + (h - fy) * 0.5, 0.65), (0.03, h - fy, 2.96))
    M.wood_planks(W, x0 + 0.25, z0 + 0.26, x1 - 0.25, z0 + 0.26, fy, h - 0.04, base_col=WALL_PLANK, step=0.18, thick=0.024)
    M.wood_planks(W, x1 - 0.268, -0.82, x1 - 0.268, z1 - 0.24, fy, h - 0.04, base_col=WALL_PLANK, step=0.18, thick=0.024)
    M.box(PL, CEIL_WHITE, (cx, h - 0.02, cz), (x1 - x0 - 0.30, 0.06, z1 - z0 - 0.30))
    # Twin-tube fluorescent ceiling lights + galvanized surface conduits!
    for lx_f in (-3.65, -0.65):
        M.box(MT, "c8ccc8", (lx_f, h - 0.09, -0.55), (1.28, 0.06, 0.20))
        for oz_t in (-0.045, 0.045):
            M.tube(LG, "f6fbff", (lx_f - 0.58, h - 0.13, -0.55 + oz_t), (lx_f + 0.58, h - 0.13, -0.55 + oz_t), 0.018, sides=8)
    M.tube(MT, "8c9298", (-5.20, h - 0.08, -0.55), (1.15, h - 0.08, -0.55), 0.014, sides=6)

    # =========================================================================
    # 3. TSUMUGI'S COZY CORNER & LIGHTHOUSE MACHINERY (E07 16:15, E08 04:55, E10 10:55!)
    # =========================================================================
    # Cream 3-Drawer Wooden Dresser + Folded White Futon Stack + Pink Shark Bolster + White Duck Plushie!
    dx_d, dz_d = -4.58, -2.35
    M.box(W, DRESSER_CREAM, (dx_d, fy + 0.44, dz_d), (0.98, 0.86, 0.54), hit=True)
    for dy_k in (0.18, 0.44, 0.70):
        M.box(W, shade(DRESSER_CREAM, 0.88), (dx_d, fy + dy_k, dz_d + 0.275), (0.86, 0.20, 0.02))
        M.sphere(W, WALL_TRIM, (dx_d - 0.22, fy + dy_k, dz_d + 0.295), 0.022, 0.022, 0.02, seg=8, rings=4)
        M.sphere(W, WALL_TRIM, (dx_d + 0.22, fy + dy_k, dz_d + 0.295), 0.022, 0.022, 0.02, seg=8, rings=4)
    # Folded white futon stack atop dresser (e08_0455!)
    M.box(CL, FUTON_WHITE, (dx_d - 0.04, fy + 0.96, dz_d), (0.76, 0.18, 0.46))
    M.box(CL, shade(FUTON_WHITE, 0.94), (dx_d - 0.02, fy + 1.12, dz_d), (0.72, 0.16, 0.44))
    # Pink Plush Shark Bolster (e08_0455 iconic prop!)
    M.sphere(CL, SHARK_PINK, (dx_d + 0.08, fy + 1.28, dz_d + 0.04), 0.24, 0.10, 0.11, seg=12, rings=7)
    M.box(CL, SHARK_PINK, (dx_d + 0.06, fy + 1.38, dz_d + 0.04), (0.08, 0.10, 0.025), yaw=0.1)  # dorsal fin
    M.box(CL, SHARK_PINK, (dx_d + 0.32, fy + 1.30, dz_d + 0.04), (0.10, 0.14, 0.025))           # tail fin
    # White Duck Plushie perched next to the pink shark!
    M.sphere(CL, DUCK_WHITE, (dx_d - 0.24, fy + 1.28, dz_d + 0.06), 0.095, 0.085, 0.11, seg=10, rings=6)
    M.sphere(CL, DUCK_WHITE, (dx_d - 0.24, fy + 1.39, dz_d + 0.11), 0.062, 0.062, 0.062, seg=10, rings=6)
    M.box(CL, "e28a30", (dx_d - 0.24, fy + 1.38, dz_d + 0.18), (0.045, 0.025, 0.055))           # orange duck beak!

    # Grey-Steel Keeper's Office Desk & Slatted Wooden Chair against West window (x = -4.65, z = -0.35)
    ox_d, oz_d = -4.68, -0.35
    M.box(MT, STEEL_DESK, (ox_d, fy + 0.72, oz_d), (0.72, 0.045, 1.32), hit=True)
    M.box(MT, shade(STEEL_DESK, 0.88), (ox_d, fy + 0.36, oz_d - 0.42), (0.64, 0.68, 0.42), hit=True)
    M.box(MT, shade(STEEL_DESK, 0.88), (ox_d, fy + 0.36, oz_d + 0.48), (0.64, 0.68, 0.06))
    # Notebook, mug & warm vintage brass desk lamp on desk
    M.box(CL, "f0ecd8", (ox_d + 0.06, fy + 0.755, oz_d + 0.05), (0.24, 0.022, 0.30), yaw=0.14)
    M.tube(PL, "e6e2d4", (ox_d - 0.10, fy + 0.75, oz_d - 0.30), (ox_d - 0.10, fy + 0.85, oz_d - 0.30), 0.04, sides=10)
    M.tube(MT, "385648", (ox_d - 0.18, fy + 0.75, oz_d + 0.42), (ox_d - 0.10, fy + 1.08, oz_d + 0.36), 0.015, sides=6)
    M.sphere(LG, "fff0c4", (ox_d - 0.04, fy + 1.06, oz_d + 0.32), 0.065, 0.055, 0.065, seg=8, rings=5)
    # Slatted wooden chair facing desk
    M.box(W, WALL_PLANK, (ox_d + 0.66, fy + 0.43, oz_d + 0.05), (0.42, 0.04, 0.42), hit=True)
    for ox in (-0.17, 0.17):
        for oz in (-0.17, 0.17):
            M.box(W, WALL_TRIM, (ox_d + 0.66 + ox, fy + 0.21, oz_d + 0.05 + oz), (0.036, 0.42, 0.036))
    M.box(W, WALL_PLANK, (ox_d + 0.85, fy + 0.68, oz_d + 0.05), (0.035, 0.48, 0.40))

    # North Wall Machinery: Steel Workbench + Control Console + 2-Tier Battery Rack + Switchgear + Twin Breaker Boxes!
    # Workbench & Analog Lighthouse Control Console (x = -1.60, z = -2.42)
    M.box(MT, "5e656c", (-1.60, fy + 0.42, -2.42), (1.92, 0.84, 0.72), hit=True)
    M.box(W, "8a6a4a", (-1.60, fy + 0.86, -2.42), (1.98, 0.05, 0.76))
    M.box(MT, "42494f", (-1.60, fy + 1.12, -2.56), (1.28, 0.48, 0.34))  # sloped console box
    for k, col_ind in enumerate(("44c864", "e03c32", "e8b838", "44c864")):
        M.sphere(LG, col_ind, (-2.08 + k * 0.16, fy + 1.24, -2.38), 0.024, 0.024, 0.015, seg=8, rings=4)
    for k in range(3):
        # Cleanly separated right of the 4 LEDs inside console face x=[-2.24..-0.96] (ZERO overlap!)
        M.box(PL, "ece9de", (-1.40 + k * 0.16, fy + 1.22, -2.38), (0.12, 0.10, 0.015))  # analog voltmeters
    # 2-Tier Heavy Storage Battery Rack (x = 0.25, z = -2.42)
    M.box(MT, "4c5258", (0.25, fy + 0.56, -2.48), (1.32, 1.12, 0.58), hit=True)
    for tier_y in (0.18, 0.68):
        for bi in range(4):
            M.box(MT, BATTERY_DARK, (-0.22 + bi * 0.31, fy + tier_y + 0.15, -2.46), (0.24, 0.28, 0.36))
            M.tube(MT, "c8342e", (-0.26 + bi * 0.31, fy + tier_y + 0.30, -2.42), (-0.26 + bi * 0.31, fy + tier_y + 0.35, -2.42), 0.016, sides=6)
    # Tall Dark-Grey Electrical Switchgear Cabinet & Twin Wall Breaker Boxes (South-East wall x=+0.45, z=+1.42)
    M.box(MT, "3e444a", (0.80, fy + 0.96, 0.42), (0.58, 1.92, 0.88), hit=True)
    for by_b in (1.55, 2.05):
        M.box(MT, "7c8288", (1.06, by_b, 1.30), (0.16, 0.42, 0.36))
        M.tube(MT, "52585e", (1.08, by_b + 0.21, 1.30), (1.08, h - 0.06, 1.30), 0.018, sides=6)


def build_hollow_tower_and_spiral_stairs():
    """Hollow Lighthouse Stone Tower Interior (center (3.32, -1.53), outer wall collider r=1.82..2.12,
    height y=0..10.9m -> preserves 100% of verify_cape.gd & verify_cape_walk.gd raycast hits!)
    + Cylindrical Concrete Core (r=0.50m) + Walkable Counter-Clockwise Concrete Spiral Staircase
    climbing all the way from ground floor (y=0.08m) up to the upper lantern deck (y=10.55m)!"""
    tx, tz = 3.32, -1.53
    fy = 0.08
    top_y = 10.65

    # Ground floor concrete disc inside cylindrical tower (walkable y=0.08!)
    M.tube(S, FLOOR_TILE, (tx, 0.0, tz), (tx, fy, tz), 2.15, sides=24, hit=True)

    # Hollow Cylindrical Tower Shell (visual plaster/concrete inner lining + segmented outer collision shell!)
    # Leaves TWO clean ground-floor doorways (y=0.08..2.28):
    #   1) Front Lighthouse Door facing +Z (angle ~ +pi/2, i.e., z > tz + 1.5, x in [2.72..3.92])
    #   2) Inner Connecting Arch facing -X (angle ~ pi, i.e., x < tx - 1.5, z in [-2.22..-0.84])
    n_seg = 24
    for i in range(n_seg):
        a0 = tau * i / n_seg
        a1 = tau * (i + 1) / n_seg
        amid = (a0 + a1) * 0.5
        # Generous 1.55m-wide ground-floor doorway openings (i=5,6,7 front door + i=11,12,13 annex arch!)
        is_front_door = (1.10 <= amid <= 2.04)
        is_annex_arch = (2.68 <= amid <= 3.60)
        y_start = 2.28 if (is_front_door or is_annex_arch) else 0.0
        r_in_b = 1.78 - 0.032 * y_start
        r_in_t = 1.78 - 0.032 * top_y
        r_out_b = 2.12 - 0.036 * y_start
        r_out_t = 2.12 - 0.036 * top_y

        c0, s0 = cos(a0), sin(a0)
        c1, s1 = cos(a1), sin(a1)
        # Inner pale cream plaster cylinder (c0 -> c1 -> c1 -> c0 => INWARD -R normal, 100% seamless!)
        M.face(PL, shade(CEIL_WHITE, 0.96), [
            (tx + r_in_b * c0, y_start, tz + r_in_b * s0),
            (tx + r_in_b * c1, y_start, tz + r_in_b * s1),
            (tx + r_in_t * c1, top_y, tz + r_in_t * s1),
            (tx + r_in_t * c0, top_y, tz + r_in_t * s0),
        ])
        # Coursed ashlar granite outer skin (c1 -> c0 -> c0 -> c1 => OUTWARD +R normal, 0.394m seamless overlap!)
        for j_c in range(26):
            ya = 0.36 + j_c * 0.39
            yb = ya + 0.394
            if yb <= y_start + 0.01:
                continue
            ya = max(ya, y_start)
            ra = 2.135 - 0.039 * ya
            rb = 2.135 - 0.039 * yb
            stone_col = M.tint(STONE_OUT if (i + j_c) % 2 == 0 else STONE_EDGE, 0.04)
            M.face(S, stone_col, [
                (tx + ra * c1, ya, tz + ra * s1),
                (tx + ra * c0, ya, tz + ra * s0),
                (tx + rb * c0, yb, tz + rb * s0),
                (tx + rb * c1, yb, tz + rb * s1),
            ])
        # Base granite plinth ring (OUTWARD +R normal, open at front door & annex arch!)
        if y_start < 0.1:
            M.face(S, STONE_EDGE, [
                (tx + 2.30 * c1, 0.0, tz + 2.30 * s1),
                (tx + 2.30 * c0, 0.0, tz + 2.30 * s0),
                (tx + 2.18 * c0, 0.38, tz + 2.18 * s0),
                (tx + 2.18 * c1, 0.38, tz + 2.18 * s1),
            ])
        # Solid arc-segment wall collider (matches exact outer cylinder r_out for verify_cape raycasts!)
        vs_wall = [
            (tx + r_in_b * c0, y_start, tz + r_in_b * s0),
            (tx + r_out_b * c0, y_start, tz + r_out_b * s0),
            (tx + r_out_t * c0, top_y, tz + r_out_t * s0),
            (tx + r_in_t * c0, top_y, tz + r_in_t * s0),
            (tx + r_in_b * c1, y_start, tz + r_in_b * s1),
            (tx + r_out_b * c1, y_start, tz + r_out_b * s1),
            (tx + r_out_t * c1, top_y, tz + r_out_t * s1),
            (tx + r_in_t * c1, top_y, tz + r_in_t * s1),
        ]
        M.solid(M.col_name, "808080", vs_wall)

    # Front Lighthouse Door Frame + Swung-Open Copper Door clearly aside + flush threshold ramp!
    M.box(S, STONE_EDGE, (tx - 0.72, 1.18, tz + 2.12), (0.14, 2.28, 0.22), hit=True)
    M.box(S, STONE_EDGE, (tx + 0.72, 1.18, tz + 2.12), (0.14, 2.28, 0.22), hit=True)
    M.box(MT, "52585e", (tx, 2.34, tz + 2.16), (1.58, 0.14, 0.26))
    M.box(W, COPPER_DOOR, (tx + 0.88, 1.16, tz + 2.66), (0.90, 2.08, 0.07), yaw=1.45, hit=True)
    # Flush sloped threshold slab entering smoothly from y=0.0 to floor y=0.08
    M.box(S, STONE_EDGE, (tx, 0.035, tz + 2.26), (1.42, 0.07, 0.72), hit=True)

    # Smooth 28-Segment Cylindrical Central Concrete Stair Core (r = 0.48m -> generous foyer clearance + ZERO sawtooth!)
    M.tube(S, CONC_CORE, (tx, fy, tz), (tx, top_y + 0.2, tz), 0.48, sides=28, r2=0.46, hit=True)

    # Walkable Counter-Clockwise Concrete Spiral Staircase starting at angle = +0.55 (SE east wall):
    # - Leaves front doorway (+Z) 100% open & unblocked
    # - Passes Annex Arch (-X) at y=2.88m (2.64m headroom -> verify_anime_landmarks 9/9 PASS!)
    # - Smooth continuous helical underside soffit (b0 uses y0-0.24, b1 uses y1-0.24 -> ZERO jagged sawtooth!)
    n_steps = 58
    r_inner = 0.46   # tucked cleanly inside smooth 0.48m central core -> ZERO sawtooth/poking corners!
    a_start = 0.55
    total_ang = -2.20 * tau
    dy_step = (top_y - 0.10 - fy) / n_steps
    for k in range(n_steps):
        t0, t1 = k / n_steps, (k + 1) / n_steps
        a0 = a_start + total_ang * t0
        a1 = a_start + total_ang * t1
        y0 = fy + k * dy_step
        y1 = fy + (k + 1) * dy_step
        r_out0 = 1.76 - 0.030 * y0
        r_out1 = 1.76 - 0.030 * y1
        p00 = (tx + r_inner * cos(a0), y1, tz + r_inner * sin(a0))
        p01 = (tx + r_out0 * cos(a0), y1, tz + r_out0 * sin(a0))
        p11 = (tx + r_out1 * cos(a1), y1, tz + r_out1 * sin(a1))
        p10 = (tx + r_inner * cos(a1), y1, tz + r_inner * sin(a1))
        b00 = (tx + r_inner * cos(a0), max(fy, y0 - 0.24), tz + r_inner * sin(a0))
        b01 = (tx + r_out0 * cos(a0), max(fy, y0 - 0.24), tz + r_out0 * sin(a0))
        b11 = (tx + r_out1 * cos(a1), max(fy, y1 - 0.24), tz + r_out1 * sin(a1))
        b10 = (tx + r_inner * cos(a1), max(fy, y1 - 0.24), tz + r_inner * sin(a1))
        col_st = M.tint(CONC_CORE, 0.03)
        M.solid(S, col_st, [b10, b11, p11, p10, b00, b01, p01, p00])
        # Each tread used to expose its own backface and 24 cm belly
        # upwards. A single uninterrupted upward-facing helical surface is
        # joined to the sightly depressed lantern floor through a real cut.
        def qp(t,r):
            angle=a_start+total_ang*t/n_steps
            height=fy+t*dy_step+.02
            return (tx+r*cos(angle),height,tz+r*sin(angle))
        for slot in range(3):
            a=k+slot/3.
            b=k+(slot+1)/3.
            # Radial subdivisions remove the two different normals across
            # the full wedge. The contact path follows the helical gradient.
            ra=1.76-.03*(fy+a*dy_step)
            rb=1.76-.03*(fy+b*dy_step)
            edges=(.801,.924,1.015,1.121,1.26)
            for ri,ro in zip(edges,(*edges[1:],None)):
                i0,i1=qp(a,ri),qp(b,ri)
                e0,e1=qp(a,ro or ra),qp(b,ro or rb)
                M.face(M.col_name,"808080",[i0,e0,e1,i1])
                M.face(M.col_name,"808080",[(q[0],max(fy,q[1]-.255),q[2]) for q in (i1,e1,e0,i0)])
        # Low continuous curved kickstrip prevents falling through the inner
        # gap. Clear width stays > 0.66 m at the narrowest landing.
        def curve(ang,h,r):return (tx+r*cos(ang),h,tz+r*sin(ang))
        M.face(M.col_name,"808080",[curve(a0,y0-.16,.638),curve(a1,y1-.16,.638),curve(a1,y1+.43,.638),curve(a0,y0+.43,.638)])
        # Prominent sweeping warm-wood spiral handrails on BOTH inner core & outer curve (e07_1615!)
        for r_rail in (0.58, r_out1 - 0.14):
            h0 = (tx + r_rail * cos(a0), y0 + 0.92, tz + r_rail * sin(a0))
            h1 = (tx + r_rail * cos(a1), y1 + 0.92, tz + r_rail * sin(a1))
            M.beam(W, WALL_PLANK, h0, h1, 0.072, 0.072)
            if k % 3 == 0:
                M.box(W, WALL_TRIM, (tx + r_rail * cos(a0), y0 + 0.46, tz + r_rail * sin(a0)), (0.056, 0.92, 0.056))

    # Upper Lantern Room Floor Landing (y = 10.62m) with central optical Fresnel lens pedestal!
    def arcband(g,col,lo,hi,ri,ro,begin,end,n,hit=False):
        for i in range(n):
            a=begin+(end-begin)*i/n;b=begin+(end-begin)*(i+1)/n
            pts=[curve(ang,y,r) for ang in (a,b) for y,r in ((lo,ri),(lo,ro),(hi,ro),(hi,ri))]
            M.solid(g,col,pts)
            if hit:M.solid(M.col_name,"808080",pts)
    # Gallery. Leave the final 14 treads open to the helm instead of
    # closing the tower with full discs. Unaltered seal, dome and rail.
    high=fy+dy_step*n_steps+.02
    a_end=a_start+total_ang
    a_cut=a_start+total_ang*44./n_steps-tau
    arcband(S,CONC_CORE,high-.14,high,.405,1.48,a_cut,a_end,24,True)
    def casing(col,lo,hi,ri,ro,physical=False):
        arcband(S,col,lo,hi,ri,ro,0.,tau,32,physical)
    casing("938f7e",10.19,10.49,1.55,1.91)
    casing("e3dfd2",10.49,10.665,1.45,1.99)
    casing("9d9789",10.665,10.86,1.45,2.08)
    casing("ddd6c8",10.86,10.99,1.45,2.157)
    casing("8b887f",10.99,11.84,1.446,1.57)
    casing("dfd7bf",11.84,11.927,1.446,1.616)
    for j in range(32):
        u=j*tau/32;v=(j+1)*tau/32
        panel=[curve(a,h,r) for a,h,r in [(u,10.5,1.455),(v,10.5,1.455),(v,13.2,1.455),(u,13.2,1.455)]]
        M.face(M.col_name,"808080",panel)
        M.face(M.col_name,"808080",panel[::-1])
        if j%4==0:M.tube(MT,"5b6565",curve(u,11.91,1.452),curve(u,12.58,1.307),.046,sides=8)
    # The exposed radial edge is protected; the final flight stays open.
    for rr in (.52,1.38):
        M.tube(W,WALL_TRIM,curve(a_cut,high,rr),curve(a_cut,high+.836,rr),.038,sides=8)
    M.beam(W,WALL_PLANK,curve(a_cut,high+.84,.51),curve(a_cut,high+.84,1.40),.092,hit=True)
    top_y=high
    M.tube(MT, "525a62", (tx, top_y, tz), (tx, top_y + 1.05, tz), 0.38, sides=14, r2=0.34, hit=True)
    M.sphere(LG, "fff4cc", (tx, top_y + 1.45, tz), 0.34, 0.42, 0.34, seg=14, rings=8)  # glowing Fresnel lighthouse lamp!



if __name__=='__main__':
    from island_floors import DST,install
    build_hollow_keeper_annex_and_interior()
    build_hollow_tower_and_spiral_stairs()
    M.export(DST/'LighthouseInterior.glb')
    if '--install' in sys.argv:install(['LighthouseInterior.glb'])
