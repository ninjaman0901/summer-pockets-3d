"""Pond0 water follows the terrain's own triangles, including the scalloped west bank.

Inputs use the project's X,Z horizontal convention. Return Blender (X,-Z,Y) vertices.
No dependency on bpy, so the same fitting routine can run on exported geometry.
"""
import math
from collections import Counter, defaultdict


def west_berm(x, z, h):
    # At this low saddle the original pond drained toward ReservoirWalk. A low,
    # grass-covered lip 5.5m or more from the path closes the catchment at 5.5m.
    if h >= 5.82 or not (-326 < x < -283 and -120 < z < -98):
        return h
    path = [(-320, -114), (-315, -107), (-308, -105), (-295, -104), (-289, -104)]
    q = math.inf
    for (a, b), (c, d) in zip(path, path[1:]):
        dx, dz = c-a, d-b
        t = max(0., min(1., ((x-a)*dx+(z-b)*dz)/(dx*dx+dz*dz)))
        q = min(q, math.hypot(x-a-t*dx, z-b-t*dz))
    t = max(0., min(1., (4.65-q)/3.2))
    return h+(5.82-h)*t*t*(3-2*t)


def fitted_reservoir(heights, xs, zs, pool):
    """Flood only the connected basin and include a short hidden shoreline skirt.

    Every included triangle touches a wet vertex. Each boundary edge then lies
    between two dry vertices, hence the ENTIRE edge is buried in the piecewise
    planar ground, not just a few hand-picked shoreline samples.
    """
    a, c, w, d, angle, level = pool
    cells = defaultdict(list)
    for i in range(1, len(xs)):
        if abs(xs[i] - a) > w+22:
            continue
        for j in range(1, len(zs)):
            if abs(zs[j] - c) > d+24:
                continue
            p = (xs[i-1], zs[j-1])
            q = (xs[i-1], zs[j])
            r = (xs[i], zs[j])
            s = (xs[i], zs[j-1])
            if not all(v in heights for v in (p,q,r,s)):
                continue
            # Exactly the alternating diagonals and winding in island_grid.grid.
            tess = ((p,q,s), (q,r,s)) if (i+j)&1 else ((p,q,r), (p,r,s))
            for tri in tess:
                for v in tri:
                    cells[v].append(tri)
    seed = min(cells, key=lambda p: (p[0]-a)**2+(p[1]-c)**2)
    assert heights[seed] < level, "Pond0 centre is dry"
    queue = [seed]
    seen = {seed}
    selected = set()
    while queue:
        v = queue.pop()
        for tri in cells[v]:
            selected.add(tri)
            for p in tri:
                if p not in seen and heights[p] < level+.055:
                    seen.add(p)
                    queue.append(p)
    rim = Counter(tuple(sorted((t[k], t[(k+1)%3]))) for t in selected for k in range(3))
    assert all(n in (1, 2) for n in rim.values())
    clearance = min(heights[p]-level for edge,n in rim.items() if n==1 for p in edge)
    assert clearance >= .0549, "Pond0 crosses a low bank. Repair the saddle before baking."
    keys = sorted({v for tri in selected for v in tri})
    ids = {p:i for i,p in enumerate(keys)}
    vertices = [(x,-z,level) for x,z in keys]
    faces = [tuple(ids[v] for v in tri) for tri in sorted(selected)]
    # Existing inland_water shader reads bank strength from the green channel.
    colors = []
    for v in keys:
        k = max(0., min(1., 1. - (level-heights[v])/2.5))
        colors.append((.026+.046*k, .155+.195*k, .226+.186*k, 1.))
    print("Pond0 fitted",len(faces),"faces; rim buried at least",round(clearance,4),"m")
    return vertices, faces, colors
