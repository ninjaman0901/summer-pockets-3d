#!/usr/bin/env bash
# Launch the local project. Only rebuild missing or stale resource imports.
set -euo pipefail

project_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
mode=play
while (($#)); do
  case "$1" in
    --help|-h)
      printf '%s\n' 'Usage: run-summer-pockets.sh [--check | --editor] [-- GAME_ARGS... | --engine-args ENGINE_ARGS...]' \
        '  Default: open the island. On Godot 4.4 a missing cache may briefly show an import window.' \
        '  --check: verify the project and the Godot executable without opening it.' \
        '  --editor: open the Godot editor instead.' \
        '  --: pass game options, e.g. -- --capture=/absolute/path.' \
        '  --engine-args: pass Godot options, e.g. --engine-args --headless --quit-after 24.' \
        '  GODOT_BIN=/path/to/godot: select a different Godot 4.4+ executable.'
      exit 0 ;;
    --check) mode=check; shift ;;
    --editor) mode=editor; shift ;;
    --engine-args) shift; break ;;
    --) break ;;
    *) printf 'Unknown argument: %s (try --help)\n' "$1" >&2; exit 2 ;;
  esac
done

if [[ ! -r "$project_dir/project.godot" || ! -r "$project_dir/scenes/main_island.tscn" ]]; then
  printf 'Could not find the Summer Pockets project beside this launcher: %s\n' "$project_dir" >&2
  exit 1
fi

required_files=(
  assets/village/WestClinic.glb scripts/west_clinic.gd lighting/clinic_bay.gdshader lighting/clinic_verge.gdshader
  assets/village/{OExtension.glb,NorthRevival.glb,OShortcut.glb,o_lanes.json} scripts/o_arrival.gd
  lighting/{o_lane_banks.gdshader,o_lane_paint.gdshader,o_shop_ink.gdshader,o_return.gdshader}
  assets/village/{SouthReach.glb,RainPool.glb,CampGrounded.glb,YoungBoar.glb,kamome_cove_local.json,reach_woods.json}
  scripts/{south_reach.gd,pond_setup.gd}
  lighting/{south_reach.dat,south_reach.gdshaderinc,pond_bed.gdshaderinc,pond_mirror.gdshader,pond_detail.gdshader}
  assets/village/{HillsideJoinery.glb,VillageFinishes.glb,hamlet_gardens.json,woodland_branch.json,GateNeighbors.glb,CoveLedge.glb,FishingTrack.glb}
  assets/village/{hillside_paths.json,hillside_groves.json,cape_glens.json,school_forest.json}
  scripts/{hill_verge.gd,cove_patina.gd,woodland_street.gd}
  lighting/{hill_verge.gdshader,cove_patina.gdshaderinc,cove_limestone.dat,woodlane.dat,headland_wear.dat,home_approaches.dat,rail_glade.dat,saddle_axis.dat}
  scripts/hamlet_finish.gd lighting/hamlet_finish.gdshader assets/village/WestOrchard_WestBotanyInk.png
  scripts/west_orchard.gd assets/village/{west_headland_routes.json,WestOrchard.glb,west_fruit_roots.json}
  lighting/{west_harvest.dat,west_orchard.gdshader,west_harvest.gdshaderinc}
  lighting/{school_banks_natural.gdshader,campus_entry.gdshader} assets/village/{cape_woods,saddle_traverses}.json lighting/cape_clearing.dat
  scripts/seat_hideout.gd assets/village/c07_earth.dat
  scripts/summer_sward.gd lighting/{summer_sward.gdshader,summer_ground.gdshaderinc,sward_controls.dat}
  assets/village/{SettlementSupport.glb,household_lanes.json,threshold_spines.json,kato_doors.json,school_alleys.json,paddy_entry.json}
  scripts/site_repairs.gd lighting/home_paths.gdshader
  assets/village/{C02_Dam.glb,school_forest.json,kamome_route_waypoints.json}
  scripts/harbor_ridge.gd lighting/harbor_ridge_study.gdshader assets/village/{HarborRidgeStudy.glb,harbor_ridge_study.json,PortTerrace.glb}
  scripts/botanical_tree.gd lighting/{woodland_boughs.gdshader,berth_stone.gdshader,anime_building.gdshader}
  assets/village/kato_walk.json lighting/kato_lane.gdshader
  scripts/anime_landmarks.gd assets/village/{KatoResidence.glb,MarinCanteen.glb,C07_Hideout.glb,hideout_sprays.json,CapeShrineHall.glb,cape_shrine_sprays.json,LighthouseInterior.glb,LittleShopInterior.glb,SchoolInterior.glb,AnimeTerrainDressing.glb,anime_terrain_sprays.json,KamomeCove.glb,kamome_cove_sprays.json,kamome_route_waypoints.json,PortHillsideAlleys.glb,port_alleys_sprays.json}
  assets/village/{CapeForest.glb,cape_litter.dat,cape_sprays.json,estuary_brush.json}
  assets/village/{Seawall.glb,SeawallFinish.glb,coast_walk.json,shoreside.json,settled.json,tide_distance.dat}
  scripts/{shore_finish.gd,walk_exclusion.gd} lighting/{terrace_blend.gdshaderinc,seafront.gdshader}
  assets/village/{school_shell,campus_canopies}.json scripts/school_trees.gd lighting/school_architecture.gdshader
  assets/village/AtticDesk.glb scripts/attic_table.gd lighting/attic_table.gdshader lighting/attic_footprint.gdshader
  assets/village/{CampusPoolWall.glb,LowerPoolLane.glb,lower_lane.json,campus_pool_wall.json,CampusVerge.glb,CampusEntryGround.glb,campus_crowns.json,SchoolApproach.glb,SchoolBanks.glb,B03_School.glb,school_grade.json,school_green.json} scripts/{lower_pool_lane.gd,school_pool_wall.gd,school_gate.gd,school_ascent.gd,school_water.gd,school_approach.gd} lighting/{school_attic.gdshader,attic_shaft.gdshader,attic_glass.gdshader,school_window_glass.gdshader,school_water.gdshader}
  scenes/player/player.tscn scripts/{main_island.gd,player_controller.gd,cape_light.gd,cape_view.gd}
  lighting/{summer_daylight.tscn,summer_sky.gdshader,summer_sea.gdshader,sea_wall.gdshader,cape_horizon.gdshader}
  lighting/{concrete_walk.gdshader,rural_island_lane.gdshader,island_hill_grass.gdshader,civic_bank.gdshader,coastal_distance.png,painted_day_sky.png}
  assets/village/{ShopGround.glb,ShopRoute.glb,LittleShop.glb,shop_flora.json,shop_edge.json,shop_route.json,little_shop.json} scripts/shore_shop.gd lighting/{shop_ink.gdshader,shop_ivy.gdshader,shop_paving.gdshader}
  assets/village/{LaneGrade.glb,LaneUpper.glb,LaneLower.glb,LaneHamlet.glb,LaneWharf.glb,lane_settlement.json,lane_bowers.json,lane_hamlet.json,leaf_ink.dat,lane_walk.json,lane_plants.json}
  lighting/{lane_concrete.gdshader,lane_banks.gdshader,lane_foliage.gdshader,lane_sprays.gdshader,lane_paint.gdshader} scripts/lane_bowers.gd
  assets/landmarks/berth.glb assets/village/{dock_trees.json,dock_homes.json,footways.json}
  assets/village/{ground.glb,sites.json,places.json,terrain_contract.json,groves.json,foothills.json}
  lighting/ao_ceiling.dat
  assets/village/{mountain_route.json,MountainTrail.glb,MountainGrove.glb,AoBend.glb,AoCitron.glb,ao_poles.json,ao_woods.json,CapeWorks.glb,CapeLight.glb,cape.json}
  scripts/{village.gd,island_atlas.gd,island_overview.gd,roadside_dressing.gd,mountain_trail.gd,mountain_access.gd,mountain_grove.gd}
)
for required in "${required_files[@]}"; do
  if [[ ! -s "$project_dir/$required" ]]; then
    printf 'Missing island resource: %s\n' "$required" >&2
    exit 1
  fi
done

resolve_engine() {
  case "$1" in
    /*) [[ -f "$1" && -x "$1" ]] && printf '%s\n' "$1" ;;
    */*) [[ -f "$1" && -x "$1" ]] && printf '%s/%s\n' "$PWD" "$1" ;;
    *) type -P -- "$1" ;;
  esac
}

find_local_godot() {
  local cand
  for cand in "$HOME"/.local/opt/*/Godot_v4.*linux* "$HOME"/.local/bin/Godot_v4.*linux*; do
    if [[ -f "$cand" && -x "$cand" ]]; then
      printf '%s\n' "$cand"
      return 0
    fi
  done
  return 1
}

if [[ -n "${GODOT_BIN:-}" ]]; then
  if ! engine="$(resolve_engine "$GODOT_BIN")"; then
    printf 'GODOT_BIN is not an executable Godot path or command: %s\n' "$GODOT_BIN" >&2
    exit 1
  fi
else
  engine="$(resolve_engine godot4 || resolve_engine godot || find_local_godot || true)"
  if [[ -z "$engine" ]]; then
    printf '%s\n' 'Godot not found. Install Godot 4.4+ or set GODOT_BIN to its executable.' >&2
    exit 1
  fi
fi

if ! version="$("$engine" --version)"; then
  printf 'Could not check the Godot executable: %s\n' "$engine" >&2
  exit 1
fi
if [[ ! "$version" =~ ^4\.([0-9]+)(\.|$) ]] || ((10#${BASH_REMATCH[1]} < 4)); then
  printf 'This project needs Godot 4.4 or later in the 4.x series. Found: %s\n' "$version" >&2
  exit 1
fi
minor=$((10#${BASH_REMATCH[1]}))

cache_ready() {
  [[ -r "$project_dir/.godot/global_script_class_cache.cfg" ]] || return 1
  local source extension candidate hash found remap
  local -a files
  for source in "$project_dir"/assets/{terrain,landmarks,village}/*.glb "$project_dir"/lighting/*.png; do
    [[ -f "$source" ]] || continue
    # A copied .godot folder alone is not enough. The source-side remap must
    # point at this exact cache entry or Godot cannot load the asset in play.
    [[ -s "$source.import" ]] || return 1
    remap=$(<"$source.import")
    extension=scn
    [[ "$source" == *.png ]] && extension=ctex
    files=("$project_dir"/.godot/imported/"${source##*/}"-*."$extension")
    found=false
    for candidate in "${files[@]}"; do
      [[ -s "$candidate" && -s "${candidate%.*}.md5" ]] || continue
      [[ "$remap" == *"=\"res://.godot/imported/${candidate##*/}\""* ]] || continue
      if [[ "$source" -nt "$candidate" ]]; then
        # Godot reuses the import when a deterministic rebuild changes only mtime.
        [[ -r "${candidate%.*}.md5" ]] || continue
        hash=$(md5sum < "$source") || continue
        grep -Fxq "source_md5=\"${hash%% *}\"" "${candidate%.*}.md5" || continue
      fi
      found=true
      break
    done
    [[ "$found" == true ]] || return 1
  done
}

if [[ "$mode" == check ]]; then
  printf 'Project: %s\nGodot: %s (%s)\n' "$project_dir" "$engine" "$version"
  if cache_ready; then
    printf '%s\n' 'Assets: ready.'
  else
    printf '%s\n' 'Assets: will import on the first launch.'
  fi
  exit 0
fi

if [[ "$mode" == editor ]]; then
  exec "$engine" --path "$project_dir" --editor "$@"
fi

if ! cache_ready; then
  # Godot 4.4.1 tries to read every GLB preview back from the dummy renderer
  # in --headless --import (godotengine/godot#108994, fixed in #109116).
  # Use a real GL context on 4.4 desktops; --import exits before play starts.
  # Do not filter stderr: bad files or a failed graphics driver must be visible.
  if (( minor == 4 )) && [[ -n "${DISPLAY:-}" || -n "${WAYLAND_DISPLAY:-}" ]]; then
    printf '%s\n' 'Preparing island assets with OpenGL. The import window will close automatically…'
    "$engine" --path "$project_dir" --import --rendering-method gl_compatibility --audio-driver Dummy --single-window
  else
    printf '%s\n' 'Preparing island assets with the headless importer…'
    if (( minor == 4 )); then
      printf '%s\n' 'No desktop display found. Godot 4.4 may report texture_2d_get while making editor previews.' >&2
    fi
    "$engine" --headless --path "$project_dir" --import
  fi
  if ! cache_ready; then
    printf '%s\n' 'Asset import did not finish. The island was not opened.' >&2
    exit 1
  fi
fi

exec "$engine" --path "$project_dir" "$@"
