"""Local civil grades, in metres. Does not change road centres or pad anchors.

The old 1 m grid changes from a hilltop to an adjoining shop too sharply to
support both a paved shoulder and a lower lane. These measured spot heights
are controls ON the regular grid, not extra collision meshes. They fair the
two routes together while leaving stair foundations and sea cuts unchanged.

Rows are z: {x: finished level}; a missing sample retains the original grade.
The port apron and tide-edge vertices are intentionally absent. Refit if the
alignment of the old harbour or the north bend changes.
"""
_NORTH = {
    -13: {4: 8.195, 5: 8.133, 8: 7.904, 9: 7.839, 10: 7.748, 11: 7.666},
    -12: {5: 8.255, 6: 8.207, 8: 8.057, 9: 7.97, 10: 7.89},
    -11: {3: 8.415, 5: 8.349, 8: 8.165},
    -10: {2: 8.44, 3: 8.458, 4: 8.461, 5: 8.426, 7: 8.319, 8: 8.24, 9: 8.117},
    -9: {1: 8.395, 2: 8.445, 4: 8.487, 6: 8.438, 7: 8.364, 8: 8.249, 9: 8.125},
    -8: {1: 8.374, 2: 8.437, 5: 8.482, 6: 8.447, 7: 8.337, 8: 8.225},
    -7: {1: 8.339, 2: 8.4, 5: 8.46, 6: 8.373, 7: 8.266},
    -6: {4: 8.436, 5: 8.372, 6: 8.275},
    -5: {0: 8.126, 3: 8.337, 4: 8.305, 5: 8.253},
    -4: {-4: 7.822, -3: 7.841, -2: 7.859, -1: 7.943, 2: 8.198, 3: 8.176, 4: 8.154},
    -3: {-5: 7.587, -4: 7.64, -3: 7.684, -2: 7.753, 1: 7.982, 2: 7.949, 3: 7.954},
    -2: {-5: 7.374, -4: 7.459, -3: 7.551, 0: 7.714, 1: 7.574, 2: 7.582},
    -1: {-5: 7.16, -4: 7.318, -2: 7.543, -1: 7.5, 0: 7.287, 1: 7.077, 2: 6.672, 3: 6.266, 4: 5.855, 5: 5.459},
    0: {-5: 7.112, -3: 7.273, -2: 7.302, -1: 7.079, 0: 6.827, 1: 6.62, 2: 6.377, 3: 6.051, 4: 5.734, 5: 5.437},
    1: {-4: 7.096, -3: 6.992, -2: 6.861, -1: 6.628, 0: 6.379, 1: 6.182, 3: 5.884, 4: 5.646, 5: 5.488},
    2: {-5: 6.856, -4: 6.896, -3: 6.577, -2: 6.383, -1: 6.23, 0: 6.093, 1: 6.043, 2: 5.928, 3: 5.668, 4: 5.396, 5: 5.197},
}


def north(x, z, fallback):
    return _NORTH.get(z, {}).get(x, fallback)


def forest(x, z, height, road_distance, road_level, smooth, lerp):
    # The 2 m grid needs an infill verge around the 3.2 m path. Make a small
    # cut at the two corners beside the hut and shrine, not under their bases.
    if -190 < x < -157 and 90 <= z < 114 and road_distance < 4.5:
        return lerp(road_level, height, smooth(2.8, 4.5, road_distance))
    return height
