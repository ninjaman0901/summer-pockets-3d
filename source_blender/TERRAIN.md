# Port4 terrain edit source

Open `island_blockout.blend` in Blender 4.x. The landmass and all model geometry are original; no game geometry or map-service extract is included. This directory is ignored by Godot.

Generate an independent copy from the project root before comparing runtime assets:

```sh
SP_TERRAIN_OUT="$PWD/terrain-rebuild" blender --background --factory-startup --python tools/build_island_port4.py
```

Use the GLB and its exact JSON contract together. The two earlier scripts are imported only to preserve original base functions and the already accepted port stair geometry. Reference geometry only: Godot [east X, up Y, south Z] with sea Y=0; Blender [X, −Z, Y].

The visual road surface rests above continuous collision geometry. Port4 is an original approximately 375 m closed circuit with one approximately 16 m lighthouse spur. The actual existing ferry, gantry and waiting pavilion are the previous model translated/rotated as a unit. For walk/route verification see the project-root README commands. Earlier captures and route counts elsewhere under docs are retained history, not proof of this layout.
