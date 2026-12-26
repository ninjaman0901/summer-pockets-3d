"""Run in a separate preview. Usage:
python3 -B tools/build_island_detail.py /absolute/path/to/Summer-Pockets-3D-P1-SchoolPoolGrade-Preview
Pass --only B03_School to update a single part. Does not edit its input.
"""
from pathlib import Path
import argparse,importlib
def main():
    p=argparse.ArgumentParser()
    p.add_argument('baseline', type=Path)
    project=Path(__file__).resolve().parents[1]
    jobs={'B03_School':'detail_school','LittleShop':'detail_shop','LaneUpper':'detail_lane'}
    p.add_argument('--only',choices=list(jobs));args=p.parse_args()
    v=Path('assets/village')
    assert args.baseline.resolve()!=project and (args.baseline/'project.godot').is_file()
    for name,key in jobs.items():
        if args.only and name!=args.only:continue
        f=v/(name+'.glb')
        importlib.import_module(key).build(args.baseline/f,project/f)
if __name__=='__main__':main()

