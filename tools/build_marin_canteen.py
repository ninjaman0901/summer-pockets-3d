"""S-Tier Anime-Faithful Marin Canteen (まりん食堂) + Full Walk-In Dining Hall & Open Kitchen!
Grounded in Summer Pockets Anime EP01 (07:50, 07:55), EP04 (06:35), EP18 (04:45), EP26 (17:05, 17:25).
Placed at B02_Shop origin (-20.0, 4.25, 49.0), yaw = 90 (+Z faces RingRoad East; -X is left, +X is right).
Preserves clear walk threshold at local (-1.0, 0.0, 2.6) for verify_village.gd, AND opens double
sliding doors under 「まりん 食堂」 noren straight into the full walkable dining hall & kitchen!
Run from project root: python3 tools/build_marin_canteen.py
"""
from math import cos, pi, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from anime_mesh_lib import MeshBuilder, shade

M = MeshBuilder(seed=202612, col_name="CanteenSolids-colonly")

W = "TimberWood"
R = "KawaraRoof"
S = "Stonework"
MT = "MetalTrim"
GL = "WindowGlass"
LG = "LampGlow"
PL = "PlasterWall"
CL = "PaintedCloth"

PLASTER = "ddd6c6"
PLASTER_IN = "d2cfc4"
TIMBER = "422e23"
TIMBER_DARK = "322119"
WOOD_SIDING = "61402c"
WOOD_DARK = "482e20"
TABLE_HONEY = "be864c"
CUSHION_PURPLE = "5a3b7a"
FLOOR_CONC = "7c7c78"
TILE_BLUEGREY = "546272"
TILE_RIDGE = "8794a2"
NOREN_PLUM = "6d4266"
NOREN_TEXT = "f2ebde"
MAILBOX_RED = "be3a34"
CURB_GREY = "a6a194"
METAL_GREY = "5d646b"
IRON_DARK = "32363a"
GLASS_WARM = "d8d2bf"
SCOOTER_WHITE = "e8e4da"
SCOOTER_DARK = "3d2b23"
RED_CRT = "8a2e28"


def grid_window(cx, y0, y1, z, w, cols, rows, glow=True):
    h = y1 - y0
    cy = (y0 + y1) * 0.5
    M.box(LG if glow else GL, GLASS_WARM, (cx, cy, z - 0.018), (w - 0.04, h - 0.04, 0.024))
    M.box(W, TIMBER, (cx, y1 - 0.028, z + 0.012), (w + 0.04, 0.058, 0.062))
    M.box(W, TIMBER, (cx, y0 + 0.028, z + 0.012), (w + 0.04, 0.058, 0.062))
    M.box(W, TIMBER, (cx - w * 0.5, cy, z + 0.012), (0.058, h, 0.062))
    M.box(W, TIMBER, (cx + w * 0.5, cy, z + 0.012), (0.058, h, 0.062))
    for c in range(1, cols):
        xx = cx - w * 0.5 + c * (w / cols)
        M.box(W, TIMBER, (xx, cy, z + 0.008), (0.022, h - 0.05, 0.032))
    for r in range(1, rows):
        yy = y0 + r * (h / rows)
        M.box(W, TIMBER, (cx, yy, z + 0.008), (w - 0.05, 0.022, 0.032))


def noren_calligraphy():
    nz = 2.18
    rod_y = 2.40
    M.tube(W, WOOD_DARK, (-2.42, rod_y, nz), (0.42, rod_y, nz), 0.022, sides=9)
    for sx in (-2.28, 0.28):
        M.box(MT, IRON_DARK, (sx, rod_y, nz - 0.14), (0.036, 0.036, 0.30))
        M.tube(MT, IRON_DARK, (sx, rod_y, nz), (sx, rod_y, nz + 0.03), 0.032, sides=8)
    panel_w = 0.57
    xs = [-1.92, -1.305, -0.69, -0.075]
    for idx, px in enumerate(xs):
        ys = [2.38, 2.24, 2.09, 1.94, 1.80]  # bottom at 1.80m -> clear headroom walking underneath!
        dzs = [0.00, 0.014, 0.028, 0.022, 0.008]
        for s in range(4):
            y0, y1 = ys[s], ys[s + 1]
            d0, d1 = dzs[s] + 0.005 * (idx % 2), dzs[s + 1] + 0.005 * ((idx + 1) % 2)
            c0 = shade(NOREN_PLUM, 0.90 + 0.05 * (s % 2))
            c1 = shade(NOREN_PLUM, 0.96 - 0.03 * s)
            M.face(CL, NOREN_PLUM, [(px - panel_w * 0.5, y1, nz + d1), (px + panel_w * 0.5, y1, nz + d1), (px + panel_w * 0.5, y0, nz + d0), (px - panel_w * 0.5, y0, nz + d0)], vcols=[c1, c1, c0, c0])
            M.face(CL, shade(NOREN_PLUM, 0.78), [(px + panel_w * 0.5, y1, nz + d1 - 0.008), (px - panel_w * 0.5, y1, nz + d1 - 0.008), (px - panel_w * 0.5, y0, nz + d0 - 0.008), (px + panel_w * 0.5, y0, nz + d0 - 0.008)])
        for tx in (-0.20, 0.0, 0.20):
            M.box(CL, shade(NOREN_PLUM, 0.84), (px + tx, rod_y + 0.01, nz), (0.045, 0.072, 0.052))
        tz = nz + 0.035
        cy = 2.08
        if idx == 0:  # ま
            M.beam(CL, NOREN_TEXT, (px - 0.13, cy + 0.10, tz), (px + 0.13, cy + 0.11, tz), 0.028, 0.012)
            M.beam(CL, NOREN_TEXT, (px - 0.11, cy + 0.01, tz), (px + 0.11, cy + 0.02, tz), 0.028, 0.012)
            M.beam(CL, NOREN_TEXT, (px + 0.01, cy + 0.16, tz), (px + 0.01, cy - 0.11, tz), 0.030, 0.012)
            M.beam(CL, NOREN_TEXT, (px + 0.01, cy - 0.11, tz), (px - 0.08, cy - 0.13, tz), 0.026, 0.012)
            M.beam(CL, NOREN_TEXT, (px - 0.08, cy - 0.13, tz), (px + 0.10, cy - 0.12, tz), 0.026, 0.012)
        elif idx == 1:  # り
            M.beam(CL, NOREN_TEXT, (px - 0.08, cy + 0.12, tz), (px - 0.09, cy - 0.06, tz), 0.030, 0.012)
            M.beam(CL, NOREN_TEXT, (px + 0.07, cy + 0.14, tz), (px + 0.08, cy - 0.08, tz), 0.032, 0.012)
            M.beam(CL, NOREN_TEXT, (px + 0.08, cy - 0.08, tz), (px - 0.03, cy - 0.18, tz), 0.028, 0.012)
        elif idx == 2:  # ん
            M.beam(CL, NOREN_TEXT, (px + 0.04, cy + 0.15, tz), (px - 0.10, cy - 0.14, tz), 0.032, 0.012)
            M.beam(CL, NOREN_TEXT, (px - 0.04, cy - 0.01, tz), (px + 0.04, cy + 0.01, tz), 0.026, 0.012)
            M.beam(CL, NOREN_TEXT, (px + 0.04, cy + 0.01, tz), (px + 0.03, cy - 0.11, tz), 0.026, 0.012)
            M.beam(CL, NOREN_TEXT, (px + 0.03, cy - 0.11, tz), (px + 0.12, cy - 0.09, tz), 0.026, 0.012)
        else:  # 食堂
            M.box(CL, NOREN_TEXT, (px, cy + 0.08, tz), (0.14, 0.09, 0.01))
            M.box(CL, NOREN_PLUM, (px, cy + 0.08, tz + 0.004), (0.08, 0.045, 0.006))
            M.box(CL, NOREN_TEXT, (px, cy - 0.08, tz), (0.15, 0.09, 0.01))
            M.box(CL, NOREN_PLUM, (px, cy - 0.08, tz + 0.004), (0.08, 0.045, 0.006))


def build_super_cub_scooter(x, z, yaw=-0.18):
    co, si = cos(yaw), sin(yaw)

    def p(lx, ly, lz):
        return (x + lx * co - lz * si, ly, z + lx * si + lz * co)

    for wz in (-0.56, 0.56):
        M.tube(MT, "242629", p(-0.048, 0.28, wz), p(0.048, 0.28, wz), 0.275, sides=16)
        M.tube(MT, "aeb4ba", p(-0.052, 0.28, wz), p(0.052, 0.28, wz), 0.195, sides=14)
        M.tube(MT, "bfc5cb", p(-0.060, 0.28, wz), p(0.060, 0.28, wz), 0.055, sides=10)
    M.beam(MT, SCOOTER_DARK, p(0, 0.34, -0.56), p(0, 0.54, 0.16), 0.16, 0.20)
    M.beam(MT, SCOOTER_DARK, p(0, 0.52, -0.66), p(0, 0.64, -0.14), 0.22, 0.24)
    M.beam(MT, SCOOTER_DARK, p(0, 0.30, 0.56), p(0, 0.94, 0.38), 0.11, 0.12)
    M.beam(CL, SCOOTER_WHITE, p(-0.15, 0.25, 0.33), p(-0.19, 0.80, 0.42), 0.045, 0.23)
    M.beam(CL, SCOOTER_WHITE, p(0.15, 0.25, 0.33), p(0.19, 0.80, 0.42), 0.045, 0.23)
    M.beam(CL, SCOOTER_WHITE, p(0, 0.52, 0.41), p(0, 0.80, 0.45), 0.15, 0.06)
    M.beam(CL, SCOOTER_WHITE, p(0, 0.46, 0.50), p(0, 0.58, 0.72), 0.09, 0.17)
    M.beam(MT, SCOOTER_DARK, p(-0.32, 0.95, 0.36), p(0.32, 0.95, 0.36), 0.042, 0.042)
    M.sphere(LG, "fff5d6", p(0, 0.94, 0.46), 0.076, 0.076, 0.045, seg=10, rings=6)
    M.box(CL, "3a2d27", p(0, 0.74, -0.16), (0.28, 0.10, 0.44), yaw=yaw)
    M.box(MT, "b4bac0", p(0, 0.69, -0.56), (0.28, 0.045, 0.30), yaw=yaw)
    M.tube(MT, "adb3ba", p(0.14, 0.24, -0.02), p(0.15, 0.33, -0.70), 0.038, sides=9, r2=0.044)
    M.colbox((x, 0.55, z), (0.68, 1.12, 1.50), yaw=yaw)


def dining_table_and_chairs(tx, tz, seats=4):
    """Honey-wood canteen table with slatted royal-purple cushion chairs + condiments (e01_0755, e26_1705)."""
    fy = 0.04
    tw = 1.24 if seats == 4 else 0.78
    td = 0.78
    M.box(W, TABLE_HONEY, (tx, fy + 0.72, tz), (tw, 0.042, td), hit=True)
    for ox in (-tw * 0.42, tw * 0.42):
        for oz in (-td * 0.40, td * 0.40):
            M.box(W, shade(TABLE_HONEY, 0.76), (tx + ox, fy + 0.36, tz + oz), (0.048, 0.70, 0.048))
    # Tabletop condiment tray: chopstick box, soy sauce bottle & folded paper menu
    M.box(W, "593824", (tx - tw * 0.24, fy + 0.765, tz), (0.22, 0.055, 0.09))
    M.tube(MT, "2b221e", (tx - tw * 0.05, fy + 0.74, tz - 0.08), (tx - tw * 0.05, fy + 0.85, tz - 0.08), 0.026, sides=8, r2=0.016)
    M.tube(CL, "c8342e", (tx - tw * 0.05, fy + 0.85, tz - 0.08), (tx - tw * 0.05, fy + 0.88, tz - 0.08), 0.020, sides=8)
    M.box(CL, "f2ecd8", (tx + tw * 0.24, fy + 0.81, tz + 0.05), (0.11, 0.14, 0.03))

    offsets = [(-0.34, -0.54, 1), (0.34, -0.54, 1), (-0.34, 0.54, -1), (0.34, 0.54, -1)] if seats == 4 else [(0.0, -0.54, 1), (0.0, 0.54, -1)]
    for ox, oz, back_dir in offsets:
        cx, cz = tx + ox, tz + oz
        M.box(W, TIMBER, (cx, fy + 0.43, cz), (0.40, 0.036, 0.38))
        M.box(CL, CUSHION_PURPLE, (cx, fy + 0.465, cz), (0.36, 0.045, 0.34))  # iconic purple cushion!
        for lx in (-0.16, 0.16):
            for lz in (-0.15, 0.15):
                M.box(W, TIMBER_DARK, (cx + lx, fy + 0.22, cz + lz), (0.034, 0.42, 0.034))
        bz = cz - back_dir * 0.17
        for lx in (-0.16, 0.16):
            M.box(W, TIMBER, (cx + lx, fy + 0.66, bz), (0.034, 0.46, 0.034))
        for ry in (0.64, 0.82):
            M.box(W, TIMBER, (cx, fy + ry, bz), (0.36, 0.075, 0.024))


def build_canteen():
    """HOLLOW Walk-In Marin Canteen (X = -4.60..+4.60, Z = -4.60..+1.84, floor y = 0.04, ceiling y = 3.50)."""
    z_back = -4.60
    z_front = 1.84
    z_mid = (z_back + z_front) * 0.5  # -1.38
    depth = z_front - z_back          # 6.44m

    # 1. Exterior Concrete Apron, Drainage Gutter & Interior Matte-Grey Concrete Floor (walkable y=0.04!)
    M.box(S, "aba598", (0.2, 0.008, 3.65), (12.8, 0.020, 4.0))
    M.box(S, "999488", (6.62, 0.045, 1.85), (0.16, 0.09, 7.65))
    M.box(S, "999488", (-6.22, 0.045, 1.85), (0.16, 0.09, 7.65))
    M.box(S, "8d887d", (0.2, 0.010, 5.48), (12.8, 0.024, 0.36))
    for gx in (-3.6, -0.4, 3.2):
        M.box(MT, "464c52", (gx, 0.016, 5.48), (0.95, 0.014, 0.30))
        for k in range(7):
            M.box(MT, "2b2f33", (gx - 0.38 + k * 0.126, 0.024, 5.48), (0.022, 0.006, 0.26))
    # Interior concrete floor slab extending flush to door threshold (ZERO trip lip!)
    M.box(S, FLOOR_CONC, (0.0, 0.02, z_mid), (9.24, 0.042, depth + 0.08), hit=True)

    # 2. HOLLOW Exterior Walls (West x=-4.60, East x=+4.60, Rear z=-4.60, Front z=+1.84 with wide OPEN entrance!)
    wt = 0.16
    # West, East, Rear solid walls (lower cedar + upper plaster)
    M.box(PL, PLASTER, (-4.52, 1.86, z_mid), (wt, 3.64, depth), hit=True, bot_ao=0.88)
    M.box(PL, PLASTER, (4.52, 1.86, z_mid), (wt, 3.64, depth), hit=True, bot_ao=0.88)
    M.box(PL, PLASTER, (0.0, 1.86, z_back + wt * 0.5), (9.20, 3.64, wt), hit=True, bot_ao=0.88)
    # Interior pale off-white plaster liners & dark espresso wooden dado rail
    M.box(PL, PLASTER_IN, (-4.42, 2.15, z_mid), (0.04, 2.75, depth - 0.24))
    M.box(PL, PLASTER_IN, (4.42, 2.15, z_mid), (0.04, 2.75, depth - 0.24))
    M.box(PL, PLASTER_IN, (0.0, 2.15, z_back + 0.18), (8.88, 2.75, 0.04))
    M.box(W, TIMBER_DARK, (-4.41, 0.52, z_mid), (0.05, 0.96, depth - 0.24))
    M.box(W, TIMBER_DARK, (4.41, 0.52, z_mid), (0.05, 0.96, depth - 0.24))
    M.box(W, TIMBER_DARK, (0.0, 0.52, z_back + 0.19), (8.88, 0.96, 0.05))
    # Front wall sections (leaving x = -1.78..-0.22 WIDE OPEN 1.56m walk-in doorway under noren!)
    M.box(W, TIMBER_DARK, (-3.45, 1.32, z_front - 0.08), (2.30, 2.56, wt), hit=True)  # Left facade (-4.60..-2.30)
    M.box(W, TIMBER_DARK, (2.42, 1.32, z_front - 0.08), (4.36, 2.56, wt), hit=True)   # Right facade (+0.24..+4.60)
    M.box(PL, PLASTER, (0.0, 3.16, z_front - 0.08), (9.20, 1.04, wt), hit=True)       # Upper clerestory band
    # Exterior vertical cedar plank siding
    M.wood_planks(W, -4.60, z_front + 0.01, -2.30, z_front + 0.01, 0.06, 2.58, base_col=WOOD_SIDING, step=0.135, bot_ao=0.78, top_ao=0.88)
    M.wood_planks(W, 0.28, z_front, 1.50, z_front, 0.06, 2.58, base_col=WOOD_DARK, step=0.135, bot_ao=0.74, top_ao=0.84)
    M.wood_planks(W, 1.50, z_front + 0.01, 4.60, z_front + 0.01, 0.06, 1.25, base_col=WOOD_SIDING, step=0.135, bot_ao=0.78, top_ao=0.92)
    M.wood_planks(W, 4.15, z_front + 0.01, 4.60, z_front + 0.01, 1.25, 2.58, base_col=WOOD_SIDING, step=0.135, bot_ao=0.86, top_ao=0.88)
    M.wood_planks(W, -4.61, z_back, -4.61, z_front, 0.06, 2.58, base_col=WOOD_SIDING, step=0.145)
    M.wood_planks(W, 4.61, z_back, 4.61, z_front, 0.06, 2.58, base_col=WOOD_SIDING, step=0.145)

    for px in (-4.60, 4.60):
        M.box(W, TIMBER, (px, 1.92, z_front + 0.02), (0.15, 3.68, 0.15), bot_ao=0.80)
    for px in (-2.30, 0.28, 1.48):
        M.box(W, TIMBER, (px, 1.34, z_front + 0.02), (0.14, 2.52, 0.14), hit=True, bot_ao=0.80)
    for yy in (2.56, 2.86, 3.55):
        M.box(W, TIMBER, (0.0, yy, z_front + 0.03), (9.36, 0.11, 0.15))

    # 3 + 3 clerestory transom windows + right facade grid window
    M.box(W, TIMBER, (-0.10, 3.20, z_front + 0.03), (0.16, 0.68, 0.08))
    for wx in (-2.80, -1.90, -1.00, 0.80, 1.70, 2.60):
        M.box(LG, GLASS_WARM, (wx, 3.20, z_front + 0.01), (0.80, 0.56, 0.04))
        M.box(W, TIMBER, (wx - 0.43, 3.20, z_front + 0.03), (0.05, 0.64, 0.06))
        M.box(W, TIMBER, (wx + 0.43, 3.20, z_front + 0.03), (0.05, 0.64, 0.06))
        M.box(W, TIMBER, (wx, 3.20, z_front + 0.028), (0.024, 0.56, 0.024))
    grid_window(2.84, 1.24, 2.34, z_front, 2.56, cols=10, rows=5, glow=True)
    M.box(W, TIMBER, (2.84, 1.21, z_front + 0.05), (2.68, 0.08, 0.14))

    # OPEN Sliding Double Entrance Doors parted cleanly to outer edges (-2.05 and +0.05) -> 1.54m wide entry!
    M.box(MT, "8e9296", (-1.00, 0.042, z_front + 0.02), (2.56, 0.018, 0.09))
    for door_cx in (-2.05, 0.05):
        M.box(W, M.tint(WOOD_SIDING, 0.05), (door_cx, 0.52, z_front - 0.02), (0.48, 0.82, 0.05), hit=True)
        grid_window(door_cx, 0.96, 2.40, z_front - 0.02, 0.48, cols=2, rows=6, glow=True)

    # Front lean-to hisashi awning + Main Kawara Gable Roof spanning full 6.44m depth!
    M.fluted_sloped_sheet(MT, (-4.82, 2.86, 1.83), (4.82, 2.86, 1.83), (-4.82, 2.48, 2.98), (4.82, 2.48, 2.98), col="596674", pitch=0.10, amp=0.012)
    M.face(W, shade(WOOD_DARK, 0.80), [(-4.80, 2.44, 2.96), (4.80, 2.44, 2.96), (4.80, 2.81, 1.84), (-4.80, 2.81, 1.84)])
    for i in range(25):
        xx = -4.72 + i * (9.44 / 24.0)
        M.beam(W, M.tint(TIMBER, 0.08), (xx, 2.79, 1.84), (xx, 2.42, 2.94), 0.044, 0.056)
    M.box(W, TIMBER, (0.0, 2.45, 2.97), (9.68, 0.095, 0.085))
    M.tube(MT, METAL_GREY, (-4.84, 2.41, 3.03), (4.84, 2.41, 3.03), 0.036, sides=8)
    for sx in (-4.68, 4.68):
        M.beam(MT, METAL_GREY, (sx, 2.41, 3.00), (sx, 2.18, 1.94), 0.036)
        M.tube(MT, METAL_GREY, (sx, 2.18, 1.94), (sx, 0.05, 1.94), 0.028, sides=7)
    for end_x, sgn in ((-4.6, -1), (4.6, 1)):
        pts = [(end_x, 3.65, z_back), (end_x, 3.65, z_front), (end_x, 3.65 + 2.05, z_mid)]
        M.face(PL, PLASTER, pts if sgn > 0 else pts[::-1])
    M.kawara_roof_stier(
        R, W, 0.0, 3.65, z_mid,
        span_along_ridge=9.36, span_across=depth + 0.10, rise=2.08, ridge_axis="x",
        tile_color=TILE_BLUEGREY, ridge_color=TILE_RIDGE, eave_wood=TIMBER,
        pitch_overhang=0.54, gable_overhang=0.42, tile_pitch=0.22, rafter_pitch=0.44,
    )

    # =========================================================================
    # 3. WALKABLE DINING HALL & OPEN KITCHEN INTERIOR (E01 07:55, E04 06:35, E26 17:05)
    # =========================================================================
    # Exposed dark-espresso timber beam ceiling (y = 3.44) + 5 hanging white conical pendant lamps!
    M.box(PL, "d8d4c8", (0.0, 3.50, z_mid), (9.00, 0.08, depth - 0.16))
    for bx in (-3.2, -1.6, 0.0, 1.6, 3.2):
        M.box(W, TIMBER_DARK, (bx, 3.42, z_mid), (0.11, 0.14, depth - 0.20))
    for bz in (-3.4, -1.6, 0.2):
        M.box(W, TIMBER_DARK, (0.0, 3.42, bz), (8.90, 0.14, 0.11))
    for lx_p, lz_p in ((-2.20, -1.80), (0.65, -2.50), (0.65, -0.30), (3.15, -2.50), (3.15, -0.30)):
        M.tube(MT, "2b2e30", (lx_p, 3.44, lz_p), (lx_p, 2.74, lz_p), 0.008, sides=6)
        M.tube(CL, "edeae0", (lx_p, 2.74, lz_p), (lx_p, 2.62, lz_p), 0.045, sides=12, r2=0.21)  # white enamel cone
        M.sphere(LG, "fff5d6", (lx_p, 2.60, lz_p), 0.065, 0.072, 0.065, seg=10, rings=6)

    # Center 3 x 4-seat Dining Tables (clear of entry walk aisle at x=-1.0, z=0.6..1.8!)
    dining_table_and_chairs(0.70, -3.25, seats=4)
    dining_table_and_chairs(0.70, -1.25, seats=4)
    dining_table_and_chairs(1.30, 0.52, seats=4)
    # Right window row 3 x 2-seat Dining Tables
    dining_table_and_chairs(3.45, -3.25, seats=2)
    dining_table_and_chairs(3.45, -1.25, seats=2)
    dining_table_and_chairs(3.45, 0.45, seats=2)

    # Tall Cream Standing Floor AC Unit at front-right corner (e26_1705!)
    M.box(PL, "e6e2d4", (4.12, 1.09, 1.38), (0.42, 2.10, 0.62), hit=True)
    M.box(MT, "42464a", (3.90, 1.78, 1.38), (0.03, 0.36, 0.48))  # louver vent
    M.box(MT, "52565a", (3.90, 0.56, 1.38), (0.03, 0.46, 0.48))

    # Left Service Counter + 3 Chrome/Black-Vinyl Swivel Stools + Cash Register + Calico Maneki-Neko + Red CRT TV!
    # Counter runs at x = -2.25, z = -3.85..+0.40 (leaves wide walk aisle x = -1.75..-0.40 straight down hall!)
    M.box(W, WOOD_DARK, (-2.38, 0.50, -1.72), (0.56, 0.92, 4.25), hit=True)
    M.box(W, TABLE_HONEY, (-2.32, 0.98, -1.72), (0.68, 0.055, 4.35), hit=True)
    M.box(W, TIMBER_DARK, (-2.05, 1.06, -1.72), (0.08, 0.14, 4.25))  # raised counter rail
    # 3 chrome-base swivel stools with glossy black vinyl seats
    for sz_s in (-2.90, -1.75, -0.60):
        M.tube(MT, "c2c7cc", (-1.62, 0.04, sz_s), (-1.62, 0.62, sz_s), 0.032, sides=10)
        M.tube(MT, "aeb4ba", (-1.62, 0.04, sz_s), (-1.62, 0.08, sz_s), 0.17, sides=12)
        M.tube(CL, "242629", (-1.62, 0.62, sz_s), (-1.62, 0.70, sz_s), 0.17, sides=12)
    # Vintage Cream Cash Register & Calico Maneki-Neko (招き猫) at front counter end (z = +0.10)!
    M.box(PL, "e6dfc8", (-2.34, 1.14, 0.12), (0.34, 0.26, 0.36))
    M.box(MT, "383c40", (-2.18, 1.18, 0.12), (0.04, 0.12, 0.28))
    # Sculpted Maneki-Neko (white body, red collar, gold koban, raised paw!)
    M.sphere(CL, "f5f2ea", (-2.26, 1.10, -0.34), 0.075, 0.095, 0.075, seg=10, rings=6)
    M.sphere(CL, "f5f2ea", (-2.26, 1.21, -0.34), 0.062, 0.058, 0.062, seg=10, rings=6)
    M.tube(CL, "c82824", (-2.26, 1.15, -0.34), (-2.26, 1.17, -0.34), 0.064, sides=10)  # red collar
    M.sphere(MT, "cfa649", (-2.19, 1.11, -0.34), 0.025, 0.036, 0.015, seg=8, rings=4)  # gold koban coin
    M.tube(CL, "f5f2ea", (-2.24, 1.14, -0.28), (-2.22, 1.26, -0.27), 0.022, sides=6)   # raised beckoning paw!
    # Stainless cold water dispenser
    M.box(MT, "c8ced4", (-2.38, 1.24, -3.45), (0.34, 0.48, 0.34))
    M.box(GL, "6ca0b4", (-2.38, 1.56, -3.45), (0.28, 0.24, 0.28))

    # Open Kitchen Behind Counter (x = -4.35..-2.75, z = -4.35..+0.40):
    # Stainless prep bench & double sink
    M.box(MT, "b4bcc2", (-3.95, 0.46, -1.90), (0.76, 0.84, 4.40), hit=True)
    M.box(MT, "ccd2d8", (-3.95, 0.90, -1.90), (0.80, 0.04, 4.46))
    # Brushed Stainless-Steel Commercial Exhaust Hood + Wall-Mounted Stainless Utensil Rail & Hanging Skillets (ZERO floating bars!)
    M.box(MT, "b6bec4", (-3.92, 2.38, -2.55), (0.84, 0.56, 2.15))
    M.box(MT, "98a0a6", (-3.92, 2.98, -2.55), (0.48, 0.72, 0.58))
    M.tube(MT, "cfd5da", (-4.35, 1.96, -3.50), (-4.35, 1.96, -1.75), 0.016, sides=8)  # horizontal wall utensil rail!
    for sz_p in (-3.25, -2.85, -2.45, -2.05):
        M.box(MT, "8e949a", (-4.38, 1.96, sz_p), (0.06, 0.03, 0.03))                  # wall bracket
        M.tube(MT, "2b2d30", (-4.34, 1.96, sz_p), (-4.34, 1.70, sz_p), 0.012, sides=6)
        M.tube(MT, "383c40", (-4.32, 1.58, sz_p), (-4.36, 1.58, sz_p), 0.13, sides=10)  # hanging skillet flat against wall!
    # Rear dining wall framed retro island summer calendar poster (sky, golden sun, island & date grid!) + beverage cooler
    M.box(W, TIMBER_DARK, (2.45, 2.05, z_back + 0.205), (0.68, 0.92, 0.022))
    M.box(CL, "f2eee2", (2.45, 2.05, z_back + 0.218), (0.62, 0.86, 0.012))
    M.box(CL, "4a96c8", (2.45, 2.26, z_back + 0.226), (0.56, 0.36, 0.008))  # summer sky
    M.box(CL, "2b6a94", (2.45, 2.13, z_back + 0.228), (0.56, 0.10, 0.008))  # deep sea horizon
    M.sphere(CL, "f5d25c", (2.60, 2.34, z_back + 0.230), 0.065, 0.065, 0.006, seg=10, rings=4)  # sun
    M.face(CL, "4d8248", [(2.22, 2.17, z_back + 0.230), (2.38, 2.30, z_back + 0.230), (2.54, 2.17, z_back + 0.230)])  # green island!
    for r_cal in range(4):
        M.box(CL, "66625c", (2.45, 1.98 - r_cal * 0.08, z_back + 0.226), (0.50, 0.018, 0.006))  # calendar date rows!
    M.box(MT, "e4e6de", (3.85, 0.98, z_back + 0.52), (0.76, 1.88, 0.62), hit=True)
    M.box(GL, "8fb8c8", (3.85, 1.02, z_back + 0.84), (0.64, 1.24, 0.02))
    # White microwave + open kitchen dish shelves with stacked bowls & lime-green pitchers!
    M.box(PL, "eceae2", (-3.98, 1.08, -0.45), (0.38, 0.30, 0.48))
    M.box(GL, "2c3034", (-3.78, 1.08, -0.49), (0.02, 0.20, 0.32))
    for yy_sh in (1.42, 1.84):
        M.box(W, WOOD_SIDING, (-4.18, yy_sh, -0.55), (0.34, 0.04, 1.45))
        for b_i in range(4):
            M.tube(PL, "f2efe6", (-4.14, yy_sh + 0.02, -1.05 + b_i * 0.28), (-4.14, yy_sh + 0.14, -1.05 + b_i * 0.28), 0.085, sides=10, r2=0.10)
        M.tube(CL, "8cc44a", (-4.14, yy_sh + 0.02, 0.02), (-4.14, yy_sh + 0.24, 0.02), 0.06, sides=9, r2=0.05)  # lime-green pitcher!
    # Iconic High-Shelf Red CRT Television (e01_0755 & e26_1725!) + Wall Menu Strips!
    M.box(W, TIMBER, (-4.05, 2.18, 0.95), (0.58, 0.05, 0.72))
    M.box(CL, RED_CRT, (-4.02, 2.46, 0.95), (0.44, 0.48, 0.56))
    M.box(GL, "2c353c", (-3.79, 2.47, 0.95), (0.02, 0.35, 0.42))
    # Rear wall hanging wooden menu boards (品書き)
    for i in range(6):
        M.box(W, "e4d4b0", (-0.85 + i * 0.34, 2.24, z_back + 0.22), (0.22, 0.68, 0.025))

    # =========================================================================
    # 4. EXTERIOR PROPS (Noren, Mailbox, A-Frame Chalkboard, Potted Plants, Super Cub!)
    # =========================================================================
    noren_calligraphy()
    M.box(CL, MAILBOX_RED, (-2.68, 1.48, 1.97), (0.36, 0.26, 0.14))
    M.box(CL, shade(MAILBOX_RED, 0.80), (-2.68, 1.59, 2.02), (0.39, 0.045, 0.11))
    M.box(MT, IRON_DARK, (-2.68, 1.54, 2.042), (0.24, 0.025, 0.01))
    M.tube(S, "c4c0b4", (-2.92, 0.02, 2.22), (-2.92, 0.42, 2.22), 0.14, sides=10, r2=0.19, hit=True)
    M.tube(S, "b06642", (-2.48, 0.02, 2.24), (-2.48, 0.25, 2.24), 0.10, sides=10, r2=0.13)
    ax, az, ayaw = -3.65, 2.48, 0.28
    M.box(W, WOOD_DARK, (ax, 0.48, az), (0.58, 0.92, 0.06), yaw=ayaw, hit=True)
    M.box(CL, "282c2f", (ax, 0.52, az), (0.48, 0.64, 0.074), yaw=ayaw)
    M.box(W, WOOD_DARK, (ax - 0.10, 0.46, az - 0.34), (0.54, 0.88, 0.05), yaw=ayaw)
    M.box(W, "8a6242", (-4.38, 0.46, 2.48), (0.70, 0.72, 0.70), hit=True)
    M.tube(W, "593f2e", (-4.38, 0.78, 2.48), (-4.38, 1.25, 2.48), 0.055, sides=7, r2=0.035)
    build_super_cub_scooter(3.25, 2.80, yaw=-0.16)


def main():
    build_canteen()
    out = Path(__file__).resolve().parents[1] / "assets/village/MarinCanteen.glb"
    M.export(out)


if __name__ == "__main__":
    main()
