#!/usr/bin/env python3
"""Content ID of the inputs to this mobile export, independent of local paths."""
from pathlib import Path
from hashlib import sha256

ROOT = Path(__file__).resolve().parent.parent
ALLOWED = {'.gd','.glb','.import','.tscn','.uid','.gdshader','.gdshaderinc','.dat','.json','.png'}
WEB = ['build.sh', 'index.html', 'island.js', 'island.css', 'icon.svg', 'headers',
       'export_presets.cfg', 'notices.gd', 'package.py', 'stops.json', 'source_id.py']


def runtime_files():
    for folder in ['assets','lighting','scenes','scripts']:
        for path in sorted((ROOT/folder).rglob('*')):
            if path.is_file() and path.suffix in ALLOWED:
                if path.is_symlink() or not path.resolve().is_relative_to(ROOT):
                    raise ValueError('Unexpected linked input: '+str(path.relative_to(ROOT)))
                yield path.relative_to(ROOT)


def source_id():
    fingerprint = sha256()
    files = list(runtime_files())+[Path('project.godot'), Path('LICENSE')]+[Path('web')/p for p in WEB]
    for path in sorted(files):
        h = sha256((ROOT/path).read_bytes()).hexdigest()
        fingerprint.update((h+'  '+path.as_posix()+'\n').encode())
    return fingerprint.hexdigest()


if __name__ == '__main__':
    print(source_id())
