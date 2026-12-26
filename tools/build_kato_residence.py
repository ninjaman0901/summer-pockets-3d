"""S-Tier Anime-Faithful Kato Residence + Walk-In Main House (Living Room, Rear Butsuma/Dining,
Hairi's 6-Tatami Bedroom) + Walk-In Two-Story Storehouse (Kura / 土蔵).

Grounded in Summer Pockets Anime EP01 (04:30, 05:38, 05:45), EP03 (03:10), EP04 (17:35, 18:35),
EP17 (05:12), EP18 (04:15, 12:55), EP26 (12:35, 16:55).
Origin matches A02_Kato in main_island.gd: (-329.0, 4.2, 44.0), yaw = 0.
+X faces RingRoad (East); walk test enters from (+6.0, +2.1) -> (+2.5, +4.0) through kabukimon gate,
climbs kutsunugi-ishi onto engawa, and walks RIGHT INSIDE Main House AND Kura!
Run from project root: python3 tools/build_kato_residence.py
"""
from math import cos, pi, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from anime_mesh_lib import MeshBuilder, shade

M = MeshBuilder(seed=202611, col_name="KatoSolids-colonly")

W = "TimberWood"     # 0: timber, cedar siding, engawa, fence, furniture
R = "KawaraRoof"     # 1: glazed clay kawara roof tiles
S = "Stonework"      # 2: nojura-zumi ishigaki, plinths, paving, toro, tobi-ishi
MT = "MetalTrim"     # 3: gutters, pipe straps, iron fittings, grates, mailbox
GL = "WindowGlass"   # 4: outer sliding glass panes
LG = "LampGlow"      # 5: orb lamp, shoji interior glow, stone lantern firebox, interior lamps
PL = "PlasterWall"   # 6: shikkui lime plaster walls
CL = "PaintedCloth"  # 7: tatami, zabuton, futon, tanuki, daruma, shishigashira

# Balanced anime daylight palette
PLASTER = "ded6c4"
PLASTER_KURA = "e2dac9"
PLASTER_CELADON = "d4d6ba"   # Living room celadon-cream plaster (e04_1735)
PLASTER_BED = "ded6c2"       # Hairi bedroom warm beige plaster (e04_1835)
TIMBER = "473124"
TIMBER_DARK = "36241a"
WOOD_MID = "684630"
WOOD_WARM = "7f5438"
WOOD_LIGHT = "a07b54"
ENGAWA_WOOD = "8e6742"
TILE_SILVER = "87929e"
TILE_RIDGE = "b4bdc6"
TILE_DARK = "636e79"
FENCE_TAN = "8f7457"
STONE_LIGHT = "b5ae9f"
STONE_MID = "948d7f"
METAL_GREY = "5e656c"
IRON_DARK = "32363a"
GLASS_DAY = "6f8494"
SHOJI_WHITE = "dfd9c8"
TATAMI_GOLD = "c9c895"
TATAMI_EDGE = "2c4634"
TATAMI_LILAC = "b6b0bc"      # Rear room pale lilac-grey floor (e18_1255)
ZABUTON_INDIGO = "5b4ba8"
ROSEWOOD = "5a2c22"
MAHOGANY = "6e3024"


def pipe_with_straps(x0, y0, z0, x1, y1, z1, r=0.036, n_straps=3):
    M.tube(MT, METAL_GREY, (x0, y0, z0), (x1, y1, z1), r, sides=8)
    for i in range(1, n_straps + 1):
        t = i / (n_straps + 1)
        px = x0 + (x1 - x0) * t
        py = y0 + (y1 - y0) * t
        pz = z0 + (z1 - z0) * t
        M.tube(MT, IRON_DARK, (px, py - 0.015, pz), (px, py + 0.015, pz), r + 0.014, sides=8)


def sliding_garasu_door(cx, y0, cz, width, height, axis="x", facing=1, n_panels=2, open_side=0):
    """EP01 05:38 garasu-do sliding door. When open_side != 0 (-1 or +1), slides one panel cleanly
    over the other to create a wide walk-in doorway into the house interior!"""
    panel_w = width / n_panels
    if axis == "x":
        M.box(W, TIMBER_DARK, (cx, y0 + 0.018, cz), (0.14, 0.036, width + 0.08))
        M.box(W, TIMBER_DARK, (cx, y0 + height - 0.018, cz), (0.14, 0.042, width + 0.08))
    else:
        M.box(W, TIMBER_DARK, (cx, y0 + 0.018, cz), (width + 0.08, 0.036, 0.14))
        M.box(W, TIMBER_DARK, (cx, y0 + height - 0.018, cz), (width + 0.08, 0.042, 0.14))

    for i in range(n_panels):
        if open_side != 0 and n_panels == 2:
            # Stack BOTH leaves cleanly on open_side edge so the other half is 100% open walk-in!
            off = open_side * (width * 0.5 - panel_w * 0.5) + (0.04 if i == 0 else -0.04) * open_side
        else:
            off = -width * 0.5 + (i + 0.5) * panel_w
        stagger = (0.028 if i % 2 == 0 else -0.028) * facing
        px = cx + (stagger if axis == "x" else off)
        pz = cz + (off if axis == "x" else stagger)
        if axis == "x":
            M.box(W, TIMBER, (px, y0 + height * 0.5, pz - panel_w * 0.47), (0.048, height, 0.056))
            M.box(W, TIMBER, (px, y0 + height * 0.5, pz + panel_w * 0.47), (0.048, height, 0.056))
            M.box(W, TIMBER, (px, y0 + height - 0.04, pz), (0.048, 0.072, panel_w))
            M.box(W, TIMBER, (px, y0 + height * 0.34, pz), (0.050, 0.064, panel_w))
            M.box(W, TIMBER, (px, y0 + 0.045, pz), (0.048, 0.078, panel_w))
            M.box(W, M.tint(WOOD_MID, 0.07), (px, y0 + height * 0.19, pz), (0.032, height * 0.30, panel_w - 0.08))
            pull_z = pz + (panel_w * 0.40 if i % 2 == 0 else -panel_w * 0.40)
            M.box(MT, IRON_DARK, (px + 0.024 * facing, y0 + height * 0.44, pull_z), (0.012, 0.13, 0.028))
            M.box(GL, GLASS_DAY, (px, y0 + height * 0.66, pz), (0.014, height * 0.60, panel_w - 0.10))
            for r in range(1, 3):
                yy = y0 + height * 0.36 + r * (height * 0.60 / 3.0)
                M.box(W, TIMBER, (px + 0.010 * facing, yy, pz), (0.026, 0.022, panel_w - 0.08))
            M.box(W, TIMBER, (px + 0.010 * facing, y0 + height * 0.66, pz), (0.026, height * 0.60, 0.022))
            if open_side == 0:
                sx = px - 0.08 * facing
                M.box(LG, SHOJI_WHITE, (sx, y0 + height * 0.64, pz), (0.014, height * 0.56, panel_w - 0.11))
        else:
            M.box(W, TIMBER, (px - panel_w * 0.47, y0 + height * 0.5, pz), (0.056, height, 0.048))
            M.box(W, TIMBER, (px + panel_w * 0.47, y0 + height * 0.5, pz), (0.056, height, 0.048))
            M.box(W, TIMBER, (px, y0 + height - 0.04, pz), (panel_w, 0.072, 0.048))
            M.box(W, TIMBER, (px, y0 + height * 0.34, pz), (panel_w, 0.064, 0.050))
            M.box(W, TIMBER, (px, y0 + 0.045, pz), (panel_w, 0.078, 0.048))
            M.box(W, M.tint(WOOD_MID, 0.06), (px, y0 + height * 0.19, pz), (panel_w - 0.08, height * 0.30, 0.032))
            M.box(GL, GLASS_DAY, (px, y0 + height * 0.66, pz), (panel_w - 0.10, height * 0.60, 0.014))
            for r in range(1, 3):
                yy = y0 + height * 0.36 + r * (height * 0.60 / 3.0)
                M.box(W, TIMBER, (px, yy, pz + 0.010 * facing), (panel_w - 0.08, 0.022, 0.026))


def tatami_mat(cx, y, cz, w, d, col=TATAMI_GOLD, edge_col=TATAMI_EDGE):
    """Authentic woven straw tatami mat with dark cloth heri borders."""
    M.box(CL, M.tint(col, 0.03), (cx, y, cz), (w - 0.02, 0.032, d - 0.02))
    if w >= d:
        M.box(CL, edge_col, (cx, y + 0.002, cz - d * 0.5 + 0.026), (w - 0.01, 0.034, 0.045))
        M.box(CL, edge_col, (cx, y + 0.002, cz + d * 0.5 - 0.026), (w - 0.01, 0.034, 0.045))
    else:
        M.box(CL, edge_col, (cx - w * 0.5 + 0.026, y + 0.002, cz), (0.045, 0.034, d - 0.01))
        M.box(CL, edge_col, (cx + w * 0.5 - 0.026, y + 0.002, cz), (0.045, 0.034, d - 0.01))


def build_main_house():
    """HOLLOW Walk-In Main Kato Residence (X in [-5.2..+0.4], Z in [-3.5..+6.3], floor y=0.46)
    with full Living Room (e04_1735), Rear Butsuma & Dining Corner (e18_1255), and Hairi's Bedroom (e04_1835)!"""
    cx, cz = -2.4, 1.4
    w, d = 5.6, 9.8  # X in [-5.20..+0.40], Z in [-3.50..+6.30]
    x0, x1 = -5.20, 0.40
    z0, z1 = -3.50, 6.30
    eave_y = 3.60
    floor_y = 0.46
    ceil_y = 3.12

    # 1. Concrete foundation plinth & solid interior subfloor (walkable y = 0.46!)
    M.box(S, STONE_LIGHT, (cx, 0.22, cz), (w + 0.18, 0.46, d + 0.18), hit=True, bot_ao=0.78, top_ao=1.0)
    for vz in (-1.2, 2.2, 4.8):
        M.box(MT, IRON_DARK, (x1 + 0.09, 0.24, vz), (0.04, 0.18, 0.42))
        for k in range(4):
            M.box(MT, METAL_GREY, (x1 + 0.11, 0.24, vz - 0.13 + k * 0.086), (0.018, 0.16, 0.018))

    # 2. HOLLOW Exterior Walls (West, North, South, East with wide open walk-in engawa doorways!)
    # West wall (x = -5.12, thickness 0.18)
    M.box(PL, PLASTER, (x0 + 0.09, 2.04, cz), (0.18, 3.16, d), hit=True, bot_ao=0.88, top_ao=0.92)
    # North wall (z = -3.41, thickness 0.18)
    M.box(PL, PLASTER, (cx, 2.04, z0 + 0.09), (w, 3.16, 0.18), hit=True, bot_ao=0.88, top_ao=0.92)
    # South wall (z = +6.21, thickness 0.18, with Hairi bedroom window recess)
    M.box(PL, PLASTER, (-4.18, 2.04, z1 - 0.09), (2.04, 3.16, 0.18), hit=True)
    M.box(PL, PLASTER, (-0.36, 2.04, z1 - 0.09), (1.52, 3.16, 0.18), hit=True)
    M.box(PL, PLASTER, (-2.14, 0.72, z1 - 0.09), (2.06, 0.56, 0.18), hit=True)
    M.box(PL, PLASTER, (-2.14, 3.14, z1 - 0.09), (2.06, 0.96, 0.18), hit=True)

    # East Engawa Wall (x = +0.32, thickness 0.16) — OPEN walk-in doors at:
    #   Bay A (Dining/Veranda north): z = -0.05..+1.80 (closed translucent shoji)
    #   Bay B (Main Living Room walk-in!): z = +1.95..+3.58 (OPEN sliding door -> 1.35m wide!)
    #   Bay C (Hairi Bedroom walk-in!): z = +3.80..+5.70 (OPEN sliding door -> 1.40m wide!)
    M.box(PL, PLASTER, (x1 - 0.08, 2.04, -1.78), (0.16, 3.16, 3.45), hit=True)      # North section solid wall (-3.50..-0.05)
    M.box(PL, PLASTER, (x1 - 0.08, 2.04, 6.02), (0.16, 3.16, 0.58), hit=True)       # South corner pier (+5.72..+6.30)
    M.box(PL, PLASTER, (x1 - 0.08, 2.04, 3.70), (0.16, 3.16, 0.24), hit=True)       # Pier between Living & Hairi Bedroom
    M.box(PL, PLASTER, (x1 - 0.08, 3.14, 2.86), (0.16, 0.96, 5.85), hit=True)       # Upper transom plaster above all 3 bays

    # Exterior shinkabe dark timber posts & lintels
    for z in (-3.5, -0.05, 1.88, 3.65, 5.75, 6.3):
        M.box(W, TIMBER, (x1, 2.04, z), (0.14, 3.18, 0.14), hit=True, bot_ao=0.82)
    for z in (-3.5, -1.85, -0.2, 1.45, 3.1, 4.75, 6.3):
        M.box(W, TIMBER, (x0, 2.04, z), (0.15, 3.18, 0.15), bot_ao=0.82)
    for x in (-5.2, -3.4, -1.5, 0.4):
        M.box(W, TIMBER, (x, 2.04, z1), (0.15, 3.18, 0.15), bot_ao=0.82)
        M.box(W, TIMBER, (x, 2.04, z0), (0.15, 3.18, 0.15), bot_ao=0.82)
    for yy in (0.45, 2.70, 3.52):
        M.box(W, TIMBER, (x1, yy, cz), (0.15, 0.12, d + 0.16))
    for yy in (0.50, 1.08, 2.80, 3.52):
        M.box(W, TIMBER, (x0, yy, cz), (0.16, 0.12, d + 0.16))
        M.box(W, TIMBER, (cx, yy, z1), (w + 0.16, 0.12, 0.16))
        M.box(W, TIMBER, (cx, yy, z0), (w + 0.16, 0.12, 0.16))
    M.wood_planks(W, -5.24, -3.5, -5.24, 6.3, 0.46, 1.08, base_col=WOOD_MID, step=0.14)
    M.wood_planks(W, -5.2, 6.34, 0.4, 6.34, 0.46, 1.08, base_col=WOOD_MID, step=0.14)

    # Gable triangles & Main Kawara Roof
    for end_z, sgn in ((z1, 1), (z0, -1)):
        pts = [(x0, eave_y, end_z), (x1, eave_y, end_z), (cx, eave_y + 2.15, end_z)]
        M.face(PL, shade(PLASTER, 0.94), pts if sgn > 0 else pts[::-1])
        M.box(W, TIMBER, (cx, eave_y + 0.95, end_z + 0.03 * sgn), (0.14, 1.85, 0.09))
        M.box(W, TIMBER, (cx, eave_y + 0.02, end_z + 0.03 * sgn), (w + 0.1, 0.13, 0.09))
    M.kawara_roof_stier(
        R, W, cx, eave_y, cz,
        span_along_ridge=d + 0.35, span_across=w, rise=2.25, ridge_axis="z",
        tile_color=TILE_SILVER, ridge_color=TILE_RIDGE, eave_wood=TIMBER,
        pitch_overhang=0.62, gable_overhang=0.45, tile_pitch=0.22, rafter_pitch=0.44,
    )

    # =========================================================================
    # 3. WALKABLE ANIME INTERIORS (EP04 17:35, EP04 18:35, EP18 12:55)
    # =========================================================================
    # Coffered dark-wood ceiling across entire house interior (y = ceil_y = 3.12)
    M.box(W, "7b5c40", (cx, ceil_y + 0.04, cz), (w - 0.18, 0.08, d - 0.18))
    for bx in (-4.2, -3.1, -1.8, -0.6):
        M.box(W, TIMBER, (bx, ceil_y - 0.02, cz), (0.07, 0.07, d - 0.24))
    for bz in (-2.4, -1.2, 0.05, 1.25, 2.50, 3.72, 4.95):
        M.box(W, TIMBER, (cx, ceil_y - 0.02, bz), (w - 0.24, 0.07, 0.07))

    # Inner celadon-cream plaster liners (Living/Rear) & beige plaster (Bedroom)
    M.box(PL, PLASTER_CELADON, (-5.01, 1.80, 0.12), (0.04, 2.66, 7.15))   # West inner wall (Living + Dining)
    M.box(PL, PLASTER_BED, (-5.01, 1.80, 4.96), (0.04, 2.66, 2.40))       # West inner wall (Bedroom)
    M.box(PL, PLASTER_CELADON, (cx, 1.80, -3.30), (5.25, 2.66, 0.04))     # North inner wall
    M.box(PL, PLASTER_BED, (-4.18, 1.80, 6.10), (1.80, 2.66, 0.04))       # South inner wall left
    M.box(PL, PLASTER_BED, (-0.36, 1.80, 6.10), (1.35, 2.66, 0.04))       # South inner wall right

    # Interior Fusuma Partition Walls (with WIDE open walk-through openings between ALL 3 rooms!)
    # Partition 1: Living Room / Hairi Bedroom divider at z = +3.72 (solid x=-5.02..-2.10, OPEN doorway x=-2.10..-0.40, solid x=-0.40..+0.24)
    M.box(PL, PLASTER_CELADON, (-3.56, 1.80, 3.72), (2.92, 2.66, 0.10), hit=True)
    M.box(W, TIMBER, (-2.10, 1.80, 3.72), (0.10, 2.66, 0.12), hit=True)
    M.box(W, TIMBER, (-0.42, 1.80, 3.72), (0.10, 2.66, 0.12), hit=True)
    M.box(PL, PLASTER_CELADON, (-1.26, 2.84, 3.72), (1.72, 0.58, 0.10))
    # Open fusuma door leaf tucked at x = -2.65
    M.box(CL, "e4decb", (-2.65, 1.48, 3.65), (0.94, 2.02, 0.035))
    M.box(W, TIMBER_DARK, (-2.65, 1.48, 3.65), (0.98, 2.06, 0.02))
    M.sphere(MT, IRON_DARK, (-2.26, 1.38, 3.63), 0.028, 0.034, 0.012, seg=8, rings=4)

    # Partition 2: Living Room / North Dining divider at z = -0.05 (solid x=-5.02..-3.55, OPEN doorway x=-3.55..-1.40, solid x=-1.40..+0.24)
    M.box(PL, PLASTER_CELADON, (-4.28, 1.80, -0.05), (1.48, 2.66, 0.10), hit=True)
    M.box(PL, PLASTER_CELADON, (-0.58, 1.80, -0.05), (1.64, 2.66, 0.10), hit=True)
    M.box(PL, PLASTER_CELADON, (-2.48, 2.84, -0.05), (2.20, 0.58, 0.10))
    for px_d in (-3.55, -1.40):
        M.box(W, TIMBER, (px_d, 1.80, -0.05), (0.10, 2.66, 0.12), hit=True)

    # --- ROOM 1: 8-TATAMI LIVING ROOM (x = -3.10..+0.24, z = +0.00..+3.68, e04_1735 & e18_1255) ---
    for row in range(4):
        for col in range(2):
            tatami_mat(-2.25 + col * 1.65, floor_y + 0.016, 0.49 + row * 0.90, 1.64, 0.89)

    # Hanging Square Shoji Wood-Lattice Ceiling Lamp (e04_1735!)
    M.tube(MT, "303438", (-1.45, ceil_y, 1.85), (-1.45, 2.68, 1.85), 0.010, sides=6)
    M.box(LG, "fff5dc", (-1.45, 2.55, 1.85), (0.48, 0.16, 0.48))
    M.box(W, WOOD_WARM, (-1.45, 2.64, 1.85), (0.54, 0.035, 0.54))
    M.box(W, WOOD_WARM, (-1.45, 2.46, 1.85), (0.54, 0.035, 0.54))
    for ox in (-0.25, 0.25):
        for oz in (-0.25, 0.25):
            M.box(W, WOOD_WARM, (-1.45 + ox, 2.55, 1.85 + oz), (0.035, 0.18, 0.035))

    # Glossy Dark-Rosewood Chabudai Table + 4 Royal Indigo-Purple Zabuton Cushions (clearly outside table legs!)
    tx_l, tz_l = -1.42, 1.88
    M.box(W, ROSEWOOD, (tx_l, floor_y + 0.36, tz_l), (0.84, 0.045, 1.20), hit=True)
    for ox in (-0.33, 0.33):
        for oz in (-0.48, 0.48):
            M.box(W, shade(ROSEWOOD, 0.78), (tx_l + ox, floor_y + 0.19, tz_l + oz), (0.055, 0.34, 0.055))
    # Tea pitcher, 2 glasses & real sculpted triangular watermelon wedges with green rind & dark seeds on ceramic plate!
    M.tube(GL, "6b482c", (tx_l + 0.10, floor_y + 0.39, tz_l - 0.22), (tx_l + 0.10, floor_y + 0.59, tz_l - 0.22), 0.058, sides=10, r2=0.048)
    M.tube(CL, "eae6da", (tx_l + 0.10, floor_y + 0.59, tz_l - 0.22), (tx_l + 0.10, floor_y + 0.62, tz_l - 0.22), 0.052, sides=10)
    M.tube(PL, "efece2", (tx_l - 0.10, floor_y + 0.39, tz_l + 0.20), (tx_l - 0.10, floor_y + 0.42, tz_l + 0.20), 0.17, sides=14)
    # 2 realistic triangular watermelon wedges
    for w_off, wyaw in (((-0.04, 0.0), 0.25), ((0.06, -0.05), -0.35)):
        wx_m, wz_m = tx_l - 0.10 + w_off[0], tz_l + 0.20 + w_off[1]
        wy_m = floor_y + 0.43
        c_w, s_w = cos(wyaw), sin(wyaw)
        def wp(lx, ly, lz):
            return (wx_m + lx * c_w - lz * s_w, wy_m + ly, wz_m + lx * s_w + lz * c_w)
        # Red wedge prism
        M.face(CL, "d83430", [wp(-0.065, 0, -0.015), wp(0.065, 0, -0.015), wp(0.0, 0.085, -0.015)])
        M.face(CL, "d83430", [wp(0.065, 0, 0.015), wp(-0.065, 0, 0.015), wp(0.0, 0.085, 0.015)])
        M.face(CL, "357434", [wp(-0.068, -0.012, -0.018), wp(0.068, -0.012, -0.018), wp(0.068, 0.008, 0.018), wp(-0.068, 0.008, 0.018)])
        M.box(CL, "24201e", wp(0.0, 0.042, 0.0), (0.012, 0.012, 0.036))
    for zx, zz in ((tx_l - 0.94, tz_l - 0.30), (tx_l - 0.94, tz_l + 0.30), (tx_l + 0.84, tz_l - 0.30), (tx_l + 0.84, tz_l + 0.30)):
        M.sphere(CL, ZABUTON_INDIGO, (zx, floor_y + 0.068, zz), 0.23, 0.042, 0.23, seg=12, rings=5)

    # Woven Rattan 3-Panel Folding Screen tucked cleanly against NE Living Wall (100% clear of dining doorway!)
    for idx_s, (sx_r, sz_r, syaw) in enumerate(((-0.78, 0.16, 0.15), (-0.42, 0.22, -0.18), (-0.06, 0.16, 0.14))):
        M.box(W, WOOD_WARM, (sx_r, floor_y + 0.76, sz_r), (0.38, 1.48, 0.032), yaw=syaw)
        M.box(CL, "c2a878", (sx_r, floor_y + 0.78, sz_r), (0.32, 1.34, 0.038), yaw=syaw)

    # Baseboards (巾木) & upper nageshi timber wall trim across Living Room & Bedroom
    M.box(W, TIMBER, (-4.99, floor_y + 0.08, 1.85), (0.05, 0.14, 9.4))
    M.box(W, TIMBER, (-4.99, 2.58, 1.85), (0.06, 0.10, 9.4))
    M.box(W, TIMBER, (-3.10, floor_y + 0.018, 1.85), (0.065, 0.036, 3.68))  # clean timber shikii divider between Living & Butsuma!

    # Reddish-Mahogany TV Cabinet + 21" CRT Television (e04_1735!)
    tvx, tvz = -2.62, 3.12
    M.box(W, MAHOGANY, (tvx, floor_y + 0.32, tvz), (0.56, 0.60, 0.92), hit=True)
    M.box(MT, "3c4045", (tvx, floor_y + 0.86, tvz), (0.42, 0.46, 0.56), hit=True)
    M.box(GL, "2c353c", (tvx + 0.215, floor_y + 0.88, tvz), (0.02, 0.34, 0.44))
    M.tube(MT, "98a0a8", (tvx, floor_y + 1.09, tvz), (tvx - 0.06, floor_y + 1.38, tvz - 0.18), 0.008, sides=5)
    M.tube(MT, "98a0a8", (tvx, floor_y + 1.09, tvz), (tvx - 0.06, floor_y + 1.38, tvz + 0.18), 0.008, sides=5)

    # Classic Blue-Bladed Standing Electric Fan with spoked wire cage & smooth round base!
    fx_l, fz_l = -0.35, 0.82
    M.tube(MT, "e4e6e2", (fx_l, floor_y + 0.02, fz_l), (fx_l, floor_y + 0.08, fz_l), 0.16, sides=18)
    M.tube(MT, "d8dcd8", (fx_l, floor_y + 0.08, fz_l), (fx_l, floor_y + 0.72, fz_l), 0.026, sides=10)
    M.tube(MT, "427ea6", (fx_l - 0.06, floor_y + 0.76, fz_l), (fx_l + 0.06, floor_y + 0.76, fz_l), 0.055, sides=12)
    for k in range(16):
        a0, a1 = tau * k / 16.0, tau * (k + 1) / 16.0
        M.tube(MT, "cfd6da", (fx_l - 0.05, floor_y + 0.76 + sin(a0) * 0.21, fz_l + cos(a0) * 0.21), (fx_l - 0.05, floor_y + 0.76 + sin(a1) * 0.21, fz_l + cos(a1) * 0.21), 0.008, sides=5)
        if k % 2 == 0:
            M.tube(MT, "cfd6da", (fx_l - 0.06, floor_y + 0.76, fz_l), (fx_l - 0.05, floor_y + 0.76 + sin(a0) * 0.21, fz_l + cos(a0) * 0.21), 0.005, sides=4)
    for ba in (0.2, 2.3, 4.4):
        M.box(CL, "3498cc", (fx_l - 0.03, floor_y + 0.76 + sin(ba) * 0.09, fz_l + cos(ba) * 0.09), (0.010, 0.13, 0.07))

    # --- ROOM 2: REAR BUTSUMA ALTAR ROOM (x = -4.98..-3.14, cleanly separated by shikii strip -> ZERO z-fighting!) ---
    for row in range(4):
        tatami_mat(-4.06, floor_y + 0.016, 0.49 + row * 0.90, 1.80, 0.89, col=TATAMI_GOLD, edge_col=TATAMI_EDGE)
    # Detailed Open Double-Door Black-Lacquer Buddhist Altar (仏壇) + Recessed Gold Interior + Tiered Shelves!
    M.box(W, "26201e", (-4.78, floor_y + 0.82, 1.82), (0.36, 1.62, 0.96), hit=True)
    M.box(W, "26201e", (-4.50, floor_y + 0.30, 1.82), (0.56, 0.58, 0.96))           # lower cabinet base
    M.box(W, "26201e", (-4.50, floor_y + 1.54, 1.82), (0.56, 0.18, 0.98))           # cornice top
    M.box(MT, "c8a246", (-4.59, floor_y + 1.02, 1.82), (0.04, 0.88, 0.78))          # recessed golden sanctum back!
    M.box(W, "26201e", (-4.48, floor_y + 0.74, 1.82), (0.24, 0.05, 0.74))           # tiered offering shelf
    M.box(W, "1c1715", (-4.54, floor_y + 1.00, 1.82), (0.06, 0.32, 0.12))           # ihai tablet
    for sgn in (-1, 1):
        M.box(W, "2c2420", (-4.32, floor_y + 1.02, 1.82 + sgn * 0.56), (0.04, 0.88, 0.36), yaw=sgn * 0.45)  # open hinged doors!
    M.box(W, "2c221e", (-4.02, floor_y + 0.22, 1.82), (0.36, 0.40, 0.64), hit=True)
    M.tube(MT, "c8a246", (-4.02, floor_y + 0.42, 1.82), (-4.02, floor_y + 0.50, 1.82), 0.045, sides=8)
    M.sphere(CL, "684874", (-3.54, floor_y + 0.06, 1.82), 0.24, 0.042, 0.24, seg=10, rings=5)
    # Glossy chestnut wardrobe (箪笥) + framed family photo on top
    M.box(W, "623822", (-4.66, floor_y + 0.86, 3.04), (0.58, 1.68, 1.05), hit=True)
    for dy_d in (0.30, 0.66, 1.02, 1.38):
        M.box(MT, IRON_DARK, (-4.36, floor_y + dy_d, 3.04), (0.02, 0.025, 0.16))
    M.box(W, TIMBER_DARK, (-4.55, floor_y + 1.82, 2.95), (0.04, 0.24, 0.18))
    M.box(CL, "d8ccb4", (-4.52, floor_y + 1.82, 2.95), (0.02, 0.18, 0.13))
    M.sphere(CL, "4a3c32", (-4.505, floor_y + 1.84, 2.95), 0.01, 0.042, 0.032, seg=8, rings=4)  # sepia family portrait silhouette!
    M.box(CL, "5c4e42", (-4.505, floor_y + 1.77, 2.95), (0.01, 0.06, 0.075))

    # North Dining Corner (x = -4.98..+0.22, z = -3.28..-0.12)
    M.box(W, "8e6946", (-2.38, floor_y + 0.015, -1.70), (5.20, 0.03, 3.16))
    # Dining Table + 4 Cream Curved-Back Wooden Chairs (e18_1255 left glimpse!)
    dx_t, dz_t = -2.25, -1.75
    M.box(W, "b58352", (dx_t, floor_y + 0.72, dz_t), (1.35, 0.05, 0.90), hit=True)
    for ox in (-0.56, 0.56):
        for oz in (-0.36, 0.36):
            M.box(W, "8f643c", (dx_t + ox, floor_y + 0.36, dz_t + oz), (0.055, 0.70, 0.055))
    for cx_c, cz_c, cyaw in ((dx_t - 0.32, dz_t - 0.64, 0.0), (dx_t + 0.32, dz_t - 0.64, 0.0), (dx_t - 0.32, dz_t + 0.64, pi), (dx_t + 0.32, dz_t + 0.64, pi)):
        M.box(W, "dfd4bc", (cx_c, floor_y + 0.44, cz_c), (0.42, 0.045, 0.40), hit=True)
        for ox in (-0.17, 0.17):
            for oz in (-0.16, 0.16):
                M.box(W, "c4b59a", (cx_c + ox, floor_y + 0.22, cz_c + oz), (0.036, 0.44, 0.036))
        bz_off = -0.18 if cyaw == 0.0 else 0.18
        M.box(W, "dfd4bc", (cx_c, floor_y + 0.70, cz_c + bz_off), (0.42, 0.46, 0.038))
    # Kitchen Sideboard against North Wall (z = -3.02)
    M.box(W, WOOD_WARM, (-2.35, floor_y + 0.46, -3.02), (3.40, 0.90, 0.54), hit=True)
    M.box(MT, "c4cacd", (-2.35, floor_y + 0.92, -3.02), (3.42, 0.04, 0.56))
    M.tube(MT, "d8dedf", (-1.55, floor_y + 0.94, -2.98), (-1.55, floor_y + 1.12, -2.98), 0.10, sides=10, r2=0.07)  # kettle
    M.box(W, WOOD_MID, (-2.35, floor_y + 2.02, -3.08), (2.80, 0.64, 0.38))  # upper dish cupboard

    # --- ROOM 3: HAIRI'S 6-TATAMI GUEST BEDROOM (x = -4.98..+0.22, z = +3.78..+6.08, e04_1835) ---
    for col in range(3):
        for row in range(2):
            tatami_mat(-4.12 + col * 1.72, floor_y + 0.016, 4.36 + row * 1.12, 1.70, 1.10)
    # Wooden room threshold sill (shikii) cleanly joining Bedroom & Living Room tatami!
    M.box(W, TIMBER, (-1.26, floor_y + 0.018, 3.72), (1.76, 0.036, 0.14))
    # Oshiire sliding cream closet doors overlapped cleanly (zero bright seam gap!) with dark recessed hikite pulls!
    M.box(W, TIMBER_DARK, (-4.96, floor_y + 1.10, 4.90), (0.04, 2.14, 2.20))  # sealed dark shadow backing
    for idx_o, oz_c in enumerate((4.36, 5.44)):
        ox_st = -4.92 if idx_o == 0 else -4.89
        M.box(CL, "e5dfc8", (ox_st, floor_y + 1.10, oz_c), (0.025, 2.08, 1.10))
        M.box(W, TIMBER, (ox_st + 0.014, floor_y + 1.10, oz_c - 0.54), (0.022, 2.12, 0.04))
        M.box(W, TIMBER, (ox_st + 0.014, floor_y + 1.10, oz_c + 0.54), (0.022, 2.12, 0.04))
        M.box(W, TIMBER, (ox_st + 0.014, floor_y + 2.13, oz_c), (0.022, 0.045, 1.10))
        M.sphere(W, TIMBER_DARK, (ox_st + 0.018, floor_y + 1.05, oz_c + (0.38 if idx_o == 0 else -0.38)), 0.012, 0.036, 0.036, seg=10, rings=5)
    # Glossy Dark-Wood Tokonoma Alcove (床の間) with real vertical tokobashira pillar + Painted Sumi-e Mountain Scroll!
    M.box(W, ROSEWOOD, (-4.10, floor_y + 0.07, 5.80), (1.58, 0.12, 0.56), hit=True)
    M.box(W, TIMBER_DARK, (-3.32, floor_y + 1.32, 5.56), (0.11, 2.64, 0.11))  # tokobashira alcove post!
    M.box(CL, "d8ccb4", (-4.10, floor_y + 1.48, 6.06), (0.50, 1.16, 0.018))   # silk scroll brocade border
    M.box(CL, "f2ecd8", (-4.10, floor_y + 1.50, 6.048), (0.38, 0.86, 0.014))  # paper painting center
    # Sumi-e ink mountain & calligraphy brushstrokes painted on scroll (never blank white!)
    M.face(CL, "4a4e52", [(-4.26, floor_y + 1.24, 6.038), (-4.14, floor_y + 1.48, 6.038), (-4.00, floor_y + 1.24, 6.038)])
    M.face(CL, "686e74", [(-4.16, floor_y + 1.24, 6.036), (-4.02, floor_y + 1.58, 6.036), (-3.92, floor_y + 1.24, 6.036)])
    M.box(CL, "302c28", (-4.16, floor_y + 1.76, 6.036), (0.04, 0.22, 0.008))  # calligraphy ink stroke
    M.box(CL, "c23832", (-4.22, floor_y + 1.62, 6.036), (0.035, 0.035, 0.008)) # red artist hanko seal!
    M.box(W, TIMBER_DARK, (-4.10, floor_y + 0.90, 6.05), (0.56, 0.032, 0.032))
    M.box(W, TIMBER_DARK, (-4.10, floor_y + 2.06, 6.05), (0.56, 0.032, 0.032))
    M.tube(S, "466674", (-3.58, floor_y + 0.13, 5.78), (-3.58, floor_y + 0.44, 5.78), 0.08, sides=12, r2=0.05)
    # Clean Continuous Soft-Beveled Cotton Futon Mattress + Draped Folded Summer Quilt + Plump Pillow!
    M.box(CL, "f2efe4", (-2.20, floor_y + 0.055, 4.92), (1.06, 0.075, 1.90))
    M.box(CL, "ece8dc", (-2.20, floor_y + 0.095, 4.92), (0.98, 0.022, 1.82))  # soft beveled top crown
    M.box(CL, "4b7aa6", (-2.20, floor_y + 0.118, 5.18), (1.12, 0.065, 1.30))  # draped summer blue quilt
    M.box(CL, "5b8ab6", (-2.20, floor_y + 0.154, 5.18), (1.02, 0.020, 1.20))  # soft quilt loft
    M.box(CL, "f4f1e6", (-2.20, floor_y + 0.145, 4.54), (1.13, 0.048, 0.16))  # neat turned-down white sheet collar!
    M.sphere(CL, "f6f4ec", (-2.20, floor_y + 0.135, 4.20), 0.23, 0.062, 0.14, seg=12, rings=6)  # plump pillow!
    M.box(CL, "3b4a5e", (-0.82, floor_y + 0.26, 5.76), (0.54, 0.44, 0.22), yaw=-0.18, hit=True)
    # Bedroom hanging pendant lamp
    M.tube(MT, "303438", (-2.20, ceil_y, 4.92), (-2.20, 2.70, 4.92), 0.010, sides=6)
    M.box(LG, "fff5dc", (-2.20, 2.58, 4.92), (0.40, 0.14, 0.40))

    # =========================================================================
    # 4. RAISED EAST ENGAWA VERANDA + WALK-UP RAMP + OPEN SLIDING DOORS
    # =========================================================================
    eng_x0, eng_x1 = 0.42, 1.78
    eng_z0, eng_z1 = -0.35, 6.10
    M.box(S, STONE_LIGHT, (1.02, 0.17, (eng_z0 + eng_z1) * 0.5), (1.16, 0.36, eng_z1 - eng_z0 - 0.12), hit=True, bot_ao=0.76)
    for vz in (0.65, 4.45):
        M.box(MT, IRON_DARK, (1.60, 0.18, vz), (0.04, 0.16, 0.38))
    n_planks = 36
    plen = (eng_z1 - eng_z0) / n_planks
    for i in range(n_planks):
        zz = eng_z0 + (i + 0.5) * plen
        M.box(W, M.tint(ENGAWA_WOOD, 0.06), ((eng_x0 + eng_x1) * 0.5, 0.41, zz), (eng_x1 - eng_x0, 0.075, plen * 0.92), bot_ao=0.86)
    M.colbox(((eng_x0 + eng_x1) * 0.5, 0.22, (eng_z0 + eng_z1) * 0.5), (eng_x1 - eng_x0, 0.45, eng_z1 - eng_z0))
    M.box(W, TIMBER, (eng_x1 - 0.04, 0.33, (eng_z0 + eng_z1) * 0.5), (0.11, 0.11, eng_z1 - eng_z0 + 0.06))
    for zz in (0.12, 2.02, 3.92, 5.88):
        M.box(S, STONE_MID, (eng_x1 - 0.09, 0.07, zz), (0.24, 0.14, 0.24))
        M.box(S, STONE_LIGHT, (eng_x1 - 0.09, 0.17, zz), (0.18, 0.08, 0.18))
        M.box(W, TIMBER, (eng_x1 - 0.09, 1.56, zz), (0.115, 2.40, 0.115), hit=True, bot_ao=0.84)

    # Lower hisashi eave skirt over engawa
    M.beam(W, TIMBER, (eng_x1 + 0.32, 2.66, eng_z0 - 0.15), (eng_x1 + 0.32, 2.66, eng_z1 + 0.15), 0.10, 0.10)
    M.beam(W, TIMBER_DARK, (eng_x1 - 0.09, 2.75, eng_z0 - 0.10), (eng_x1 - 0.09, 2.75, eng_z1 + 0.10), 0.11, 0.12)
    for end_z in (eng_z0 - 0.15, eng_z1 + 0.15):
        M.beam(W, TIMBER, (0.36, 3.06, end_z), (eng_x1 + 0.34, 2.68, end_z), 0.10, 0.12)
        M.beam(R, TILE_RIDGE, (0.36, 3.14, end_z), (eng_x1 + 0.36, 2.76, end_z), 0.065, 0.09)
    for i in range(18):
        zz = eng_z0 - 0.10 + i * ((eng_z1 - eng_z0 + 0.20) / 17.0)
        M.beam(W, M.tint(TIMBER, 0.08), (0.36, 3.02, zz), (eng_x1 + 0.32, 2.64, zz), 0.048, 0.058)
    M.face(W, shade(TIMBER, 0.80), [(0.36, 3.04, eng_z0 - 0.14), (0.36, 3.04, eng_z1 + 0.14), (eng_x1 + 0.33, 2.66, eng_z1 + 0.14), (eng_x1 + 0.33, 2.66, eng_z0 - 0.14)])
    n_his = 30
    for i in range(n_his):
        zz = eng_z0 - 0.14 + (i + 0.5) * ((eng_z1 - eng_z0 + 0.28) / n_his)
        M.beam(R, M.tint(TILE_SILVER, 0.05), (0.35, 3.10, zz), (eng_x1 + 0.34, 2.72, zz), 0.055, 0.21)
        M.tube(R, shade(TILE_RIDGE, 0.94), (0.35, 3.14, zz), (eng_x1 + 0.37, 2.75, zz), 0.032, sides=6)
    M.tube(MT, METAL_GREY, (eng_x1 + 0.40, 2.64, eng_z0 - 0.14), (eng_x1 + 0.40, 2.64, eng_z1 + 0.14), 0.042, sides=7)
    pipe_with_straps(eng_x1 + 0.12, 2.58, eng_z1 + 0.02, eng_x1 + 0.12, 0.05, eng_z1 + 0.02, r=0.030, n_straps=3)

    # Sliding glass doors: Bay 1 closed shoji, Bay 2 (Living Room) & Bay 3 (Hairi Bedroom) SLID WIDE OPEN for walk-in!
    sliding_garasu_door(0.44, 0.46, 0.92, 1.76, 2.22, axis="x", facing=1, n_panels=2, open_side=0)
    sliding_garasu_door(0.44, 0.46, 2.76, 1.66, 2.22, axis="x", facing=1, n_panels=2, open_side=-1)  # opens z=2.76..3.58!
    sliding_garasu_door(0.44, 0.46, 4.72, 1.92, 2.22, axis="x", facing=1, n_panels=2, open_side=1)   # opens z=3.76..4.72!
    # Open sunlit Hairi Bedroom South window frame (wooden mullions ONLY, zero opaque blue slab blocking the summer garden!)
    M.box(W, TIMBER, (-2.14, 0.98, 6.22), (2.08, 0.08, 0.14))
    M.box(W, TIMBER, (-2.14, 2.66, 6.22), (2.08, 0.08, 0.14))
    for wx_m in (-3.14, -2.14, -1.14):
        M.box(W, TIMBER, (wx_m, 1.82, 6.22), (0.06, 1.68, 0.10))
    for wy_m in (1.42, 1.84, 2.26):
        M.box(W, TIMBER, (-2.14, wy_m, 6.22), (2.02, 0.032, 0.05))

    # Kutsunugi-ishi dressed flat stepping stone + smooth 22-deg convex walk-up ramp (+Y outward normal!)
    M.box(S, STONE_LIGHT, (2.14, 0.11, 2.95), (0.76, 0.22, 1.32), bot_ao=0.80)
    M.box(S, shade(STONE_LIGHT, 1.05), (2.14, 0.225, 2.95), (0.72, 0.02, 1.28))
    # Correct M.solid vertex ordering: 0..3 at z=2.28 (-Z), 4..7 at z=3.62 (+Z), x=1.72 left (0,3,4,7), x=2.85 right (1,2,5,6) -> ny > 0!
    vs_eng = [
        (1.72, -0.10, 2.28), (2.85, -0.10, 2.28), (2.85, 0.015, 2.28), (1.72, 0.465, 2.28),
        (1.72, -0.10, 3.62), (2.85, -0.10, 3.62), (2.85, 0.015, 3.62), (1.72, 0.465, 3.62),
    ]
    M.solid(M.col_name, "808080", vs_eng)

    # Engawa storytelling props (shifted neatly clear of open walk-in doorway z=2.76..3.58!)
    M.tube(MT, METAL_GREY, (eng_x1 + 0.14, 2.66, 2.22), (eng_x1 + 0.14, 2.38, 2.22), 0.005, sides=5)
    M.sphere(GL, "a8dcf0", (eng_x1 + 0.14, 2.33, 2.22), 0.052, 0.055, 0.052, seg=12, rings=7)
    M.box(CL, "e24f49", (eng_x1 + 0.14, 2.15, 2.22), (0.008, 0.20, 0.048), yaw=0.14)
    # Zabuton + tea tray on south engawa
    M.sphere(CL, "684874", (1.16, 0.485, 5.25), 0.30, 0.048, 0.30, seg=14, rings=6)
    M.box(W, "522820", (1.18, 0.465, 4.55), (0.40, 0.022, 0.32), yaw=-0.08)
    M.sphere(S, "7c5640", (1.12, 0.535, 4.52), 0.072, 0.056, 0.072, seg=12, rings=7)
    for tx_c, tz_c in ((1.26, 4.60), (1.24, 4.45)):
        M.tube(S, "9aa48e", (tx_c, 0.478, tz_c), (tx_c, 0.548, tz_c), 0.030, sides=10, r2=0.036)
        M.tube(CL, "688c42", (tx_c, 0.538, tz_c), (tx_c, 0.549, tz_c), 0.028, sides=10)
    # Terracotta mosquito-coil pig (katori-buta)
    px_p, pz_p = 1.40, 1.38
    M.sphere(CL, "c87b58", (px_p, 0.53, pz_p), 0.092, 0.082, 0.112, seg=12, rings=7)
    M.tube(CL, "ba6d4b", (px_p + 0.08, 0.53, pz_p), (px_p + 0.125, 0.53, pz_p), 0.042, sides=10)
    M.box(CL, "c87b58", (px_p + 0.03, 0.615, pz_p - 0.055), (0.028, 0.042, 0.024), yaw=0.3)
    M.box(CL, "c87b58", (px_p + 0.03, 0.615, pz_p + 0.055), (0.028, 0.042, 0.024), yaw=-0.3)


def build_right_projecting_wing():
    wx0, wx1 = 0.2, 4.85
    wz0, wz1 = -5.5, -0.55
    cx, cz = (wx0 + wx1) * 0.5, (wz0 + wz1) * 0.5
    w, d = wx1 - wx0, wz1 - wz0
    eave_y = 3.42

    M.box(S, STONE_MID, (cx, 0.20, cz), (w + 0.12, 0.46, d + 0.12), hit=True, bot_ao=0.78)
    M.box(PL, PLASTER, (cx, 1.92, cz), (w, 3.04, d), hit=True, bot_ao=0.88, top_ao=0.92)
    for zz in (wz0, -4.1, -2.25, wz1):
        M.box(W, TIMBER, (wx1, 1.92, zz), (0.15, 3.06, 0.15), bot_ao=0.82)
    for yy in (0.42, 1.08, 2.42, 3.36):
        M.box(W, TIMBER, (wx1, yy, cz), (0.16, 0.11, d + 0.14))
    M.wood_planks(W, wx1 + 0.04, wz0, wx1 + 0.04, wz1, 0.40, 1.08, base_col=WOOD_WARM, step=0.135)
    M.wood_planks(W, wx0, wz1 + 0.04, wx1, wz1 + 0.04, 0.40, 1.08, base_col=WOOD_WARM, step=0.135)
    M.box(MT, "565b60", (wx1 + 0.09, 1.54, -1.48), (0.11, 0.28, 0.36))
    M.box(MT, "383c40", (wx1 + 0.146, 1.62, -1.48), (0.015, 0.04, 0.28))
    M.box(MT, "dcdad4", (wx1 + 0.148, 1.54, -1.48), (0.015, 0.055, 0.11))
    sliding_garasu_door(wx1 + 0.04, 0.42, -3.15, 1.65, 2.00, axis="x", facing=1, n_panels=2)
    M.box(W, TIMBER, (wx1 + 0.05, 2.74, -3.15), (0.08, 0.52, 1.70))
    M.box(GL, GLASS_DAY, (wx1 + 0.04, 2.74, -3.15), (0.025, 0.42, 1.56))
    for end_z, sgn in ((wz1, 1), (wz0, -1)):
        pts = [(wx0, eave_y, end_z), (wx1, eave_y, end_z), (cx, eave_y + 1.92, end_z)]
        M.face(W, TIMBER_DARK, pts if sgn > 0 else pts[::-1])
        for i in range(1, 24):
            xx = wx0 + i * (w / 24.0)
            h_g = 1.88 * (1.0 - abs(xx - cx) / (w * 0.5))
            M.box(W, M.tint(TIMBER, 0.09), (xx, eave_y + h_g * 0.5, end_z + 0.025 * sgn), (0.14, h_g, 0.038))
    M.kawara_roof_stier(
        R, W, cx, eave_y, cz,
        span_along_ridge=d + 0.25, span_across=w, rise=1.96, ridge_axis="z",
        tile_color=TILE_SILVER, ridge_color=TILE_RIDGE, eave_wood=TIMBER,
        pitch_overhang=0.52, gable_overhang=0.35, tile_pitch=0.22, rafter_pitch=0.42,
    )
    M.tube(MT, METAL_GREY, (wx1 + 0.52, eave_y - 0.08, wz0 - 0.25), (wx1 + 0.52, eave_y - 0.08, wz1 + 0.25), 0.046, sides=8)
    M.beam(MT, METAL_GREY, (wx1 + 0.52, eave_y - 0.14, wz1 + 0.12), (wx1 + 0.16, eave_y - 0.48, wz1 + 0.02), 0.064)
    pipe_with_straps(wx1 + 0.16, eave_y - 0.48, wz1 + 0.02, wx1 + 0.16, 0.05, wz1 + 0.02, r=0.035, n_straps=4)
    M.box(S, STONE_MID, (wx1 + 0.18, 0.04, wz1 + 0.02), (0.34, 0.08, 0.34))


def build_kabukimon_gate_and_wall():
    gx = 5.15
    M.box(S, STONE_MID, (gx, 0.16, 0.38), (0.32, 0.36, 1.90), hit=True, bot_ao=0.76)
    M.box(S, STONE_LIGHT, (gx, 0.34, 0.38), (0.35, 0.05, 1.92))
    M.box(W, TIMBER_DARK, (gx, 1.32, 0.38), (0.10, 1.96, 1.82))
    M.wood_planks(W, gx + 0.055, -0.52, gx + 0.055, 1.28, 0.35, 2.28, base_col=WOOD_WARM, step=0.13, thick=0.04)
    M.wood_planks(W, gx - 0.055, -0.52, gx - 0.055, 1.28, 0.35, 2.28, base_col=WOOD_MID, step=0.13, thick=0.04)
    M.colbox((gx, 1.30, 0.38), (0.24, 2.05, 1.86))
    M.box(W, TIMBER, (gx, 2.30, 0.38), (0.24, 0.11, 1.90))
    for i in range(11):
        zz = -0.46 + i * 0.175
        M.beam(R, M.tint(TILE_DARK, 0.06), (gx - 0.22, 2.43, zz), (gx + 0.24, 2.34, zz), 0.052, 0.155)
        M.tube(R, TILE_RIDGE, (gx - 0.22, 2.46, zz), (gx + 0.26, 2.37, zz), 0.028, sides=6)
    M.tube(R, TILE_RIDGE, (gx - 0.14, 2.49, -0.52), (gx - 0.14, 2.49, 1.34), 0.036, sides=6)
    for pz in (1.32, 3.72, 4.30):
        M.box(S, STONE_MID, (gx, 0.12, pz), (0.32, 0.26, 0.32), bot_ao=0.78)
        M.box(S, STONE_LIGHT, (gx, 0.27, pz), (0.26, 0.08, 0.26))
        M.box(W, TIMBER, (gx, 1.52, pz), (0.175, 2.58, 0.175), hit=True, bot_ao=0.84)
    M.box(W, TIMBER, (gx, 2.48, 2.52), (0.19, 0.14, 3.28))
    M.box(PL, PLASTER, (gx, 2.66, 2.52), (0.12, 0.26, 3.10), bot_ao=0.90)
    M.box(W, TIMBER, (gx, 2.82, 2.52), (0.21, 0.13, 3.34))
    kz0, kz1 = 3.36, 4.18
    kx = gx - 0.14
    M.box(W, TIMBER_DARK, (kx, 2.43, 2.80), (0.09, 0.06, 2.95))
    M.box(S, STONE_MID, (kx, 0.025, 2.80), (0.11, 0.05, 2.95))
    M.box(W, WOOD_WARM, (kx, 1.21, kz0), (0.056, 2.34, 0.056))
    M.box(W, WOOD_WARM, (kx, 1.21, kz1), (0.056, 2.34, 0.056))
    for yy in (0.07, 0.54, 0.98, 1.42, 1.86, 2.35):
        M.box(W, WOOD_WARM, (kx, yy, (kz0 + kz1) * 0.5), (0.050, 0.042, kz1 - kz0))
    for i in range(6):
        M.box(W, WOOD_MID, (kx, 1.21, kz0 + 0.10 + i * 0.122), (0.034, 2.26, 0.026))
    M.colbox((kx, 1.21, (kz0 + kz1) * 0.5), (0.12, 2.36, kz1 - kz0))
    M.box(W, WOOD_LIGHT, (gx + 0.105, 1.56, 1.32), (0.028, 0.28, 0.125))
    M.box(W, TIMBER, (gx + 0.11, 2.66, 2.50), (0.08, 0.22, 0.08))
    M.tube(MT, IRON_DARK, (gx + 0.14, 2.56, 2.50), (gx + 0.14, 2.49, 2.50), 0.048, sides=10, r2=0.058)
    M.sphere(LG, "fff8ea", (gx + 0.14, 2.39, 2.50), 0.112, 0.112, 0.112, seg=12, rings=8)
    M.kawara_roof_stier(
        R, W, gx, 2.84, 2.05,
        span_along_ridge=4.55, span_across=1.60, rise=0.95, ridge_axis="z",
        tile_color=TILE_SILVER, ridge_color=TILE_RIDGE, eave_wood=TIMBER,
        pitch_overhang=0.42, gable_overhang=0.28, tile_pitch=0.21, rafter_pitch=0.38,
    )
    M.tube(MT, METAL_GREY, (gx + 1.24, 2.75, -0.35), (gx + 1.24, 2.75, 4.45), 0.038, sides=8)
    M.beam(MT, METAL_GREY, (gx + 1.24, 2.72, 4.38), (gx + 0.34, 2.48, 4.34), 0.052)
    pipe_with_straps(gx + 0.34, 2.48, 4.34, gx + 0.34, 0.05, 4.34, r=0.028, n_straps=3)
    M.nojura_ishigaki(S, gx, 4.38, gx, 7.58, base_y=-0.06, height=1.52, thickness=0.56, hit=True)
    M.nojura_ishigaki(S, gx, 7.58, 2.20, 7.58, base_y=-0.06, height=1.38, thickness=0.50, hit=True)
    px, pz = 3.85, 6.75
    M.tube(W, "553f30", (px, 0.0, pz), (px + 0.14, 1.45, pz + 0.10), 0.18, sides=10, r2=0.13, hit=True)
    M.tube(W, "5d4636", (px + 0.14, 1.45, pz + 0.10), (px + 0.28, 2.65, pz + 0.18), 0.13, sides=9, r2=0.085)
    M.tube(W, "634b3a", (px + 0.28, 2.65, pz + 0.18), (px + 0.42, 3.45, pz + 0.28), 0.085, sides=8, r2=0.045)
    M.tube(W, "5d4636", (px + 0.16, 2.15, pz + 0.12), (px + 1.18, 2.72, pz + 0.56), 0.072, sides=7, r2=0.032)
    M.tube(W, "5d4636", (px + 0.22, 2.55, pz + 0.15), (px - 0.58, 3.15, pz - 0.36), 0.068, sides=7, r2=0.030)


def build_kura_storehouse():
    """HOLLOW Walk-In Seto-Naikai Dozo Storehouse (土蔵 / Kura, EP18 04:15, EP26 12:35 & 16:55)!
    Footprint: x = -6.70..-1.70 (w=5.0), z = -9.15..-4.75 (d=4.4), floor y = 0.44, eave y = 4.05!
    Open double fireproof cedar doors at dx = -4.00, dz = -4.75 facing +Z into courtyard!
    """
    kx, kz = -4.20, -6.95
    w, d = 5.00, 4.40
    x0, x1 = kx - w * 0.5, kx + w * 0.5  # -6.70 .. -1.70
    z0, z1 = kz - d * 0.5, kz + d * 0.5  # -9.15 .. -4.75
    floor_y = 0.44
    eave_y = 4.05
    wt = 0.26  # thick authentic fireproof earth-plaster kura walls

    # 1. Stepped ashlar plinth & sealed dark subfloor + wide plank interior floor (ZERO white seam gaps!)
    M.box(S, STONE_MID, (kx, 0.20, kz), (w + 0.28, 0.44, d + 0.28), hit=True, bot_ao=0.75)
    M.box(S, STONE_LIGHT, (kx, 0.42, kz), (w + 0.20, 0.06, d + 0.20))
    M.box(W, "38261a", (kx, floor_y + 0.004, kz), (w - 0.18, 0.024, d - 0.18))  # solid dark subfloor sealing all seams!
    for i in range(18):
        xx = x0 + 0.30 + i * ((w - 0.60) / 18.0)
        M.box(W, M.tint("4d3626", 0.06), (xx, floor_y + 0.016, kz), ((w - 0.60) / 18.0 - 0.004, 0.024, d - 0.36))

    # 2. HOLLOW Thick Fireproof Shikkui Plaster Walls (open 1.50m doorway centered at dx = -4.00, z = z1!)
    dx = -4.00
    dl, dr = dx - 0.76, dx + 0.76  # -4.76 .. -3.24
    # West, East, North walls
    M.box(PL, PLASTER_KURA, (x0 + wt * 0.5, 2.25, kz), (wt, 3.62, d), hit=True, bot_ao=0.88)
    M.box(PL, PLASTER_KURA, (x1 - wt * 0.5, 2.25, kz), (wt, 3.62, d), hit=True, bot_ao=0.88)
    M.box(PL, PLASTER_KURA, (kx, 2.25, z0 + wt * 0.5), (w, 3.62, wt), hit=True, bot_ao=0.88)
    # South doorway wall (left pier, right pier, upper header above y=2.52)
    M.box(PL, PLASTER_KURA, ((x0 + dl) * 0.5, 2.25, z1 - wt * 0.5), (dl - x0, 3.62, wt), hit=True, bot_ao=0.88)
    M.box(PL, PLASTER_KURA, ((dr + x1) * 0.5, 2.25, z1 - wt * 0.5), (x1 - dr, 3.62, wt), hit=True, bot_ao=0.88)
    M.box(PL, PLASTER_KURA, (dx, 3.29, z1 - wt * 0.5), (dr - dl + 0.08, 1.54, wt), hit=True)
    # Exterior dark charcoal lower splash skirt (namako base) — cleanly broken around doorway!
    M.box(W, "393a3e", (x0 - 0.015, 0.88, kz), (0.04, 0.84, d + 0.04))
    M.box(W, "393a3e", (x1 + 0.015, 0.88, kz), (0.04, 0.84, d + 0.04))
    M.box(W, "393a3e", (kx, 0.88, z0 - 0.015), (w + 0.04, 0.84, 0.04))
    M.box(W, "393a3e", ((x0 + dl) * 0.5, 0.88, z1 + 0.015), (dl - x0, 0.84, 0.04))
    M.box(W, "393a3e", ((dr + x1) * 0.5, 0.88, z1 + 0.015), (x1 - dr, 0.84, 0.04))

    # Stepped fireproof plaster jamb + SWUNG-OPEN heavy iron-strapped double doors!
    M.box(PL, shade(PLASTER_KURA, 0.90), (dl - 0.06, 1.50, z1 + 0.08), (0.14, 2.16, 0.16))
    M.box(PL, shade(PLASTER_KURA, 0.90), (dr + 0.06, 1.50, z1 + 0.08), (0.14, 2.16, 0.16))
    M.box(PL, shade(PLASTER_KURA, 0.90), (dx, 2.58, z1 + 0.08), (1.84, 0.18, 0.16))
    for sgn, hx in ((-1, dl + 0.02), (1, dr - 0.02)):
        dyaw = sgn * 1.95  # swung wide open outward (~112 deg!)
        co_k, si_k = cos(dyaw), sin(dyaw)
        dcx = hx - sgn * co_k * 0.38
        dcz = z1 + 0.12 - sgn * si_k * 0.38
        M.box(W, "302722", (dcx, 1.48, dcz), (0.74, 2.02, 0.09), yaw=dyaw, hit=True)
        for yy in (0.78, 1.48, 2.12):
            M.box(MT, IRON_DARK, (dcx, yy, dcz), (0.72, 0.05, 0.105), yaw=dyaw)
    # Tiled pent roof awning over doorway + granite entry threshold & smooth convex walk-up ramp!
    for sx in (-0.92, 0.92):
        M.beam(W, TIMBER_DARK, (dx + sx, 2.38, z1 + 0.04), (dx + sx, 2.74, z1 + 0.68), 0.085)
    for i in range(11):
        xx = dx - 1.00 + i * 0.20
        M.beam(R, M.tint(TILE_DARK, 0.06), (xx, 3.06, z1 + 0.02), (xx, 2.68, z1 + 0.80), 0.052, 0.18)
        M.tube(R, TILE_RIDGE, (xx, 3.09, z1 + 0.02), (xx, 2.72, z1 + 0.82), 0.026, sides=6)
    M.box(S, STONE_LIGHT, (dx, 0.11, z1 + 0.52), (1.88, 0.22, 0.72), bot_ao=0.78)
    # Crest strictly IN FRONT of stone plinth (z1 + 0.22 > z1 + 0.14) and bridge flat into floor -> ZERO vertical lip!
    vs_kr = [
        (dl + 0.04, -0.10, z1 + 0.22), (dr - 0.04, -0.10, z1 + 0.22), (dr - 0.04, floor_y + 0.015, z1 + 0.22), (dl + 0.04, floor_y + 0.015, z1 + 0.22),
        (dl + 0.04, -0.10, z1 + 1.28), (dr - 0.04, -0.10, z1 + 1.28), (dr - 0.04, 0.015, z1 + 1.28), (dl + 0.04, 0.015, z1 + 1.28),
    ]
    M.solid(M.col_name, "808080", vs_kr)
    M.colbox((dx, floor_y - 0.10, z1 + 0.04), (dr - dl - 0.08, 0.23, 0.42))

    # 3. Exposed King-Post Roof Trusses, Rear High 4x4 Barred Gable Window, Bare Bulb & White Chochin (e26_1235!)
    for end_x, sgn in ((x1, 1), (x0, -1)):
        pts = [(end_x, eave_y, z0), (end_x, eave_y, z1), (end_x, eave_y + 1.62, kz)]
        M.face(PL, shade(PLASTER_KURA, 0.95), pts if sgn > 0 else pts[::-1])
        M.face(PL, shade(PLASTER_KURA, 0.86), pts[::-1] if sgn > 0 else pts)  # interior plaster gable!
    M.kawara_roof_stier(
        R, W, kx, eave_y, kz,
        span_along_ridge=w + 0.40, span_across=d, rise=1.65, ridge_axis="x",
        tile_color=TILE_DARK, ridge_color=TILE_RIDGE, eave_wood="342f2c",
        pitch_overhang=0.48, gable_overhang=0.40, tile_pitch=0.22, rafter_pitch=0.44,
    )
    # Dark exposed interior trusses & collar beams
    M.box(W, TIMBER_DARK, (kx, eave_y + 1.50, kz), (w - 0.35, 0.16, 0.16))
    for tx_t in (-5.65, -4.20, -2.75):
        M.box(W, TIMBER_DARK, (tx_t, eave_y - 0.06, kz), (0.14, 0.16, d - 0.45))
        M.box(W, TIMBER_DARK, (tx_t, eave_y + 0.72, kz), (0.12, 1.48, 0.12))
        M.beam(W, TIMBER_DARK, (tx_t, eave_y - 0.04, z0 + 0.25), (tx_t, eave_y + 1.48, kz), 0.11)
        M.beam(W, TIMBER_DARK, (tx_t, eave_y - 0.04, z1 - 0.25), (tx_t, eave_y + 1.48, kz), 0.11)
    # High backlit 4x4 barred gable window on North/East wall + hanging bare bulb & white ribbed lantern (提灯)!
    M.box(LG, "f6f1de", (kx, 3.35, z0 + 0.27), (0.96, 0.72, 0.04))
    for bx_w in (-4.52, -4.31, -4.09, -3.88):
        M.box(MT, IRON_DARK, (bx_w, 3.35, z0 + 0.30), (0.025, 0.72, 0.025))
    M.tube(MT, "2b2e30", (kx, eave_y + 1.44, kz + 0.25), (kx, 3.25, kz + 0.25), 0.009, sides=6)
    M.sphere(LG, "fff3ca", (kx, 3.16, kz + 0.25), 0.075, 0.088, 0.075, seg=10, rings=6)  # bare hanging bulb
    M.tube(MT, "2b2e30", (kx - 0.85, eave_y - 0.08, kz - 0.40), (kx - 0.85, 3.20, kz - 0.40), 0.008, sides=5)
    M.sphere(LG, "f6f1e0", (kx - 0.85, 2.94, kz - 0.40), 0.16, 0.22, 0.16, seg=12, rings=8)  # white ribbed chochin!

    # 4. KURA ICONIC TREASURES & MEZZANINE LOFT (e26_1235, e26_1655, e18_0415!)
    # Right-side Wooden Mezzanine Loft supported on BOTH front & back posts + Steep Open-Riser Stairs!
    M.box(W, TIMBER, (-2.56, 2.50, -7.52), (1.22, 0.10, 2.66), hit=True)
    M.box(W, TIMBER_DARK, (-3.14, 1.46, -6.22), (0.12, 2.08, 0.12), hit=True)
    M.box(W, TIMBER_DARK, (-3.14, 1.46, -8.80), (0.12, 2.08, 0.12), hit=True)
    for ox in (-0.28, 0.28):
        M.beam(W, TIMBER_DARK, (-2.60 + ox, floor_y, -5.12), (-2.60 + ox, 2.52, -6.32), 0.06, 0.12)
    for st in range(8):
        t = (st + 0.5) / 8.0
        M.box(W, WOOD_MID, (-2.60, floor_y + t * 2.06, -5.12 - t * 1.18), (0.58, 0.04, 0.18))
    # Detailed Heirloom Tansu Chest with recessed drawer fronts, iron corner brackets & circular bail pulls!
    M.box(W, "593624", (-2.42, 2.92, -8.35), (0.64, 0.74, 0.92))
    M.box(W, "785236", (-2.45, 2.74, -7.15), (0.56, 0.38, 0.64))
    M.box(W, "593624", (-4.30, floor_y + 0.62, -8.52), (1.42, 1.20, 0.64), hit=True)
    for dr_i in range(4):
        dy_dr = floor_y + 0.18 + dr_i * 0.28
        M.box(W, "6b432d", (-4.30, dy_dr, -8.19), (1.30, 0.23, 0.028))
        for px_h in (-4.68, -3.92):
            M.box(MT, IRON_DARK, (px_h, dy_dr, -8.17), (0.12, 0.045, 0.022))
    for cx_b in (-4.99, -3.61):
        for cy_b in (floor_y + 0.06, floor_y + 1.18):
            M.box(MT, IRON_DARK, (cx_b, cy_b, -8.19), (0.09, 0.09, 0.032))
    for k in range(4):
        M.box(CL, "dcd5be", (-5.42, floor_y + 0.12 + k * 0.14, -8.48), (0.42, 0.12, 0.32), yaw=0.05 * k)

    # Left-Wall 4-Tier Shelving Unit (boxes & scrolls aligned cleanly inside bays — zero divider clipping!)
    sx_k = -6.12
    for oz in (-8.50, -7.35, -6.20):
        M.box(W, TIMBER, (sx_k, floor_y + 1.15, oz), (0.48, 2.28, 0.06), hit=True)
    for tier in range(4):
        yy = floor_y + 0.12 + tier * 0.56
        M.box(W, WOOD_MID, (sx_k, yy, -7.35), (0.50, 0.045, 2.38))
        for bz_bx in (-8.15, -7.68, -6.96, -6.52):
            M.box(W, M.tint("9d774c", 0.12), (sx_k, yy + 0.16, bz_bx), (0.36, 0.26, 0.34))

    # Front-Left Iconic Props: Ø1.05m Spoked Cart Wheel + 3 Djembe Drums + Detailed Brass-Horn Gramophone!
    wx_c, wy_c, wz_c = -6.28, floor_y + 0.54, -5.50
    for k in range(16):
        a0, a1 = tau * k / 16.0, tau * (k + 1) / 16.0
        M.tube(W, "62412c", (wx_c, wy_c + sin(a0) * 0.50, wz_c + cos(a0) * 0.50), (wx_c, wy_c + sin(a1) * 0.50, wz_c + cos(a1) * 0.50), 0.034, sides=6)
    for k in range(8):
        a = tau * k / 8.0
        M.tube(W, "785236", (wx_c, wy_c, wz_c), (wx_c, wy_c + sin(a) * 0.49, wz_c + cos(a) * 0.49), 0.018, sides=5)
    for dx_d, dz_d, dh_d in ((-5.58, -5.55, 0.56), (-5.28, -5.85, 0.48), (-5.62, -6.02, 0.52)):
        M.tube(W, "754b2c", (dx_d, floor_y, dz_d), (dx_d, floor_y + dh_d * 0.55, dz_d), 0.085, sides=10, r2=0.068)
        M.tube(W, "8a5a36", (dx_d, floor_y + dh_d * 0.55, dz_d), (dx_d, floor_y + dh_d, dz_d), 0.068, sides=10, r2=0.145)
        M.tube(CL, "e2d4b4", (dx_d, floor_y + dh_d - 0.02, dz_d), (dx_d, floor_y + dh_d + 0.01, dz_d), 0.142, sides=10)
    # Detailed Brass-Horn Gramophone (wooden case, black vinyl turntable, tonearm & flared brass horn!)
    gx_m, gz_m = -5.55, -7.20
    M.box(W, "8c643c", (gx_m, floor_y + 0.24, gz_m), (0.50, 0.48, 0.50), hit=True)
    M.box(W, ROSEWOOD, (gx_m, floor_y + 0.56, gz_m), (0.36, 0.15, 0.36))
    M.tube(MT, "242629", (gx_m, floor_y + 0.64, gz_m), (gx_m, floor_y + 0.66, gz_m), 0.14, sides=16)  # vinyl record platter!
    M.tube(MT, "cfa649", (gx_m - 0.10, floor_y + 0.64, gz_m - 0.10), (gx_m - 0.10, floor_y + 0.80, gz_m - 0.10), 0.022, sides=8)
    M.tube(MT, "cfa649", (gx_m - 0.10, floor_y + 0.80, gz_m - 0.10), (gx_m + 0.14, floor_y + 0.98, gz_m + 0.08), 0.028, sides=14, r2=0.18)

    # Front-Right Iconic Props: Shigaraki Tanuki + Red Daruma + Red-Gold Shishigashira Mask + Glass Cabinet!
    # 0.95m Ceramic Shigaraki Tanuki Statue (x=-2.45, z=-5.50)
    tx_t, tz_t = -2.35, -5.45
    M.sphere(S, "825a3c", (tx_t, floor_y + 0.30, tz_t), 0.21, 0.26, 0.19, seg=10, rings=7)
    M.sphere(S, "d8ccb4", (tx_t - 0.06, floor_y + 0.28, tz_t), 0.17, 0.20, 0.15, seg=10, rings=6)  # cream belly
    M.sphere(S, "7c5436", (tx_t, floor_y + 0.62, tz_t), 0.15, 0.14, 0.15, seg=10, rings=6)
    M.tube(W, "b99558", (tx_t, floor_y + 0.72, tz_t), (tx_t, floor_y + 0.88, tz_t), 0.27, sides=12, r2=0.04)  # woven straw hat!
    # Bright Crimson Daruma Doll + Red-Gold Shishigashira Lion Mask on wooden display chest
    M.box(W, "62402a", (-2.30, floor_y + 0.36, -6.55), (0.52, 0.72, 1.05), hit=True)
    M.sphere(CL, "c82824", (-2.30, floor_y + 0.92, -6.28), 0.17, 0.19, 0.17, seg=10, rings=7)  # Red Daruma!
    M.sphere(CL, "f2e8d4", (-2.42, floor_y + 0.96, -6.28), 0.08, 0.06, 0.11, seg=8, rings=4)  # Daruma face
    M.box(CL, "c42622", (-2.30, floor_y + 0.92, -6.82), (0.28, 0.28, 0.30))                    # Red Shishigashira lion head!
    M.box(MT, "d8b04a", (-2.44, floor_y + 0.96, -6.82), (0.04, 0.08, 0.22))                    # Gold eyes & teeth!

    # Exterior ceramic jars & bamboo broom outside Kura left corner
    for jx, jz, jr, jh in ((x0 + 0.85, z1 + 0.42, 0.24, 0.52), (x0 + 0.38, z1 + 0.36, 0.19, 0.42)):
        M.tube(S, "6e4532", (jx, 0.0, jz), (jx, jh * 0.55, jz), jr * 0.78, sides=10, r2=jr, hit=True)
        M.tube(S, "5d3828", (jx, jh * 0.55, jz), (jx, jh, jz), jr, sides=10, r2=jr * 0.72)


def build_sculpted_toro_lantern(lx, lz):
    M.tube(S, STONE_MID, (lx, 0.0, lz), (lx, 0.18, lz), 0.36, sides=6, r2=0.33, hit=True)
    M.tube(S, STONE_LIGHT, (lx, 0.18, lz), (lx, 0.28, lz), 0.30, sides=6, r2=0.20)
    M.tube(S, STONE_LIGHT, (lx, 0.28, lz), (lx, 0.96, lz), 0.125, sides=10, r2=0.105, hit=True)
    M.tube(S, STONE_MID, (lx, 0.58, lz), (lx, 0.66, lz), 0.142, sides=10, r2=0.142)
    M.tube(S, STONE_MID, (lx, 0.96, lz), (lx, 1.08, lz), 0.14, sides=6, r2=0.28)
    M.tube(S, STONE_LIGHT, (lx, 1.08, lz), (lx, 1.13, lz), 0.28, sides=6, r2=0.27)
    M.tube(LG, "fff0c8", (lx, 1.14, lz), (lx, 1.42, lz), 0.14, sides=6, r2=0.14)
    for k in range(6):
        a = tau * k / 6.0
        M.box(S, STONE_LIGHT, (lx + cos(a) * 0.19, 1.28, lz + sin(a) * 0.19), (0.055, 0.30, 0.055), yaw=-a)
    M.tube(S, STONE_MID, (lx, 1.42, lz), (lx, 1.54, lz), 0.42, sides=6, r2=0.22)
    M.tube(S, STONE_LIGHT, (lx, 1.54, lz), (lx, 1.62, lz), 0.22, sides=6, r2=0.07)
    M.sphere(S, STONE_LIGHT, (lx, 1.69, lz), 0.075, 0.095, 0.075, seg=8, rings=5)


def build_courtyard_fence_and_roadside():
    def fence_run(x0, z0, x1, z1, h=2.00):
        dx, dz = x1 - x0, z1 - z0
        length = (dx * dx + dz * dz) ** 0.5
        if length < 0.1:
            return
        yaw = 0.0 if abs(dz) < 1e-5 else (-pi * 0.5 if dz > 0 else pi * 0.5)
        M.box(S, STONE_MID, ((x0 + x1) * 0.5, 0.12, (z0 + z1) * 0.5), (length + 0.10, 0.28, 0.18), yaw=yaw, bot_ao=0.76)
        M.wood_planks(W, x0, z0, x1, z1, 0.22, h, base_col=FENCE_TAN, step=0.145, thick=0.045, bot_ao=0.80, top_ao=0.96)
        M.box(W, shade(FENCE_TAN, 0.78), ((x0 + x1) * 0.5, h + 0.035, (z0 + z1) * 0.5), (length + 0.10, 0.075, 0.13), yaw=yaw)
        for yy in (0.52, 1.42):
            M.box(W, shade(FENCE_TAN, 0.84), ((x0 + x1) * 0.5, yy, (z0 + z1) * 0.5), (length, 0.065, 0.095), yaw=yaw)
        n_posts = max(2, int(round(length / 1.75)))
        for i in range(n_posts + 1):
            t = i / n_posts
            M.box(W, TIMBER, (x0 + dx * t, h * 0.5 + 0.04, z0 + dz * t), (0.11, h + 0.08, 0.11))
        M.colbox(((x0 + x1) * 0.5, h * 0.5, (z0 + z1) * 0.5), (length, h, 0.18), yaw=yaw)

    fence_run(-7.1, -9.4, -7.1, 7.58)
    fence_run(-7.1, 7.58, 2.25, 7.58)
    fence_run(-7.1, -9.4, 4.85, -9.4)
    fence_run(4.85, -9.4, 4.85, -5.5)
    M.box(S, "aba391", (3.6, 0.012, 2.6), (5.8, 0.024, 9.2))
    M.box(S, "a69e8d", (-0.8, 0.012, -4.4), (7.6, 0.024, 3.6))
    M.box(S, "a8a296", (6.05, 0.012, 0.85), (2.75, 0.024, 13.6))
    M.box(S, "8a857a", (7.28, 0.010, 0.85), (0.36, 0.022, 13.6))
    for gz in (-3.2, 2.2, 6.0):
        M.box(MT, "464c52", (7.28, 0.016, gz), (0.30, 0.014, 0.92))
        for k in range(7):
            M.box(MT, "2b2f33", (7.28, 0.024, gz - 0.36 + k * 0.12), (0.26, 0.006, 0.022))

    steps = [
        (7.15, 1.75, 0.72, 0.52, 0.06), (6.45, 1.98, 0.70, 0.50, -0.08),
        (5.72, 2.24, 0.68, 0.50, 0.10), (4.96, 2.48, 0.72, 0.52, -0.05),
        (4.18, 2.66, 0.68, 0.48, 0.08), (3.40, 2.72, 0.66, 0.50, -0.06),
        (2.70, 2.68, 0.64, 0.48, 0.04), (3.38, 3.58, 0.62, 0.46, 0.22),
        (2.85, 4.42, 0.64, 0.48, -0.14), (2.35, 5.26, 0.60, 0.46, 0.12),
        (2.25, -0.45, 0.62, 0.46, -0.10), (1.45, -1.50, 0.62, 0.48, 0.16),
        (-0.20, -4.10, 0.66, 0.50, -0.08), (-1.75, -4.15, 0.66, 0.50, 0.12),
        (-3.20, -4.20, 0.68, 0.52, -0.06),
    ]
    for sx, sz, sw, sd, syaw in steps:
        M.box(S, M.tint(STONE_LIGHT, 0.06), (sx, 0.025, sz), (sw, 0.028, sd), yaw=syaw)

    build_sculpted_toro_lantern(3.65, 5.65)
    bx, bz = 2.30, 6.25
    M.tube(S, "6e7265", (bx, 0.0, bz), (bx, 0.04, bz), 0.72, sides=10)
    M.tube(S, STONE_MID, (bx, 0.02, bz), (bx, 0.44, bz), 0.36, sides=10, r2=0.40, hit=True)
    M.tube(GL, "437888", (bx, 0.42, bz), (bx, 0.45, bz), 0.26, sides=10)
    M.tube(W, "627842", (bx - 0.32, 0.0, bz + 0.32), (bx - 0.32, 0.80, bz + 0.32), 0.042, sides=8)
    M.tube(W, "879452", (bx - 0.34, 0.74, bz + 0.32), (bx - 0.02, 0.67, bz + 0.04), 0.036, sides=8)
    M.fieldstone_boulder(S, "828475", (1.55, 0.24, 6.65), 0.56, 0.38, 0.42, yaw=0.4, sides=7)
    M.fieldstone_boulder(S, "797e6e", (4.22, 0.20, 6.12), 0.46, 0.32, 0.36, yaw=-0.5, sides=7)


def main():
    build_main_house()
    build_right_projecting_wing()
    build_kabukimon_gate_and_wall()
    build_kura_storehouse()
    build_courtyard_fence_and_roadside()
    out = Path(__file__).resolve().parents[1] / "assets/village/KatoResidence.glb"
    M.export(out)


if __name__ == "__main__":
    main()
