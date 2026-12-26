"""Port4 village kit. Godot local +Z faces the street. Run from project root."""

from pathlib import Path
import sys, math, json, bpy

sys.path.insert(0, str(Path(__file__).parent))
import build_landmarks as kit
from build_landmarks import box, tube, beam, colbox, pts
from math import pi, sin, cos

root = Path.cwd()
out = root / "assets/village"
src = root / "source_blender/village"
kit.PALETTE.update(
    Sea="40bcca",
    Foam="9de4e3",
    Clay="b25c42",
    Petal="e38996",
    Sky="7eb4c8",
    Navy="27445b",
    Mint="9fcaba",
    Lemon="ffcb57",
    Red="c73730",
)
wood = "CedarEnd"
dark = "InkTimber"
ivory = "FreshLime"
teal = "WeatheredCopper"
stone = "WalkStone"


def block(g, m, x, y, z, w, h, d, solid=False):
    box(g, m, (x, y, z), (w, h, d))
    if solid:
        colbox(g + "Hull", (x, y, z), (w, h, d))


def sign(s, x, y, z, size, material=ivory):
    bpy.ops.object.text_add(location=(x, -z, y), rotation=(pi / 2, 0, 0))
    ob = bpy.context.object
    ob.name = "Sign_" + s
    data = ob.data
    data.font = font
    data.body = s
    data.size = size * 2.15
    data.align_x = "CENTER"
    data.align_y = "CENTER"
    data.extrude = 0.004
    data.resolution_u = 3
    data.materials.append(kit.mat(material))
    bpy.ops.object.convert(target="MESH")


def pane(x, y, z, w, h, frame, side=0, n=4, rear=False):
    # Side glazing uses the same mullion spacing as the street elevation.
    def part(m, u, v, t, a, b, d):
        if side:
            block("Windows", m, x + side * t, y + v, z + u, d, b, a)
        else:
            block("Windows", m, x + u, y + v, z + (-t if rear else t), a, b, d)

    part("Navy", 0, 0, 0.025, w + 0.1, h + 0.12, 0.075)
    for i in range(n):
        u = (i + 0.5) * w / n - w / 2
        part(
            ["DeepGlass", "GlazedTeal", "DeepGlass"][i % 3],
            u,
            0,
            0.065,
            w / n - 0.025,
            h,
            0.025,
        )
        part("Sky", u, h * 0.31, 0.083, w / n - 0.025, h * 0.36, 0.012)
    for i in range(n + 1):
        part(frame, i * w / n - w / 2, 0, 0.1, 0.042, h, 0.065)
    for v in [-0.5, 0.12, 0.5]:
        part(frame, 0, v * h, 0.11, w + 0.13, 0.056, 0.09)
    part(frame, 0, -h * 0.5 - 0.06, 0.09, w + 0.26, 0.085, 0.27)


def roof(x, y, z, w, d, rise, tile="KawaraMid"):
    g = "Kawara"
    for s in [-1, 1]:
        a = (x, y + rise, z)
        b = (x, y, z + s * d / 2)
        beam(g, tile, a, b, w, 0.17)
        for i in range(int(w * 4) + 1):
            u = x - w / 2 + w * i / int(w * 4)
            tube(
                g,
                "KawaraLight",
                (u, y + rise + 0.085, z),
                (u, y + 0.085, z + s * d / 2),
                0.045,
                seg=7,
            )
        for i in range(1, 10):
            f = i / 10
            block(
                g, tile, x, y + rise * (1 - f) + 0.09, z + s * d * f / 2, w, 0.038, 0.06
            )
        block(g, dark, x, y - 0.105, z + s * d / 2, w, 0.17, 0.115)
        for u in [x - w / 2, x + w / 2]:
            beam(g, "KawaraDark", (u, y + rise, z), (u, y, z + s * d / 2), 0.12, 0.26)
    tube(
        g,
        "KawaraDark",
        (x - w / 2 - 0.15, y + rise + 0.14, z),
        (x + w / 2 + 0.15, y + rise + 0.14, z),
        0.145,
    )
    for s in [-1, 1]:
        u = x + s * (w / 2 - 0.58)
        pts(
            g,
            "WarmPlaster",
            [(u, y - 0.13, z - d / 2), (u, y - 0.13, z + d / 2), (u, y + rise, z)],
            [(0, 1, 2) if s < 0 else (2, 1, 0)],
        )
        for i in range(-2, 3):
            h = rise * (1 - abs(i) * 0.32)
            block(g, wood, u + s * 0.03, y + h / 2, z + i * d * 0.16, 0.09, h, 0.1)


def cottage(x, y, z, w, d, h, color):
    g = "Timber"
    front = z + d / 2
    block(g, color, x, y + h / 2, z, w, h, d, True)
    block(g, "StoneShadow", x, y + 0.16, z, w + 0.18, 0.38, d + 0.16)
    for j in range(7):
        block(
            g,
            ["SlatShade", wood][j % 2],
            x,
            y + 0.37 + j * 0.103,
            z,
            w + 0.06,
            0.097,
            d + 0.07,
        )
    for i in range(5):
        block(g, dark, x - w / 2 + w * i / 4, y + h / 2, front + 0.05, 0.128, h, 0.17)
    for v in [0.32, 1.06, h - 0.18]:
        block(g, wood, x, y + v, front + 0.066, w + 0.18, 0.14, 0.16)
    for s in [-1, 1]:
        pane(x + s * w / 2, y + 1.82, z, 2, 1.25, wood, s)
        block(
            g,
            "Gunmetal",
            x + s * (w / 2 + 0.16),
            y + h / 2,
            front - 0.2,
            0.095,
            h,
            0.095,
        )
        pane(x + s * w * 0.24, y + 1.77, z - d / 2, 1.84, 1.2, wood, rear=True)
    roof(x, y + h, z, w + 1.16, d + 1.3, 1.55)


def pot(x, z, y=0):
    tube("Planters", "Clay", (x, y, z), (x, y + 0.43, z), 0.18, 0.27)
    for i in range(12):
        u = x + 0.27 * cos(i * 2.4)
        v = z + 0.27 * sin(i * 2.4)
        p = (u, y + 0.62 + i % 4 * 0.08, v)
        tube(
            "Planters",
            ["LeafDark", "LeafMint", "LeafSun"][i % 3],
            (x, y + 0.36, z),
            p,
            0.1,
            0.047,
            6,
        )
        if i % 2:
            tube(
                "Planters", "Petal", p, (u, y + 0.71 + i % 4 * 0.08, v), 0.068, 0.045, 6
            )


def shop():
    cottage(-0.7, 0, -1, 8.6, 5.6, 3.65, "PaperIvory")
    pane(-3.65, 1.66, 1.84, 2.12, 1.45, wood)
    pane(1.9, 1.66, 1.84, 2.45, 1.45, wood)
    pane(-1, 1.29, 1.86, 2.36, 2.32, dark, n=8)
    g = "Sunshade"
    for i in range(18):
        x = -4.95 + (i + 0.5) * 0.47
        m = ["LampCoral", "BoatTrim"][i % 2]
        beam(g, m, (x, 2.98, 1.91), (x, 2.44, 3.61), 0.471, 0.068)
        block(g, m, x, 2.34, 3.6, 0.47, 0.23, 0.053)
    for x in [-4.84, 3.39]:
        block(g, wood, x, 1.24, 3.55, 0.11, 2.48, 0.11, True)
    for i in range(5):
        block("Noren", "NorenIndigo", -2 + i * 0.5, 2, 2.16, 0.478, 0.65, 0.05)
    sign("食", -1.5, 2, 2.2, 0.41)
    sign("堂", -0.5, 2, 2.2, 0.41)
    block(g, dark, -0.8, 3.29, 2, 5.4, 0.66, 0.18)
    sign("潮 風 食 堂 ・ 菓 子", -0.8, 3.29, 2.105, 0.44, "BoatTrim")
    g = "Vend"
    block(g, "Red", 4.52, 0.98, 2.34, 1.23, 1.96, 0.91, True)
    block(g, ivory, 4.52, 1.36, 2.81, 1.1, 0.95, 0.05)
    for i in range(3):
        for j in range(7):
            x = 4.075 + j * 0.148
            y = 1.04 + i * 0.3
            tube(
                g,
                ["Lemon", "Red", "Mint", "Sky"][((i * 7 + j) // 2) % 4],
                (x, y, 2.86),
                (x, y + 0.17, 2.86),
                0.054,
            )
            block(g, "Navy", x, y - 0.047, 2.85, 0.08, 0.027, 0.03)
    block(g, "Rubber", 4.52, 0.32, 2.82, 0.8, 0.22, 0.05)
    block(g, "Gunmetal", 4.88, 0.72, 2.83, 0.24, 0.2, 0.08)
    sign("氷", 4.24, 0.67, 2.86, 0.32)
    block("Bench", wood, -3.59, 0.43, 2.68, 2.02, 0.12, 0.48, True)
    for x in [-4.38, -2.8]:
        block("Bench", dark, x, 0.19, 2.68, 0.12, 0.38, 0.41)
    for i in range(4):
        x = 1.16 + i * 0.57
        for z in [3.56, 4.25]:
            tube("CycleRack", "SteelShade", (x, 0, z), (x, 0.52, z), 0.026)
        tube("CycleRack", "SteelShade", (x, 0.52, 3.56), (x, 0.52, 4.25), 0.026)
    colbox("Rack", (2, 0.25, 3.9), (1.8, 0.5, 0.74))
    pot(-5.35, 3.4)
    pot(3.86, 3.42)


def civic(x, w, school):
    g = "School" if school else "Hall"
    trim = teal if school else "Bootstripe"
    z = -1
    block(g, ivory, x, 3.42, z, w, 6.84, 6, True)
    for y in [0.27, 3.46, 6.78]:
        block(g, "PlasterBand", x, y, z, w + 0.48, 0.31, 6.43)
        block(g, trim, x, y + 0.15, z, w + 0.52, 0.085, 6.48)
    n = 5 if school else 3
    for i in range(n + 1):
        u = x - w / 2 + i * w / n
        block(g, "WarmPlaster", u, 3.42, 2.14, 0.32, 6.84, 0.31)
        if i == n:
            continue
        for j in [0, 1]:
            pane(
                u + w / n / 2,
                1.9 + j * 3.34,
                -4,
                w / n - 0.72,
                1.54,
                "Galvanized",
                rear=True,
            )
            door = i == n // 2 and j == 0
            pane(
                u + w / n / 2,
                1.35 if door else 1.91 + j * 3.34,
                2,
                w / n - 0.61,
                2.51 if door else 1.78,
                "Galvanized",
            )
    for s in [-1, 1]:
        for j in [0, 1]:
            pane(x + s * w / 2, 1.91 + j * 3.34, z, 3.88, 1.78, "Galvanized", s, 6)
        block(g, trim, x + s * (w / 2 + 0.05), 3.36, 1.51, 0.14, 6.72, 0.14)
        block(g, trim, x + s * 1.81, 1.48, 3.86, 0.19, 2.96, 0.19, True)
        pot(x + s * 2.35, 3.68)
    block(g, trim, x, 2.99, 3.13, 4.54, 0.22, 2.32)
    block(g, wood, x, 3.42, 4.14, 4.12, 0.67, 0.14)
    sign("鳥白島小中学校" if school else "鳥 白 島 役 場", x, 3.42, 4.23, 0.46)
    if school:
        roof(x, 7, z, w + 1.16, 7.3, 1.44)
        block(g, "PaperIvory", x, 7.72, 1.54, 3.18, 2.75, 1.73)
        block(g, trim, x, 9.17, 1.54, 3.56, 0.19, 2.05)
        tube(g, "Navy", (x, 8.07, 2.4), (x, 8.07, 2.54), 0.87, seg=40)
        tube(g, ivory, (x, 8.07, 2.54), (x, 8.07, 2.56), 0.78, seg=40)
        for i in range(12):
            a = i * pi / 6
            beam(
                g,
                dark,
                (x + 0.61 * cos(a), 8.07 + 0.61 * sin(a), 2.58),
                (x + 0.73 * cos(a), 8.07 + 0.73 * sin(a), 2.58),
                0.045,
            )
        for dx, dy in [(-0.36, 0.22), (0.46, 0.28)]:
            beam(g, dark, (x, 8.07, 2.6), (x + dx, 8.07 + dy, 2.6), 0.065)
    else:
        block(g, "WarmPlaster", 2.9, 7.61, -1, 3.8, 1.48, 3.7)
        block(g, trim, 2.9, 8.4, -1, 4.05, 0.16, 4)
        for i in range(6):
            block(g, "Gunmetal", 2.9, 7.36 + 0.12 * i, 0.88, 1.82, 0.057, 0.09)
        for s in [-1, 1]:
            block("Board", wood, -4 + s * 1.26, 1.12, 4, 0.12, 2.24, 0.15, True)
        block("Board", "Navy", -4, 1.44, 4, 2.54, 1.28, 0.135, True)
        block("Board", trim, -4, 2.16, 4, 2.96, 0.16, 0.59)
        for i in range(5):
            block(
                "Board",
                ["BoatTrim", "Sky", ivory][i % 3],
                -4.91 + i * 0.45,
                1.34,
                4.08,
                0.382,
                0.61,
                0.02,
            )
            for j in range(5):
                block(
                    "Board",
                    "Gunmetal",
                    -4.91 + i * 0.45,
                    1.49 - j * 0.07,
                    4.1,
                    0.26,
                    0.014,
                    0.009,
                )
        sign("掲 示 板", -4, 1.87, 4.1, 0.26)


def school():
    import school_courtyard
    civic(-5.4, 16.5, True)
    school_courtyard.make(sign)


def homes():
    for i, x in enumerate([-9, 0, 9]):
        y = [0.48, 1.12, 0.64][i]
        z = [-0.6, -1.72, -0.94][i]
        block(
            "Plinth", "GraniteJoint", x, y / 2 - 0.1, -1.23, 8.54, y + 0.2, 8.54, True
        )
        for row in range(round(y / 0.16)):
            for j in range(12):
                block(
                    "Masonry",
                    ["GraniteCool", "StoneShadow", "GraniteWarm"][(j + row * 2) % 3],
                    x - 3.905 + j * 0.71,
                    0.075 + row * 0.16,
                    3.06,
                    0.695,
                    0.149,
                    0.08,
                )
        cottage(
            x,
            y,
            z,
            6.76,
            5.38,
            3.21 + i * 0.24,
            ["WarmPlaster", "OldWhite", "Straw"][i],
        )
        pane(x - 1.65, y + 1.23, z + 2.74, 1.74, 2.25, wood, n=7)
        pane(x + 1.22, y + 1.76, z + 2.74, 2.48, 1.35, dark)
        beam("Porch", wood, (x, y + 2.8, z + 2.78), (x, y + 2.45, z + 3.88), 6.86, 0.13)
        for s in [-1, 1]:
            block(
                "Porch", wood, x + 3.22 * s, y + 1.24, z + 3.76, 0.12, 2.48, 0.12, True
            )
        pot(x + 2.67, 2.66, y)
        steps = round(y / 0.16)
        for j in range(steps):
            block(
                "Steps",
                stone,
                x - 1.65,
                y * (steps - j) / steps - 0.09,
                3.24 + j * 0.36,
                2.12,
                0.18,
                0.365,
            )
        beam(
            "StairRamp-colonly",
            "CollisionProxy",
            (x - 1.65, y - 0.015, 3),
            (x - 1.65, -0.04, 3.1 + steps * 0.36),
            2.12,
            0.11,
        )
        for j in range(7):
            for k in range(5):
                u = x + 0.04 + j * 0.57 + 0.18 * cos(k * 2.4)
                v = 2.76 + 0.18 * sin(k * 2.4)
                h = y + 0.74 + 0.12 * sin(j) + 0.06 * cos(j + k)
                tube(
                    "Screen",
                    ["LeafDark", "LeafMint", "LeafSun"][(j + k) % 3],
                    (u, h - 0.26, v),
                    (u, h + 0.12, v),
                    0.22,
                    0.115,
                    6,
                )
            block(
                "Screen",
                "LeafDark" if j % 2 else "LeafMint",
                x + 0.04 + j * 0.57,
                y + 0.37,
                2.76,
                0.59,
                0.74 + sin(j) * 0.12,
                0.53,
            )
        colbox("Screen", (x + 1.75, y + 0.37, 2.76), (4, 0.74, 0.54))


def machiya(kind):
    # Compact frontage, deeper eaves and recessed display. Local street at Z=3.75.
    names = {
        "Candy": "みなと 駄菓子店",
        "Fish": "鮮魚　浜屋",
        "Cafe": "喫茶　汐音",
        "Grocery": "日用品　小島商店",
    }
    paint = {
        "Candy": "LampCoral",
        "Fish": "Bootstripe",
        "Cafe": "WeatheredCopper",
        "Grocery": "NorenIndigo",
        "Tile": "KawaraDark",
        "Blue": "PaintMarine",
    }[kind]
    tall = kind in ["Fish", "Grocery", "Blue"]
    height = 5.86 if tall else 3.56
    cottage(
        0,
        0,
        -0.23,
        5.44,
        4.28,
        height,
        {"Blue": "PaintAqua", "Cafe": "Straw", "Tile": "OldWhite"}.get(
            kind, "PaperIvory"
        ),
    )
    block("Base", "GraniteJoint", 0, -0.43, -0.19, 5.5, 1.14, 4.4)
    block("Base", "GranitePale", 0, 0.13, 1.94, 5.52, 0.18, 0.34)
    pane(-1.39, 1.34, 2, 1.69, 2.24, wood, n=6)
    pane(1.08, 1.63, 2, 2.5, 1.51, dark, n=4)
    if tall:
        for s in [-1, 1]:
            pane(s * 1.28, 4.31, 1.94, 2.04, 1.49, wood)
            pane(s * 2.72, 4.31, -0.25, 2.1, 1.42, wood, s)
            pane(s * 1.28, 4.31, -2.37, 1.94, 1.24, wood, rear=True)
        block("Veranda", wood, 0, 3.51, 2.26, 5.66, 0.14, 0.86)
        block("Veranda", dark, 0, 4.16, 2.65, 5.65, 0.075, 0.092)
        for i in range(25):
            block("Veranda", wood, -2.75 + i * 0.23, 3.83, 2.65, 0.046, 0.65, 0.048)
    if kind in names:
        for j in range(14):
            x = (j - 6.5) * 0.4
            m = paint if j % 2 or kind in ["Fish", "Grocery"] else "BoatTrim"
            beam("Awning", m, (x, 2.83, 1.95), (x, 2.34, 2.98), 0.401, 0.065)
            block("Awning", m, x, 2.24, 2.98, 0.4, 0.2, 0.052)
        block("Fascia", dark, 0, 3.1, 2.04, 4.78, 0.61, 0.17)
        sign(names[kind], 0, 3.1, 2.14, 0.38, "BoatTrim")
        # Projecting blade visible along either approach.
        block("Blade", wood, 2.56, 3.33, 2.76, 0.09, 0.1, 1.68)
        block("Blade", paint, 2.56, 2.91, 3.27, 0.13, 0.76, 0.64)
        glyph = {"Candy": "菓", "Fish": "魚", "Cafe": "茶", "Grocery": "店"}[kind]
        for s in [-1, 1]:
            sign(glyph, 2.56 + s * 0.075, 2.91, 3.27, 0.42)
            bpy.context.object.rotation_euler.z = s * pi / 2
        block("Plinth", "StoneShadow", 1, -0.36, 2.44, 2.42, 0.91, 0.53)
        block("Counter", wood, 1, 0.44, 2.44, 2.46, 0.7, 0.55, True)
        for row in range(2):
            for j in range(3):
                x = 0.22 + j * 0.78
                y = 0.8 + row * 0.185
                z = 2.58 - row * 0.29
                block("Trays", "FloorOakPale", x, y, z, 0.75, 0.12, 0.28)
                for i in range(5):
                    m = ["Lemon", "Petal", "Red", "Mint", "Sky"][(i + j * 2 + row) % 5]
                    if kind == "Fish":
                        m = ["SteelShade", "PoolGlass"][i % 2]
                    tube(
                        "Trays",
                        m,
                        (x - 0.28 + i * 0.14, y, z),
                        (x - 0.28 + i * 0.14, y + 0.19, z),
                        0.065,
                        0.04,
                        7,
                    )
        for i in range(3):
            block("Curtain", paint, -2 + i * 0.57, 1.94, 2.28, 0.55, 0.63, 0.035)
        sign("営 業 中", -1.43, 1.96, 2.31, 0.21)
    else:
        beam("Eave", paint, (0, 2.95, 1.98), (0, 2.57, 2.91), 5.88, 0.13)
        for s in [-1, 1]:
            block("Posts", wood, s * 2.56, 1.31, 2.74, 0.11, 2.62, 0.11, True)
        block("Letterbox", "Red", -0.33, 1.21, 2.19, 0.37, 0.46, 0.21)
        block("Letterbox", dark, -0.33, 1.31, 2.31, 0.29, 0.043, 0.03)
        for i in range(10):
            block("Slats", wood, 0.04 + 0.236 * i, 1.65, 2.24, 0.036, 1.54, 0.06)
        block("Plinth", "StoneShadow", 0.62, -0.37, 2.51, 0.43, 0.75, 0.43)
        pot(0.62, 2.51)
    block("Plinth", "StoneShadow", -2.44, -0.37, 2.36, 0.43, 0.75, 0.43)
    pot(-2.44, 2.36)


def lines():
    for row in [
        [(26.15, 2, 0), (12.5, 3.72, -0.08), (5.5, 5.42, -0.08), (1.2, 6.90, -0.72)],
        [(19.56, 2.1, 10.26), (5.51, 5.42, 10.26), (-5, 6.68, 10.26)],
        [(-12.3, 7.05, 11.58), (-12.3, 6.88, 4.8), (-12.3, 7.84, -8.52)],
    ]:
        for x, h, z in row:
            tube("Pole", "StoneShadow", (x, h - 1, z), (x, h + 7.85, z), 0.133, 0.092)
            colbox("Pole", (x, h + 3, z), (0.23, 8, 0.23))
            block("Crossarm", "Gunmetal", x, h + 7.44, z, 0.11, 0.102, 1.64)
            block("Lamp", "Gunmetal", x, h + 4.24, z, 0.19, 0.12, 0.91)
            block("Lamp", ivory, x, h + 4.17, z, 0.16, 0.06, 0.76)
            for k in [-0.62, 0, 0.62]:
                tube(
                    "Insulators",
                    ivory,
                    (x, h + 7.47, z + k),
                    (x, h + 7.66, z + k),
                    0.064,
                )
        for a, b in zip(row, row[1:]):
            for k in [-0.62, 0, 0.62]:

                def point(t):
                    return (
                        a[0] + (b[0] - a[0]) * t,
                        7.65 + a[1] + (b[1] - a[1]) * t - 2.63 * t * (1 - t),
                        a[2] + (b[2] - a[2]) * t + k,
                    )

                for j in range(12):
                    tube(
                        "Wire",
                        "Rubber",
                        point(j / 12),
                        point((j + 1) / 12),
                        0.019,
                        seg=5,
                    )


jobs = zip(
    json.loads((out / "sites.json").read_text()),
    [lambda: civic(0, 10.8, False), shop, school, homes],
)
if "--street" in sys.argv:
    types = sorted(
        {lot["id"] for lot in json.loads((out / "harbor.json").read_text())["lots"]}
    )
    jobs = [({"id": "H_" + kind}, lambda k=kind: machiya(k)) for kind in types] + [
        ({"id": "H_Lines"}, lines)
    ]
if "--school" in sys.argv:
    jobs = [(site, build) for site, build in jobs if site["id"] == "B03_School"]
    if not jobs:
        raise ValueError("Missing B03_School lot; --street and --school are separate builds.")
for site, build in jobs:
    name = site["id"]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    kit.buckets.clear()
    kit.mats.clear()
    # Preserve the original local font, with Noto CJK as a Linux fallback.
    font_path = next((p for p in (
        "/usr/share/fonts/adobe-source-han-sans/SourceHanSansCN-Bold.otf",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
    ) if Path(p).is_file()), None)
    if not font_path:
        raise RuntimeError("Install Source Han Sans CN Bold or Noto Sans CJK Bold for mesh signage.")
    font = bpy.data.fonts.load(font_path)
    if "half" in site and name != "B03_School":
        w, d = site["half"]
        block("Court", "WalkSand", 0, -0.07, -0.32, 2 * w, 0.2, 2 * d - 0.9)
    build()
    if "half" in site and name not in ("B03_School", "B04_Homes"):
        for side in [-1, 1]:
            for j in range(6):
                block(
                    "Edging",
                    "GraniteWarm",
                    side * (w - 0.18),
                    0.12,
                    -d + 0.96 + j * 1.36,
                    0.32,
                    0.26,
                    1.33,
                )
    for group in kit.buckets:
        kit.build_mesh(group)
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.ops.wm.save_as_mainfile(filepath=str(src / (name + ".blend")))
    bpy.ops.export_scene.gltf(
        filepath=str(out / (name + ".glb")), export_animations=False
    )
    bpy.ops.object.select_all(action="DESELECT")
    for ob in bpy.context.scene.objects:
        ob.select_set(not ob.hide_render)
    bpy.ops.wm.obj_export(
        filepath=str(src / (name + ".obj")), export_selected_objects=True
    )
    bpy.ops.wm.stl_export(
        filepath=str(src / (name + ".stl")), export_selected_objects=True
    )
