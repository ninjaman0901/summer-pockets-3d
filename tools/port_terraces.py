"""Terraced waterfront silhouettes and retaining walls fitted to IslandTerrain."""

import json, math, random
from pathlib import Path
from math import sin, cos
from ground_sampler import GroundSampler
import build_landmarks as m
from build_landmarks import box as box, beam as beam, tube, pts

rng = random.Random(2494)


def design(root):
    ground = GroundSampler(root)
    db = json.loads((root / "assets/village/terrain_contract.json").read_text())
    lanes = db["ring_centerline_xyz"] + sum(db["trails"].values(), [])
    lots = []
    for x, cols in [
        (-25, [-37, -28, -19, -10, -1, 8, 17]),
        (-33, [-40, -31, -22, -13, -4, 5, 14]),
        (-41, [-37, -28, -19, -10, -1, 8]),
        (-50, [-39, -30, -21, -12, -3, 6]),
        (-59, [-38, -29, -20, -11]),
        (-8, [-36, -26, -18]),
        (-5, [25, 44]),
        (7, [20, 29]),
        (17, [24]),
    ]:
        for z in cols:
            if min((a - x) ** 2 + (c - z) ** 2 for a, b, c in lanes) < 6.2**2:
                continue
            # Upper parts of a steep lot enter the bank. A stone plinth carries the downhill side.
            x0 = x + rng.uniform(-0.63, 0.63)
            z0 = z + rng.uniform(-0.46, 0.46)
            w = rng.uniform(5.45, 6.6)
            d = rng.uniform(4.16, 5.25)
            heights = [
                ground.new(x0 + i * d / 2, z0 + j * w / 2)
                for i in (-1, 0, 1)
                for j in (-1, 0, 1)
            ]
            if (
                not all(math.isfinite(t) for t in heights)
                or max(heights) - min(heights) > 10
            ):
                continue
            y = max(ground.new(x0, z0) + 0.36, max(heights) - 1.6)
            h = rng.choice([3.15, 3.48, 3.6, 5.63, 5.94])
            lots.append([x0, y, z0, w, d, h])
            build(x0, z0, y, w, d, h, min(heights) - 0.65)
    for x, lo, hi in [(-21.3, -36, 15), (-37, -30, 9)]:
        prev = None
        for z in range(lo, hi, 12):
            y = ground.new(x, z)
            top = y + 9.4
            tube("Pole", "StoneShadow", (x, y - 0.25, z), (x, top, z), 0.113, 0.082, 8)
            box("Cross", "SeaGray", (x, top - 0.45, z), (1.71, 0.105, 0.085))
            if prev:
                for off in [-0.67, 0, 0.67]:
                    for i in range(10):

                        def q(f):
                            return (
                                x + off,
                                prev + (top - prev) * f - 0.36 - 2.7 * f * (1 - f),
                                z - 12 + 12 * f,
                            )

                        tube(
                            "Wires",
                            "Gunmetal",
                            q(i / 10),
                            q((i + 1) / 10),
                            0.019,
                            seg=5,
                        )
            prev = top
    # Low foliage weaves around the exposed base courses while the higher
    # wooded ridge stays visible over the staggered roofline.
    planting = []
    for x0, y, z0, w, d, h in lots:
        for s in [-1, 1]:
            a = x0 + d / 2 + 0.65
            c = z0 + s * w * 0.46
            floor = ground.new(a, c)
            if min((a - u) ** 2 + (c - v) ** 2 for u, b0, v in lanes) < 3.8**2:
                continue
            planting.append(
                [a, floor, c, rng.uniform(1.3, 2.65) + min(2, max(0, y - floor) * 0.5)]
            )
    for x0, z0 in [
        (26, -16),
        (28, -17),
        (30, -17),
        (23, -16),
        (21, -15),
        (18, -14),
        (15, -13),
        (13, -13),
        (12, -16),
        (8, -15),
        (5, -15),
        (2, -16),
        (-2, -15),
        (-5, -15),
        (-10, -15),
        (-23, 12),
        (-27, 14),
        (-29, 14),
        (-2, 13),
        (6, 18),
        (12, 18),
    ]:
        h = ground.new(x0, z0)
        if h > 0.7:
            planting.append([x0, h, z0, rng.uniform(2.2, 3.95)])
    for _ in range(640):
        a = rng.uniform(-101, -55.5)
        c = rng.uniform(-44, 10)
        h = ground.new(a, c)
        if h < 10 or min((a - u) ** 2 + (c - v) ** 2 for u, b0, v in lanes) < 7**2:
            continue
        planting.append(
            [a, h, c, rng.uniform(5.2, 10.8) + 8.3 * math.exp(-(((a + 74) / 14) ** 2))]
        )
    (root / "assets/village/dock_trees.json").write_text(
        json.dumps([[round(v, 2) for v in row] for row in planting])
    )
    print("Terraced homes", len(lots))
    (root / "assets/village/dock_homes.json").write_text(
        json.dumps([[round(v, 3) for v in row] for row in lots])
    )


def build(x, z, y, w, d, h, base):
    wall = rng.choice(
        [
            "OldWhite",
            "PlasterBand",
            "ConcreteEdge",
            "WarmPlaster",
            "Ochre",
            "CedarMellow",
            "PaperIvory",
        ]
    )
    tile = rng.choice(
        [
            "KawaraDark",
            "KawaraMid",
            "SeaSlate",
            "Dusk",
            "SteelShade",
            "Kiln",
            "SillStone",
        ]
    )
    frame = rng.choice(["CedarEnd", "SlatShade", "InkTimber"])

    def part(mat, u, v, t, a, b, c):
        box("Terraces", mat, (x + t, y + v, z + u), (c, b, a))

    f = d / 2
    part("StoneShadow", 0, (base - y) / 2, 0.28, w + 0.5, y - base, d + 1.0)
    m.colbox(
        "TerraceFooting",
        (x, y + h / 2 + (base - y) / 2, z),
        (d + 0.11, h + y - base, w + 0.1),
    )
    for j in range(min(7, int((y - base) / 0.48))):
        for i in range(6):
            part(
                rng.choice(["GraniteCool", "GraniteWarm", "SillStone"]),
                w * (i - 2.5) / 6,
                -0.25 - j * 0.48,
                f + 0.8,
                w / 6 - 0.025,
                0.45,
                0.07,
            )
    part("GraniteEdge", 0, 0.045, 0.37, w + 0.68, 0.14, d + 1.19)
    part(wall, 0, h / 2, 0, w, h, d)
    for s in [-1, 1]:
        for k in range(3):
            part(frame, w * 0.49 * s, 0.65 + k * 0.36, 0, 0.105, 0.07, d + 0.07)
        part(frame, w * 0.49 * s, h / 2, f, 0.14, h, 0.13)
        part("DeepGlass", s * (w * 0.5 + 0.03), 1.86, 0, 0.075, 1.2, 1.85)
        for t in (-0.96, 0, 0.96):
            part(frame, s * (w * 0.5 + 0.08), 1.86, t, 0.1, 1.31, 0.061)
    for row in range(1 + int(h > 5)):
        v = 1.74 + row * 2.67
        for i in [-1, 1]:
            u = i * w * 0.232
            part(frame, u, v, f + 0.055, w * 0.37, 1.54, 0.11)
            part(
                rng.choice(["DeepGlass", "BlueGlass", "GlazedTeal"]),
                u,
                v,
                f + 0.126,
                w * 0.34,
                1.35,
                0.04,
            )
            part("SkyBleachedSteel", u, v + 0.55, f + 0.16, w * 0.34, 0.21, 0.04)
            part(frame, u, v, f + 0.19, 0.052, 1.38, 0.051)
            part(frame, u, v - 0.71, f + 0.21, w * 0.39, 0.08, 0.24)
        part(tile, 0, v + 0.898, f + 0.23, w + 0.29, 0.11, 0.83)
    if h > 5:
        part(frame, 0, 2.95, f + 0.4, w + 0.31, 0.14, 0.95)
        part(frame, 0, 3.64, f + 0.85, w + 0.12, 0.07, 0.08)
        for i in range(16):
            part(frame, w * (i / 15 - 0.5), 3.3, f + 0.85, 0.04, 0.7, 0.044)
    rise = rng.uniform(1.05, 1.55)
    # Blunted hipped ends and a rolled ridge.
    hw = w / 2 + 0.48
    hd = f + 0.54
    top = hw * rng.choice([0.58, 0.8, 1])
    vertices = [
        (x + i, y + h, z + j) for i, j in [(-hd, -hw), (-hd, hw), (hd, hw), (hd, -hw)]
    ] + [(x, y + h + rise, z + t) for t in [-top, top]]
    pts("HipTiles", tile, vertices, [(0, 1, 5, 4), (1, 2, 5), (2, 3, 4, 5), (3, 0, 4)])
    for a, b in [(0, 4), (1, 5), (2, 5), (3, 4), (4, 5)]:
        tube("RoofCap", tile, vertices[a], vertices[b], 0.097, seg=8)
    part(frame, 0, h - 0.09, 0, 2 * hw, 0.16, 2 * hd)
    for j in range(1, 9):
        k = j / 9
        part(
            tile,
            0,
            h + rise * k + 0.026,
            hd * (1 - k),
            2 * (hw + (top - hw) * k),
            0.051,
            0.075,
        )
    if rng.random() < 0.38:
        a = (x, y + h + rise, z + 0.21)
        tube("Antennas", "Gunmetal", a, (x, a[1] + 1.7, z + 0.21), 0.031, seg=6)
        part("Gunmetal", 0.21, h + rise + 1.65, 0, 1.04, 0.034, 0.036)
