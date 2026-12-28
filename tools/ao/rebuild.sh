#!/bin/bash
# Rebuild the M assets in this copy from the independently preserved L.
# Game startup needs neither the source copy nor Blender.
set -eu
. "$(dirname "$0")/env.sh"
mkdir -p /tmp/aoM/bank
python tools/ao/earth.py --western-only --bend >proof/ao/logs/build.log
nice -n 15 taskset -c 2-4 blender -b --factory-startup -t 2 --python-exit-code 1 -P tools/ao/oldwoods.py >proof/ao/logs/oldwoods.log 2>&1
python tools/ao/make_tree.py assets/village/AoCitron.glb
python tools/ao/woods.py
python tools/ao/walk.py
python tools/ao/edge.py
python tools/ao/summer.py
python tools/ao/walk.py
cp --reflink=auto assets/village/{ground.glb,MountainTrail.glb,ao_woods.json} /tmp/aoM/bank/
bash tools/ao/bankrun.sh
