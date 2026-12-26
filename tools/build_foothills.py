"""Rebase the old canopy onto an authored terrain overlay. Python 3, NumPy, SciPy.

Required input: untouched MountainWalk, regraded ground.glb and the matching
pre-grade probe survey. Run this file and survey_foothills.gd from this package:
  godot --headless --path "$OLD" --script "$NEW/tools/survey_foothills.gd" -- /tmp/old-contacts.json
  python3 -B "$NEW/tools/build_foothills.py" "$OLD" "$NEW" /tmp/old-contacts.json "$OUT"
The output directory is an overlay; only groves.json and foothills.json change.
No game content or data from other products is needed.
"""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

from ground_sampler import GroundSampler, XS, ZS


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(".json.tmp")
    temp.write_text(json.dumps(data, separators=(",", ":"), allow_nan=False), encoding="utf-8")
    temp.replace(path)


def refit(points, sampler):
    # A root already embedded in the preserved mountain layer is not moved.
    # Original X, Z, height/radius, order, and unrelated roots are retained.
    x, y, z, _ = np.array(points, dtype=float).T
    before, after = sampler.old(x, z), sampler.new(x, z)
    dirty = np.flatnonzero(np.abs(after - before) > 1e-5)
    assert np.all(np.isfinite(after[dirty]))
    assert np.all(np.abs(y[dirty] - before[dirty]) < .01)
    for i in dirty:
        points[i][1] = round(float(after[i]), 5)
    return len(dirty)


def changed_probes(rows, sampler):
    """Freeze only eligibility and tree spacing on altered triangles.

    The classic random stream advances conditionally on a slope test. Altering
    one face can otherwise recolour a tree clear across the bay. Project real
    roots against Godot at play time, using the old Y only to test spacing.
    """
    x, z, _ = np.array(rows, dtype=float).T
    ix = (XS.searchsorted(x, "right") - 1).clip(0, len(XS) - 2)
    iz = (ZS.searchsorted(z, "right") - 1).clip(0, len(ZS) - 2)
    u = (x-XS[ix]) / (XS[ix+1]-XS[ix])
    v = (z-ZS[iz]) / (ZS[iz+1]-ZS[iz])
    r = np.where((ix+iz) & 1, u+v > 1, u > v)
    d = np.where((ix+iz) & 1, u+v > 1, u <= v)
    delta = np.abs(sampler.base - sampler.redo) > 1e-6
    a = delta[ix+r, iz+d]
    b = delta[ix+(~r), iz+d]
    c = delta[ix+r, iz+(~d)]
    dirty = np.flatnonzero(a | b | c)
    # Godot roundi: half cases go away from zero.
    keys = [tuple(int(np.sign(n)*np.floor(abs(n)*32+.5)) for n in q[:2]) for q in rows]
    assert len(keys) == len(set(keys))
    return [[*keys[i], rows[i][2]] for i in dirty]


def new_copses(assets, sampler, existing):
    """Shape discontinuous, contour-following bands of secondary woodland.

    Broad crowns in treeless pockets, then smaller heath at the dappled edge.
    Avoid all roads, close views and village pads. No per-frame scatter cost.
    """
    tc = load(assets / "terrain_contract.json")
    mountain = load(assets / "mountain_route.json")
    tracks = [tc[k] for k in ("ring_centerline_xyz","lighthouse_spur_xyz","port_connector_xyz")]
    tracks.extend(tc["trails"].values())
    tracks.append(mountain["centerline"])
    roads = cKDTree(np.concatenate([np.array(t)[:,[0,2]] for t in tracks]))
    roots = cKDTree(np.array(existing)[:,[0,2]])
    # Draw in metres, never in the nonuniform grid index. Use an independent
    # seed, separate from the runtime seed and from the shoreline generator.
    rng = np.random.default_rng(1250319)
    x, z = np.round(rng.uniform([-773,-325],[121,351], (43000,2)), 3).T
    old, new = sampler.old(x,z), sampler.new(x,z)
    keep = (np.abs(new-old) > .35) & (new > 6.45)
    # Preserve the named vistas, architectural silhouettes and working shore.
    for cx, cz, rx, rz in [
        (15,4,51,26), (-394,-43,26,20), (-250,-260,30,64), (-64,323,20,24),
        (-254,39,30,35), (-329,44,17,17), (-357,-12,38,19),
        (-149,43,29,21), (-245,-95,23,14), (-143,-220,54,24),
        (-142,130,99,51), # summit sky, valley porches, mountain grove
    ]:
        keep &= (abs(x-cx)>rx) | (abs(z-cz)>rz)
    for site in load(assets/"places.json") + load(assets/"sites.json"):
        cx, _, cz = site["p"]
        rx, rz = site["half"]
        if abs(site["yaw"]) == 90:
            rx, rz = rz, rx
        keep &= (abs(x-cx)>rx+9.) | (abs(z-cz)>rz+9.)
    for lot in load(assets/"hamlets.json") + load(assets/"harbor.json")["lots"]:
        cx, _, cz = lot["p"]
        keep &= np.hypot(x-cx,z-cz) > 13.
    x,z,y = x[keep],z[keep],new[keep]
    dx = sampler.new(x+.8,z) - sampler.new(x-.8,z)
    dz = sampler.new(x,z+.8) - sampler.new(x,z-.8)
    gradient = np.hypot(dx,dz)/1.6
    road = roads.query(np.c_[x,z])[0]
    root = roots.query(np.c_[x,z])[0]
    # Regional sun, three scales of patch shape and a break in the shrub line
    # along hollow fingers. Neither the shoreline nor a built-up zone is seeded.
    sun = .5+.5*np.sin(.083*x+.119*z+.8*np.sin(.234*x))
    patch = np.sin(.093*x+.061*z)+.62*np.cos(.119*z-.059*x)+.49*np.sin(.219*x-.126*z)
    theta = np.arctan2(dx,dz) + rng.uniform(-.37,.37,len(x))
    t = np.clip(.34+.21*patch+.14*sun+.3*rng.random(len(x)),0.,1.)
    height = 3.84+2.45*t+.49*np.tanh((y-13.)*.13)
    under = 1.03+1.47*t
    tall = (root>6.8)&(road>11.7)&(gradient<.85)&(patch>-.18)&(y>8.6)
    low = (root>1.7)&(root<9.5)&(road>8.8)&(gradient<1.24)&(patch>-.43)
    out = []
    cells = {}
    def seed(i, h):
        a,b = int(x[i]//8),int(z[i]//8)
        radius = h*.57
        for u in range(a-1,a+2):
            for v in range(b-1,b+2):
                for px,pz,r in cells.get((u,v),()):
                    if (px-x[i])**2 + (pz-z[i])**2 < (radius+r)**2:
                        return False
        cells.setdefault((a,b),[]).append((x[i],z[i],radius))
        out.append([round(float(x[i]),3),round(float(y[i]),5),round(float(z[i]),3),
                    round(float(h),3),round(float(theta[i]),3),round(float(sun[i]),3)])
        return True
    groups = []
    for i in np.flatnonzero(tall):
        if seed(i,height[i]):
            groups.append(i)
            if len(groups) == 175:
                break
    # Group two or three low masses along a contour. Let some ledges stand bare
    # rather than outlining every road with a hedge.
    heath = np.flatnonzero(low)
    knots = cKDTree(np.c_[x[heath],z[heath]])
    for i in groups + list(heath[::6]):
        d, j = knots.query([x[i],z[i]],k=5,distance_upper_bound=6.7)
        for distance, local in zip(d,j):
            if not np.isfinite(distance):
                continue
            k = heath[local]
            seed(k, under[k])
        if len(out)-len(groups) >= 420:
            break
    print("Grove groups:", len(groups), "low crowns:", len(out)-len(groups))
    return out


def bank_gardens(assets, sampler):
    """A few interrupted swathes of mature evergreen brush in a road cut.

    Anchor a separate foot for each tuft. Leave reveals in the stone between
    runs; the upper, earlier retaining slope is terrain, not a backdrop card.
    """
    tc = load(assets / "terrain_contract.json")
    trails = [tc[k] for k in ("ring_centerline_xyz","lighthouse_spur_xyz","port_connector_xyz")]
    trails.extend(tc["trails"].values())
    trails.append(load(assets/"mountain_route.json")["centerline"])
    roads = cKDTree(np.concatenate([np.array(t)[:,[0,2]] for t in trails]))
    lots = cKDTree(np.array([r["p"] for r in load(assets/"hamlets.json")])[:,[0,2]])
    rng = np.random.default_rng(952344)
    # Descending lobes rather than a horizontal slash across the foot of the hill.
    patches = [
        # x, z, horizontal radius, radius along slope, seed count, scale
        (-142,80,5,2.4,10,1.35),(-135,86,7,3,13,1.53),(-126,81,7,2.2,10,1.41),
        (-118,88,7,4,14,1.75),(-114,82,5,3.4,10,1.53),(-107,79.7,5,1.2,9,1.15),
        (-103,85,5.5,3,9,1.46),(-96,90,6,3,9,1.47),(-94,81,5,2,9,1.28),
        (-86,82,5,2.2,10,1.60),(-76,87,6,3,13,1.48),(-68,81,5,2.4,10,1.38),
        (-61,88,4,2,9,1.51),(-50,92,6,3,10,1.52),(-38,94,6,4,11,1.49),
        (-29,98,6,3,14,1.46),(-21,96,6,3,10,1.34),(-13,102,7,3,11,1.75),
        # Edges of the reservoir that rise above the retained low terrace.
        (-274,-157,9,2,10,1.65),(-252,-154,9,3,10,1.64),(-229,-150,8,3,10,1.61),
        (-211,-148,7,3.5,9,1.50),(-188,-139,9,3,12,1.29),(-211,-121,8,3,11,1.46),
    ]
    points = []
    for cx,cz,rx,rz,n,h in patches:
        for j in range(n):
            t = rng.uniform(-np.pi,np.pi)
            radius = (.07+.93*j/n)**.63
            x = round(cx+radius*rx*np.cos(t),3)
            z = round(cz+radius*rz*np.sin(t)+.9*np.cos(.71*t),3)
            r = h*max(.48,1.37-.69*radius)*rng.uniform(.78,1.19)
            sun = np.clip(.18+.62*radius+rng.uniform(-.18,.16),0,1)
            points.append([x,z,r,sun])
    x,z,r,solar = np.array(points).T
    new = sampler.new(x,z)
    dx = sampler.new(x+.42,z) - sampler.new(x-.42,z)
    dz = sampler.new(x,z+.42) - sampler.new(x,z-.42)
    yaw = np.arctan2(dx,dz) + rng.uniform(-.36,.36,len(x))
    valid = (abs(new-sampler.old(x,z))>.09) & (new>4.4)
    valid &= roads.query(np.c_[x,z])[0] > (5.95+r*.72)
    valid &= lots.query(np.c_[x,z])[0] > (5.8+r*1.47)
    valid &= (abs(x+40) > 11.2) | (abs(z-81)>10.)
    out=[]
    for i in np.flatnonzero(valid):
        # Split one planted mass into three asymmetrical lobes in Godot.
        out.append([round(float(x[i]),3),round(float(new[i]),5),round(float(z[i]),3),
                    round(float(r[i]),3),round(float(yaw[i]),3),round(float(solar[i]),3)])
    print("Bank clusters:",len(out))
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for arg in ("original", "regraded", "contacts", "destination"):
        p.add_argument(arg, type=Path)
    a = p.parse_args()
    if a.original.resolve() == a.destination.resolve():
        p.error("The original project is read-only.")
    assets = a.original/"assets/village"
    dest = a.destination/"assets/village"
    survey = load(a.contacts)
    if len(survey) != 2498:
        p.error("Use the original MountainWalk contact survey (2498 probes).")
    sampler = GroundSampler(a.original,a.regraded)
    grove = load(assets/"groves.json")
    for key in ("trees","rocks"):
        print(key, "rebased", refit(grove[key],sampler), "of", len(grove[key]))
    board = dict(terrain_sha256=hashlib.sha256((a.regraded/"assets/village/ground.glb").read_bytes()).hexdigest(),
                 probes=changed_probes(survey,sampler),
                 copses=new_copses(assets,sampler,grove["trees"]),
                 banks=bank_gardens(assets,sampler))
    print("changed contact cells:",len(board["probes"]))
    save(dest/"groves.json",grove)
    save(dest/"foothills.json",board)


if __name__ == "__main__":
    main()
