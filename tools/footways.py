"""Retain the P1 mountain, shore edits and collision. Refit only walking ribbons."""

from ground_sampler import GLB, grid, sample_field, XS, ZS
from pathlib import Path
import json, numpy as np

root = Path(__file__).resolve().parents[1]
g = GLB(root / "source_blender/harbor/IslandTerrain.glb")
v = root / "assets/village"
plan = json.loads((v / "terrain_contract.json").read_text())
field = grid(g.read("IslandGround-col"))
widths = dict(
    IslandRingRoad=3.52,
    HeadlandFootpath=2.71,
    PortRingConnector=3.86,
    HarborLane0=2.55,
    HarborLane1=2.55,
    HarborLane2=2.55,
)
for k, w in plan["road_widths_m"].items():
    if w >= 4.5:
        widths[k] = {
            "CountryRoad": 2.74,
            "VillageStreet": 3.08,
            "MarketStreet": 3.34,
            "BeachRoad": 3.52,
            "CapeRoad": 2.94,
        }.get(k, 3.24)
for name, width in widths.items():
    pos = g.read(name).reshape(-1, 33, 3)
    color = g.read(name, "COLOR_0").reshape(-1, 33, 3)
    center = pos[:, 16:17].copy()
    assert np.abs(pos[:, 0] + pos[:, -1] - 2 * center[:, 0])[:, [0, 2]].max() < 0.003
    old = np.linalg.norm((pos[:, 0] - pos[:, -1])[:, [0, 2]], axis=1)
    # Preserve the original small height offset between crossing footways.
    lift = pos[:, :, 1] - sample_field(field, XS, ZS, pos[:, :, 0], pos[:, :, 2])
    scale = np.minimum(width / old, 1)[:, None, None]
    pos[:] = center + (pos - center) * scale
    pos[:, :, 1] = sample_field(field, XS, ZS, pos[:, :, 0], pos[:, :, 2]) + lift
    assert np.isfinite(pos).all()
    # Warm grey concrete, no traffic paint or parallel white stripes.
    color[:] = [0.487, 0.48, 0.445]
    color[:, [0, -1]] = [0.40, 0.402, 0.365]
    print(
        name,
        "width",
        round(
            float(np.max(np.linalg.norm((pos[:, 0] - pos[:, -1])[:, [0, 2]], axis=1))),
            2,
        ),
    )
g.save(v / "ground.glb")
(v / "footways.json").write_text(json.dumps(widths, indent=2) + "\n")
