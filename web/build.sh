#!/usr/bin/env bash
# Reproducible offline build. GODOT_BIN must point to Godot 4.4.1 with
# web_nothreads_release.zip in the standard export_templates directory.
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1
if [[ -n "${PYTHONOPTIMIZE:-}" ]];then echo "Unset PYTHONOPTIMIZE to verify this release.";exit 1;fi
SRC="$(cd -- "$(dirname -- "$0")/.." && pwd -P)"
ENG="${KAMOME_WORK:-$SRC/exports/engine}"
STAGE="$ENG/stage"
OUT="$ENG/export"
GD="${GODOT_BIN:-${GD:-godot}}"
REL="${KAMOME_RELEASE:-$SRC/exports/pages}"
mkdir -p "$STAGE" "$OUT" "$REL"
if [[ "$ENG" == "$SRC/exports/"* ]];then touch "$SRC/exports/.gdignore";fi
cd "$SRC"
if [[ "$("$GD" --version)" != 4.4.1.stable.* ]]; then echo 'Expected Godot 4.4.1 stable';exit 1;fi
python3 - "$STAGE" <<'PY'
from pathlib import Path
from shutil import copy2
import sys,hashlib,filecmp
stage=Path(sys.argv[1])
assert hashlib.sha256(Path('assets/village/Seawall.glb').read_bytes()).hexdigest()=='9164e1280728f2ecb0de6b3b47269ec827e95c70358a76065df087d2c63a087e','Unexpected Seawall.glb; expected the validated 0.4.1 release coastline'
from web.source_id import runtime_files, source_id
files=set(runtime_files())
stage=stage.resolve()
assert stage not in (Path.cwd(),Path('/')) and stage.is_absolute()
for folder in ['assets','lighting','scenes','scripts']:
 for old in (stage/folder).rglob('*'):
  if old.is_file() and old.relative_to(stage) not in files:
   raise SystemExit('Stale or foreign input in '+str(stage)+'; use a fresh KAMOME_WORK directory.')
for p in sorted(files):
 target=stage/p
 target.parent.mkdir(parents=True,exist_ok=True)
 if p.name.endswith('.glb.import'):
  t=p.read_text().replace('meshes/create_shadow_meshes=true','meshes/create_shadow_meshes=false')
  if not target.exists() or t!=target.read_text():target.write_text(t)
 elif not target.exists() or not filecmp.cmp(p, target, shallow=False):copy2(p,target)
(stage.parent/'source-id.txt').write_text(source_id()+'\n')
raw=Path('project.godot').read_text()
assert 'config/version="0.4.1"' in raw
raw=raw.replace('[application]','[application]\nboot_splash/show_image=false\nboot_splash/bg_color=Color(0.07, 0.19, 0.24, 1)\nrun/max_fps=60')
raw=raw.replace('window/stretch/mode="canvas_items"','window/stretch/mode="disabled"\nwindow/handheld/orientation=6\nwindow/dpi/allow_hidpi=false\n\n[input_devices]\npointing/emulate_mouse_from_touch=false\npointing/emulate_touch_from_mouse=false')
# Five imported camp, orchard and boar textures need a mobile fallback.
raw=raw.replace('[rendering]', '[rendering]\ntextures/vram_compression/import_etc2_astc=true')
raw=raw.replace('directional_shadow/size=2048','directional_shadow/size=1024')
(stage/'project.godot').write_text(raw)
copy2('web/export_presets.cfg',stage/'export_presets.cfg')
PY
"$GD" --headless --path "$STAGE" --import
"$GD" --headless --path "$STAGE" --export-release Kamome "$OUT/game.html"
"$GD" --headless --path "$STAGE" --script "$SRC/web/notices.gd" -- "$OUT/NOTICE.txt"
if [[ "${1:-}" != --engine-only ]]; then
  python3 web/package.py "$OUT" "$REL"
  python3 web/verify_package.py "$REL.zip" "$OUT"
fi
