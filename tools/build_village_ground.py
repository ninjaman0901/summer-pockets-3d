"""Build an alternate Port4 ground with graded village lots, keeping P0 intact."""

import sys, json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import build_island_port4 as base
import street_surface
import shoulder_survey
import landscape as land
import bpy

out = Path.cwd() / "assets/village"


def graded(x, z, *args):
    h, *rest = land.surface(x, z, *args)
    h = street_surface.grade(x, z, h)
    td, ty = land.near(x, z, land.side)
    if td < 8:
        rd, _ = land.near(x, z, land.main)
        weight = (1 - base.smooth(4.35, 8, td)) * base.smooth(3.85, 7.5, rd)
        h = base.lerp(h, ty, weight)
    # Level the keeper courtyard where the rising approach reaches its gate.
    tx, tower_y, tz = land.tower
    distance = base.rect_dist(x,z,tx,tz,7,7)
    h = base.lerp(tower_y,h,base.smooth(0,5,distance))
    h = land.forecourts(x, z, h)
    h = shoulder_survey.forest(x, z, h, td, ty, base.smooth, base.lerp)
    return shoulder_survey.north(x, z, h), *rest


base.palette = land.palette
base.surf = graded
bpy.ops.wm.read_factory_settings(use_empty=True)
mat = base.create_material("Torishirojima palette: stone turf lane")
ground, lut = land.island_grid.grid(mat)
street_surface.paving(ground, mat, land.paths)
land.finish(ground, lut, mat)
base.moved_stair(mat, open_lanes=True)
bpy.ops.export_scene.gltf(
    filepath=str(out / "ground.glb"),
    export_format="GLB",
    export_yup=True,
    export_vertex_color="MATERIAL",
    export_animations=False,
)
