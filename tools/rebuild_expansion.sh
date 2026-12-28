#!/usr/bin/env bash
# Only scratch files below /tmp. The source and the packaged I preview are read-only.
set -euo pipefail
here="$(cd -- "$(dirname -- "$0")/.." && pwd -P)"
H="${1:-$(dirname "$here")/Summer-Pockets-3D-P1-HiddenPass-Preview}"
A="$here/assets/village"
B="$H/assets/village"
test -r "$B/ground.glb" || { echo 'Please supply the unchanged H project as argument 1.' >&2;exit 2; }
out=$(mktemp -d /tmp/HouseFinishI.XXXXXXXX)
echo "Scratch $out"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENCV_FOR_THREADS_NUM=1
export P="$here"
python3 -B "$here/tools/estate/merge.py" "$H" "$out/seated"
cmp "$out/seated/assets/village/hamlets.json" "$A/hamlets.json"
echo "8 home placements OK"
bash "$here/tools/westcape/replay_west_i.sh" "$H" "$out/seated/assets/village/ground.glb" "$out/west" --contract "$B/terrain_contract.json" --wall "$B/Seawall.glb" --coast "$B/coast_walk.json" >"$out/build.log"
for f in ground.glb terrain_contract.json west_headland_routes.json; do cmp "$out/west/$f" "$A/$f";done
cmp "$out/west/west_headland_qa.json" "$here/tests/west_headland_qa.json"
echo "Mainland mesh, shoreline and walking coordinates OK"
python3 -B "$here/tools/school_rock/bank.py" --source "$B/ground.glb" --output "$out/rock" >"$out/school.log"
cmp "$out/rock/CampusEntryGround.glb" "$A/CampusEntryGround.glb"
echo "School face and collision OK"
mkdir -p "$out/v2"
cp "$here/tools/house_finish/"*.py "$out/v2/"
cp "$here/tools/house_finish/template.gd.in" "$out/v2/template.gd"
cp "$here/lighting/hamlet_finish.gdshader" "$out/v2/"
( cd "$out/v2" && python3 -B bake.py >bake.log && python3 -B check.py >verified.log )
cmp "$out/v2/hamlet_finish.gd" "$here/scripts/hamlet_finish.gd"
echo "8 rendered house kits OK"
bash "$here/tools/west_orchard/rebuild.sh" "$here" "$out/west" "$A/ground.glb" "$out/grove" >"$out/grove.log"
for f in assets/village/WestOrchard.glb scripts/west_orchard.gd lighting/west_orchard.gdshader; do cmp "$out/grove/$f" "$here/$f";done
echo "Orchard, trees, materials OK"
echo "All byte comparisons passed; no project files were modified."
