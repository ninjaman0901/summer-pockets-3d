#!/usr/bin/env python3
"""Build a new South Reach overlay from the independent M-AoUpland input.
Usage: python3 -B rebuild.py /path/to/M-project /path/to/new-output

Does NOT invoke Godot, modify M, or overwrite any existing output. Requires
Python 3.10+, NumPy, OpenCV, Pillow and a C++17 compiler configured as CXX.
The working copy exists only for this run, beside the requested output.
"""
import os, sys, json, argparse, subprocess, tempfile, shutil, hashlib, shlex
from pathlib import Path
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def run():
    root=Path(__file__).resolve().parent
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('project',type=Path);parser.add_argument('output',type=Path)
    args=parser.parse_args()
    P=args.project.resolve(strict=True)
    O=args.output.resolve()
    if O.exists() or O.is_relative_to(P) or P.is_relative_to(O) or O.is_relative_to(root):
        raise SystemExit('Use a new external output directory, outside M and the source kit.')
    if not (P/'assets/village/KamomeCove.glb').is_file() or not (P/'tools/seawall_surface.cc').is_file():
        raise SystemExit('Select the original M-AoUpland folder containing assets, scripts and tools.')
    if sys.flags.optimize:
        raise SystemExit('Do not disable mesh guards with python -O.')
    O.parent.mkdir(parents=True,exist_ok=True)
    env=os.environ.copy()
    env['PYTHONDONTWRITEBYTECODE']='1'
    env['OPENBLAS_NUM_THREADS']='1'
    env['OMP_NUM_THREADS']='1'
    env.pop('PYTHONPATH',None)
    baseline=json.loads((root/'m-inputs.json').read_text())
    inputs={n:digest(P/n) for n in baseline if (P/n).is_file()}
    different=[n for n in baseline if baseline[n]!=inputs.get(n)]
    if different:print('M differs in these files; guarded contextual patches will use the selected M inputs:',different,flush=True)
    with tempfile.TemporaryDirectory(dir=O.parent,prefix='.south-build-') as wd:
        scratch=Path(wd)
        for folder in ('code','aoN-camp','aoN-pond','aoN-boar'):
            shutil.copytree(root/folder,scratch/folder,ignore=shutil.ignore_patterns('__pycache__','*.pyc','.godot'))
        code=scratch/'code';camp=scratch/'aoN-camp';pond=scratch/'aoN-pond';pig=scratch/'aoN-boar'
        def stage(job,*args):
            print('Building',job.name,flush=True)
            subprocess.run([sys.executable,'-B',str(job),*map(str,args)],cwd=job.parent,env=env,check=True)
        compiler=shlex.split(env.get('CXX','c++'))
        subprocess.run(compiler+['-std=c++17','-fPIC','-O3','-shared',str(P/'tools/seawall_surface.cc'),'-o',str(code/'probe.so')],cwd=code,env=env,check=True)
        stage(camp/'strip_tents.py',P/'assets/village/KamomeCove.glb',camp/'KamomeCove.glb')
        stage(camp/'ground_camp.py',code)
        stage(camp/'inspect_anchors.py',code)
        stage(pond/'build_pond.py')
        stage(pond/'check_pond.py')
        stage(pig/'build_boar.py')
        stage(pig/'verify.py')
        overlay=scratch/'delta'
        stage(code/'southreach.py',P,overlay)
        stage(code/'audit.py',P,overlay)
        measured=overlay/'measure'
        for src,name in [(camp/'placement.json','camp_placement.json'),(pig/'placement.json','boar_placement.json'),(pond/'pond_points.json','pond_points.json'),(pond/'geometry_check.json','pond_geometry.json')]:
            shutil.copyfile(src,measured/name)
        changed={str(p.relative_to(overlay)):digest(p) for p in sorted(overlay.rglob('*')) if p.is_file() and measured not in p.parents}
        (measured/'emitted.json').write_text(json.dumps(changed,sort_keys=True,indent=2)+'\n')
        (measured/'actual_input.json').write_text(json.dumps(inputs,sort_keys=True,indent=2)+'\n')
        if O.exists():raise FileExistsError(O)
        overlay.rename(O)
    print('OK:',len(changed),'overlay files. Incoming M untouched. Godot testing is separate.')
if __name__=='__main__':run()

