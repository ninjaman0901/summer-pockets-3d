"""Original island relief. All path tuples are (x,z,altitude)."""

import math, json, random
from functools import lru_cache
from pathlib import Path
import build_island_port4 as b
from build_island_p0 import smooth, lerp, rect_dist, mix, segments, curve
from math import hypot, sin, cos, exp

out = Path("assets/village")
import island_grid
import reservoir_surface
from lowlands import coast, ring, fork, spur, tower, paths, widths, pools, ridges


def configure():
    b.B = fork
    b.SPUR = spur
    b.SPUR_CURVE = curve(spur, 7, False)
    b.SPUR_SEGS = segments(b.SPUR_CURVE)
    b.RING = ring
    b.RING_CURVE = curve(ring, 6, True)
    b.RING_SEGS = segments(b.RING_CURVE)
    b.SHORE_SEGS = segments(curve(coast, 3, True))
    b.ROAD_AND_SPUR = b.RING_SEGS + b.SPUR_SEGS
    b.LANES = b.ROAD_AND_SPUR + b.CONNECT_SEGS
    print("Main route", b.length(b.RING_CURVE), flush=True)


# Bucket segments for local grading and tree placement.
def index(lines):
    cells = {}
    for segment in lines:
        a, c = segment[:2]
        for i in range(
            math.floor((min(a[0], c[0]) - 10) / 10),
            math.floor((max(a[0], c[0]) + 10) / 10) + 1,
        ):
            for j in range(
                math.floor((min(a[1], c[1]) - 10) / 10),
                math.floor((max(a[1], c[1]) + 10) / 10) + 1,
            ):
                cells.setdefault((i, j), []).append(segment)
    return cells


configure()
main = index(b.LANES)
side = index(sum([segments(p) for p in paths.values()], []))


def near(x, z, table):
    return b.nearest(x, z, table.get((x // 10, z // 10), []))


def pooldist(x, z, p):
    a, c, w, d, t, h = p
    u = (x - a) * cos(t) + (z - c) * sin(t)
    v = (z - c) * cos(t) - (x - a) * sin(t)
    if w>40:
        # Scalloped coves with a straight edge along the near dam.
        v+=2.4*sin(.108*u)+1.5*sin(.232*u)
        d*=1+.13*sin(.19*u)+.085*cos(.34*u)
    return hypot(u / w, (v + 0.75 * sin(u * 0.27)) / d)


places = json.loads((out / "places.json").read_text())
lots = json.loads((out / "hamlets.json").read_text())
pads = [(*lot["p"], 3.02, 3.02) for lot in lots]
for site in json.loads((out / "sites.json").read_text()):
    w, d = site["half"]
    if abs(site["yaw"]) == 90:
        w, d = d, w
    pads.append((*site["p"], w, d))
pads.extend([(-329, 4.2, 44, 7, 7), (*tower, 8, 8)])


def pad_distance(x, z):
    return min(
        [
            (rect_dist(x, z, a, c, w, d), y)
            for a, y, c, w, d in pads
            if abs(a - x) < w + 8 and abs(c - z) < d + 8
        ]
        + [(99, 0)]
    )


def beach(x, z):
    return (
        (-209 < x < -50 and z < -191)
        or (-450 < x < -371 and 80 < z < 147)
        or (x > 73 and -98 < z < -43)
    )


original = b.surf


@lru_cache(None)
def surface(x, z, d=None, w=None):
    if w is None:
        w = b.port_amount(x, z)
    if d is None:
        d = b.signed_d(x, z, w)
    if -22 <= x <= 57 and -14 <= z <= 23:
        keep = 1 - smooth(0, 6, max(-16 - x, x - 51, -8 - z, z - 17))
        if keep > 0:
            legacy = original(x, z, d, w)[0]
            if keep == 1:
                return (legacy, 0, d, w, 0, 0, 0, 0)
    else:
        keep = 0
    if d <= 0:
        h = -0.64 + 0.41 * d
    else:
        rough = (
            sin(0.18 * x + 0.06 * z)
            + 0.54 * cos(0.32 * z - 0.16 * x)
            + 0.32 * sin(0.48 * x + 0.38 * z)
        )
        mass = sum(
            v * exp(-(((x - a) / sx) ** 2) - ((z - c) / sz) ** 2)
            for a, c, sx, sz, v in ridges
        )
        depth = d + 0.37 * rough
        h = 4.7 + mass + 0.68 * rough + 0.24 * sin(x * 0.9) * cos(z * 0.63)
        if beach(x, z):
            h = lerp(0.22 * depth - 0.26, h, smooth(6, 21, d))
        else:
            h = lerp(0.57 * depth - 0.32, h, smooth(0, 14, d))
        for p in pools:
            q = pooldist(x, z, p)
            h = lerp(p[-1] + (q - 1) * 3.1, h, smooth(1.13, 1.85, q))
        rd, ry = near(x, z, main)
        td, ty = near(x, z, side)
        h = lerp(h, ty, 1 - smooth(5.25, 24, td))
        h = lerp(h, ry, 1 - smooth(6.2, 27, rd))
        pd, py = pad_distance(x, z)
        h = lerp(
            h,
            py,
            (1 - smooth(0.4, 4.65, pd))
            * smooth(3.55, 5.45, rd)
            * smooth(3.35, 5.45, td),
        )
    if keep:
        h = lerp(h, legacy, keep)
    if x >= 40 and -7.7 < z < 11.4:
        h = min(h, -2.45)
    return h, 0, d, w, 0, 0, 0, 0


def palette(x, z, h, rd, d, *unused):
    shade = (
        0.89
        + 0.10 * sin(0.27 * x + 0.13 * z)
        + 0.06 * cos(z * 0.54 - x * 0.44)
        + 0.04 * sin(2 * x + 3 * z)
    )
    grass = mix((0.24, 0.385, 0.115), (0.057, 0.195, 0.073), smooth(4, 18, h))
    rock = (0.33, 0.326, 0.262)
    sand = (0.83, 0.726, 0.489)
    edge = sand if beach(x, z) else rock
    color = mix(
        edge, grass, smooth(4 if beach(x, z) else 1.2, 8 if beach(x, z) else 4.4, d)
    )
    if -188 < x < -62 and z < -210:
        color=mix(color,sand,smooth(-210,-217,z))
    if 106<x<129 and 41<z<64:
        color=mix(color,(.36,.51,.16),smooth(0,3,min(x-106,129-x,z-41,64-z)))
    if 19 <= x < 36 and -5 < z < 15:
        color = (0.48, 0.47, 0.409)
    return tuple(k * shade for k in color) + (1,)


def finish(ground, lut, mat):
    heights = {(round(v.co.x), round(-v.co.y)): v.co.z for v in ground.data.vertices}
    for j, p in enumerate(pools):
        a, c, w, d, t, h = p
        if j == 0:
            geometry = reservoir_surface.fitted_reservoir(heights, island_grid.xs, island_grid.zs, p)
            b.mesh("Pond0", *geometry, mat)
            continue
        vertices = [(a, -c, h)]
        colors = [(0.026, 0.155, 0.226, 1)]
        faces = []
        for i in range(80):
            u = 1.12 * w * cos(i * math.tau / 80)
            v = 1.12 * d * sin(i * math.tau / 80) - 0.75 * sin(0.27 * u)
            vertices.append(
                (a + u * cos(t) - v * sin(t), -c - u * sin(t) - v * cos(t), h)
            )
            faces.append((0, (i + 1) % 80 + 1, i + 1))
            colors.append((0.072, 0.35, 0.412, 1))
        b.mesh("Pond" + str(j), vertices, faces, colors, mat)
    rng = random.Random(88281)
    trees = []
    rocks = []
    for (x, z), h in heights.items():
        d = lut[x, z]
        if cleared(x,z):
            continue
        if x >= -22 and x < 39 and -13 < z < 20:
            continue
        if (
            near(x, z, main)[0] < 7.8
            or near(x, z, side)[0] < 7.3
            or pad_distance(x, z)[0] < 2.9
        ):
            continue
        if d < 3.65:
            if -1.2 < d < 3.3 and not beach(x, z) and rng.random() < 0.17:
                rocks.append([x, round(h, 2), z, round(rng.uniform(0.62, 2.35), 2)])
            continue
        if h < 2.15 or any(pooldist(x, z, p) < 1.42 for p in pools):
            continue
        density = (
            0.13 + 0.039 * sin(0.3 * x + 0.2 * z) + 0.03 * cos(0.18 * x - 0.32 * z)
        )
        if h < 8:
            density *= 0.26 if d > 12 else 0.44
        if rng.random() < density:
            trees.append([x, round(h, 2), z, round(rng.uniform(5.75, 11.7), 2)])
    (out / "groves.json").write_text(
        json.dumps(dict(trees=trees, rocks=rocks, pools=pools), separators=(",", ":"))
    )
    print("trees, rocks", len(trees), len(rocks))
    js = json.loads(Path("assets/terrain/terrain_contract.json").read_text())
    for k in [
        "reference_view_points",
        "shore_and_prop_lookup_grid_y",
        "mesh",
        "signs",
        "ring_full_operation",
    ]:
        js.pop(k, None)
    js.update(
        status="Original forest and bay layout, metric walking scale",
        ring_waypoints_xyz=b.xyz_rows(ring + [b.J], False),
        ring_centerline_xyz=b.xyz_rows(b.dense(b.RING_CURVE)),
        ring_length_xz_m=b.length(b.RING_CURVE),
        lighthouse_spur_xyz=b.xyz_rows(b.dense(b.SPUR_CURVE)),
        port_connector_xyz=b.xyz_rows(b.dense(b.CONNECT_CURVE)),
        trails={k: b.xyz_rows(b.dense(v), False) for k, v in paths.items()},
        shore_curve_xz_y_near_minus_0p82=island_grid.contour(heights),
        shoreline_reference_y=0,
        full_coast=True,
    )
    js["lighthouse_spur_length_xz_m"] = b.length(b.SPUR_CURVE)
    js["lighthouse_junction"] = [fork[0], fork[2], fork[1]]
    js["lighthouse_approach"] = [spur[-1][0], spur[-1][2], spur[-1][1]]
    js["road_widths_m"] = widths
    for key, center in [("A02", [-329, 4.2, 44]), ("A04", list(tower))]:
        x, y, z = center
        rad = 7 if key == "A02" else 8
        js["build_pads"][key] = dict(
            center=center, xmin=x - rad, xmax=x + rad, zmin=z - rad, zmax=z + rad
        )
    js["route_centerline_xyz"] = js["ring_centerline_xyz"]
    js["route_spots"] = js["ring_waypoints_xyz"]
    (out / "terrain_contract.json").write_text(json.dumps(js, separators=(",", ":")))


def cleared(x,z):
    if -188<x<-62 and -251<z<-209:return True
    if -277<x<-234 and 9<z<66:return True
    if -211<x<-163 and 87<z<143:return True
    return any(abs(x-v['p'][0])<v['half'][0]+4 and abs(z-v['p'][2])<v['half'][1]+4 for v in places)

def forecourts(x,z,h):
    h = reservoir_surface.west_berm(x, z, h)
    # Extend terrain itself out to the walking surface, keeping open spaces free of road paint.
    if -188<x<-62 and -252<z<-210:
        w=smooth(-210,-218,z)*smooth(-188,-164,x)*smooth(-62,-85,x)
        if h>0:h=lerp(h,min(h, max(.12,2.8+.087*(z+210))),w)
    if -212<x<-179 and 99<z<143:
        w=(1-smooth(1.9,6.8,abs(x-(-205+.52*(z-103)))))*smooth(102,107,z)*(1-smooth(114,122,z))
        h=lerp(h,lerp(14.2,16,smooth(103,115,z)),w)
    for site in places:
        a,y,c=site['p']
        w,d=site['half']
        if abs(x-a)>w+9 or abs(z-c)>d+9:continue
        dist=rect_dist(x,z,a,c,w,d)
        fade=6
        if site['id']=='C02_Dam' and z<c:fade=2.1
        if site['id']=='C01_Headland' and x>a:fade=2
        if site['id']=='C04_Breakwater' and z<c:fade=5
        weight=1-smooth(.25,fade,dist)
        if dist>0:
            weight*=smooth(1.1,3.9,near(x,z,side)[0])
        h=lerp(h,y,weight)
    return h
