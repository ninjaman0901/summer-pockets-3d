#!/usr/bin/env bash
cd "$(dirname "$0")/../.."
bash tools/hillside/import.sh || exit 2
for pair in link:midfork cape:firgrove soil:inlandfan east:eastfern ridge:fieldmargin shoulders:midfork cove:slopepath;do
 job=${pair%:*};loc=${pair#*:}
 bash tools/hillside/check.sh trial-$job hillside --walk=$job --harbor=$loc --sprint
done
