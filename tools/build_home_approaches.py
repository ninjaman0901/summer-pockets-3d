"""H district approaches. Run only in the target copy, not the prior build.
Reads project-local XZ metre anchors, emits the R8 mask and patches the two
actual ground materials. Repeated runs update the mask without double-binding.
Existing concrete streets, lower pool lane, front steps, house materials and
collisions are intentionally outside this pass.
"""
from pathlib import Path
import json,math
import numpy as np
P=Path(__file__).resolve().parents[1]
tools=P/'tools'
routes=json.loads((tools/'home_approaches_xz.json').read_text())
assert len(routes)==30 and len([k for k in routes if k.startswith('Sc')])==27
w,h,scale=928,528,8.
origin=np.array([-330.,-274.])
def smooth(a,b,x):
    t=np.clip((x-a)/(b-a),0,1)
    return t*t*(3.-2.*t)
def bake():
    mask=np.zeros((h,w),dtype=float)
    for idx,(key,raw) in enumerate(routes.items()):
        q=np.array(raw)
        assert q.shape[1]==2 and np.isfinite(q).all()
        radius={'EastLink':.62,'WestMouth':.66,'EastMouth':.625,'WestJetty':.594,'Sc21':.505,'Sc22':.459,'Sc05':.452,'Sc15':.471}.get(key,.393+.037*math.cos(idx*2.42))
        length=0.
        for a,b in zip(q[:-1],q[1:]):
            lo=np.floor((np.minimum(a,b)-origin-1.24)*scale).astype(int)
            hi=np.ceil((np.maximum(a,b)-origin+1.24)*scale).astype(int)
            assert (lo>=0).all() and (hi<=[w,h]).all()
            X,Z=np.meshgrid(np.arange(lo[0],hi[0]),np.arange(lo[1],hi[1]))
            x,z=(X+.5)/scale+origin[0],(Z+.5)/scale+origin[1]
            dx,dz=b-a;d=math.hypot(dx,dz)
            assert d>0.01
            t=np.clip(((x-a[0])*dx+(z-a[1])*dz)/(d*d),0,1)
            s=length+d*t
            # Gently smooth boundaries, rather than a highway-width strip
            # or copies of the same ellipse on every doorstep.
            sway=.061*np.sin(.71*s+idx*.97)+.020*np.sin(2.1*s+idx*1.031)
            tx=x-(a[0]+dx*t)+sway*dz/d
            tz=z-(a[1]+dz*t)-sway*dx/d
            fleck=.026*np.sin(4.36*x+2.72*z)+.037*np.cos(3.25*z-.71*x)+.013*np.sin(10.27*x-2.29*z)
            rel=np.hypot(tx,tz)+fleck
            width=radius*(1.+.12*np.sin(1.41*s+.7*idx)+.07*np.cos(.46*s-.61*idx))
            worn=1.-smooth(width*.42,width*1.56,rel)
            pressure=worn*(.943+.039*np.sin(.76*x+1.55*z)+.016*np.cos(1.81*x+.63*z))
            mask[Z,X]=np.maximum(pressure,mask[Z,X])
            length+=d
    assert mask[0].max()==mask[-1].max()==mask[:,0].max()==mask[:,-1].max()==0.
    data=np.rint(mask.clip(0,1)*255).astype('uint8')
    (P/'lighting/home_approaches.dat').write_bytes(data.tobytes())
    print('HOME_PRESSURE',len(routes),'strokes,',data.size,'bytes, compact soil (>50%%) %.2f m2'%((data>=128).sum()/scale**2))
def change(file,anchor,block,unique):
    p=P/file;s=p.read_text()
    if unique in s:return
    assert s.count(anchor)==1,(file,anchor,s.count(anchor))
    p.write_text(s.replace(anchor,block,1))
def bind():
    include='#include "res://lighting/summer_ground.gdshaderinc"'
    h='#include "res://lighting/home_approaches.gdshaderinc"'
    for f in ['lighting/civic_bank.gdshader','lighting/school_banks_natural.gdshader']:
        change(f,include,include+'\n'+h,'home_approaches.gdshaderinc')
    anchor='    ALBEDO=soil_root(ALBEDO,same_ground,root,dist);'
    change('lighting/civic_bank.gdshader',anchor,'    ALBEDO=home_soil(soil,real_up,ALBEDO);\n'+anchor,'home_soil(')
    anchor='    ALBEDO=school_earth(land_world,land_normal,exposure);'
    change('lighting/school_banks_natural.gdshader',anchor,anchor+'\n    ALBEDO=home_soil(land_world,land_normal,ALBEDO);','home_soil(')
    anchor='\tfinish.shader = preload("res://lighting/civic_bank.gdshader")'
    change('scripts/roadside_dressing.gd',anchor,anchor+'\n\tpreload("res://scripts/home_approaches.gd").bind(finish)','home_approaches.gd')
    anchor='\t\t\tmat.shader=preload("res://lighting/school_banks_natural.gdshader")'
    change('scripts/school_approach.gd',anchor,anchor+'\n\t\t\tpreload("res://scripts/home_approaches.gd").bind(mat)','home_approaches.gd')
    if 'SchoolWestBank' not in (P/'scripts/school_approach.gd').read_text():
        anchor='"SchoolLaneCut","SchoolBank","SchoolEastBank"'
        change('scripts/school_approach.gd',anchor,anchor+',"SchoolWestBank"','"SchoolWestBank"')
if __name__=='__main__':
    bake()
    bind()
