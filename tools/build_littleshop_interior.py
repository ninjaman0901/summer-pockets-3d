"""S-Tier Walkable LittleShop / Dagashiya Interior (粗点心店 / 海堤小卖铺).
Grounded in Summer Pockets Anime EP02 (12:15) & EP11 (10:25).

Mounted at (0, 0, 0) as a child of LittleShop (world (-471, 3.2, -303), rotation.y = PI).
Fits cleanly inside the hollowed LittleShop building shell (x = 3.28..9.20, z = -5.72..+0.02,
floor y = 0.07m, ceiling y = 3.12m) with front entrance opening at x = 5.42..7.16, z = +0.05!
Features:
- Front Dagashiya candy shop: ★BEER glass beverage cooler, turquoise hand-crank shaved-ice machine,
  wooden counter with glass candy jars, tiered dagashi snack display racks, honey-orange wood walls,
  and colorful hanging festival bunting!
- Raised back 4.5-tatami living room: low chabudai + 4 plum zabuton, mizuya-dansu cupboard, retro CRT TV!
Run from project root: python3 tools/build_littleshop_interior.py
"""
from math import cos, pi, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from anime_mesh_lib import MeshBuilder, shade

BASE = Path(__file__).resolve().parents[1]
M = MeshBuilder(seed=202602, col_name="LittleShopInteriorSolids-colonly")

W = "TimberWood"
R = "KawaraRoof"
S = "Stonework"
MT = "MetalTrim"
GL = "WindowGlass"
LG = "LampGlow"
PL = "PlasterWall"
CL = "PaintedCloth"

FLOOR_CONC = "8e8b82"
PANEL_HONEY = "b67e46"     # Warm honey-orange wood paneling (e02_1215)
WOOD_DARK = "4e3426"
COUNTER_WOOD = "8a5e3c"
TATAMI_GOLD = "c8c690"
TATAMI_EDGE = "2f4a36"
ZABUTON_PLUM = "6a4066"
SHAVED_ICE_TEAL = "32989e" # Iconic turquoise cast-iron shaved-ice machine (e02_1215!)
COOLER_WHITE = "e8e6de"
BEER_RED = "c4342e"


def build_interior():
    """Local footprint: x in [3.34..9.14] (w=5.80m), z in [-5.66..-0.06] (d=5.60m), floor y=0.07m."""
    x0, x1 = 3.34, 9.14
    z0, z1 = -5.66, -0.06
    cx, cz = (x0 + x1) * 0.5, (z0 + z1) * 0.5  # 6.24, -2.86
    fy = 0.07
    cy = 3.08

    # 1. Shop concrete floor (front half z=-2.80..-0.06) + warm honey-orange vertical paneled inner walls & ceiling!
    M.box(S, FLOOR_CONC, (cx, fy - 0.03, -1.43), (x1 - x0, 0.065, 2.76), hit=True)
    M.box(PL, "dfd9c8", (cx, cy, cz), (x1 - x0, 0.06, z1 - z0))
    for bx in (4.5, 6.24, 8.0):
        M.box(W, WOOD_DARK, (bx, cy - 0.06, cz), (0.09, 0.10, z1 - z0))
    # Interior warm honey-orange wood paneling along West (x0), East (x1) & Back (z0) walls
    M.wood_planks(W, x0 + 0.04, z0 + 0.04, x0 + 0.04, z1 - 0.04, fy, cy - 0.04, base_col=PANEL_HONEY, step=0.16, thick=0.025)
    M.wood_planks(W, x1 - 0.04, z0 + 0.04, x1 - 0.04, z1 - 0.04, fy, cy - 0.04, base_col=PANEL_HONEY, step=0.16, thick=0.025)
    M.wood_planks(W, x0 + 0.04, z0 + 0.04, x1 - 0.04, z0 + 0.04, fy, cy - 0.04, base_col=PANEL_HONEY, step=0.16, thick=0.025)

    # Overhead hanging conical shop lamp & colorful triangle festival bunting (e02_1215!)
    for lx in (5.2, 7.3):
        M.tube(MT, "2b2e30", (lx, cy, -1.50), (lx, 2.56, -1.50), 0.008, sides=6)
        M.tube(CL, "edeae0", (lx, 2.56, -1.50), (lx, 2.46, -1.50), 0.04, sides=10, r2=0.18)
        M.sphere(LG, "fff4d2", (lx, 2.44, -1.50), 0.06, 0.065, 0.06, seg=8, rings=5)
    bunt_cols = ("d9423a", "e8be3e", "3e88c2", "52a656", "e27436", "8c56a4")
    M.tube(CL, "dcd8cc", (3.50, 2.68, -0.75), (8.98, 2.68, -0.75), 0.006, sides=4)
    for k in range(15):
        bx_f = 3.72 + k * 0.36
        M.face(CL, bunt_cols[k % len(bunt_cols)], [
            (bx_f - 0.11, 2.68, -0.75), (bx_f + 0.11, 2.68, -0.75), (bx_f, 2.44, -0.75),
        ])
        M.face(CL, bunt_cols[k % len(bunt_cols)], [
            (bx_f + 0.11, 2.68, -0.75), (bx_f - 0.11, 2.68, -0.75), (bx_f, 2.44, -0.75),
        ])

    # 2. FRONT CANDY SHOP (駄菓子屋, z = -2.75..-0.15, clear entrance aisle at x = 5.45..7.15!)
    # Left Wooden Shop Counter (x = 3.75..5.30, z = -2.20) + Turquoise Hand-Crank Shaved-Ice Machine (かき氷機)!
    M.box(W, COUNTER_WOOD, (4.48, fy + 0.44, -2.18), (1.76, 0.86, 0.68), hit=True)
    M.box(W, shade(COUNTER_WOOD, 1.12), (4.48, fy + 0.89, -2.18), (1.84, 0.045, 0.74))
    # Iconic Turquoise Cast-Iron Shaved-Ice Machine (e02_1215!)
    ix, iz = 4.92, -2.14
    M.box(MT, SHAVED_ICE_TEAL, (ix, fy + 0.94, iz), (0.30, 0.06, 0.32))
    M.tube(MT, SHAVED_ICE_TEAL, (ix, fy + 0.96, iz - 0.10), (ix, fy + 1.48, iz - 0.10), 0.035, sides=8)
    M.box(MT, SHAVED_ICE_TEAL, (ix, fy + 1.48, iz), (0.28, 0.06, 0.28))
    M.box(GL, "d8eff6", (ix, fy + 1.24, iz + 0.02), (0.16, 0.18, 0.16))  # crystal ice block!
    # Cast-iron hand crank flywheel on side
    for k in range(12):
        a0, a1 = tau * k / 12.0, tau * (k + 1) / 12.0
        M.tube(MT, SHAVED_ICE_TEAL, (ix + 0.16, fy + 1.32 + sin(a0) * 0.13, iz + cos(a0) * 0.13), (ix + 0.16, fy + 1.32 + sin(a1) * 0.13, iz + cos(a1) * 0.13), 0.012, sides=5)
    # 3 colorful kakigori syrup bottles (strawberry red, melon green, blue Hawaii) + glass candy jars!
    for idx_s, (sx_b, col_s) in enumerate(((4.20, "d6323a"), (4.36, "3ea84e"), (4.52, "3292d4"))):
        M.tube(CL, col_s, (sx_b, fy + 0.91, -2.12), (sx_b, fy + 1.12, -2.12), 0.036, sides=8, r2=0.026)
        M.tube(CL, "f2efe6", (sx_b, fy + 1.12, -2.12), (sx_b, fy + 1.17, -2.12), 0.018, sides=8)
    for gx_j in (3.78, 4.00):
        M.tube(GL, "b2ccd6", (gx_j, fy + 0.92, -2.10), (gx_j, fy + 1.18, -2.10), 0.085, sides=10)
        M.tube(MT, "c8463e", (gx_j, fy + 1.18, -2.10), (gx_j, fy + 1.22, -2.10), 0.09, sides=10)

    # Low Tiered Wooden Dagashi Candy & Snack Display Shelves along Left & Right Walls!
    snack_cols = ("e24b44", "ecc440", "4a96d2", "58b058", "e68636", "c46aa8", "f2ece0")
    # West wall candy rack (x = 3.68, z = -1.35..-0.30)
    M.box(W, COUNTER_WOOD, (3.62, fy + 0.56, -0.85), (0.44, 1.12, 1.28), hit=True)
    for tier in range(3):
        ty = fy + 0.24 + tier * 0.34
        for s_i in range(6):
            M.box(CL, snack_cols[(tier * 3 + s_i) % len(snack_cols)], (3.76, ty + 0.09, -1.36 + s_i * 0.20), (0.20, 0.16, 0.15))

    # East Wall Iconic ★BEER Glass-Front Beverage Cooler (x = 8.68, z = -1.65, e02_1215!)
    cx_b, cz_b = 8.68, -1.68
    M.box(MT, COOLER_WHITE, (cx_b, fy + 0.98, cz_b), (0.66, 1.94, 0.86), hit=True)
    M.box(CL, BEER_RED, (cx_b - 0.335, fy + 1.76, cz_b), (0.02, 0.28, 0.78))  # red header sign band
    M.box(GL, "8cb4c4", (cx_b - 0.33, fy + 0.96, cz_b), (0.02, 1.26, 0.74))   # glass fridge door
    # Visible colorful rows of bottles glowing inside beverage cooler
    for shelf_y in (0.52, 0.88, 1.24):
        for bi in range(5):
            M.tube(CL, snack_cols[bi % 5], (cx_b - 0.22, fy + shelf_y, cz_b - 0.26 + bi * 0.13), (cx_b - 0.22, fy + shelf_y + 0.22, cz_b - 0.26 + bi * 0.13), 0.032, sides=8)
    # Right candy display shelves beside cooler (x = 8.68, z = -0.62)
    M.box(W, COUNTER_WOOD, (8.68, fy + 0.52, -0.62), (0.52, 1.04, 0.96), hit=True)
    for tier in range(3):
        ty = fy + 0.20 + tier * 0.32
        for s_i in range(4):
            M.box(CL, snack_cols[(tier + s_i + 2) % len(snack_cols)], (8.56, ty + 0.08, -0.96 + s_i * 0.22), (0.22, 0.15, 0.16))

    # Richly stocked wall-mounted Dagashiya candy shelves + hanging snack strips along left & right walls!
    for w_x, w_sgn in ((3.56, 1), (8.92, -1)):
        for sy_w in (1.38, 1.82):
            M.box(W, COUNTER_WOOD, (w_x, fy + sy_w, -1.05), (0.28, 0.04, 1.85))
            for k in range(8):
                M.box(CL, snack_cols[(k + int(sy_w * 5)) % len(snack_cols)], (w_x + w_sgn * 0.02, fy + sy_w + 0.11, -1.82 + k * 0.22), (0.18, 0.18, 0.15))
    # Retro framed wall posters (かき氷 & ラムネ) enriching upper walls
    M.box(CL, "e8f2f8", (3.39, fy + 2.28, -2.18), (0.02, 0.62, 0.44))
    M.box(CL, "d8342e", (3.405, fy + 2.38, -2.18), (0.01, 0.16, 0.34))
    M.box(CL, "f4ebd2", (8.94, fy + 2.28, -0.82), (0.02, 0.58, 0.42))
    M.box(CL, "3b7ab2", (8.925, fy + 2.36, -0.82), (0.01, 0.14, 0.30))

    # 3. RAISED BACK 4.5-TATAMI LIVING ROOM (z = -5.60..-2.82, y = 0.42m, flush 2-step stair snapped directly into riser!)
    ry = 0.42
    M.box(W, WOOD_DARK, (cx, (fy + ry) * 0.5, -4.22), (x1 - x0 - 0.04, ry - fy, 2.78), hit=True)
    # 2 flush solid wooden steps meeting riser at z=-2.83 seamlessly (ZERO detached gap!)
    M.box(W, COUNTER_WOOD, (6.35, fy + 0.08, -2.52), (1.62, 0.16, 0.30))
    M.box(W, COUNTER_WOOD, (6.35, fy + 0.16, -2.74), (1.62, 0.32, 0.24))
    vs_step = [
        (5.55, fy, -2.84), (7.15, fy, -2.84), (7.15, ry + 0.015, -2.84), (5.55, ry + 0.015, -2.84),
        (5.55, fy, -2.36), (7.15, fy, -2.36), (7.15, fy + 0.02, -2.36), (5.55, fy + 0.02, -2.36),
    ]
    M.solid(M.col_name, "808080", vs_step)

    # 4.5 Tatami Mats covering raised back room (x = 3.44..9.04, z = -5.56..-2.86)
    for col in range(3):
        for row in range(2):
            tx = 4.38 + col * 1.86
            tz = -4.90 + row * 1.34
            M.box(CL, M.tint(TATAMI_GOLD, 0.03), (tx, ry + 0.016, tz), (1.82, 0.03, 1.30))
            M.box(CL, TATAMI_EDGE, (tx, ry + 0.018, tz - 0.63), (1.84, 0.032, 0.042))
            M.box(CL, TATAMI_EDGE, (tx, ry + 0.018, tz + 0.63), (1.84, 0.032, 0.042))

    # Low Round/Rectangular Chabudai + 4 Plum Zabuton Cushions (e02_1215!)
    M.box(W, "6a3e28", (6.24, ry + 0.34, -4.18), (1.18, 0.042, 0.82), hit=True)
    for ox in (-0.48, 0.48):
        for oz in (-0.32, 0.32):
            M.box(W, WOOD_DARK, (6.24 + ox, ry + 0.17, -4.18 + oz), (0.045, 0.34, 0.045))
    for zx, zz in ((5.85, -3.52), (6.62, -3.52), (5.85, -4.84), (6.62, -4.84)):
        M.sphere(CL, ZABUTON_PLUM, (zx, ry + 0.06, zz), 0.25, 0.042, 0.25, seg=10, rings=5)

    # Detailed Stocked Mizuya-Dansu Cupboard (水屋箪笥) with bowls, teapots & colorful candy jars PROUDLY in front of recess!
    M.box(W, "523424", (4.55, ry + 0.88, -5.28), (1.58, 1.72, 0.48), hit=True)
    M.box(W, "3a2418", (4.55, ry + 1.24, -5.06), (1.42, 0.72, 0.06))
    for sh_m in (1.02, 1.34):
        M.box(W, COUNTER_WOOD, (4.55, ry + sh_m, -4.96), (1.42, 0.035, 0.26))
        for k in range(5):
            M.tube(CL, snack_cols[(k + int(sh_m * 4)) % len(snack_cols)], (3.98 + k * 0.28, ry + sh_m + 0.02, -4.94), (3.98 + k * 0.28, ry + sh_m + 0.22, -4.94), 0.072, sides=10)
            M.tube(MT, "d8d4c8", (3.98 + k * 0.28, ry + sh_m + 0.22, -4.94), (3.98 + k * 0.28, ry + sh_m + 0.25, -4.94), 0.076, sides=10)
    for dx_d in (-0.38, 0.38):
        M.box(W, "68422c", (4.55 + dx_d, ry + 0.44, -5.01), (0.66, 0.62, 0.03))
        M.box(MT, "2b2e30", (4.55 + dx_d, ry + 0.48, -4.99), (0.12, 0.035, 0.02))
    # Retro wooden-cabinet rotary-dial CRT TV (e11_1025!)
    M.box(W, "623e28", (8.18, ry + 0.32, -5.12), (0.72, 0.62, 0.48), hit=True)
    M.box(W, "4c2f1e", (8.18, ry + 0.86, -5.12), (0.62, 0.48, 0.42))
    M.box(GL, "2c353c", (8.12, ry + 0.88, -4.90), (0.42, 0.34, 0.02))
    M.tube(MT, "c4cacf", (8.40, ry + 0.96, -4.90), (8.40, ry + 0.96, -4.87), 0.026, sides=8)  # rotary channel dial!
    M.tube(MT, "c4cacf", (8.40, ry + 0.84, -4.90), (8.40, ry + 0.84, -4.87), 0.022, sides=8)


def main():
    build_interior()
    out = BASE / "assets/village/LittleShopInterior.glb"
    M.export(out)


if __name__ == "__main__":
    main()
