# Hm31–34 / Hm37–40 | frontage study

Use **v2**. Work in an independent project copy only. The earlier version at this scratch root is preserved for comparison.

1. Copy v2/hamlet_finish.gd to scripts/ and v2/hamlet_finish.gdshader to lighting/.
2. In scripts/village.gd directly after the existing woodland_street.gd frontage invocation, at the same indentation, add:
   `preload("res://scripts/hamlet_finish.gd").dress(building, lot_index)`
3. Run the usual project entry. Check for shader/parse errors and changed-kit warnings. Compare Hm38–39 shared courtyard and both main-street directions, including the near side windows. Add --plain-hamlet to Godot *user* arguments to compare to the original. The old finish still executes first so fallback is intact.
4. Confirm walk and sprint in tests/verify_home_row.gd or tests/verify_breathing.gd. Player motion, live shadows, sun lighting and camera culling are not proven by this scratch test.

## Scope

The timber and tile renderer formerly collapsed six surfaces on each to one tint. Local per-surface finishes restore the original separate plinth, timber, pillar, wall, tile, gable and drain. The added single surface per lot is authored trim/porch detailing, not a second building and not collidable. V2 covers the 13 cm plaster/gable overlap and the 10 cm side-plinth overlap in the stock geometry. Gables use the actual 0.8928 m original batten spacing. Reed screens attach to existing windows, never the door.

Planters and Plinth are a separate two-pot motif; the actual house foundation is Base and Timber. Stock source has only TimberHull and PostsHull collision. V2 explicitly varies this one motif without editing shared resources or removing structural parts. All unchanged locations continue using the old finish. No house is alleged to match a specific canonical home. Entries remain exterior shells.

The 647 added pieces (7,764 triangles) are batched to eight additional visual surfaces once at creation; the retained 8 of 16 planters also omit their matching support when not shown. Positions, inclinations, doors, roofs and all hulls remain original. Case-sensitive node/surface count checks and the original 5.855m × (H+0.03)m × 4.506m Timber AABB gate protect against another source kit.

## Reproduce the independent checks

In v2/ set P to the absolute project path, with the original assets/village/hamlets.json, woodlane.json, H_Blue.glb, H_Tile.glb. From this scratch directory only:

- `python -B bake.py` regenerates hamlet_finish.gd from template.gd and the local deterministic recipes. It intentionally refuses non-scratch output.
- `python -B check.py` reads primitive and triangle bounds, paired-pot segmentation, gable batten gaps, stock overall envelope, visible-axis coplanarity (rectangular parts only), above-door clearance and low trim vs original main lane and all 25 entrance traces sampled every ≤3.5 cm, with 29 cm capsule expansion. The smallest 1.179 m margin concerns **only the new low trim**; it is not the complete pre-existing path clearance. Both shader bodies are syntax-checked as GLSL with Godot built-ins stubbed.
- `bash runcheck` independently projects the old GLB surfaces and new details with the shader body using an off-screen Mesa EGL software context. scratch_*.png isolates the houses; the terrain, atmosphere, sky, foliage, shadows and in-game lighting are deliberately absent. The exposed underground supports are buried in the real game.

All tests above are offline model checks. No Godot process was started for this study. Only the integrating owner should perform final engine and play verification.
