#!/usr/bin/env bash
cd "$(dirname "$0")/../.."
failures=0
check(){ bash tools/hillside/check.sh "$@" || failures=$((failures+1)); }
if [[ "${1:-}" != main ]];then
check doors-land-fast breathing --harbor=foresthomes --sprint
check tour home_wear --harbor=pooldescent --tour
check doorstreet-fast home_row --harbor=foresthomes --sprint
check doors-land breathing --harbor=foresthomes
check back-land breathing --harbor=orchard --coast-only --reverse
check back-land-fast breathing --harbor=orchard --coast-only --reverse --sprint
check doorstreet home_row --harbor=foresthomes
check school campus_route --harbor=poolside
check doors home_wear --harbor=pooldescent
check banks natural_banks --harbor=weirwest
check opposite seahouse_doors --harbor=pooldescent
check longshop shop_fork --harbor=shopdoor --west-first
check ship-walk natural_forest --harbor=railforest
check beacon live_beacon --harbor=towerfoot
check seashore shore_edge
check seafoyer beach
check oldspan coast_links
check south-steps cape_walk
check coast perimeter --harbor=quay
check coast-back perimeter --harbor=quay --reverse
check shop-east shop_fork --harbor=shopdoor --sprint
check oldship natural_forest --harbor=railforest --sprint
fi
if [[ "${1:-}" != old ]]; then
check anchors entry_book
check regional site_loops
check head-atlas coast_atlas
check forest cape_woods --harbor=capewood
for pair in link:midfork cape:firgrove soil:inlandfan east:eastfern ridge:fieldmargin shoulders:midfork cove:slopepath hillback:bankfoot school:middlelane; do
 job=${pair%:*};loc=${pair#*:}
 for flag in "" --sprint; do check new-$job$flag hillside --walk=$job --harbor=$loc $flag; done
done
fi
exit "$failures"
