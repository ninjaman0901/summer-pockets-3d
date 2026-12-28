#!/bin/bash
set -eu
. "$(dirname "$0")/env.sh"
export AOBACK=/tmp/aoM/bank
python tools/ao/earth.py >proof/ao/logs/build2.log
cp "$AOBACK/ao_woods.json" assets/village/
python tools/ao/footwoods.py
python - <<'PY'
from layout import *
f=Field(A,'ground MountainTrail')
for job in ['ao','aofull']:
 for label,line in read('hillside_'+job,P/'tests'):
  p=np.asarray(line);print(label,round(abs(f(p)-p[:,1]).max(),5))
d=read('poses',Q)
write('berm',[r for r in d if r[0] in ['seam','grass','aerialFoot','aerialWest','aerialRidge','aerialTop','clubhouse','rim','field','three','cross','east','crown','back','reveal','enterwood','oldstraight','oldtrunk','lookback','overroot']],Q)
PY
bash tools/ao/import.sh
bash tools/ao/photos.sh bank berm
