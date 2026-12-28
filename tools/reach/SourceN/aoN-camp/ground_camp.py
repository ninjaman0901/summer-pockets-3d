"""Binding for N; place reach_api.py on sys.path or pass its directory."""
import json,sys,hashlib
from pathlib import Path
import make_camp as c
def main():
    if len(sys.argv)>1:sys.path.insert(0,sys.argv[1])
    from reach_api import H,CAMP,OFFSET
    path=Path(__file__).resolve().parent
    out=path/'CampGrounded.glb'
    q=c.build(out,H)
    q.update(CAMP=CAMP.tolist(),OFFSET=OFFSET.tolist(),world_origin=(CAMP+OFFSET).tolist(),front=[0,0,1],
        sha256=hashlib.sha256(out.read_bytes()).hexdigest(),
        notes='Tents [x,z,yaw,rx,rz,height]. Blockers [x,z,radius] suggested; rear boulders [x,z,rx,rz,height].',
        tents=c.TENTS,blockers=c.BLOCKERS,rocks=c.BOULDERS,fire=c.HEARTH,seat=c.SEAT,
        local_hearth_ground=H(*c.HEARTH),local_fire_light=[c.HEARTH[0],H(*c.HEARTH)+.27,c.HEARTH[1]],
        approach=[[.12,3.35],[.26,1.75],[.10,.72],[.0,-.33]],view_left=[-1.41,4.87],view_both=[.95,6.65])
    (path/'placement.json').write_text(json.dumps(q,indent=2))
    print(json.dumps(q,indent=2))
if __name__=='__main__':main()
