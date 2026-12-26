"""S-Tier Canonical Hilltop Naruse Shrine (鳴瀬神社) Haiden + Walkable Inner Sanctuary (E20 19:05)
+ Courtyard Upgrades (Komainu, Tamagaki, Bench, Streetlamp, Ema Rack).

Mounted directly onto C05_Shrine (CapeWorks.glb) at world (-102.0, 34.0, 210.0) with
rotation.y = atan2(0.2766211197136957, 0.9609790612330433), matching build_cape.py's shrine()
local frame 100% identically (+Z toward Torii & Lighthouse, -Z into Haiden & Inner Sanctuary).

Preserves Torii (z=0), FrontStairs (z>1), ShrineSteps (entering along z=-3, x<=0),
ShrineDescent (x=0, z>=0), Toro lanterns (x=+-2.7, z=-5.0/-7.6), and view #6 Lighthouse sightline!
Run from project root: python3 tools/build_cape_shrine_hall.py
"""
import json
from math import cos, pi, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from anime_mesh_lib import MeshBuilder, shade

BASE = Path(__file__).resolve().parents[1]
M = MeshBuilder(seed=202620, col_name="CapeShrineSolids-colonly")

W = "TimberWood"
R = "KawaraRoof"
S = "Stonework"
MT = "MetalTrim"
GL = "WindowGlass"
LG = "LampGlow"
PL = "PlasterWall"
CL = "PaintedCloth"

# Canonical anime palette (EP04 07:32, EP07 05:35, EP11 04:35, EP15 21:05, EP20 19:05)
GRANITE_WARM = "cfc4ab"
GRANITE_PALE = "c6c1b4"
GRANITE_MID = "9b9588"
TIMBER_DARK = "4c3126"
TIMBER_WEATH = "6c4e3b"
TIMBER_SUN = "a08463"
CEDAR_INNER = "5c4635"
CEDAR_FLOOR = "684f3b"
PLASTER_SHR = "dedad0"
TILE_GREY = "879098"
TILE_RIDGE = "bcc2c8"
ROPE_STRAW = "b89866"
SHIDE_WHITE = "f2efe6"
SAISEN_FRAME = "3b3735"
SAISEN_PANEL = "d9d6cc"
MURASAKI = "3f3578"       # Royal indigo-purple sanctuary drape (E20 19:05)
CRIMSON_SILK = "c81e24"   # Crimson bow & tassels
GOLD_BRASS = "cfa649"     # Giboshi finials, mirror & sanctuary door hardware
CYPRESS_PALE = "d8c49a"   # Hassoku-an & sanbo offering wood
SAKAKI_GREEN = "38683a"   # Sacred sakaki leaves

PORCH_Y = 0.84
SANCT_Y = 0.86
DAIS_Y = 1.20


def build_komainu(cx, cz, mirror=1):
    """Sculpted stone Komainu guardian lion-dog on tiered granite pedestal (「献」/「奉」 via Label3D)."""
    M.box(S, GRANITE_MID, (cx, 0.14, cz), (1.02, 0.28, 1.02), hit=True, bot_ao=0.76)
    M.box(S, GRANITE_PALE, (cx, 0.60, cz), (0.76, 0.68, 0.76), hit=True, bot_ao=0.86)
    M.box(S, shade(GRANITE_PALE, 1.04), (cx, 1.00, cz), (0.88, 0.12, 0.88))

    by = 1.06
    yaw = mirror * 0.26
    co, si = cos(yaw), sin(yaw)

    def kp(lx, ly, lz):
        return (cx + lx * co - lz * si, by + ly, cz + lx * si + lz * co)

    M.sphere(S, GRANITE_PALE, kp(0.0, 0.22, -0.14), 0.21, 0.21, 0.25, seg=10, rings=6)
    M.beam(S, GRANITE_PALE, kp(0.0, 0.26, -0.10), kp(0.0, 0.54, 0.12), 0.28, 0.30)
    for sx in (-0.12, 0.12):
        M.tube(S, GRANITE_PALE, kp(sx, 0.04, 0.19), kp(sx, 0.44, 0.14), 0.064, sides=8, r2=0.074)
        M.sphere(S, GRANITE_MID, kp(sx, 0.05, 0.22), 0.075, 0.048, 0.095, seg=7, rings=4)
    M.sphere(S, shade(GRANITE_PALE, 1.05), kp(0.0, 0.68, 0.16), 0.18, 0.17, 0.20, seg=10, rings=7)
    M.box(S, GRANITE_PALE, kp(0.0, 0.64, 0.29), (0.13, 0.10, 0.11), yaw=yaw)
    for sx in (-0.11, 0.11):
        M.sphere(S, shade(GRANITE_PALE, 0.94), kp(sx, 0.76, 0.14), 0.056, 0.076, 0.056, seg=6, rings=4)
    M.tube(S, shade(GRANITE_PALE, 0.96), kp(0.0, 0.22, -0.32), kp(0.0, 0.56, -0.30), 0.082, sides=8, r2=0.105)
    M.sphere(S, shade(GRANITE_PALE, 1.02), kp(0.0, 0.62, -0.26), 0.11, 0.12, 0.095, seg=8, rings=5)


def build_weathered_myojin_torii():
    """Authentic EP15 Weathered Pale-Ochre Granite Myojin Torii (石鳥居) replacing CapeWorks' blocky white Torii.
    Unclipped stone gakuzuka tablet cleanly centered at y = 4.52..5.42 between Nuki (4.28) and Kasagi (5.56)!
    Preserves exact 4.8m opening & View #6 Lighthouse sightline (x=-2.2..+2.2, z>=0)."""
    torii_warm = "d4c6a8"    # Sun-warmed weathered ochre granite matching ep15_naruse_shrine!
    torii_shade = "aba088"
    torii_dark = "7c7464"
    for s in (-1, 1):
        x = s * 2.40
        # Stepped octagonal kamebara stone plinths
        M.tube(S, torii_dark, (x, -0.35, 0.0), (x, 0.28, 0.0), 0.62, sides=10, r2=0.56, hit=True)
        M.tube(S, torii_shade, (x, 0.28, 0.0), (x, 0.56, 0.0), 0.48, sides=12, r2=0.41)
        # Gracefully inward-canted 18-sided tapered stone hashira column (entasis!)
        M.tube(S, torii_warm, (x, 0.54, 0.0), (x * 0.945, 5.42, 0.0), 0.36, sides=18, r2=0.275, c2=shade(torii_warm, 0.95))
        # Upper collar ring (daiwa) at pillar crown
        M.tube(S, torii_shade, (x * 0.945, 5.20, 0.0), (x * 0.945, 5.48, 0.0), 0.33, sides=18, r2=0.39)
        # Gracefully curved upturned Kasagi (top cap) & Shimaki (sub-lintel) eaves!
        for i in range(12):
            f0, f1 = i / 12.0, (i + 1) / 12.0
            x0, x1 = s * 3.75 * f0, s * 3.75 * f1
            y_sh0, y_sh1 = 5.54 + 0.32 * (f0 ** 2.6), 5.54 + 0.32 * (f1 ** 2.6)
            y_ka0, y_ka1 = 5.74 + 0.36 * (f0 ** 2.6), 5.74 + 0.36 * (f1 ** 2.6)
            M.beam(S, torii_warm, (x0, y_sh0, 0.0), (x1, y_sh1, 0.0), 0.56, 0.22)
            M.beam(S, torii_dark, (x0, y_ka0, 0.0), (x1, y_ka1, 0.0), 0.72, 0.16)
    # Recessed Nuki tie-beam (y = 4.26) with wooden/stone kusabi wedges on each pillar
    M.box(S, torii_warm, (0.0, 4.26, 0.0), (6.52, 0.32, 0.28), bot_ao=0.86)
    for s in (-1, 1):
        M.box(S, torii_dark, (s * 2.28, 4.26, 0.0), (0.68, 0.42, 0.34))
    # UNCLIPPED carved granite Gakuzuka Plaque Frame cleanly centered at y = 4.46..5.46 (center y = 4.96 -> ZERO clipping!)
    M.box(S, torii_dark, (0.0, 4.96, 0.16), (0.78, 1.00, 0.16))
    M.box(S, shade(torii_warm, 1.06), (0.0, 4.96, 0.245), (0.64, 0.88, 0.032))
    # Sculpted golden-straw twisted Shimenawa rope + 5 crisp zigzag Shide paper streamers!
    for i in range(28):
        a0 = i / 14.0 - 1.0
        a1 = (i + 1) / 14.0 - 1.0
        p0 = (a0 * 2.15, 3.68 + 0.44 * a0 * a0, 0.18)
        p1 = (a1 * 2.15, 3.68 + 0.44 * a1 * a1, 0.18)
        r_seg = 0.052 + 0.058 * sin(pi * (i + 0.5) / 28.0)
        M.tube(CL, ROPE_STRAW, p0, p1, r_seg, sides=8)
        if i in (5, 10, 14, 18, 23):
            sx_sh, sy_sh, sz_sh = p0
            for j in range(4):
                M.box(CL, SHIDE_WHITE, (sx_sh + (0.055 if j % 2 else -0.055), sy_sh - 0.12 - j * 0.095, sz_sh + 0.04), (0.11, 0.12, 0.018), yaw=0.14 * (1 if j % 2 else -1))


def build_stone_toro(cx, base_y, cz):
    """Ornate mossy carved granite Toro shrine lantern with curved lotus-petal roof cap (ep15_naruse_shrine!)."""
    M.box(S, GRANITE_MID, (cx, base_y + 0.14, cz), (0.86, 0.28, 0.86), hit=True, bot_ao=0.76)
    M.tube(S, GRANITE_PALE, (cx, base_y + 0.28, cz), (cx, base_y + 1.18, cz), 0.20, sides=10, r2=0.15)
    M.box(S, GRANITE_WARM, (cx, base_y + 1.26, cz), (0.64, 0.16, 0.64))
    M.box(LG, "fff0ca", (cx, base_y + 1.56, cz), (0.36, 0.44, 0.36))
    for ox in (-0.21, 0.21):
        for oz in (-0.21, 0.21):
            M.box(S, GRANITE_MID, (cx + ox, base_y + 1.56, cz + oz), (0.08, 0.46, 0.08))
    M.tube(S, GRANITE_WARM, (cx, base_y + 1.82, cz), (cx, base_y + 2.22, cz), 0.62, sides=6, r2=0.12)
    M.sphere(S, GRANITE_PALE, (cx, base_y + 2.30, cz), 0.11, 0.14, 0.11, seg=8, rings=5)


def build_chozuya_and_sacred_forest(sprays):
    """Authentic EP15 Chozuya water purification pavilion (手水舎), Omikuji tying rack, festival banners,
    staircase stone lanterns & dense encircling sacred cedar forest (鎮守の森) + Goshinboku sacred tree!
    Keeps central View #6 Lighthouse corridor (x=-2.3..+2.3, z>=0) 100% OPEN!"""
    # 1. Grand Timber & Stone Chozuya Water Pavilion (手水舎) at East-rear courtyard (x = +4.85, z = -7.35)
    chx, chz = 4.85, -7.35
    M.box(S, GRANITE_MID, (chx, 0.05, chz), (2.25, 0.12, 1.85), hit=True)
    for ox in (-0.88, 0.88):
        for oz in (-0.68, 0.68):
            M.box(S, GRANITE_PALE, (chx + ox, 0.16, chz + oz), (0.24, 0.16, 0.24))
            M.box(W, TIMBER_WEATH, (chx + ox, 1.28, chz + oz), (0.14, 2.16, 0.14), hit=True)
    M.kawara_roof_stier(
        R, W, chx, 2.34, chz,
        span_along_ridge=2.45, span_across=1.75, rise=0.68, ridge_axis="x",
        tile_color=TILE_GREY, ridge_color=TILE_RIDGE, eave_wood=TIMBER_DARK,
        pitch_overhang=0.38, gable_overhang=0.34, tile_pitch=0.22, rafter_pitch=0.52,
    )
    # Carved granite water trough (水盤), shimmering water, bamboo spout & ladles (柄杓)
    M.box(S, GRANITE_MID, (chx, 0.50, chz), (1.36, 0.82, 0.82), hit=True)
    M.box(GL, "4c92a8", (chx, 0.90, chz), (1.14, 0.04, 0.60))
    M.tube(W, "6a8846", (chx + 0.56, 0.90, chz), (chx + 0.56, 1.32, chz), 0.036, sides=8)
    M.tube(W, "789852", (chx + 0.56, 1.26, chz), (chx + 0.16, 1.16, chz), 0.028, sides=8)
    for lz_h in (chz - 0.16, chz + 0.16):
        M.beam(W, CYPRESS_PALE, (chx - 0.56, 0.95, lz_h), (chx + 0.12, 0.95, lz_h), 0.022)
        M.tube(W, CYPRESS_PALE, (chx - 0.36, 0.94, lz_h), (chx - 0.36, 1.04, lz_h), 0.046, sides=8)

    # 2. Omikuji Paper-Strip Tying Rack (おみくじ結び所) at West-rear (x = -4.85, z = -7.45)
    ox_r, oz_r = -4.85, -7.45
    for oz in (-0.75, 0.75):
        M.box(W, TIMBER_WEATH, (ox_r, 0.88, oz_r + oz), (0.09, 1.76, 0.09), hit=True)
    for ry in (0.72, 1.08, 1.44):
        M.tube(MT, "52565c", (ox_r, ry, oz_r - 0.74), (ox_r, ry, oz_r + 0.74), 0.010, sides=5)
        for k in range(11):
            zz_p = oz_r - 0.62 + k * 0.125
            M.box(CL, SHIDE_WHITE, (ox_r + 0.015, ry - 0.06, zz_p), (0.016, 0.11, 0.026), yaw=M.rng.uniform(-0.3, 0.3))

    # 3. Pair of Crisp White/Crimson Shrine Festival Banners (奉納のぼり) flanking entrance courtyard!
    for sgn_b in (-1, 1):
        bx_f, bz_f = sgn_b * 3.95, -1.65
        M.tube(W, "788854", (bx_f, 0.0, bz_f), (bx_f, 3.85, bz_f), 0.036, sides=8, hit=True)
        M.tube(W, "788854", (bx_f, 3.78, bz_f), (bx_f - sgn_b * 0.65, 3.78, bz_f), 0.024, sides=6)
        M.box(CL, "f4f0e4", (bx_f - sgn_b * 0.34, 2.75, bz_f), (0.58, 2.02, 0.022))
        M.box(CL, CRIMSON_SILK, (bx_f - sgn_b * 0.34, 3.62, bz_f), (0.58, 0.16, 0.026))
        M.box(CL, CRIMSON_SILK, (bx_f - sgn_b * 0.34, 1.88, bz_f), (0.58, 0.16, 0.026))

    # 4. Ornate Mossy Stone Lanterns lining BOTH sides of FrontStairs descending toward the sea (clear of stairs & View #6!)
    for z_l, y_l in ((2.8, -0.75), (6.2, -2.35), (9.6, -4.05)):
        for sgn_l in (-1, 1):
            build_stone_toro(sgn_l * 2.35, y_l, z_l)

    # 5. Ancient Sacred Goshinboku Cedar Tree (御神木) wrapped with golden Shimenawa rope at East-rear (x=+7.8, z=-11.8)!
    gx_t, gz_t = 7.9, -11.8
    M.tube(W, "4c3627", (gx_t, -2.8, gz_t), (gx_t, 13.5, gz_t), 0.72, sides=12, r2=0.34, hit=True)
    for k in range(18):
        a0, a1 = tau * k / 18.0, tau * (k + 1) / 18.0
        M.tube(CL, ROPE_STRAW, (gx_t + cos(a0) * 0.74, 2.15, gz_t + sin(a0) * 0.74), (gx_t + cos(a1) * 0.74, 2.15, gz_t + sin(a1) * 0.74), 0.095, sides=6)
    for k in range(5):
        ang = tau * k / 5.0
        M.box(CL, SHIDE_WHITE, (gx_t + cos(ang) * 0.80, 1.92, gz_t + sin(ang) * 0.80), (0.14, 0.24, 0.025), yaw=ang)

    # 6. DENSE ENCIRCLING SACRED SHRINE CEDAR FOREST (鎮守の森, exact match to ep15_naruse_shrine Row 2 & Row 5!)
    # Wraps rear, East, West & FrontStairs flanks while keeping View #6 corridor (x=-2.6..+2.6, z>=0) & ShrineSteps (x<=0, z=-3) 100% OPEN!
    forest_trees = [
        # Dense cathedral backdrop towering directly behind Haiden (z = -17..-24)
        (-10.5, -18.0, 14.5, 4.8), (-6.8, -18.5, 15.8, 5.2), (-3.0, -19.2, 16.2, 5.4),
        ( 0.8, -19.5, 16.5, 5.4), ( 4.6, -18.8, 15.6, 5.2), ( 8.4, -18.0, 14.8, 5.0),
        (11.8, -16.5, 14.0, 4.6), (-12.5, -14.5, 14.2, 4.8),
        # Dense flanking sacred cedar walls on West (-X) & East (+X) of courtyard
        (-8.6, -12.5, 14.5, 4.6), (-8.4, -8.2, 13.8, 4.5), (-8.8, -5.4, 13.0, 4.2),
        (-9.2,  1.2, 12.2, 4.4), (-7.2,  4.2, 11.4, 4.2), (-6.4,  8.2, 10.2, 4.0),
        ( 8.2, -7.8, 14.0, 4.6), ( 8.4, -3.6, 13.5, 4.4), ( 8.6,  0.4, 12.8, 4.4),
        ( 7.2,  4.0, 11.6, 4.2), ( 6.4,  8.0, 10.4, 4.0), ( 7.9, -11.8, 14.8, 5.6),
        # Lower woodland depth trees flanking FrontStairs tunnel (strictly |x| >= 4.4 -> View #6 100% open!)
        (-4.8,  2.8,  9.8, 3.6), (-4.6,  6.5,  8.8, 3.4), (-4.6, 10.2,  7.6, 3.4),
        ( 4.8,  2.8,  9.8, 3.6), ( 4.6,  6.5,  8.8, 3.4), ( 4.6, 10.2,  7.6, 3.4),
    ]
    for idx_t, (tx, tz, th, rad) in enumerate(forest_trees):
        base_drop = -3.8 if tz < 2.0 else (-2.0 - tz * 0.45)
        bark = M.tint("4d3829", 0.08)
        if not (abs(tx - gx_t) < 0.5 and abs(tz - gz_t) < 0.5):
            rb = 0.28 + 0.015 * th
            M.tube(W, bark, (tx, base_drop, tz), (tx, th - rad * 0.2, tz), rb, sides=8, r2=rb * 0.36)
        # 3 rich layered emerald foliage crowns per sacred cedar tree!
        sprays.append([round(tx, 2), round(th + 0.6, 2), round(tz, 2), round(rad * 1.15, 2), round(rad * 0.92, 2), round(rad * 1.15, 2), round(idx_t * 0.9, 2)])
        sprays.append([round(tx + cos(idx_t) * 1.3, 2), round(th - 2.2, 2), round(tz + sin(idx_t) * 1.3, 2), round(rad * 1.05, 2), round(rad * 0.85, 2), round(rad * 1.05, 2), round(idx_t * 1.7, 2)])
        sprays.append([round(tx - cos(idx_t) * 1.1, 2), round(th - 4.4, 2), round(tz - sin(idx_t) * 1.1, 2), round(rad * 0.92, 2), round(rad * 0.78, 2), round(rad * 0.92, 2), round(idx_t * 2.3, 2)])

    # Low mossy granite shrine boulders & lush hydrangea/fern shrubs hugging the Tamagaki stone walls!
    for bx_r, bz_r in ((-6.8, -5.5), (-6.9, -8.5), (6.9, -1.8), (6.9, -5.2), (6.8, -8.6), (-4.2, 1.4), (4.4, 1.4)):
        M.fieldstone_boulder(S, GRANITE_MID, (bx_r, 0.35, bz_r), 0.95, 0.62, 0.85, yaw=bx_r, sides=7)
        sprays.append([round(bx_r, 2), 1.15, round(bz_r, 2), 1.85, 1.45, 1.85, round(bx_r + bz_r, 2)])


def build_courtyard_details():
    """Courtyard anime details from E07 05:35, E11 04:35, E15 21:05."""
    build_weathered_myojin_torii()

    # Twin Komainu at (+-3.65, 0.0, -6.25) — clear of Toro lanterns (+-2.7, -5.0/-7.6) & ShrineSteps (z=-3)!
    build_komainu(-3.65, -6.25, mirror=-1)
    build_komainu(3.65, -6.25, mirror=1)

    # Stone Tamagaki donor fence pillars (玉垣) framing East & West-rear shrine boundary (E11 04:35)
    # East side: z = -0.8..-8.4 at x = +6.15
    M.box(S, GRANITE_MID, (6.15, 0.06, -4.60), (0.32, 0.42, 7.80), hit=True)
    for k in range(11):
        zz = -0.90 - k * 0.74
        M.box(S, M.tint(GRANITE_PALE, 0.04), (6.15, 0.72, zz), (0.16, 1.14, 0.16), hit=True, bot_ao=0.82)
        M.box(S, GRANITE_WARM, (6.15, 1.32, zz), (0.18, 0.08, 0.18))
    M.box(S, GRANITE_PALE, (6.15, 0.92, -4.60), (0.12, 0.10, 7.60))
    M.box(S, GRANITE_PALE, (6.15, 0.48, -4.60), (0.12, 0.10, 7.60))

    # West-rear side: z = -4.6..-8.4 at x = -6.15 (starts strictly BEHIND ShrineSteps at z=-3.0!)
    M.box(S, GRANITE_MID, (-6.15, 0.06, -6.50), (0.32, 0.42, 4.00), hit=True)
    for k in range(6):
        zz = -4.70 - k * 0.74
        M.box(S, M.tint(GRANITE_PALE, 0.04), (-6.15, 0.72, zz), (0.16, 1.14, 0.16), hit=True, bot_ao=0.82)
        M.box(S, GRANITE_WARM, (-6.15, 1.32, zz), (0.18, 0.08, 0.18))
    M.box(S, GRANITE_PALE, (-6.15, 0.92, -6.50), (0.12, 0.10, 3.85))
    M.box(S, GRANITE_PALE, (-6.15, 0.48, -6.50), (0.12, 0.10, 3.85))

    # Anime wooden shrine bench & tall slim white-globe streetlamp on East side (E11 04:35!)
    bx, bz = 4.72, -2.25
    for oz in (-0.68, 0.68):
        M.box(S, GRANITE_MID, (bx, 0.21, bz + oz), (0.44, 0.42, 0.12), hit=True)
    for ox in (-0.15, 0.0, 0.15):
        M.box(W, M.tint(TIMBER_WEATH, 0.06), (bx + ox, 0.45, bz), (0.12, 0.045, 1.66), hit=True)
    # Backrest slats facing -X toward courtyard
    for oz in (-0.64, 0.64):
        M.beam(MT, "3e4246", (bx + 0.18, 0.44, bz + oz), (bx + 0.26, 0.86, bz + oz), 0.036)
    for yy in (0.64, 0.80):
        M.box(W, M.tint(TIMBER_WEATH, 0.05), (bx + 0.22, yy, bz), (0.04, 0.12, 1.64))

    # Tall slim anime shrine courtyard streetlamp (E11 04:35!)
    lx, lz = 5.35, -1.15
    M.tube(S, GRANITE_MID, (lx, -0.20, lz), (lx, 0.26, lz), 0.16, sides=10, r2=0.13, hit=True)
    M.tube(MT, "52585e", (lx, 0.24, lz), (lx, 4.35, lz), 0.058, sides=10, r2=0.040, hit=True)
    M.beam(MT, "464c52", (lx, 4.28, lz), (lx - 0.56, 4.44, lz), 0.034)
    M.tube(MT, "383d42", (lx - 0.56, 4.44, lz), (lx - 0.56, 4.36, lz), 0.08, sides=10, r2=0.18)
    M.sphere(LG, "fff2cd", (lx - 0.56, 4.24, lz), 0.12, 0.13, 0.12, seg=10, rings=7)

    # Wooden Ema Votive Plaque Rack at East side (local x = +4.95, z = -4.65)
    ex, ez = 4.95, -4.65
    for oz in (-0.82, 0.82):
        M.box(W, TIMBER_WEATH, (ex, 0.98, ez + oz), (0.11, 1.96, 0.11), hit=True)
    M.kawara_roof_stier(
        R, W, ex, 1.96, ez,
        span_along_ridge=2.0, span_across=0.65, rise=0.32, ridge_axis="z",
        tile_color=TILE_GREY, ridge_color=TILE_RIDGE, eave_wood=TIMBER_DARK,
        pitch_overhang=0.22, gable_overhang=0.18, tile_pitch=0.22, rafter_pitch=0.50,
    )
    for row in range(3):
        yy = 1.12 + row * 0.28
        M.box(W, TIMBER_DARK, (ex, yy, ez), (0.04, 0.035, 1.62))
        for k in range(7):
            zz = ez - 0.66 + k * 0.22
            M.box(CL, M.tint("dfd2b2", 0.06), (ex - 0.04, yy - 0.09, zz), (0.015, 0.11, 0.15), yaw=M.rng.uniform(-0.15, 0.15))

    # Wide dressed granite entrance apron immediately before Haiden steps (z = -7.65..-9.0)
    M.box(S, shade(GRANITE_PALE, 1.02), (0.0, 0.018, -8.35), (8.40, 0.044, 1.55))


def build_haiden_and_inner_sanctuary():
    """S-Tier Naruse Shrine Haiden + Walk-In Inner Sanctuary (E15 21:05 + E20 19:05).
    Coordinate frame (local to C05_Shrine):
      Front porch steps: z = -7.90 -> -9.05 (y = 0.0 -> 0.84)
      Front veranda deck: z = -9.00 .. -10.45, x = -6.20 .. +6.20
      Walkable Inner Sanctuary: x = -3.70 .. +3.70, z = -10.45 .. -15.45, floor y = 0.86
      Elevated Altar Dais: x = -3.50 .. +3.50, z = -13.65 .. -15.25, floor y = 1.20
      Open entrance doorway: x = -0.15 .. +1.75 at z = -10.45 (wide 1.9m walk-in!)
      Saisen-bako at x = -1.10, z = -9.62 + Omikuji at x = -2.25, z = -9.62
    """
    z_step_front = -7.90
    z_porch_front = -9.05
    z_hall_front = -10.45
    z_hall_back = -15.65
    z_center = (z_hall_front + z_hall_back) * 0.5  # -13.05

    # 1. Four wide pale-grey granite entrance steps + gentle 26-deg walkable ramp collider (+Y upward normal!)
    step_w = 4.40
    for i in range(4):
        sy = (i + 1) * (PORCH_Y / 4.0)
        sz = z_step_front - i * 0.30
        M.box(S, M.tint(GRANITE_PALE, 0.03), (0.0, sy - 0.105, sz), (step_w, 0.21, 0.32), bot_ao=0.84)
    # Convex ramp cresting cleanly at z=-8.95 (in front of porch collider z=-9.05) with gentle 26.5-deg climb!
    vs_st = [
        (-2.20, -0.20, -8.95), (2.20, -0.20, -8.95), (2.20, PORCH_Y + 0.015, -8.95), (-2.20, PORCH_Y + 0.015, -8.95),
        (-2.20, -0.20, -7.25), (2.20, -0.20, -7.25), (2.20, 0.015, -7.25), (-2.20, 0.015, -7.25),
    ]
    M.solid(M.col_name, "808080", vs_st)
    # Level bridge slab joining ramp crest (-8.95) cleanly into porch deck (-9.25)
    M.colbox((0.0, PORCH_Y - 0.12, -9.12), (4.40, 0.27, 0.40))

    # 2. Deep granite foundation plinth (rooted to y=-1.30 so slope drop at z=-16 is 100% sealed!)
    M.box(S, GRANITE_MID, (0.0, -0.52, -12.45), (12.90, 1.56, 7.10), hit=True, bot_ao=0.74)
    M.box(S, GRANITE_PALE, (0.0, 0.26, -12.45), (12.70, 0.10, 6.96))

    # 3. Raised cedar veranda & sanctuary subfloor (porch_y = 0.84, walk-in collider solid below y=0.855)
    M.box(W, TIMBER_DARK, (0.0, PORCH_Y - 0.06, -12.45), (12.40, 0.12, 6.80), hit=True)
    for i in range(44):
        xx = -6.10 + i * (12.2 / 43.0)
        M.box(W, M.tint(TIMBER_WEATH, 0.06), (xx, PORCH_Y + 0.012, -9.75), (0.26, 0.026, 1.44))
    # Dark slatted underfloor skirting wrapping front & sides
    for sx0, sx1 in ((-6.10, -2.25), (2.25, 6.10)):
        M.box(W, shade(TIMBER_DARK, 0.55), ((sx0 + sx1) * 0.5, 0.50, -9.12), (sx1 - sx0, 0.62, 0.08))
        n_sl = int(round((sx1 - sx0) / 0.14))
        for k in range(n_sl):
            sx = sx0 + (k + 0.5) * ((sx1 - sx0) / n_sl)
            M.box(W, TIMBER_DARK, (sx, 0.50, -9.06), (0.055, 0.62, 0.055))
    # Side balcony balustrades (高欄) with 16-sided bronze giboshi finials
    for side in (-1, 1):
        bx = side * 6.08
        M.box(W, shade(TIMBER_DARK, 0.55), (bx - side * 0.06, 0.50, -12.45), (0.08, 0.62, 6.62))
        for k in range(44):
            sz_sl = -15.65 + (k + 0.5) * (6.52 / 44)
            M.box(W, TIMBER_DARK, (bx + side * 0.01, 0.50, sz_sl), (0.055, 0.62, 0.055))
        for bz in (-15.70, -14.05, -12.40, -10.75, -9.12):
            M.box(W, TIMBER_DARK, (bx, 0.46, bz), (0.14, 0.80, 0.14), hit=True)
            M.box(W, TIMBER_WEATH, (bx, PORCH_Y + 0.44, bz), (0.11, 0.88, 0.11))
            if bz in (-9.12, -15.70):
                M.tube(MT, "4c423a", (bx, PORCH_Y + 0.88, bz), (bx, PORCH_Y + 1.06, bz), 0.062, sides=16, r2=0.052)
                M.sphere(MT, "564a40", (bx, PORCH_Y + 1.12, bz), 0.068, 0.088, 0.068, seg=16, rings=10)
        M.box(W, TIMBER_WEATH, (bx, PORCH_Y + 0.86, -12.41), (0.11, 0.08, 6.62), hit=True)
        M.box(W, TIMBER_DARK, (bx, PORCH_Y + 0.46, -12.41), (0.08, 0.06, 6.56))

    # 4. Stout square sun-bleached cedar porch columns on stone soseki bases
    for side in (-1, 1):
        px, pz = side * 2.42, -8.38
        M.box(S, GRANITE_PALE, (px, 0.07, pz), (0.64, 0.14, 0.64), hit=True)
        M.tube(S, shade(GRANITE_PALE, 1.04), (px, 0.14, pz), (px, 0.25, pz), 0.26, sides=12, r2=0.20)
        M.box(W, TIMBER_SUN, (px, 0.96, pz), (0.30, 1.42, 0.30), hit=True, bot_ao=0.88)
        M.box(W, TIMBER_WEATH, (px, 2.66, pz), (0.30, 1.98, 0.30), hit=True, top_ao=0.82)
        M.box(W, TIMBER_DARK, (px, 3.74, pz), (0.56, 0.20, 0.56))
        M.box(W, TIMBER_DARK, (px, 3.90, pz), (0.86, 0.16, 0.64))

    # 5. HOLLOW Walk-In Haiden Shell (exterior x = -5.2..+5.2, z = -10.45..-15.65, wall top y = 4.22)
    hy_top = 4.22
    hall_h = hy_top - PORCH_Y  # 3.38m
    # Left & right hollow side rooms / outer walls (x = -5.20..-3.80 and +3.80..+5.20 act as deep timber wing walls!)
    for side in (-1, 1):
        wx_mid = side * 4.50
        M.box(W, TIMBER_DARK, (wx_mid, PORCH_Y + hall_h * 0.5, z_center), (1.40, hall_h, 5.20), hit=True)
        M.box(PL, PLASTER_SHR, (wx_mid, 3.66, z_center), (1.46, 0.96, 5.24), bot_ao=0.90)
        # Exterior side shoji window
        sx = side * 5.22
        M.box(LG, "dedad0", (sx + side * 0.02, 2.52, z_center), (0.024, 1.44, 2.58))
        M.box(W, TIMBER_DARK, (sx + side * 0.035, 3.28, z_center), (0.075, 0.10, 2.74))
        M.box(W, TIMBER_DARK, (sx + side * 0.035, 1.76, z_center), (0.075, 0.10, 2.74))
        for k in range(11):
            M.box(W, TIMBER_WEATH, (sx + side * 0.045, 2.52, z_center - 1.25 + k * 0.25), (0.026, 1.46, 0.026))
        for r in range(6):
            M.box(W, TIMBER_WEATH, (sx + side * 0.045, 1.84 + r * 0.27, z_center), (0.026, 0.026, 2.62))
        # Front translucent wing shoji bay flanking doorway
        fx_c = side * 3.65
        M.box(LG, "e5e1d4", (fx_c, 2.40, z_hall_front + 0.02), (2.70, 1.18, 0.025))
        M.box(W, TIMBER_DARK, (fx_c, 1.36, z_hall_front + 0.03), (2.76, 0.96, 0.05))
        for c in range(11):
            M.box(W, TIMBER_WEATH, (fx_c - 1.30 + c * 0.26, 2.40, z_hall_front + 0.045), (0.025, 1.20, 0.028))
        for r in range(5):
            M.box(W, TIMBER_WEATH, (fx_c, 1.88 + r * 0.25, z_hall_front + 0.045), (2.74, 0.025, 0.028))

    # Solid rear sanctuary wall (z = z_hall_back = -15.65, thickness 0.28)
    M.box(W, TIMBER_DARK, (0.0, PORCH_Y + hall_h * 0.5, z_hall_back), (10.40, hall_h, 0.28), hit=True)
    M.box(PL, PLASTER_SHR, (0.0, 3.66, z_hall_back - 0.12), (10.46, 0.96, 0.08))

    # Front header transom above central open doorway (x = -3.8..+3.8, y = 3.06..4.22)
    M.box(W, TIMBER_DARK, (0.0, 3.64, z_hall_front), (7.64, 1.16, 0.20), hit=True)
    M.box(PL, PLASTER_SHR, (0.0, 3.68, z_hall_front + 0.09), (10.46, 0.92, 0.06))
    # Front timber columns & lintels framing the wide open walk-in doorway!
    for xx in (-5.20, -3.72, -1.95, 1.95, 3.72, 5.20):
        M.box(W, TIMBER_DARK, (xx, PORCH_Y + hall_h * 0.5, z_hall_front + 0.04), (0.16, hall_h, 0.16), hit=True)
    for yy in (3.08, 3.64, 4.16):
        M.box(W, TIMBER_DARK, (0.0, yy, z_hall_front + 0.06), (10.56, 0.12, 0.15))

    # Open sliding koushido lattice doors pushed gracefully to the left & right jambs!
    # Leaves wide x = -1.65..+1.65 (3.30m wide!) open into the sacred purple-draped Inner Sanctuary!
    for side in (-1, 1):
        dx = side * 2.15
        M.box(W, shade(TIMBER_DARK, 0.70), (dx, 1.96, z_hall_front + 0.04), (0.86, 2.22, 0.05), hit=True)
        for c in range(5):
            M.box(W, TIMBER_WEATH, (dx - 0.34 + c * 0.17, 2.42, z_hall_front + 0.07), (0.025, 1.24, 0.028))
        for r in range(6):
            M.box(W, TIMBER_WEATH, (dx, 1.88 + r * 0.22, z_hall_front + 0.07), (0.82, 0.025, 0.028))

    # 6. Centered Dark-Cedar Slatted Saisen-bako Offering Box directly under Bell Rope (x=0.0, leaves 1.3m aisles on BOTH sides!)
    sx_b, sz_b = 0.0, -9.62
    M.box(W, TIMBER_DARK, (sx_b, PORCH_Y + 0.42, sz_b), (1.34, 0.76, 0.62), hit=True)
    M.box(W, TIMBER_WEATH, (sx_b, PORCH_Y + 0.44, sz_b + 0.315), (1.14, 0.56, 0.025))  # warm dark cedar front plaque
    M.box(W, TIMBER_SUN, (sx_b, PORCH_Y + 0.44, sz_b + 0.330), (0.46, 0.46, 0.016))    # wooden 「賽」 tablet
    for fx in (-0.62, 0.62):
        M.box(W, SAISEN_FRAME, (sx_b + fx, PORCH_Y + 0.05, sz_b), (0.12, 0.10, 0.74))
    for j in range(7):
        M.box(W, TIMBER_SUN, (sx_b, PORCH_Y + 0.83, sz_b - 0.24 + j * 0.08), (1.30, 0.05, 0.04))
    # Traditional wooden Omikuji fortune stand tucked left of stairs (x = -2.25)
    M.box(W, TIMBER_WEATH, (-2.25, PORCH_Y + 0.40, sz_b), (0.36, 0.74, 0.32), hit=True)
    M.box(CL, SAISEN_PANEL, (-2.25, PORCH_Y + 0.42, sz_b + 0.165), (0.26, 0.56, 0.016))
    M.box(W, TIMBER_DARK, (-2.25, PORCH_Y + 0.79, sz_b), (0.40, 0.05, 0.36))

    # 7. Brass Suzu Bell, Braided Red-White Rope & Twisted Straw Shimenawa + 4 Zigzag Shide!
    M.sphere(MT, GOLD_BRASS, (0.0, 3.24, -8.85), 0.18, 0.17, 0.18, seg=12, rings=8)
    M.tube(MT, shade(GOLD_BRASS, 0.78), (0.0, 3.42, -8.85), (0.0, 3.74, -8.85), 0.025, sides=8)
    for k in range(11):
        yy = 3.04 - k * 0.14
        M.sphere(CL, CRIMSON_SILK if k % 2 == 0 else SHIDE_WHITE, (0.0, yy, -8.85), 0.058, 0.085, 0.058, seg=8, rings=5)
    for i in range(28):
        t0, t1 = i / 28.0, (i + 1) / 28.0
        a0, a1 = t0 * 2.0 - 1.0, t1 * 2.0 - 1.0
        p0 = (a0 * 2.26, 3.26 + 0.38 * a0 * a0, -8.38)
        p1 = (a1 * 2.26, 3.26 + 0.38 * a1 * a1, -8.38)
        rad = 0.065 + 0.062 * sin(pi * (t0 + t1) * 0.5)
        M.tube(CL, ROPE_STRAW, p0, p1, rad, sides=9)
    for sx in (-1.38, -0.46, 0.46, 1.38):
        a = sx / 2.26
        sy = 3.24 + 0.38 * a * a
        M.tube(CL, shade(ROPE_STRAW, 0.88), (sx - 0.12, sy - 0.04, -8.38), (sx - 0.12, sy - 0.26, -8.38), 0.032, sides=6, r2=0.055)
        for seg in range(4):
            ox = 0.068 * (1 if seg % 2 == 0 else -1)
            M.box(CL, SHIDE_WHITE, (sx + ox, sy - 0.14 - seg * 0.155, -8.36), (0.145, 0.165, 0.018), yaw=0.22 * (1 if seg % 2 == 0 else -1))

    # =========================================================================
    # 8. WALKABLE INNER SANCTUARY (E20 19:05 — Royal Purple Drape, Gold Altar!)
    # =========================================================================
    # Cedar plank interior sanctuary floor (x=-3.78..+3.78, z=-10.45..-15.50, y=SANCT_Y=0.86)
    n_fl = 28
    for i in range(n_fl):
        xx = -3.70 + (i + 0.5) * (7.40 / n_fl)
        M.box(W, M.tint(CEDAR_FLOOR, 0.05), (xx, SANCT_Y - 0.015, -12.95), (7.40 / n_fl - 0.012, 0.03, 5.05))
    # Dark cedar inner walls (left x=-3.76, right x=+3.76, back z=-15.48) with vertical pilasters & ceiling coffers
    for side in (-1, 1):
        ix = side * 3.76
        M.box(W, CEDAR_INNER, (ix, SANCT_Y + 1.56, -12.95), (0.08, 3.12, 5.08))
        for iz in (-10.65, -12.15, -13.65, -15.30):
            M.box(W, TIMBER_DARK, (ix - side * 0.06, SANCT_Y + 1.56, iz), (0.12, 3.12, 0.14))
    M.box(W, shade(CEDAR_INNER, 0.88), (0.0, SANCT_Y + 1.56, -15.48), (7.56, 3.12, 0.08))
    # Coffered dark-cedar ceiling (y = 3.96) + twin hanging warm brass sanctuary lanterns
    M.box(W, shade(TIMBER_DARK, 0.80), (0.0, 3.98, -12.95), (7.64, 0.08, 5.15))
    for cx_b in (-2.5, -1.25, 0.0, 1.25, 2.5):
        M.box(W, TIMBER_DARK, (cx_b, 3.92, -12.95), (0.09, 0.10, 5.08))
    for cz_b in (-11.2, -12.4, -13.6, -14.8):
        M.box(W, TIMBER_DARK, (0.0, 3.92, cz_b), (7.54, 0.10, 0.09))
    for lx_l in (-1.55, 1.55):
        M.tube(MT, GOLD_BRASS, (lx_l, 3.92, -12.55), (lx_l, 3.30, -12.55), 0.012, sides=6)
        M.tube(MT, GOLD_BRASS, (lx_l, 3.30, -12.55), (lx_l, 3.22, -12.55), 0.12, sides=6, r2=0.16)
        M.tube(LG, "ffe9b5", (lx_l, 2.98, -12.55), (lx_l, 3.22, -12.55), 0.10, sides=6)
        M.tube(MT, GOLD_BRASS, (lx_l, 2.94, -12.55), (lx_l, 2.99, -12.55), 0.13, sides=6)

    # Iconic Full-Width Royal Indigo-Purple Swagged Drape (紫幕, E20 19:05) with smooth 48 pleats & delicate crimson bow!
    z_drape = -11.05
    n_pleats = 48
    for i in range(n_pleats):
        u0 = -1.0 + 2.0 * i / n_pleats
        u1 = -1.0 + 2.0 * (i + 1) / n_pleats
        x0, x1 = u0 * 3.68, u1 * 3.68
        bot0 = 3.04 - 0.82 * (abs(u0) ** 0.85)
        bot1 = 3.04 - 0.82 * (abs(u1) ** 0.85)
        pleat0 = 0.032 * sin(i * 1.35)
        pleat1 = 0.032 * sin((i + 1) * 1.35)
        c_shade = shade(MURASAKI, 0.90 + 0.12 * (0.5 + 0.5 * sin(i * 1.35)))
        M.face(CL, c_shade, [(x0, bot0, z_drape + pleat0), (x1, bot1, z_drape + pleat1), (x1, 3.92, z_drape + pleat1 * 0.3), (x0, 3.92, z_drape + pleat0 * 0.3)])
        M.face(CL, shade(c_shade, 0.84), [(x1, bot1, z_drape + pleat1 - 0.01), (x0, bot0, z_drape + pleat0 - 0.01), (x0, 3.92, z_drape + pleat0 * 0.3 - 0.01), (x1, 3.92, z_drape + pleat1 * 0.3 - 0.01)])
    # Refined delicate crimson silk bow & slim short tassels gathered neatly at the V-peak (zero megaphone clutter!)
    M.sphere(CL, CRIMSON_SILK, (0.0, 3.06, z_drape + 0.04), 0.048, 0.042, 0.036, seg=10, rings=6)
    for s in (-1, 1):
        M.beam(CL, CRIMSON_SILK, (0.0, 3.06, z_drape + 0.04), (s * 0.16, 3.11, z_drape + 0.045), 0.052, 0.022)
        M.beam(CL, shade(CRIMSON_SILK, 0.88), (0.0, 3.04, z_drape + 0.04), (s * 0.09, 2.80, z_drape + 0.045), 0.022, 0.016)
        M.tube(CL, CRIMSON_SILK, (s * 0.09, 2.80, z_drape + 0.045), (s * 0.095, 2.71, z_drape + 0.045), 0.016, sides=8, r2=0.022)
    # White circular 3-sphere Naruse family crests (丸に三つ星) flanking the indigo valance
    for cx_cr in (-2.42, 2.42):
        cy_cr = 3.24
        for k in range(16):
            a0, a1 = tau * k / 16.0, tau * (k + 1) / 16.0
            M.tube(CL, SHIDE_WHITE, (cx_cr + cos(a0) * 0.24, cy_cr + sin(a0) * 0.24, z_drape + 0.055), (cx_cr + cos(a1) * 0.24, cy_cr + sin(a1) * 0.24, z_drape + 0.055), 0.018, sides=5)
        for ox, oy in ((0.0, 0.08), (-0.085, -0.065), (0.085, -0.065)):
            M.sphere(CL, SHIDE_WHITE, (cx_cr + ox, cy_cr + oy, z_drape + 0.055), 0.058, 0.058, 0.014, seg=10, rings=5)

    # Elevated Inner Altar Dais (z = -13.68 .. -15.44, y = DAIS_Y = 1.20) + flush grounded step (zero hover shadow!)
    M.box(W, shade(CEDAR_FLOOR, 0.84), (0.0, (SANCT_Y + DAIS_Y) * 0.5, -14.56), (7.44, DAIS_Y - SANCT_Y + 0.04, 1.78), hit=True)
    M.box(W, TIMBER_WEATH, (0.0, SANCT_Y + 0.08, -13.52), (2.20, 0.20, 0.38), hit=True)
    # Flanking gold-giboshi lacquered inner altar railings (高欄, E20 19:05!)
    for side in (-1, 1):
        rx0, rx1 = side * 1.18, side * 3.55
        rx_mid = (rx0 + rx1) * 0.5
        M.box(W, TIMBER_DARK, (rx_mid, DAIS_Y + 0.54, -13.74), (abs(rx1 - rx0), 0.075, 0.095), hit=True)
        M.box(W, TIMBER_DARK, (rx_mid, DAIS_Y + 0.28, -13.74), (abs(rx1 - rx0), 0.055, 0.07))
        for px in (rx0, rx_mid, rx1):
            M.box(W, TIMBER_DARK, (px, DAIS_Y + 0.28, -13.74), (0.085, 0.56, 0.085))
        # Gleaming gold giboshi finial on inner altar corner post!
        M.tube(MT, GOLD_BRASS, (rx0, DAIS_Y + 0.56, -13.74), (rx0, DAIS_Y + 0.72, -13.74), 0.048, sides=14, r2=0.042)
        M.sphere(MT, GOLD_BRASS, (rx0, DAIS_Y + 0.77, -13.74), 0.054, 0.072, 0.054, seg=14, rings=8)

    # Ornate Sacred Double Sanctuary Doors (御扉) with gold hinges & diamond studs (z = -15.32)
    M.box(W, TIMBER_DARK, (0.0, DAIS_Y + 1.24, -15.34), (2.28, 2.48, 0.14), hit=True)
    M.box(W, shade(TIMBER_DARK, 0.75), (0.0, DAIS_Y + 1.18, -15.26), (1.84, 2.24, 0.05))
    M.box(MT, GOLD_BRASS, (0.0, DAIS_Y + 1.18, -15.225), (0.035, 2.22, 0.02))  # center seam gold strip
    for yy in (DAIS_Y + 0.45, DAIS_Y + 1.18, DAIS_Y + 1.92):
        for s in (-1, 1):
            M.box(MT, GOLD_BRASS, (s * 0.78, yy, -15.22), (0.28, 0.085, 0.02))
            M.sphere(MT, GOLD_BRASS, (s * 0.32, yy, -15.22), 0.045, 0.045, 0.02, seg=8, rings=4)
    # Sacred Shinto Mirror (神鏡) on flame-halo carved pedestal at center dais!
    M.box(W, TIMBER_WEATH, (0.0, DAIS_Y + 0.14, -14.52), (0.44, 0.28, 0.22))
    M.tube(MT, GOLD_BRASS, (0.0, DAIS_Y + 0.56, -14.48), (0.0, DAIS_Y + 0.56, -14.55), 0.21, sides=18)
    M.tube(MT, "e2dcbe", (0.0, DAIS_Y + 0.56, -14.47), (0.0, DAIS_Y + 0.56, -14.49), 0.165, sides=18)

    # Twin 8-legged pale-cypress offering tables (八足案) with leafy green Sakaki vases & fruit Sanbo trays!
    for side in (-1, 1):
        tx, tz = side * 1.95, -12.95
        M.box(W, CYPRESS_PALE, (tx, SANCT_Y + 0.72, tz), (1.12, 0.045, 0.44), hit=True)
        for ox in (-0.46, -0.18, 0.18, 0.46):
            for oz in (-0.16, 0.16):
                M.box(W, shade(CYPRESS_PALE, 0.90), (tx + ox, SANCT_Y + 0.36, tz + oz), (0.036, 0.72, 0.036))
        M.box(W, shade(CYPRESS_PALE, 0.92), (tx, SANCT_Y + 0.18, tz), (1.00, 0.035, 0.36))
        # White ceramic vase + delicate fanned leafy green Sakaki sprigs (zero blocky icospheres!)
        vx = tx + side * 0.32
        M.tube(PL, "ebe8df", (vx, SANCT_Y + 0.74, tz), (vx, SANCT_Y + 0.98, tz), 0.055, sides=10, r2=0.038)
        M.tube(W, "52402c", (vx, SANCT_Y + 0.96, tz), (vx, SANCT_Y + 1.32, tz), 0.012, sides=6)
        for twig in range(9):
            ang = twig * 2.399
            h_lf = 1.04 + (twig / 9.0) * 0.28
            rx_l, rz_l = cos(ang) * 0.14, sin(ang) * 0.14
            M.beam(W, "52402c", (vx, SANCT_Y + h_lf - 0.03, tz), (vx + rx_l, SANCT_Y + h_lf + 0.04, tz + rz_l), 0.008)
            p_base = (vx + rx_l * 0.45, SANCT_Y + h_lf, tz + rz_l * 0.45)
            p_tip = (vx + rx_l * 1.35, SANCT_Y + h_lf + 0.06, tz + rz_l * 1.35)
            nx_l, nz_l = -sin(ang) * 0.045, cos(ang) * 0.045
            p_l = (vx + rx_l * 0.9 + nx_l, SANCT_Y + h_lf + 0.035, tz + rz_l * 0.9 + nz_l)
            p_r = (vx + rx_l * 0.9 - nx_l, SANCT_Y + h_lf + 0.035, tz + rz_l * 0.9 - nz_l)
            col_sk = M.tint(SAKAKI_GREEN, 0.10)
            M.face(CL, col_sk, [p_base, p_l, p_tip, p_r])
            M.face(CL, shade(col_sk, 0.88), [p_base, p_r, p_tip, p_l])
        # Sanbo tray + fruit offerings (apples/oranges/kagami-mochi) on inner end
        sx_t = tx - side * 0.22
        M.box(W, CYPRESS_PALE, (sx_t, SANCT_Y + 0.84, tz), (0.20, 0.18, 0.20))
        M.box(W, CYPRESS_PALE, (sx_t, SANCT_Y + 0.95, tz), (0.30, 0.05, 0.30))
        if side < 0:
            for fx, fz, fc in ((-0.06, -0.04, "c9382e"), (0.06, -0.04, "e0822a"), (0.0, 0.05, "d84434")):
                M.sphere(CL, fc, (sx_t + fx, SANCT_Y + 1.02, tz + fz), 0.052, 0.048, 0.052, seg=8, rings=5)
        else:
            M.sphere(CL, "f2eee2", (sx_t, SANCT_Y + 1.01, tz), 0.10, 0.045, 0.10, seg=10, rings=5)
            M.sphere(CL, "f5f2e8", (sx_t, SANCT_Y + 1.07, tz), 0.072, 0.036, 0.072, seg=10, rings=5)
            M.sphere(CL, "e28228", (sx_t, SANCT_Y + 1.12, tz), 0.032, 0.028, 0.032, seg=8, rings=4)

    # Centered Ceremonial Folding Stool (胡床, positioned cleanly mid-sanctuary)
    kx, kz = 0.0, -12.80
    for oz in (-0.17, 0.17):
        M.beam(W, CYPRESS_PALE, (kx - 0.18, SANCT_Y + 0.01, kz + oz), (kx + 0.18, SANCT_Y + 0.42, kz + oz), 0.032)
        M.beam(W, CYPRESS_PALE, (kx + 0.18, SANCT_Y + 0.01, kz + oz), (kx - 0.18, SANCT_Y + 0.42, kz + oz), 0.032)
    M.box(CL, "e6dfc8", (kx, SANCT_Y + 0.43, kz), (0.38, 0.026, 0.36), hit=True)

    # 9. S-Tier Light-Grey Glazed Kawara Irimoya Main Roof (E15 21:05!)
    M.kawara_roof_stier(
        R, W, 0.0, 4.38, z_center,
        span_along_ridge=11.5, span_across=6.1, rise=2.50, ridge_axis="x",
        tile_color=TILE_GREY, ridge_color=TILE_RIDGE, eave_wood=TIMBER_DARK,
        pitch_overhang=0.86, gable_overhang=0.72, tile_pitch=0.22, rafter_pitch=0.38, hip=0.14,
    )

    # 10. Iconic Curved Front Karahafu Gable Canopy + Carved Phoenix/Cloud Pediment Relief (E15 21:05!)
    n_k = 20
    kz_back, kz_front = -10.45, -7.70
    for i in range(n_k):
        u0 = -1.0 + 2.0 * i / n_k
        u1 = -1.0 + 2.0 * (i + 1) / n_k
        x0, x1 = u0 * 3.18, u1 * 3.18

        def kh(u):
            au = abs(u)
            return 3.94 + 1.36 * (cos(au * pi * 0.5) ** 1.45) + 0.12 * max(0.0, au - 0.72) ** 2

        y_k0, y_k1 = kh(u0), kh(u1)
        M.face(R, M.tint(TILE_GREY, 0.04), [(x0, y_k0, kz_front), (x1, y_k1, kz_front), (x1, y_k1 + 0.22, kz_back), (x0, y_k0 + 0.22, kz_back)])
        M.face(W, shade(TIMBER_DARK, 0.78), [(x0, y_k0 + 0.13, kz_back), (x1, y_k1 + 0.13, kz_back), (x1, y_k1 - 0.09, kz_front), (x0, y_k0 - 0.09, kz_front)])
        M.beam(W, TIMBER_DARK, (x0, y_k0 - 0.08, kz_front), (x1, y_k1 - 0.08, kz_front), 0.16, 0.14)
        M.beam(R, TILE_RIDGE, (x0, y_k0 + 0.06, kz_front + 0.02), (x1, y_k1 + 0.06, kz_front + 0.02), 0.11, 0.16)
        M.tube(R, M.tint(TILE_GREY, 0.05), (x0, y_k0 + 0.03, kz_front), (x0, y_k0 + 0.25, kz_back), 0.030, sides=6)
        if abs(u0) < 0.85 and abs(u1) < 0.85:
            M.face(W, shade(TIMBER_DARK, 0.82), [(x0, 3.94, kz_front - 0.28), (x1, 3.94, kz_front - 0.28), (x1, y_k1 - 0.08, kz_front - 0.28), (x0, y_k0 - 0.08, kz_front - 0.28)])

    # Carved phoenix & cloud relief inside karahafu pediment
    M.box(W, TIMBER_WEATH, (0.0, 4.56, kz_front - 0.18), (0.48, 0.56, 0.16))
    for s in (-1, 1):
        M.beam(W, TIMBER_WEATH, (s * 0.16, 4.62, kz_front - 0.16), (s * 1.12, 4.92, kz_front - 0.16), 0.18, 0.12)
        M.beam(W, shade(TIMBER_WEATH, 0.90), (s * 0.22, 4.40, kz_front - 0.18), (s * 0.82, 4.48, kz_front - 0.18), 0.14, 0.10)
        M.sphere(W, TIMBER_WEATH, (s * 0.52, 4.28, kz_front - 0.18), 0.18, 0.14, 0.08, seg=8, rings=5)
    M.box(R, TILE_RIDGE, (0.0, 5.48, kz_front + 0.04), (0.44, 0.36, 0.16))
    M.box(R, shade(TILE_RIDGE, 1.06), (0.0, 5.72, kz_front + 0.04), (0.24, 0.20, 0.12))


def main():
    sprays = []
    build_courtyard_details()
    build_chozuya_and_sacred_forest(sprays)
    build_haiden_and_inner_sanctuary()
    out = BASE / "assets/village/CapeShrineHall.glb"
    M.export(out)
    (BASE / "assets/village/cape_shrine_sprays.json").write_text(json.dumps(sprays))
    print(f"Saved {len(sprays)} sacred shrine cedar sprays to assets/village/cape_shrine_sprays.json")


if __name__ == "__main__":
    main()
