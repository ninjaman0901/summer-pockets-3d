"""S-Tier Two-Story Walkable Torishirojima Elementary School Interior (鳥白島小学校 校舎室内).
Grounded in Summer Pockets Anime EP09 (05:56 Classroom, 06:09 School Library, 06:26 Blackboard),
EP17 (PA Broadcast Room), and EP24 (Lantern Craft Class).

Mounted at (0, 0, 0) as a child of B03_School (world (-297, 26.4, -146), rotation_degrees.y = 180).
Fits strictly inside the hollowed 1F/2F envelope of B03_School.glb (y = 0.46..6.18m) with ZERO
overlap into the roof, crossing, gym, swimming pool, SchoolAscent climb anchors, or 3F Attic (y >= 8.03m)!

Walk-in route:
- Walk up the front courtyard steps (smooth invisible ramp collider y = 0.01..0.46m) into the portico
  at x = 8.66, z = -2.85, through the slid-open double wooden entrance doors into 1F 昇降口 (Main Foyer).
- 1F (y = 0.46m): 昇降口 (Shoe Lockers), 44m Sunlit North Corridor (手洗い場), １年・２年 教室 (EP09 Hero
  Classroom), 職員室 (Faculty & PA Broadcast Room), 図書室 (EP09 Hero School Library), ５年・６年 教室, 図工室.
- Central Sunlit Switchback Wooden Staircase (中央階段, slope 22.5 deg, width 1.35m) climbing smoothly
  from 1F (y = 0.46m) -> Mid-Landing (y = 1.93m) -> 2F (y = 3.40m).
- 2F (y = 3.40m): 二階ホール (Clock Balcony Hall), ３年・４年 教室 (Pool-View), 理科室 (Science & Specimen
  Room), 郷土資料室 (Island Folklore Archive), 音楽室 (Music Room with Upright Piano).

Run from project root: python3 tools/build_school_interior.py
"""
from math import cos, pi, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from anime_mesh_lib import MeshBuilder, shade

BASE = Path(__file__).resolve().parents[1]
M = MeshBuilder(seed=202609, col_name="SchoolInteriorSolids-colonly")

# Material groups matching scripts/anime_landmarks.gd FINISH_MAP
W = "TimberWood"
S = "Stonework"
MT = "MetalTrim"
GL = "WindowGlass"
LG = "LampGlow"
PL = "PlasterWall"
CL = "PaintedCloth"

# Authentic Summer Pockets EP09 Showa Wooden School Palette
FLOOR_OAK = "967452"        # Sun-warmed aged oak school floorboards
FLOOR_DARK = "7d5d3f"
WAINSCOT = "6f523b"         # Vertical wood wainscoting (ep09_class_back / ep09_blackboard_wide)
WOOD_TRIM = "503827"        # Dark oak mouldings, rails, frames
WOOD_DESK = "876342"        # Showa all-wood student desks & library reading tables
WOOD_CHAIR = "785639"
WOOD_LIGHT = "a6835d"       # Lighter maple/cedar trim & podium boards
PLASTER = "e5dfc8"          # Warm aged ivory classroom plaster
CEIL_CREAM = "ebe6d6"       # Slatted cream acoustic school ceiling
GENKAN_TILE = "929088"      # Entrance foyer terrazzo floor
GENKAN_GROUT = "787670"
BOARD_GREEN = "3a4d42"      # Classic dusty dark-green chalkboard
SLATE_TOP = "383e44"        # Science lab slate benchtop
TILE_SINK = "d4e0dc"        # Pale seafoam ceramic corridor handwashing sink
CURTAIN_LINEN = "ede7d4"    # Gathered cream linen library curtains
PIANO_EBONY = "282628"      # Glossy dark ebony upright piano

BOOK_PALETTE = (
    "395370", "7c3a38", "3c6248", "b08642", "d4cbb2",
    "5a496b", "8c563a", "4a727a", "9a4854", "6e7550",
)
ART_PALETTE = ("d86b58", "568eb8", "6ea862", "e2be52", "a86ea2", "e2964e")

# Core B03_School envelope constants (exact match with tools/build_school_rebuild.py!)
LO_X, HI_X = -9.16, 34.83
Z_NORTH, Z_SOUTH = -12.06, -4.14
Z_CORR = -9.80              # Partition wall centerline (corridor z=-12.06..-9.88, rooms z=-9.72..-4.14)
XA_IN, XB_IN = 5.30, 12.02  # Clock tower inner walls
CX = 8.66
Z_BACK = -15.10             # Stairwell back inner wall
Z_PORT = -3.08              # Front portico inner wall

Y1 = 0.46                   # 1F finished floor (flush with exterior porch y=0.457!)
Y1_C = 3.24                 # 1F ceiling (clear height 2.78m)
Y2 = 3.40                   # 2F finished floor
Y2_C = 6.18                 # 2F ceiling (clear height 2.78m; safely under 6.40 roof / 8.03 attic!)
Y_MID = 1.93                # Staircase mid-landing elevation


def _compute_wing_holes():
    """Exact window cutouts matching tools/build_school_rebuild.py so interior lining never blocks light."""
    holes = []
    lo, hi = -9.4, 35.07
    xa, xb = 5.06, 12.26
    for x0, x1, n in [(lo, 6.23, 4), (11.09, hi, 6)]:
        k = (x1 - x0) / n
        for i in range(n):
            xx = x0 + i * k
            a, b = xx + k * 0.148, xx + k * 0.852
            if x0 < 0:
                b = min(b, xa - 0.12)
            else:
                a = max(a, xb + 0.12)
            if b - a < 0.45:
                continue
            for j, y in enumerate((1.191, 4.642)):
                ht = 1.263 if j == 0 else 1.106
                holes.append((a - 0.03, b + 0.03, y - 0.03, y + ht + 0.03))
    return holes


WING_HOLES = _compute_wing_holes()
STAIR_HOLES = [(7.22, 10.10, 2.32, 4.98)]
PORTICO_HOLES = [(CX - 1.16, CX + 1.16, 0.42, 2.58), (CX - 1.19, CX + 1.19, 4.00, 5.48)]


def _sub_intervals(x0, x1, cuts):
    cuts = sorted((max(x0, a), min(x1, b)) for a, b in cuts if min(x1, b) > max(x0, a) + 1e-4)
    merged = []
    for a, b in cuts:
        if merged and a <= merged[-1][1] + 1e-4:
            merged[-1] = (merged[-1][0], max(merged[-1][1], b))
        else:
            merged.append((a, b))
    out = []
    cur = x0
    for a, b in merged:
        if a > cur + 1e-4:
            out.append((cur, a))
        cur = max(cur, b)
    if x1 > cur + 1e-4:
        out.append((cur, x1))
    return out


def wall_liner_z(x0, x1, fy, cy, z_face, normal_sign, holes):
    """Interior oak wainscoting + chair rail + cream plaster lining along a Z-facing perimeter wall."""
    wy = fy + 1.08
    t = 0.032
    zc = z_face + normal_sign * (t * 0.5)
    # Collect bands split by wainscot line and any hole boundaries
    ys = sorted({fy, wy, cy} | {y for _, _, ha, hb in holes for y in (ha, hb) if fy < y < cy})
    for ya, yb in zip(ys, ys[1:]):
        if yb - ya < 1e-3:
            continue
        ym = 0.5 * (ya + yb)
        cuts = [(ha, hb) for ha, hb, hya, hyb in holes if hya < yb - 1e-3 and hyb > ya + 1e-3]
        g, col = (W, WAINSCOT) if ym < wy else (PL, PLASTER)
        for xa, xb in _sub_intervals(x0, x1, cuts):
            M.box(g, col, ((xa + xb) * 0.5, ym, zc), (xb - xa, yb - ya, t), bot_ao=0.88, top_ao=0.98)
            if ym < wy and (yb - ya) > 0.25:
                # Subtle vertical wainscoting stiles every 0.45m for Showa tongue-and-groove look
                n_st = max(1, int((xb - xa) / 0.48))
                for k in range(1, n_st):
                    sx = xa + (xb - xa) * k / n_st
                    M.box(W, shade(WAINSCOT, 0.80), (sx, ym, zc + normal_sign * 0.014), (0.018, yb - ya, 0.012))
    # Horizontal chair rail at wy and baseboard at fy + 0.05 (clipped by holes)
    for ry, rh, rd in ((fy + 0.055, 0.11, 0.042), (wy, 0.055, 0.052), (cy - 0.04, 0.08, 0.045)):
        cuts = [(ha, hb) for ha, hb, hya, hyb in holes if hya < ry + rh * 0.5 and hyb > ry - rh * 0.5]
        for xa, xb in _sub_intervals(x0, x1, cuts):
            M.box(W, WOOD_TRIM, ((xa + xb) * 0.5, ry, z_face + normal_sign * rd * 0.5), (xb - xa, rh, rd))


def solid_wall_x(x, z0, z1, fy, cy, thickness=0.14, hit=True):
    """Interior room-dividing cross-wall perpendicular to X with oak wainscoting & cream plaster on BOTH sides."""
    wy = fy + 1.08
    dz = z1 - z0
    cz = 0.5 * (z0 + z1)
    M.box(W, WAINSCOT, (x, 0.5 * (fy + wy), cz), (thickness, wy - fy, dz), hit=hit, bot_ao=0.86)
    M.box(PL, PLASTER, (x, 0.5 * (wy + cy), cz), (thickness, cy - wy, dz), hit=hit, bot_ao=0.92)
    M.box(W, WOOD_TRIM, (x, wy, cz), (thickness + 0.04, 0.055, dz))
    M.box(W, WOOD_TRIM, (x, fy + 0.055, cz), (thickness + 0.03, 0.11, dz))
    M.box(W, WOOD_TRIM, (x, cy - 0.04, cz), (thickness + 0.03, 0.08, dz))
    # Vertical timber wall posts at both ends and center
    for pz in (z0 + 0.07, cz, z1 - 0.07):
        M.box(W, WOOD_TRIM, (x, 0.5 * (fy + cy), pz), (thickness + 0.035, cy - fy, 0.10))


def corridor_partition(x0, x1, fy, cy, door_centers):
    """Iconic Japanese wooden school corridor wall (z = Z_CORR = -9.80) with:
    - Oak wainscoting below (y = fy..fy+1.08)
    - Open wooden-mullion corridor windows above (y = fy+1.08..fy+2.24) so classrooms are visible from hall!
    - Slid-open wooden glass-grid classroom sliding doors (clear 1.38m width x 2.18m height!)
    """
    wy = fy + 1.08
    hy = fy + 2.22
    t = 0.16
    door_half = 0.69  # 1.38m wide clear opening!
    door_spans = [(dc - door_half, dc + door_half) for dc in door_centers]

    # Top header plaster beam continuous across full span (above y = fy + 2.22 -> clear headroom 2.22m!)
    M.box(PL, PLASTER, (0.5 * (x0 + x1), 0.5 * (hy + cy), Z_CORR), (x1 - x0, cy - hy, t), hit=True)
    M.box(W, WOOD_TRIM, (0.5 * (x0 + x1), hy, Z_CORR), (x1 - x0, 0.075, t + 0.03))
    M.box(W, WOOD_TRIM, (0.5 * (x0 + x1), cy - 0.04, Z_CORR), (x1 - x0, 0.08, t + 0.03))

    # Solid wall segments between doors: lower wainscot + upper framed corridor windows (open sightlines!)
    for xa, xb in _sub_intervals(x0, x1, door_spans):
        w = xb - xa
        xm = 0.5 * (xa + xb)
        # Lower wainscoting (solid collision)
        M.box(W, WAINSCOT, (xm, 0.5 * (fy + wy), Z_CORR), (w, wy - fy, t), hit=True, bot_ao=0.84)
        M.box(W, WOOD_TRIM, (xm, wy, Z_CORR), (w, 0.06, t + 0.04))
        M.box(W, WOOD_TRIM, (xm, fy + 0.05, Z_CORR), (w, 0.10, t + 0.03))
        # Structural timber posts at segment ends
        for px in (xa + 0.055, xb - 0.055):
            M.box(W, WOOD_TRIM, (px, 0.5 * (fy + cy), Z_CORR), (0.11, cy - fy, t + 0.02), hit=True)
        # Corridor-side framed glass mullions (y = wy..hy) with invisible collision barrier so player stays on path
        if w > 0.65:
            M.colbox((xm, 0.5 * (wy + hy), Z_CORR), (w, hy - wy, 0.06))
            n_mull = max(2, int(w / 0.85))
            for k in range(1, n_mull):
                mx = xa + w * k / n_mull
                M.box(W, WOOD_TRIM, (mx, 0.5 * (wy + hy), Z_CORR), (0.045, hy - wy, 0.06))
            # Horizontal mid-rail across corridor window panes
            M.box(W, WOOD_TRIM, (xm, wy + (hy - wy) * 0.55, Z_CORR), (w - 0.10, 0.038, 0.055))

    # Slid-open wooden sliding door leaf parked neatly beside each doorway (zero obstruction in doorway!)
    for dc in door_centers:
        # Door jambs & top/bottom slide tracks
        M.box(W, WOOD_TRIM, (dc, fy + 0.012, Z_CORR), (door_half * 2.0 + 0.16, 0.022, t + 0.02))
        # Parked sliding door leaf shifted +1.05m or -1.05m onto adjacent wall (check bounds!)
        park_dir = 1.0 if (dc + 1.55 < x1) else -1.0
        px = dc + park_dir * (door_half + 0.42)
        dz = Z_CORR - 0.105  # tucked cleanly on corridor face of track
        M.box(W, WOOD_DESK, (px, fy + 0.52, dz), (0.86, 1.04, 0.042))  # lower wood panel
        # Upper open-grid wooden door frame
        M.box(W, WOOD_DESK, (px - 0.40, fy + 1.58, dz), (0.06, 1.12, 0.042))
        M.box(W, WOOD_DESK, (px + 0.40, fy + 1.58, dz), (0.06, 1.12, 0.042))
        M.box(W, WOOD_DESK, (px, fy + 2.13, dz), (0.86, 0.06, 0.042))
        M.box(W, WOOD_DESK, (px, fy + 1.60, dz), (0.78, 0.03, 0.03))
        M.box(W, WOOD_DESK, (px, fy + 1.58, dz), (0.03, 1.08, 0.03))
        M.box(MT, "52565c", (px - park_dir * 0.34, fy + 1.02, dz - 0.025), (0.035, 0.13, 0.015))


def build_ramp_collider(x0, x1, z0, z1, y_at_z0, y_at_z1, axis="z"):
    """Smooth walkable sloped ramp collider with verified +Y upward top normal (cross(v7-v3, v6-v3))."""
    thick = 0.14
    if axis == "z":
        # v0..v3 at z0 (bottom/top), v4..v7 at z1 (bottom/top); top face (3,7,6,2) -> normal +Y!
        vs = [
            (x0, y_at_z0 - thick, z0), (x1, y_at_z0 - thick, z0),
            (x1, y_at_z0, z0),         (x0, y_at_z0, z0),
            (x0, y_at_z1 - thick, z1), (x1, y_at_z1 - thick, z1),
            (x1, y_at_z1, z1),         (x0, y_at_z1, z1),
        ]
    else:
        # Ramp sloping along X: y_at_z0 is y at x0, y_at_z1 is y at x1
        ya, yb = y_at_z0, y_at_z1
        vs = [
            (x0, ya - thick, z0), (x1, yb - thick, z0),
            (x1, yb, z0),         (x0, ya, z0),
            (x0, ya - thick, z1), (x1, yb - thick, z1),
            (x1, yb, z1),         (x0, ya, z1),
        ]
    M.solid(M.col_name, "808080", vs)


def build_structure_and_stairs():
    """Floors, ceilings, perimeter linings, corridor partitions, room walls & Central Switchback Staircase."""
    # 0. Smooth walk-up ramp collider over existing exterior concrete front entrance steps!
    # Strictly clears every concrete step nose (Step0=-0.295/0.112 .. Step3=-0.980/0.449 -> Porch=-1.211/0.457)
    build_ramp_collider(CX - 2.30, CX + 2.30, -1.00, -0.02, 0.462, 0.008, axis="z")
    M.colbox((CX, 0.462 - 0.07, -1.14), (4.60, 0.14, 0.30))

    # 1. 1F Floor (Y1 = 0.46) — continuous solid floor across wings, foyer, portico vestibule & stair base!
    # Wing floors (oak plank flooring)
    M.box(W, FLOOR_OAK, (0.5 * (LO_X + HI_X), Y1 - 0.08, 0.5 * (Z_NORTH + Z_SOUTH)), (HI_X - LO_X, 0.16, Z_SOUTH - Z_NORTH), hit=True, bot_ao=0.85)
    # Central Hall rear (under staircase, z=-15.10..-12.06) & foyer + portico (z=-4.14..-2.86)
    M.box(W, FLOOR_OAK, (CX, Y1 - 0.08, 0.5 * (Z_BACK + Z_NORTH)), (XB_IN - XA_IN, 0.16, Z_NORTH - Z_BACK), hit=True)
    M.box(S, GENKAN_TILE, (CX, Y1 - 0.08, 0.5 * (Z_SOUTH + Z_PORT + 0.22)), (XB_IN - XA_IN, 0.16, -2.86 - Z_SOUTH), hit=True)
    # Terrazzo genkan floor inlay in 1F Entrance Foyer (z = -6.40..-2.86)
    M.box(S, GENKAN_TILE, (CX, Y1 + 0.006, -4.64), (XB_IN - XA_IN - 0.04, 0.014, 3.54))
    M.box(W, WOOD_TRIM, (CX, Y1 + 0.010, -6.42), (XB_IN - XA_IN - 0.04, 0.022, 0.12))  # oak threshold (上がり框)
    # Subtle plank seam stripes along 1F corridor for crisp wooden floorboard texture
    for zi in range(5):
        zp = Z_NORTH + 0.22 + zi * 0.44
        M.box(W, FLOOR_DARK, (0.5 * (LO_X + HI_X), Y1 + 0.004, zp), (HI_X - LO_X - 0.10, 0.008, 0.022))

    # 2. 2F Floor / 1F Ceiling Slab (y = Y1_C..Y2 = 3.24..3.40)
    # Full classroom wings + Central Hall South of stairwell (z >= Z_NORTH) + 2F top stair landing (x=5.30..6.90)!
    M.box(W, FLOOR_OAK, (0.5 * (LO_X + HI_X), 0.5 * (Y1_C + Y2), 0.5 * (Z_NORTH + Z_SOUTH)), (HI_X - LO_X, Y2 - Y1_C, Z_SOUTH - Z_NORTH), hit=True)
    M.box(W, FLOOR_OAK, (CX, 0.5 * (Y1_C + Y2), 0.5 * (Z_SOUTH + Z_PORT)), (XB_IN - XA_IN, Y2 - Y1_C, Z_PORT - Z_SOUTH), hit=True)
    # 2F top stair landing platform on West side of stairwell (x = 5.30..6.92, z = -15.10..-12.06)
    M.box(W, FLOOR_OAK, (6.11, 0.5 * (Y1_C + Y2), 0.5 * (Z_BACK + Z_NORTH)), (1.62, Y2 - Y1_C, Z_NORTH - Z_BACK), hit=True)
    # 1F & 2F Cream Acoustic Ceilings + Exposed Oak Cross-Beams + Fluorescent Light Fixtures
    for fy, cy, is_2f in ((Y1, Y1_C, False), (Y2, Y2_C, True)):
        # Main wing ceiling
        M.box(PL, CEIL_CREAM, (0.5 * (LO_X + HI_X), cy - 0.015, 0.5 * (Z_NORTH + Z_SOUTH)), (HI_X - LO_X, 0.03, Z_SOUTH - Z_NORTH))
        # Central hall front ceiling
        M.box(PL, CEIL_CREAM, (CX, cy - 0.015, 0.5 * (Z_SOUTH + Z_PORT)), (XB_IN - XA_IN, 0.03, Z_PORT - Z_SOUTH))
        if is_2f:
            # 2F full ceiling over stairwell shaft too (cathedral height over stairs!)
            M.box(PL, CEIL_CREAM, (CX, cy - 0.015, 0.5 * (Z_BACK + Z_NORTH)), (XB_IN - XA_IN, 0.03, Z_NORTH - Z_BACK))
        else:
            # 1F ceiling only under 2F landing (x=5.30..6.92)
            M.box(PL, CEIL_CREAM, (6.11, cy - 0.015, 0.5 * (Z_BACK + Z_NORTH)), (1.62, 0.03, Z_NORTH - Z_BACK))
        # Exposed oak cross-beams across wing every ~3.9m
        for bx in (-9.10, -5.49, -1.585, 2.32, 5.24, 8.66, 12.08, 15.09, 19.08, 23.08, 27.08, 31.07, 34.76):
            M.box(W, WOOD_TRIM, (bx, cy - 0.06, 0.5 * (Z_NORTH + Z_SOUTH)), (0.12, 0.11, Z_SOUTH - Z_NORTH))
        # Twin-tube school fluorescent ceiling lights in corridors and rooms!
        for fx in (-7.2, -3.5, 0.4, 3.6, 8.66, 14.5, 18.2, 21.5, 25.4, 29.0, 32.9):
            for fz in (-10.95, -6.95):
                if 5.2 < fx < 12.1 and fz > -8.0:
                    fz = -4.85
                M.box(MT, "c4c8c4", (fx, cy - 0.07, fz), (1.30, 0.055, 0.18))
                for oz in (-0.042, 0.042):
                    M.tube(LG, "f8fbff", (fx - 0.58, cy - 0.108, fz + oz), (fx + 0.58, cy - 0.108, fz + oz), 0.016, sides=6)
        # 2F plank seam lines
        if is_2f:
            for zi in range(5):
                zp = Z_NORTH + 0.22 + zi * 0.44
                M.box(W, FLOOR_DARK, (0.5 * (LO_X + HI_X), Y2 + 0.004, zp), (HI_X - LO_X - 0.10, 0.008, 0.022))

    # 3. Interior Perimeter Wall Linings (oak wainscot + cream plaster, clipped around EVERY window!)
    for fy, cy in ((Y1, Y1_C), (Y2, Y2_C)):
        # West & East wing South walls (facing courtyard, normal -Z -> -1)
        wall_liner_z(LO_X, XA_IN, fy, cy, Z_SOUTH, -1, WING_HOLES)
        wall_liner_z(XB_IN, HI_X, fy, cy, Z_SOUTH, -1, WING_HOLES)
        # West & East wing North walls (facing hillside, normal +Z -> +1)
        wall_liner_z(LO_X, XA_IN, fy, cy, Z_NORTH, +1, WING_HOLES)
        wall_liner_z(XB_IN, HI_X, fy, cy, Z_NORTH, +1, WING_HOLES)
        # Front portico wall (z = Z_PORT, x = 6.47..10.85, normal -Z -> -1)
        wall_liner_z(6.47, 10.85, fy, cy, Z_PORT, -1, PORTICO_HOLES)
        # Front tower shoulders (z = -3.58, x = 5.30..6.47 & 10.85..12.02)
        wall_liner_z(XA_IN, 6.47, fy, cy, -3.58, -1, [])
        wall_liner_z(10.85, XB_IN, fy, cy, -3.58, -1, [])
        # End walls (West x = LO_X, East x = HI_X)
        solid_wall_x(LO_X + 0.03, Z_NORTH, Z_SOUTH, fy, cy, thickness=0.05, hit=False)
        solid_wall_x(HI_X - 0.03, Z_NORTH, Z_SOUTH, fy, cy, thickness=0.05, hit=False)
        # Tower rear & front side inner linings
        for sx in (XA_IN + 0.025, XB_IN - 0.025):
            solid_wall_x(sx, Z_BACK, Z_NORTH, fy, cy, thickness=0.04, hit=False)
            solid_wall_x(sx, Z_SOUTH, -3.58, fy, cy, thickness=0.04, hit=False)
        for sx in (6.49, 10.83):
            solid_wall_x(sx, -3.58, Z_PORT, fy, cy, thickness=0.04, hit=False)
    # Stairwell back wall lining (continuous Y1..Y2_C around STAIR_HOLES!)
    wall_liner_z(XA_IN, XB_IN, Y1, Y2_C, Z_BACK, +1, STAIR_HOLES)

    # 4. Corridor Partition Walls & Room Cross-Walls
    # 1F Corridor Partitions (with wide slid-open doors!)
    corridor_partition(LO_X, XA_IN - 0.10, Y1, Y1_C, [-7.90, -2.85, 3.65])
    corridor_partition(XB_IN + 0.10, HI_X, Y1, Y1_C, [13.65, 21.75, 24.45, 29.75, 32.85])
    # 1F Room Cross-Walls (strictly aligned with exterior window piers!)
    for rx in (-1.585, 5.20, 12.12, 23.08, 31.07):
        solid_wall_x(rx, Z_CORR + 0.08, Z_SOUTH, Y1, Y1_C, thickness=0.14, hit=True)

    # 2F Corridor Partitions
    corridor_partition(LO_X, XA_IN - 0.10, Y2, Y2_C, [-7.90, -2.85, -0.25, 3.65])
    corridor_partition(XB_IN + 0.10, HI_X, Y2, Y2_C, [13.65, 21.75, 24.45, 32.85])
    # 2F Room Cross-Walls
    for rx in (-1.585, 5.20, 12.12, 23.08):
        solid_wall_x(rx, Z_CORR + 0.08, Z_SOUTH, Y2, Y2_C, thickness=0.14, hit=True)

    # 5. GRAND CENTRAL SWITCHBACK WOODEN STAIRCASE (中央階段: 1F Y1=0.46 -> Mid Y_MID=1.93 -> 2F Y2=3.40!)
    # Flight 1 (South run: z = -13.48..-12.12, climbs +X from x = 6.90 -> 10.45, slope 22.5 deg!)
    build_ramp_collider(6.90, 10.45, -13.50, -12.10, Y1, Y_MID, axis="x")
    n_st = 10
    for k in range(n_st):
        t0, t1 = k / n_st, (k + 1) / n_st
        sx0, sx1 = 6.90 + 3.55 * t0, 6.90 + 3.55 * t1
        sy = Y1 + (Y_MID - Y1) * t1
        # Oak tread + dark riser + brass non-slip stair nosing
        M.box(W, FLOOR_OAK, (0.5 * (sx0 + sx1), sy - 0.03, -12.80), (sx1 - sx0 + 0.03, 0.06, 1.38))
        M.box(W, WAINSCOT, (sx0 + 0.02, sy - 0.10, -12.80), (0.04, 0.16, 1.36))
        M.box(MT, "b59c62", (sx0 + 0.015, sy + 0.002, -12.80), (0.025, 0.008, 1.34))
    # Flight 1 oak stringers & handrails
    for sz in (-12.14, -13.48):
        M.beam(W, WOOD_TRIM, (6.90, Y1 + 0.02, sz), (10.45, Y_MID + 0.02, sz), 0.06, 0.18)
        M.beam(W, WOOD_TRIM, (6.90, Y1 + 0.88, sz), (10.45, Y_MID + 0.88, sz), 0.065, 0.065)
        for k in range(0, n_st + 1, 2):
            px = 6.90 + 3.55 * k / n_st
            py = Y1 + (Y_MID - Y1) * k / n_st
            M.box(W, WOOD_TRIM, (px, py + 0.44, sz), (0.055, 0.88, 0.055))

    # Mid-Landing Platform (East turn: x = 10.45..11.98, z = -15.08..-12.10, top y = Y_MID = 1.93m!)
    M.box(W, FLOOR_OAK, (11.215, Y_MID - 0.08, -13.59), (1.53, 0.16, 2.98), hit=True)
    # Solid oak wainscot enclosure on BOTH West and South faces under mid-landing (ZERO hollow gap!)
    M.box(W, WAINSCOT, (10.48, 0.5 * (Y1 + Y_MID - 0.16), -13.59), (0.12, Y_MID - Y1 - 0.16, 2.96), hit=True)
    M.box(W, WAINSCOT, (11.22, 0.5 * (Y1 + Y_MID - 0.16), -12.14), (1.52, Y_MID - Y1 - 0.16, 0.12), hit=True)
    M.box(W, WOOD_TRIM, (11.22, Y1 + 0.055, -12.09), (1.54, 0.11, 0.04))
    # Framed safety mirror / school crest on East mid-landing wall
    M.box(W, WOOD_TRIM, (11.94, Y_MID + 1.38, -13.59), (0.04, 1.05, 0.72))
    M.box(GL, "a4bcc8", (11.915, Y_MID + 1.38, -13.59), (0.015, 0.92, 0.60))

    # Flight 2 (North run, right below the tall sunlit stairwell window: z = -15.04..-13.64, climbs -X from 10.45 -> 6.90!)
    build_ramp_collider(6.90, 10.45, -15.06, -13.62, Y2, Y_MID, axis="x")
    for k in range(n_st):
        t0, t1 = k / n_st, (k + 1) / n_st
        sx0, sx1 = 10.45 - 3.55 * t0, 10.45 - 3.55 * t1
        sy = Y_MID + (Y2 - Y_MID) * t1
        M.box(W, FLOOR_OAK, (0.5 * (sx0 + sx1), sy - 0.03, -14.34), (abs(sx0 - sx1) + 0.03, 0.06, 1.38))
        M.box(W, WAINSCOT, (sx0 - 0.02, sy - 0.10, -14.34), (0.04, 0.16, 1.36))
        M.box(MT, "b59c62", (sx0 - 0.015, sy + 0.002, -14.34), (0.025, 0.008, 1.34))
    for sz in (-13.64, -15.00):
        M.beam(W, WOOD_TRIM, (10.45, Y_MID + 0.02, sz), (6.90, Y2 + 0.02, sz), 0.06, 0.18)
        M.beam(W, WOOD_TRIM, (10.45, Y_MID + 0.88, sz), (6.90, Y2 + 0.88, sz), 0.065, 0.065)
        for k in range(0, n_st + 1, 2):
            px = 10.45 - 3.55 * k / n_st
            py = Y_MID + (Y2 - Y_MID) * k / n_st
            M.box(W, WOOD_TRIM, (px, py + 0.44, sz), (0.055, 0.88, 0.055))

    # Central stairwell oak divider spine between Flight 1 & Flight 2 (z = -13.56, x = 6.90..10.45)
    M.box(W, WAINSCOT, (8.675, 0.5 * (Y1 + Y_MID + 0.72), -13.56), (3.58, Y_MID - Y1 + 0.72, 0.12), hit=True)
    # 2F Hall Safety Balustrade overlooking the open stairwell (z = -12.08, x = 6.92..12.00, height 0.96m!)
    M.box(W, WOOD_TRIM, (9.46, Y2 + 0.94, -12.08), (5.08, 0.07, 0.11), hit=True)
    M.box(W, WOOD_TRIM, (9.46, Y2 + 0.07, -12.08), (5.08, 0.14, 0.09), hit=True)
    M.colbox((9.46, Y2 + 0.50, -12.08), (5.08, 0.96, 0.12))
    for k in range(20):
        bx = 7.05 + k * 0.255
        M.box(W, WOOD_DESK, (bx, Y2 + 0.50, -12.08), (0.042, 0.84, 0.042))
    # Newel post at 2F stair head
    M.box(W, WOOD_TRIM, (6.92, Y2 + 0.52, -12.08), (0.12, 1.04, 0.12), hit=True)
    # Under-stair 1F janitor closet paneling strictly below Mid-Landing (y <= 1.72m < Y_MID=1.93m -> ZERO Flight 2 intrusion!)
    M.box(W, WAINSCOT, (8.675, Y1 + 0.63, -14.34), (3.44, 1.26, 1.32), hit=True)


# =============================================================================
# REUSABLE ANIME SCHOOL FURNITURE PROPS
# =============================================================================
def shokko_double_desk(cx, cz, fy, face_dir=-1):
    """Authentic Summer Pockets EP09 Showa all-wood two-seater school desk + 2 wooden chairs!
    face_dir = -1 means students sit at +X facing blackboard at -X; +1 means sit at -X facing +X."""
    # Desk oriented with long dimension along Z (width 1.18m), depth along X (0.46m), height 0.72m
    M.box(W, WOOD_DESK, (cx, fy + 0.71, cz), (0.46, 0.036, 1.18), hit=True, top_ao=1.04)
    M.box(W, shade(WOOD_DESK, 0.88), (cx, fy + 0.57, cz), (0.40, 0.026, 1.08))  # under-desk book shelf
    M.box(W, shade(WOOD_DESK, 0.84), (cx + face_dir * 0.19, fy + 0.64, cz), (0.024, 0.14, 1.08))  # front modesty panel
    for sx in (-0.19, 0.19):
        for sz in (-0.54, 0.54):
            M.box(W, WOOD_CHAIR, (cx + sx, fy + 0.35, cz + sz), (0.044, 0.70, 0.044))
    for sz in (-0.54, 0.54):
        M.box(W, WOOD_CHAIR, (cx, fy + 0.18, cz + sz), (0.38, 0.034, 0.034))
    # Subtle open notebook or colored textbook on some desks
    if (int(abs(cx * 7 + cz * 11)) % 2) == 0:
        M.box(CL, "f4f0e2", (cx, fy + 0.736, cz - 0.24), (0.20, 0.014, 0.28), yaw=0.08)
        M.box(CL, BOOK_PALETTE[int(abs(cx * 3 + cz * 5)) % len(BOOK_PALETTE)], (cx + 0.02, fy + 0.738, cz + 0.28), (0.18, 0.022, 0.24), yaw=-0.12)
    # 2 matching straight-backed wooden student chairs tucked neatly on the seating side (-face_dir)
    seat_x = cx - face_dir * 0.34
    for dz in (-0.30, 0.30):
        M.box(W, WOOD_CHAIR, (seat_x, fy + 0.42, cz + dz), (0.34, 0.032, 0.36))
        for ox in (-0.14, 0.14):
            for oz in (-0.15, 0.15):
                M.box(W, WOOD_TRIM, (seat_x + ox, fy + 0.21, cz + dz + oz), (0.034, 0.42, 0.034))
        # Chair backrest posts + dual horizontal slats
        bx = seat_x - face_dir * 0.15
        for oz in (-0.15, 0.15):
            M.box(W, WOOD_TRIM, (bx, fy + 0.62, cz + dz + oz), (0.034, 0.42, 0.034))
        M.box(W, WOOD_CHAIR, (bx, fy + 0.76, cz + dz), (0.026, 0.11, 0.34))
        M.box(W, WOOD_CHAIR, (bx, fy + 0.58, cz + dz), (0.026, 0.07, 0.34))


def classroom_front_wall(wall_x, fy, normal_dir=+1, has_music_staves=False):
    """EP09 exact blackboard (黒板), chalk rail + chalk & erasers, raised podium (教壇), lectern (教卓) & clock!"""
    cz = -6.92
    # Large dusty-green blackboard framed in solid aged oak (width 3.60m, height 1.24m)
    bx = wall_x + normal_dir * 0.045
    M.box(W, WOOD_DESK, (bx, fy + 1.62, cz), (0.055, 1.32, 3.72))
    M.box(CL, BOARD_GREEN, (bx + normal_dir * 0.018, fy + 1.62, cz), (0.03, 1.20, 3.56))
    # Chalk rail + chalk sticks + two classic orange-backed felt erasers (ep09_blackboard_wide!)
    M.box(W, WOOD_LIGHT, (bx + normal_dir * 0.065, fy + 0.99, cz), (0.11, 0.042, 3.74))
    for oz in (-0.55, -0.42, 0.35):
        M.tube(PL, "f6f4ec", (bx + normal_dir * 0.08, fy + 1.022, cz + oz), (bx + normal_dir * 0.08, fy + 1.022, cz + oz + 0.07), 0.008, sides=6)
    for oz in (-0.18, 0.16):
        M.box(CL, "42454a", (bx + normal_dir * 0.08, fy + 1.032, cz + oz), (0.05, 0.028, 0.13))
        M.box(CL, "d46a34", (bx + normal_dir * 0.08, fy + 1.052, cz + oz), (0.052, 0.018, 0.13))
    if has_music_staves:
        for k in range(5):
            M.box(PL, "ece9dd", (bx + normal_dir * 0.036, fy + 1.42 + k * 0.095, cz), (0.008, 0.012, 3.15))
    # Classic round wooden school clock centered above blackboard
    M.tube(W, WOOD_TRIM, (bx, fy + 2.50, cz), (bx + normal_dir * 0.05, fy + 2.50, cz), 0.19, sides=16)
    M.tube(PL, "f5f2e6", (bx + normal_dir * 0.04, fy + 2.50, cz), (bx + normal_dir * 0.058, fy + 2.50, cz), 0.16, sides=16)
    M.box(MT, "26282a", (bx + normal_dir * 0.062, fy + 2.54, cz), (0.01, 0.10, 0.016))
    M.box(MT, "26282a", (bx + normal_dir * 0.062, fy + 2.50, cz + 0.04), (0.01, 0.016, 0.08))
    # Bulletin schedule right of blackboard
    M.box(W, WOOD_DESK, (bx, fy + 1.62, cz - 2.25 * normal_dir), (0.03, 0.92, 0.62))
    M.box(PL, "f2eee0", (bx + normal_dir * 0.016, fy + 1.62, cz - 2.25 * normal_dir), (0.012, 0.84, 0.54))
    # Raised oak teacher's podium (教壇) + two-panel wooden teacher's lectern (教卓, ep09_blackboard_wide!)
    M.box(W, WOOD_LIGHT, (wall_x + normal_dir * 0.64, fy + 0.075, cz), (1.22, 0.15, 3.20))
    lx = wall_x + normal_dir * 0.86
    M.box(W, WOOD_DESK, (lx, fy + 0.57, cz), (0.52, 0.86, 1.02), hit=True)
    M.box(W, WOOD_LIGHT, (lx, fy + 1.02, cz), (0.60, 0.048, 1.12))
    # Recessed twin wood panels on front face of lectern
    for oz in (-0.23, 0.23):
        M.box(W, shade(WOOD_DESK, 0.84), (lx + normal_dir * 0.255, fy + 0.56, cz + oz), (0.02, 0.68, 0.38))
    M.box(CL, "3b5878", (lx + normal_dir * 0.04, fy + 1.055, cz - 0.14), (0.22, 0.024, 0.28), yaw=0.06)


def classroom_back_wall(wall_x, fy, normal_dir=-1):
    """EP09 back wall layered student art gallery (掲示板), wooden cubby lockers & corner broom cupboard."""
    bx = wall_x + normal_dir * 0.035
    # Wooden bulletin strip & 6 layered miniature island summer paintings (ep09_class_back!)
    M.box(W, WOOD_LIGHT, (bx, fy + 1.72, -6.92), (0.025, 0.96, 3.84))
    scenes = [
        ("74b2dc", "3c84a8", "5c9e52", "f2dc58"),  # island sea & summer sun
        ("82bce2", "4a90b8", "d65a48", "f4f0e4"),  # red torii / shrine hill
        ("6aa8d8", "3a7ca4", "629c56", "f6f4ec"),  # white lighthouse on green cape
        ("7ebae0", "d8c888", "5e984c", "efc83e"),  # sunflower meadow
        ("e8a678", "586e96", "4a684c", "f8d688"),  # sunset ocean horizon
        ("78b6dc", "448cb4", "5a944e", "e86a52"),  # harbor & ferry
    ]
    for k, (sky_c, mid_c, fg_c, acc_c) in enumerate(scenes):
        pz = -8.42 + k * 0.60
        ph = 0.56 if k % 2 == 0 else 0.50
        py = fy + 1.74 + (0.04 if k % 2 == 0 else -0.03)
        M.box(PL, "f4f0e4", (bx + normal_dir * 0.016, py, pz), (0.012, ph, 0.44))
        M.box(CL, sky_c, (bx + normal_dir * 0.023, py + ph * 0.14, pz), (0.008, ph * 0.42, 0.36))
        M.box(CL, mid_c, (bx + normal_dir * 0.024, py - ph * 0.16, pz), (0.008, ph * 0.28, 0.36))
        M.box(CL, fg_c,  (bx + normal_dir * 0.026, py - ph * 0.24, pz - 0.06), (0.008, ph * 0.16, 0.22))
        M.box(CL, acc_c, (bx + normal_dir * 0.027, py + ph * 0.10, pz + 0.07), (0.008, 0.09, 0.09))
    # Low wooden student back cubby lockers (z = -8.6..-5.6)
    M.box(W, WOOD_DESK, (wall_x + normal_dir * 0.22, fy + 0.46, -7.10), (0.38, 0.92, 2.80), hit=True)
    for k in range(6):
        M.box(W, shade(WOOD_DESK, 0.72), (wall_x + normal_dir * 0.38, fy + 0.50, -8.25 + k * 0.46), (0.08, 0.70, 0.38))
    # Tall corner wooden broom cupboard (掃除用具入れ) at z = -4.65
    M.box(W, WOOD_CHAIR, (wall_x + normal_dir * 0.28, fy + 0.94, -4.65), (0.50, 1.88, 0.82), hit=True)
    M.box(W, WOOD_TRIM, (wall_x + normal_dir * 0.535, fy + 0.94, -4.65), (0.016, 1.72, 0.03))


def bookcase_bay(cx, cz, fy, width=1.02, depth=0.42, height=2.24, face_axis="z", face_dir=+1, open_door=False):
    """Authentic EP09 School Library open-cavity vintage oak glass-front bookcase packed with vivid book spines!"""
    sx, sz = (width, depth) if face_axis == "z" else (depth, width)
    # Single clean collision volume for the bay
    M.colbox((cx, fy + height * 0.5, cz), (sx, height, sz))
    # Lower solid paneled cupboard (y = fy..fy+0.78) + thin rear backpanel + left/right side cheeks + top cornice!
    M.box(W, WOOD_CHAIR, (cx, fy + 0.39, cz), (sx, 0.78, sz), bot_ao=0.82)
    M.box(W, WOOD_CHAIR, (cx, fy + height - 0.055, cz), (sx, 0.11, sz))
    if face_axis == "z":
        # Thin dark oak back panel at rear edge (NOT blocking the books!) + side cheeks
        M.box(W, "3e2b1d", (cx, fy + 1.46, cz - face_dir * (depth * 0.44)), (width - 0.04, 1.38, 0.05))
        for ox in (-width * 0.475, width * 0.475):
            M.box(W, WOOD_CHAIR, (cx + ox, fy + 1.46, cz), (0.05, 1.38, depth))
        # Lower paneled cupboard doors + brass pulls
        for ox in (-width * 0.23, width * 0.23):
            M.box(W, WOOD_DESK, (cx + ox, fy + 0.38, cz + face_dir * (depth * 0.50)), (width * 0.43, 0.66, 0.028))
            M.box(MT, "c4a862", (cx + ox * 0.35, fy + 0.42, cz + face_dir * (depth * 0.52)), (0.03, 0.05, 0.02))
        # 4 open shelves packed densely with vivid multicolored clothbound book spines sitting PROUD inside cavity!
        for sh in range(4):
            sy = fy + 0.80 + sh * 0.335
            M.box(W, WOOD_DESK, (cx, sy, cz), (width - 0.08, 0.026, depth - 0.06))
            n_bk = 9
            for bi in range(n_bk):
                bh = 0.20 + ((bi * 7 + sh * 13 + int(abs(cx * 5))) % 5) * 0.020
                bw = (width - 0.14) / n_bk
                bx = cx - (width - 0.14) * 0.5 + (bi + 0.5) * bw
                col = BOOK_PALETTE[(bi * 3 + sh * 5 + int(abs(cx * 2))) % len(BOOK_PALETTE)]
                M.box(CL, col, (bx, sy + 0.013 + bh * 0.5, cz + face_dir * 0.04), (bw - 0.008, bh, depth * 0.58))
        # Slender oak glass-door muntin bars framing the books cleanly at front edge!
        door_z = cz + face_dir * (depth * 0.49)
        if not open_door:
            for ox in (-width * 0.46, 0.0, width * 0.46):
                M.box(W, WOOD_TRIM, (cx + ox, fy + 1.46, door_z), (0.032, 1.36, 0.024))
            for my in (fy + 0.81, fy + 1.46, fy + 2.13):
                M.box(W, WOOD_TRIM, (cx, my, door_z), (width - 0.04, 0.032, 0.024))
        M.box(PL, "f0ece0", (cx, fy + height - 0.06, door_z + face_dir * 0.012), (0.24, 0.06, 0.012))
    else:
        M.box(W, "3e2b1d", (cx - face_dir * (depth * 0.44), fy + 1.46, cz), (0.05, 1.38, width - 0.04))
        for oz in (-width * 0.475, width * 0.475):
            M.box(W, WOOD_CHAIR, (cx, fy + 1.46, cz + oz), (depth, 1.38, 0.05))
        for oz in (-width * 0.23, width * 0.23):
            M.box(W, WOOD_DESK, (cx + face_dir * (depth * 0.50), fy + 0.38, cz + oz), (0.028, 0.66, width * 0.43))
            M.box(MT, "c4a862", (cx + face_dir * (depth * 0.52), fy + 0.42, cz + oz * 0.35), (0.02, 0.05, 0.03))
        for sh in range(4):
            sy = fy + 0.80 + sh * 0.335
            M.box(W, WOOD_DESK, (cx, sy, cz), (depth - 0.06, 0.026, width - 0.08))
            n_bk = 9
            for bi in range(n_bk):
                bh = 0.20 + ((bi * 5 + sh * 11 + int(abs(cz * 5))) % 5) * 0.020
                bw = (width - 0.14) / n_bk
                bz = cz - (width - 0.14) * 0.5 + (bi + 0.5) * bw
                col = BOOK_PALETTE[(bi * 2 + sh * 7 + int(abs(cz * 3))) % len(BOOK_PALETTE)]
                M.box(CL, col, (cx + face_dir * 0.04, sy + 0.013 + bh * 0.5, bz), (depth * 0.58, bh, bw - 0.008))
        door_x = cx + face_dir * (depth * 0.49)
        for oz in (-width * 0.46, 0.0, width * 0.46):
            M.box(W, WOOD_TRIM, (door_x, fy + 1.46, cz + oz), (0.024, 1.36, 0.032))
        for my in (fy + 0.81, fy + 1.46, fy + 2.13):
            M.box(W, WOOD_TRIM, (door_x, my, cz), (0.024, 0.032, width - 0.04))
        M.box(PL, "f0ece0", (door_x + face_dir * 0.012, fy + height - 0.06, cz), (0.012, 0.06, 0.24))


def corridor_handwashing_sink(cx, fy):
    """Grounded Japanese school tiled handwashing trough (手洗い場) with support piers & drain pipes."""
    sz = Z_NORTH + 0.28
    M.box(S, TILE_SINK, (cx, fy + 0.56, sz), (2.05, 0.56, 0.46), hit=True)
    # Grounded tiled support pedestals & stainless drain pipes reaching cleanly to floor fy!
    for ox in (-0.82, 0.82):
        M.box(S, shade(TILE_SINK, 0.90), (cx + ox, fy + 0.15, sz), (0.24, 0.30, 0.40), hit=True)
    for ox in (-0.36, 0.36):
        M.tube(MT, "7c8288", (cx + ox, fy, sz - 0.04), (cx + ox, fy + 0.30, sz - 0.04), 0.032, sides=8)
    M.box(S, "b0c2be", (cx, fy + 0.72, sz), (1.92, 0.16, 0.34))  # sunken trough interior
    M.box(S, TILE_SINK, (cx, fy + 1.05, Z_NORTH + 0.06), (2.08, 0.58, 0.05))  # tiled splashback
    # 4 brass faucets + wall mirror above
    for k in range(4):
        fx = cx - 0.72 + k * 0.48
        M.tube(MT, "c4a85a", (fx, fy + 0.92, Z_NORTH + 0.08), (fx, fy + 0.92, sz - 0.04), 0.016, sides=8)
        M.tube(MT, "c4a85a", (fx, fy + 0.92, sz - 0.04), (fx, fy + 0.86, sz - 0.04), 0.014, sides=8)
    M.box(W, WOOD_TRIM, (cx, fy + 1.56, Z_NORTH + 0.06), (1.50, 0.54, 0.04))
    M.box(GL, "a8c2ce", (cx, fy + 1.56, Z_NORTH + 0.082), (1.40, 0.45, 0.012))


def room_plaque(x, fy):
    """Hanging wooden corridor room-name sign blade perpendicular to Z_CORR at y = fy + 2.40."""
    M.box(W, WOOD_LIGHT, (x, fy + 2.40, Z_CORR - 0.24), (0.036, 0.18, 0.38))
    M.box(MT, "383c40", (x, fy + 2.48, Z_CORR - 0.14), (0.02, 0.025, 0.22))


# =============================================================================
# ROOM-BY-ROOM FURNISHING (1F & 2F)
# =============================================================================
def furnish_1f_foyer():
    """1F Main Entrance Foyer (昇降口, x = 5.30..12.02, z = -12.06..-3.08, Y1 = 0.46)."""
    # Slid-open double wooden glass-paneled main entrance doors at z = -2.98 (leaving x=7.82..9.50 wide open!)
    for dx_door in (CX - 1.02, CX + 1.02):
        M.box(W, WOOD_DESK, (dx_door, Y1 + 0.46, -2.98), (0.48, 0.92, 0.055))
        M.box(W, WOOD_DESK, (dx_door - 0.21, Y1 + 1.48, -2.98), (0.06, 1.16, 0.055))
        M.box(W, WOOD_DESK, (dx_door + 0.21, Y1 + 1.48, -2.98), (0.06, 1.16, 0.055))
        M.box(W, WOOD_DESK, (dx_door, Y1 + 2.04, -2.98), (0.48, 0.06, 0.055))
        M.box(W, WOOD_DESK, (dx_door, Y1 + 1.48, -2.98), (0.42, 0.035, 0.04))
    # Welcome doormat inside front entry
    M.box(CL, "476850", (CX, Y1 + 0.015, -3.52), (1.42, 0.018, 0.78))
    M.box(CL, "c8bc9e", (CX, Y1 + 0.018, -3.52), (1.28, 0.014, 0.66))

    # Flanking Student Shoe Lockers (下駄箱) on West (x=5.62) & East (x=11.70) walls!
    for sx, sdir in ((5.60, +1), (11.72, -1)):
        M.box(W, WOOD_DESK, (sx, Y1 + 0.62, -6.10), (0.44, 1.24, 3.20), hit=True, bot_ao=0.82)
        M.box(W, WOOD_LIGHT, (sx, Y1 + 1.26, -6.10), (0.48, 0.045, 3.26))
        for col in range(6):
            cz = -7.45 + col * 0.54
            for row in range(3):
                cy = Y1 + 0.24 + row * 0.34
                M.box(W, "463222", (sx + sdir * 0.16, cy, cz), (0.16, 0.26, 0.44))
                # Tiny white indoor school slippers (上履き) in alternate cubbies!
                if (col + row) % 2 == 0:
                    for oz in (-0.07, 0.07):
                        M.box(PL, "f0eee6", (sx + sdir * 0.16, cy - 0.09, cz + oz), (0.18, 0.045, 0.085))
                        M.box(CL, "3b649c", (sx + sdir * 0.22, cy - 0.07, cz + oz), (0.04, 0.02, 0.082))

    # Umbrella Stand with colorful summer umbrellas (left of entrance)
    ux, uz = 6.86, -3.56
    M.box(MT, "525860", (ux, Y1 + 0.28, uz), (0.56, 0.54, 0.28), hit=True)
    for k, col_u in enumerate(("d84440", "3d7eb8", "e6be3a", "4a9c5a")):
        M.tube(CL, col_u, (ux - 0.18 + k * 0.12, Y1 + 0.08, uz), (ux - 0.16 + k * 0.12, Y1 + 0.78, uz + (k % 2 - 0.5) * 0.06), 0.022, sides=8)
    # Wooden Trophy & Award Display Cabinet (right of entrance)
    tx, tz = 10.44, -3.62
    M.box(W, WOOD_CHAIR, (tx, Y1 + 0.88, tz), (0.64, 1.76, 0.44), hit=True)
    M.box(W, "3e2c1e", (tx, Y1 + 1.18, tz - 0.08), (0.54, 0.92, 0.30))
    for ty in (0.90, 1.24):
        M.box(W, WOOD_LIGHT, (tx, Y1 + ty, tz - 0.04), (0.54, 0.028, 0.32))
        M.tube(MT, "d8b44e", (tx - 0.12, Y1 + ty + 0.02, tz - 0.04), (tx - 0.12, Y1 + ty + 0.22, tz - 0.04), 0.045, sides=10, r2=0.075)
        M.tube(MT, "c4c8ce", (tx + 0.12, Y1 + ty + 0.02, tz - 0.04), (tx + 0.12, Y1 + ty + 0.18, tz - 0.04), 0.038, sides=10, r2=0.06)
    # Wooden overhead school plaque beam suspended cleanly from 1F ceiling by twin iron rods!
    M.box(W, WOOD_TRIM, (CX, Y1 + 2.46, -6.38), (2.20, 0.34, 0.08))
    M.box(W, WOOD_LIGHT, (CX, Y1 + 2.46, -6.33), (2.06, 0.26, 0.025))
    for ox in (-0.82, 0.82):
        M.tube(MT, "383c40", (CX + ox, Y1 + 2.63, -6.38), (CX + ox, Y1_C - 0.02, -6.38), 0.014, sides=6)


def furnish_1f_hero_classroom():
    """1F West Hero Classroom (１年・２年 教室, x = -9.16..-1.66) — Exact Summer Pockets EP09 replica!"""
    classroom_front_wall(-9.10, Y1, normal_dir=+1)
    classroom_back_wall(-1.68, Y1, normal_dir=-1)
    # 3 rows x 2 columns of Showa all-wood double desks facing West blackboard (-X)!
    # Windows on South (+Z = -4.14, students' LEFT!), corridor on North (-Z = -9.80, students' RIGHT!) -> exact EP09 match!
    for rx in (-6.40, -4.80, -3.20):
        for cz in (-8.22, -5.62):
            shokko_double_desk(rx, cz, Y1, face_dir=-1)
    room_plaque(-7.0, Y1)


def furnish_1f_staff_room():
    """1F Faculty & PA Broadcast Room (職員室, x = -1.52..5.10) — EP17 broadcast & EP24 lantern nod!"""
    # 4 facing teacher wooden desks arranged in an island cluster (clear perimeter walking aisles!)
    for tx in (0.75, 2.35):
        for tz, fdir in ((-7.75, +1), (-6.35, -1)):
            M.box(W, WOOD_DESK, (tx, Y1 + 0.72, tz), (1.18, 0.045, 0.66), hit=True)
            M.box(W, WOOD_CHAIR, (tx - 0.42, Y1 + 0.36, tz), (0.32, 0.68, 0.60), hit=True)
            M.box(W, WOOD_CHAIR, (tx + 0.48, Y1 + 0.36, tz), (0.06, 0.68, 0.60))
            # Books & desk stacks
            M.box(CL, "f2ede0", (tx + 0.12, Y1 + 0.76, tz), (0.24, 0.04, 0.32))
            M.box(CL, "426486", (tx - 0.20, Y1 + 0.765, tz - 0.08), (0.20, 0.05, 0.24))
            # Grounded wooden chair facing desk (with all 4 sturdy legs reaching floor Y1!)
            cz_ch = tz - fdir * 0.56
            M.box(W, WOOD_CHAIR, (tx + 0.08, Y1 + 0.43, cz_ch), (0.40, 0.04, 0.40))
            M.box(W, WOOD_TRIM, (tx + 0.08, Y1 + 0.68, cz_ch - fdir * 0.18), (0.38, 0.44, 0.036))
            for ox in (-0.16, 0.16):
                for oz in (-0.16, 0.16):
                    M.box(W, WOOD_TRIM, (tx + 0.08 + ox, Y1 + 0.21, cz_ch + oz), (0.036, 0.42, 0.036))
    # School PA Broadcast Console & Gooseneck Microphone against West wall (x = -1.10, z = -7.0)!
    M.box(W, WOOD_CHAIR, (-1.12, Y1 + 0.44, -7.00), (0.64, 0.86, 1.56), hit=True)
    M.box(MT, "4a5056", (-1.22, Y1 + 1.06, -7.00), (0.36, 0.38, 1.18))  # broadcast mixer console
    for k, led_c in enumerate(("48d068", "e8b838", "e04238", "48d068")):
        M.sphere(LG, led_c, (-1.03, Y1 + 1.14, -7.36 + k * 0.16), 0.020, 0.020, 0.015, seg=6, rings=4)
    M.tube(MT, "2b2e32", (-1.04, Y1 + 0.88, -6.58), (-0.98, Y1 + 1.18, -6.58), 0.012, sides=6)
    M.sphere(MT, "767c82", (-0.96, Y1 + 1.21, -6.58), 0.032, 0.042, 0.032, seg=8, rings=5)
    # Tall wooden file cabinets & white schedule board on East wall (x = 4.82)
    for fz in (-8.30, -7.10, -5.90):
        M.box(W, WOOD_CHAIR, (4.84, Y1 + 0.94, fz), (0.48, 1.88, 1.04), hit=True)
    M.box(W, WOOD_TRIM, (4.98, Y1 + 1.64, -4.78), (0.04, 0.96, 1.04))
    M.box(PL, "f4f2ea", (4.96, Y1 + 1.64, -4.78), (0.016, 0.88, 0.96))
    room_plaque(2.8, Y1)


def furnish_1f_hero_library():
    """1F East Hero School Library (図書室, x = 12.24..23.00) — Exact Summer Pockets EP09 06:09 replica!"""
    # 1. Full North wall of 6 continuous tall vintage wooden glass-front bookcases (x = 14.55..20.85, z = -9.44)!
    for k in range(6):
        bx = 15.08 + k * 1.04
        bookcase_bay(bx, -9.44, Y1, width=1.02, depth=0.42, height=2.24, face_axis="z", face_dir=+1, open_door=(k == 1))
    # 2. East back wall of 4 tall wooden reference bookcases (x = 22.74, z = -8.70..-5.40)!
    for k in range(4):
        bz = -8.65 + k * 1.08
        bookcase_bay(22.74, bz, Y1, width=1.04, depth=0.42, height=2.24, face_axis="x", face_dir=-1)
    # 3. Low open-cavity scalloped-crest wooden bookshelves beneath sunlit South courtyard windows (z = -4.42)!
    for sx in (13.6, 15.6, 17.6, 19.6, 21.5):
        M.colbox((sx, Y1 + 0.42, -4.42), (1.84, 0.84, 0.34))
        M.box(W, WOOD_DESK, (sx, Y1 + 0.42, -4.27), (1.84, 0.82, 0.045))  # rear backplate against South wall
        M.box(W, WOOD_DESK, (sx, Y1 + 0.82, -4.42), (1.86, 0.036, 0.34))  # top shelf
        M.box(W, WOOD_DESK, (sx, Y1 + 0.04, -4.42), (1.84, 0.08, 0.34))   # base plinth
        M.box(W, WOOD_DESK, (sx, Y1 + 0.44, -4.42), (1.80, 0.028, 0.30))  # middle shelf
        for ox in (-0.90, 0.0, 0.90):
            M.box(W, WOOD_CHAIR, (sx + ox, Y1 + 0.42, -4.42), (0.04, 0.80, 0.32))
        # Decorative arched wooden crest along top rail (ep09_library_wide!)
        M.sphere(W, WOOD_DESK, (sx - 0.46, Y1 + 0.86, -4.27), 0.36, 0.075, 0.025, seg=10, rings=4)
        M.sphere(W, WOOD_DESK, (sx + 0.46, Y1 + 0.86, -4.27), 0.36, 0.075, 0.025, seg=10, rings=4)
        for sh in (0.08, 0.46):
            for bi in range(10):
                col = BOOK_PALETTE[(bi * 3 + int(sx)) % len(BOOK_PALETTE)]
                bh = 0.24 + ((bi * 5 + int(sx)) % 3) * 0.025
                M.box(CL, col, (sx - 0.78 + bi * 0.172, Y1 + sh + bh * 0.5, -4.44), (0.12, bh, 0.24))
    # 4. Gathered cream linen library curtains framing the tall South windows!
    for cx_curt in (12.42, 14.95, 15.23, 18.94, 19.22, 22.86):
        M.tube(CL, CURTAIN_LINEN, (cx_curt, Y1 + 0.65, -4.24), (cx_curt, Y1 + 2.48, -4.24), 0.10, sides=8, r2=0.13)
    # 5. Four Long Solid-Oak Reading Tables + Round Wooden Library Stools (丸椅子) + Open Illustrated Books!
    for tx in (16.25, 19.95):
        for tz in (-7.88, -5.88):
            M.box(W, WOOD_DESK, (tx, Y1 + 0.73, tz), (2.56, 0.048, 0.82), hit=True, top_ao=1.04)
            M.box(W, shade(WOOD_DESK, 0.86), (tx, Y1 + 0.67, tz), (2.40, 0.075, 0.68))
            for ox in (-1.16, 1.16):
                for oz in (-0.34, 0.34):
                    M.box(W, WOOD_CHAIR, (tx + ox, Y1 + 0.36, tz + oz), (0.06, 0.72, 0.06))
            # Open books & stacked books on reading table!
            M.box(CL, "f5f1e4", (tx - 0.55, Y1 + 0.764, tz + 0.08), (0.34, 0.018, 0.24), yaw=0.06)
            M.box(CL, "8c3c3a", (tx + 0.65, Y1 + 0.768, tz - 0.10), (0.22, 0.028, 0.28), yaw=-0.12)
            # 6 round wooden stools tucked cleanly along both long sides of each reading table!
            for ox in (-0.82, 0.0, 0.82):
                for oz in (-0.54, 0.54):
                    M.tube(W, WOOD_LIGHT, (tx + ox, Y1 + 0.42, tz + oz), (tx + ox, Y1 + 0.46, tz + oz), 0.155, sides=12)
                    for lx in (-0.08, 0.08):
                        for lz in (-0.08, 0.08):
                            M.box(W, WOOD_TRIM, (tx + ox + lx, Y1 + 0.21, tz + oz + lz), (0.032, 0.42, 0.032))
    # 6. Librarian's Checkout Counter (貸出カウンター) & Card Catalog Cabinet near West entry
    M.box(W, WOOD_CHAIR, (13.05, Y1 + 0.46, -6.15), (0.72, 0.90, 1.85), hit=True)
    M.box(W, WOOD_LIGHT, (13.05, Y1 + 0.92, -6.15), (0.78, 0.045, 1.92))
    M.box(CL, "3b648a", (13.08, Y1 + 0.96, -5.70), (0.24, 0.04, 0.30))
    M.box(W, WOOD_DESK, (12.48, Y1 + 0.64, -8.35), (0.44, 1.26, 0.96), hit=True)  # card catalog drawers
    room_plaque(14.6, Y1)


def furnish_1f_east_classroom_and_craft():
    """1F East Classroom (５年・６年 教室, x = 23.15..31.00) + Lantern Craft Room (図工室, x = 31.14..34.80)."""
    # 5-6 Grade Classroom facing East blackboard (+X)
    classroom_front_wall(30.94, Y1, normal_dir=-1)
    classroom_back_wall(23.22, Y1, normal_dir=+1)
    for rx in (25.15, 26.85, 28.55):
        for cz in (-8.22, -5.62):
            shokko_double_desk(rx, cz, Y1, face_dir=+1)
    # Wooden school globe on side stand beside blackboard
    M.box(W, WOOD_CHAIR, (30.40, Y1 + 0.38, -4.65), (0.44, 0.76, 0.44), hit=True)
    M.tube(MT, "b89e58", (30.40, Y1 + 0.76, -4.65), (30.40, Y1 + 0.96, -4.65), 0.016, sides=8)
    M.sphere(CL, "4686a8", (30.40, Y1 + 1.06, -4.65), 0.14, 0.14, 0.14, seg=12, rings=8)
    room_plaque(25.4, Y1)

    # Craft Room (図工室, x = 31.14..34.80): EP24 Summer Festival Lantern-Making Craft Table!
    M.box(W, WOOD_DESK, (32.95, Y1 + 0.76, -6.85), (1.96, 0.06, 1.12), hit=True)
    for ox in (-0.86, 0.86):
        for oz in (-0.46, 0.46):
            M.box(W, WOOD_CHAIR, (32.95 + ox, Y1 + 0.38, -6.85 + oz), (0.07, 0.76, 0.07))
    # Glowing handmade paper lanterns (紙灯籠) on the craft table!
    for lx, lz, col_l in ((32.45, -6.85, "fff2cc"), (32.95, -6.65, "ffe0b8"), (33.42, -7.02, "f8e8d4")):
        M.box(W, WOOD_TRIM, (lx, Y1 + 0.81, lz), (0.22, 0.03, 0.22))
        M.box(LG, col_l, (lx, Y1 + 0.96, lz), (0.18, 0.28, 0.18))
        M.box(W, WOOD_TRIM, (lx, Y1 + 1.11, lz), (0.22, 0.03, 0.22))
    for ox in (-0.55, 0.55):
        for oz in (-0.76, 0.76):
            sx_c, sz_c = 32.95 + ox, -6.85 + oz
            M.tube(W, WOOD_LIGHT, (sx_c, Y1 + 0.42, sz_c), (sx_c, Y1 + 0.46, sz_c), 0.15, sides=10)
            for lx in (-0.08, 0.08):
                for lz in (-0.08, 0.08):
                    M.box(W, WOOD_TRIM, (sx_c + lx, Y1 + 0.21, sz_c + lz), (0.032, 0.42, 0.032))
    # Wall supply cabinet on East wall
    M.box(W, WOOD_CHAIR, (34.48, Y1 + 0.94, -6.85), (0.50, 1.88, 2.80), hit=True)
    room_plaque(33.7, Y1)


def furnish_2f_rooms():
    """2F Central Hall, 3-4 Grade Classroom, Science Room, Torishirojima Folklore Archive & Grand Music Room!"""
    # 1. 2F Central Clock Hall (二階ホール, x = 5.30..12.02, Y2 = 3.40)
    # Flanking oak benches + central flower display table + layered island-scenery framed photos!
    for bx in (5.68, 11.64):
        M.box(W, WOOD_LIGHT, (bx, Y2 + 0.44, -6.80), (0.44, 0.05, 1.85), hit=True)
        for oz in (-0.76, 0.76):
            M.box(W, WOOD_TRIM, (bx, Y2 + 0.22, -6.80 + oz), (0.36, 0.44, 0.06))
    # Central oak display stand with ceramic vase & summer blossoms facing balcony window
    M.box(W, WOOD_DESK, (CX, Y2 + 0.74, -5.80), (0.76, 0.05, 0.76), hit=True)
    for ox in (-0.30, 0.30):
        for oz in (-0.30, 0.30):
            M.box(W, WOOD_TRIM, (CX + ox, Y2 + 0.37, -5.80 + oz), (0.055, 0.74, 0.055))
    M.tube(PL, "d8e2e6", (CX, Y2 + 0.76, -5.80), (CX, Y2 + 1.04, -5.80), 0.085, sides=12, r2=0.052)
    for k, fcol in enumerate(("e6c84a", "f0ece0", "e8949c", "6ca858", "e6c84a")):
        ang = tau * k / 5.0
        M.sphere(CL, fcol, (CX + cos(ang) * 0.08, Y2 + 1.12 + (k % 2) * 0.05, -5.80 + sin(ang) * 0.08), 0.075, 0.065, 0.075, seg=8, rings=5)
    # Layered Torishirojima island scenery photographs in oak frames
    for px, pz, sdir, sky_c, sea_c, hill_c in (
        (5.34, -5.2, +1, "74b2dc", "367aa4", "5a944e"),
        (5.34, -8.4, +1, "e8a678", "566e98", "46664a"),
        (11.98, -6.8, -1, "80bce2", "3c84ae", "629c56"),
    ):
        M.box(W, WOOD_TRIM, (px, Y2 + 1.68, pz), (0.04, 0.64, 0.86))
        M.box(PL, "f4f0e4", (px + sdir * 0.02, Y2 + 1.68, pz), (0.012, 0.56, 0.78))
        M.box(CL, sky_c, (px + sdir * 0.028, Y2 + 1.79, pz), (0.008, 0.26, 0.68))
        M.box(CL, sea_c, (px + sdir * 0.028, Y2 + 1.56, pz), (0.008, 0.20, 0.68))
        M.box(CL, hill_c, (px + sdir * 0.032, Y2 + 1.65, pz - 0.12), (0.008, 0.14, 0.36))

    # 2. 2F Science & Nature Specimen Room (理科室, x = -9.16..-1.66)
    classroom_front_wall(-9.10, Y2, normal_dir=+1)
    # 4 dark-oak slate-topped science lab tables with curved swan-neck brass faucets, flasks & GROUNDED 4-legged stools!
    for rx in (-6.05, -3.55):
        for cz in (-8.15, -5.65):
            M.box(W, WOOD_CHAIR, (rx, Y2 + 0.38, cz), (1.58, 0.74, 0.84), hit=True)
            M.box(S, SLATE_TOP, (rx, Y2 + 0.77, cz), (1.64, 0.045, 0.90))
            M.box(S, "262c30", (rx - 0.56, Y2 + 0.794, cz), (0.28, 0.014, 0.34))  # dark lab sink rim
            # Curved swan-neck brass lab faucet + glassware flasks
            M.tube(MT, "c4a85a", (rx - 0.68, Y2 + 0.79, cz), (rx - 0.68, Y2 + 1.03, cz), 0.014, sides=8)
            M.tube(MT, "c4a85a", (rx - 0.68, Y2 + 1.03, cz), (rx - 0.56, Y2 + 1.03, cz), 0.013, sides=8)
            M.tube(MT, "c4a85a", (rx - 0.56, Y2 + 1.03, cz), (rx - 0.56, Y2 + 0.96, cz), 0.012, sides=8)
            M.tube(GL, "b8dce8", (rx + 0.25, Y2 + 0.80, cz - 0.14), (rx + 0.25, Y2 + 0.98, cz - 0.14), 0.055, sides=10, r2=0.022)
            M.tube(CL, "4894b8", (rx + 0.42, Y2 + 0.80, cz + 0.14), (rx + 0.42, Y2 + 0.93, cz + 0.14), 0.036, sides=8)
            for ox in (-0.42, 0.42):
                for oz in (-0.60, 0.60):
                    sx_l, sz_l = rx + ox, cz + oz
                    M.tube(W, WOOD_LIGHT, (sx_l, Y2 + 0.44, sz_l), (sx_l, Y2 + 0.48, sz_l), 0.145, sides=10)
                    for lx in (-0.08, 0.08):
                        for lz in (-0.08, 0.08):
                            M.box(W, WOOD_TRIM, (sx_l + lx, Y2 + 0.22, sz_l + lz), (0.032, 0.44, 0.032))
    # Tall glass specimen & microscope cabinets along East wall (x = -1.92)
    for fz in (-8.20, -6.90, -5.60):
        bookcase_bay(-1.92, fz, Y2, width=1.10, depth=0.46, height=2.22, face_axis="x", face_dir=-1)
    room_plaque(-7.0, Y2)

    # 3. 2F Pool-View Classroom (３年・４年 教室, x = -1.52..5.10)
    classroom_front_wall(-1.46, Y2, normal_dir=+1)
    classroom_back_wall(5.06, Y2, normal_dir=-1)
    for rx in (1.15, 2.85):
        for cz in (-8.22, -5.62):
            shokko_double_desk(rx, cz, Y2, face_dir=-1)
    room_plaque(2.8, Y2)

    # 4. 2F Torishirojima Folklore & Reading Archive (郷土資料室, x = 12.24..23.00)
    for k in range(5):
        bookcase_bay(15.25 + k * 1.10, -9.44, Y2, width=1.06, depth=0.42, height=2.24, face_axis="z", face_dir=+1)
    # 3 Museum Display Tables with Detailed Wooden-Framed Festival Lanterns (夏鳥の儀) & Folklore Scrolls!
    for dx in (15.0, 17.8, 20.6):
        M.box(W, WOOD_CHAIR, (dx, Y2 + 0.42, -6.85), (1.42, 0.82, 0.82), hit=True)
        M.box(W, WOOD_LIGHT, (dx, Y2 + 0.85, -6.85), (1.48, 0.04, 0.88))
        # Detailed festival paper lantern with wooden base, corner ribs & top cap
        lx_f = dx - 0.32
        M.box(W, WOOD_TRIM, (lx_f, Y2 + 0.89, -6.85), (0.24, 0.035, 0.24))
        M.box(LG, "ffe8b8", (lx_f, Y2 + 1.06, -6.85), (0.19, 0.30, 0.19))
        M.box(W, WOOD_TRIM, (lx_f, Y2 + 1.22, -6.85), (0.24, 0.035, 0.24))
        for rx_r in (-0.095, 0.095):
            for rz_r in (-0.095, 0.095):
                M.box(W, WOOD_TRIM, (lx_f + rx_r, Y2 + 1.06, -6.85 + rz_r), (0.018, 0.32, 0.018))
        # Unrolled folklore scroll with wooden end rods (軸木)
        M.box(CL, "ede6ce", (dx + 0.22, Y2 + 0.89, -6.85), (0.48, 0.018, 0.34), yaw=0.05)
        for ox_s in (-0.24, 0.24):
            M.tube(W, WOOD_TRIM, (dx + 0.22 + ox_s, Y2 + 0.90, -7.04), (dx + 0.22 + ox_s, Y2 + 0.90, -6.66), 0.018, sides=8)
        for ox in (-0.68, 0.68):
            for oz in (-0.38, 0.38):
                M.box(W, WOOD_TRIM, (dx + ox, Y2 + 1.12, -6.85 + oz), (0.032, 0.50, 0.032))
        M.box(W, WOOD_TRIM, (dx, Y2 + 1.37, -6.85), (1.40, 0.03, 0.80))
    # Sunlit wooden window reading benches overlooking the sea & village (z = -4.52)
    for bx in (15.4, 19.6):
        M.box(W, WOOD_LIGHT, (bx, Y2 + 0.44, -4.52), (2.20, 0.05, 0.44), hit=True)
        for ox in (-0.95, 0.95):
            M.box(W, WOOD_TRIM, (bx + ox, Y2 + 0.22, -4.52), (0.06, 0.44, 0.38))
    room_plaque(14.6, Y2)

    # 5. 2F Grand East Music Room (音楽室, x = 23.15..34.80)
    classroom_front_wall(34.74, Y2, normal_dir=-1, has_music_staves=True)
    # 4 framed classical composer portraits above East blackboard
    for k, col_c in enumerate(("665a4e", "545e6a", "6e5848", "4e5e56")):
        M.box(W, WOOD_TRIM, (34.70, Y2 + 2.48, -8.35 + k * 0.94), (0.035, 0.40, 0.32))
        M.box(CL, col_c, (34.68, Y2 + 2.48, -8.35 + k * 0.94), (0.012, 0.32, 0.24))
    # Iconic Glossy Ebony Upright School Piano (アップライトピアノ) on raised corner deck!
    px, pz = 33.10, -5.35
    M.box(W, PIANO_EBONY, (px, Y2 + 0.66, pz), (0.64, 1.28, 1.50), hit=True)
    M.box(W, PIANO_EBONY, (px - 0.38, Y2 + 0.72, pz), (0.28, 0.14, 1.46))  # keyboard console
    M.box(PL, "f8f6ee", (px - 0.42, Y2 + 0.80, pz), (0.16, 0.024, 1.32))    # ivory keys
    for k in range(18):
        if k % 7 not in (2, 6):
            M.box(W, "1e1c20", (px - 0.38, Y2 + 0.818, pz - 0.58 + k * 0.068), (0.09, 0.018, 0.026))
    M.box(CL, "f4f0e4", (px - 0.33, Y2 + 1.02, pz), (0.02, 0.28, 0.42))     # open sheet music!
    for oz in (-0.09, 0.0, 0.09):
        M.box(MT, "cfa84c", (px - 0.34, Y2 + 0.06, pz + oz), (0.08, 0.024, 0.028))  # brass pedals
    # Padded piano bench
    M.box(W, PIANO_EBONY, (px - 0.82, Y2 + 0.46, pz), (0.36, 0.06, 0.78), hit=True)
    for oz in (-0.32, 0.32):
        M.box(W, PIANO_EBONY, (px - 0.82, Y2 + 0.23, pz + oz), (0.30, 0.46, 0.05))
    # 3 rows of wooden music chairs & folding music stands (譜面台) with stave-printed sheet music!
    for rx in (25.6, 27.6, 29.6):
        for cz in (-8.45, -7.25, -6.05, -4.85):
            M.box(W, WOOD_CHAIR, (rx, Y2 + 0.43, cz), (0.38, 0.036, 0.38))
            M.box(W, WOOD_TRIM, (rx - 0.17, Y2 + 0.68, cz), (0.034, 0.46, 0.36))
            for ox in (-0.15, 0.15):
                for oz in (-0.15, 0.15):
                    M.box(W, WOOD_TRIM, (rx + ox, Y2 + 0.21, cz + oz), (0.032, 0.42, 0.032))
            M.tube(MT, "3a3e44", (rx + 0.52, Y2 + 0.02, cz), (rx + 0.52, Y2 + 0.96, cz), 0.012, sides=6)
            M.box(MT, "3a3e44", (rx + 0.52, Y2 + 0.98, cz), (0.02, 0.30, 0.42), yaw=0.0)
            M.box(PL, "f6f3e8", (rx + 0.505, Y2 + 0.99, cz), (0.012, 0.26, 0.36))
            for sy_m in (-0.075, -0.025, 0.025, 0.075):
                M.box(MT, "52565c", (rx + 0.496, Y2 + 0.99 + sy_m, cz), (0.004, 0.010, 0.28))
    # Vintage wooden bass drum & xylophone rack along West wall (x = 23.65)
    M.box(W, WOOD_CHAIR, (23.68, Y2 + 0.46, -6.85), (0.58, 0.88, 1.90), hit=True)
    M.tube(CL, "a83e36", (23.72, Y2 + 1.18, -7.35), (23.72, Y2 + 1.18, -6.95), 0.26, sides=14)
    room_plaque(25.4, Y2)

    # Corridor Handwashing Sinks (手洗い場) on BOTH 1F & 2F!
    corridor_handwashing_sink(1.40, Y1)
    corridor_handwashing_sink(27.50, Y1)
    corridor_handwashing_sink(17.50, Y2)


def main():
    build_structure_and_stairs()
    furnish_1f_foyer()
    furnish_1f_hero_classroom()
    furnish_1f_staff_room()
    furnish_1f_hero_library()
    furnish_1f_east_classroom_and_craft()
    furnish_2f_rooms()
    out = BASE / "assets/village/SchoolInterior.glb"
    M.export(out)


if __name__ == "__main__":
    main()
