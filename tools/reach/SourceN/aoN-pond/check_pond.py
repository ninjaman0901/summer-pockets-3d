"""Independent GLB, support, and route checks at 0.25m terrain resolution.
Does not start an engine, alter project files, or assume the final external layout.
The optional --where X Y Z overrides the world position in the route report.
"""
from pathlib import Path
import struct,json,hashlib,sys,math
import numpy as np
import pond
ROOT=Path(__file__).resolve().parent
class Model:
    def __init__(self,fn='RainPool.glb'):
        self.raw=(ROOT/fn).read_bytes()
        tag,vers,nbytes,ns,info=struct.unpack_from('<4sIII4s',self.raw)
        assert tag==b'glTF' and vers==2 and nbytes==len(self.raw) and info==b'JSON'
        self.d=json.loads(self.raw[20:20+ns]);self.start=28+ns
        assert self.d['buffers'][0]['byteLength']==nbytes-self.start
        self.groups={}
        for part in self.d['nodes']:
            mesh=self.d['meshes'][part['mesh']]['primitives'][0]
            a={k:self.read(v) for k,v in mesh['attributes'].items()}
            a['indices']=self.read(mesh['indices']).reshape(-1,3).astype(int)
            i=a['indices'];n=a['NORMAL'];p=a['POSITION']
            assert i.min()>=0 and i.max()<len(p)
            assert np.isfinite(p).all() and abs(np.linalg.norm(n,axis=-1)-1).max()<.00002
            u,v,w=p[i].transpose(1,0,2);cross=np.cross(v-u,w-u)
            assert np.linalg.norm(cross,axis=1).min()>1.e-9
            if part['name'].endswith('-colonly'):
                ed=np.vstack([i[:,[0,1]],i[:,[1,2]],i[:,[2,0]]])
                _,count=np.unique(np.sort(ed,axis=1),axis=0,return_counts=True)
                assert set(count)=={2}
                assert np.all((np.unique(ed,axis=0,return_counts=True)[1]==1))
            self.groups[part['name']]=a
    def read(self,k):
        a=self.d['accessors'][k]; v=self.d['bufferViews'][a['bufferView']]
        dtype={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
        n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
        b=np.frombuffer(self.raw,dtype=dtype,offset=self.start+v.get('byteOffset',0),count=n*a['count']).reshape(-1,n)
        if a.get('normalized'):b=b.astype(float)/255
        return b
    def triangles(self,g):
        data=self.groups[g]
        return data['POSITION'][data['indices']].astype(float)
def ground(x,z,step=.25,phase=0):
    # Height on a triangle mesh with either of the two diagonal conventions.
    x,z=np.broadcast_arrays(x,z)
    i=np.floor(x/step).astype(int);j=np.floor(z/step).astype(int)
    u=x/step-i;v=z/step-j
    odd=((i+j+phase)&1).astype(bool)
    right=np.where(odd,u+v>1,u>v)
    down=np.where(odd,u+v>1,u<=v)
    i=i+right;j=j+down
    u=np.abs(u-right);v=np.abs(v-down)
    return ((1.-u-v)*pond.height(i*step,j*step)+u*pond.height((i+1-right*2)*step,j*step)+v*pond.height(i*step,(j+1-down*2)*step))
def project(tri,step=.05):
    # Exact ray/triangle intersection on a local verification grid.
    size=int(22/step)+1
    field=np.full((size,size),-99.)
    for a,b,c in tri:
        e=b-a;f=c-a
        det=e[0]*f[2]-e[2]*f[0]
        if abs(det)<1.e-11:continue
        lo=np.maximum(0,np.ceil((np.minimum(np.minimum(a,c),b)+11)/step).astype(int))
        hi=np.minimum(size,np.floor((np.maximum(np.maximum(a,c),b)+11)/step).astype(int)+1)
        ix=np.arange(lo[0],hi[0]);iz=np.arange(lo[2],hi[2])
        if not len(ix) or not len(iz):continue
        x=ix*step-11-a[0];z=iz[:,None]*step-11-a[2]
        u=(x*f[2]-z*f[0])/det;v=(z*e[0]-x*e[2])/det
        sel=(u>=-1.e-6)&(v>=-1.e-6)&(u+v<1.000001)
        h=a[1]+u*e[1]+v*f[1]
        i=iz[:,None],ix
        field[i]=np.maximum(field[i],np.where(sel,h,-99.))
    return field
def clear(path,tris):
    """Conservative distance to every edge (centerline in XZ)."""
    verts=tris[:,:,[0,2]]
    a=verts.reshape(-1,2);b=np.roll(verts,-1,axis=1).reshape(-1,2)
    v=b-a;ss=np.maximum((v*v).sum(-1),1.e-12)
    result=[]
    for q in path:
        t=np.clip(((q-a)*v).sum(-1)/ss,0.,1.)
        d=q-a-v*t[:,None]
        result.append(float(np.sqrt(np.min((d*d).sum(-1)))))
    return np.min(result)
def points(anchor):
    samples={'near':(1.15,8.08),'near_lip':(.94,6.42),'centre':(.28,.06),'far_lip':(-.66,-6.89),'far':(-.66,-7.12),'far_west':(-.60,-8.54),'far_back':(-.84,-9.78),'east':(7.2,.32),'west':(-6.69,.38)}
    positions={k:np.array([x,float(ground(x,z)),z]) for k,(x,z) in samples.items()}
    legs=[['near','near_lip','centre','far_lip','far','far_west','far_back'],['west','centre','east']]
    cameras={'from_near':('near',[-.2,.39,-6.68]),'against_light':('far',[1.23,.16,6.46]),'bed':('near_lip',[-.26,-.22,3.72]),'stone':('centre',[-2.22,.58,-6.74]),'under_tree':('far_west',[-2.53,.22,-6.43])}
    data={'origin_xyz':anchor.tolist(),'points_local':{k:p.round(5).tolist() for k,p in positions.items()},'points_xyz':{k:(p+anchor).round(5).tolist() for k,p in positions.items()},'legs':legs,'camera_targets_xyz':{k:[p,(np.array(t)+anchor).round(5).tolist()] for k,(p,t) in cameras.items()},'note':'Y is terrain Y, not eye or spawn offsets. For physics add the usual clearance. Each leg is continuous, both directions are intended. Optional reference views are not gameplay proof.'}
    (ROOT/'pond_points.json').write_text(json.dumps(data,indent=2)+'\n')
    return positions,legs
def main(anchor):
    m=Model()
    manifest=json.loads((ROOT/'pond_manifest.json').read_text())
    assert hashlib.sha256(m.raw).hexdigest()==manifest['sha256']
    off=.05;axis=np.arange(-220,221)*off
    x,z=np.meshgrid(axis,axis)
    y=ground(x,z);wet=y<0.
    area=float(wet.sum()*off**2)
    print('Wet area',round(area,2),'m2; dims',np.ptp(x[wet]),np.ptp(z[wet]),'bed min',round(y.min(),4))
    g=np.hypot(*np.gradient(y,off))
    print('Grade in 10.6m disk:',np.percentile(g[np.hypot(x,z)<10.6],[50,90,99,100]).round(4))
    assert 176<area<195 and -.58<y.min()<-.4 and g[np.hypot(x,z)<10.6].max()<.60
    plate=project(m.triangles('RainMirror'),off)
    assert np.all(plate[wet]==0) and np.all(plate[ground(x,z,phase=1)<0]==0)
    print('Wet bed cells covered on both ground triangulations: yes')
    difference=np.abs(y-pond.height(x,z))
    print('Peak 25cm terrain sampling error',difference.max().round(6))
    solid=project(m.triangles('BankStones-colonly'),off)
    ledge=project(m.triangles('BankGranite'),off)
    gap=np.maximum(solid-y,0)-np.maximum(ledge-y,0)
    print('Above-surface stone collision overhang max:',gap.max().round(4),'p99',np.percentile(gap[solid>y],99).round(4),'exposed >3 cm area',round(np.sum(gap>.03)*off**2,4))
    print('Visible stone above ground and collision >15cm area',round(np.sum(gap<-.15)*off**2,4))
    colliders=np.concatenate([m.triangles(k) for k in m.groups if k.endswith('-colonly')])
    pos,legs=points(anchor)
    clearance=clear([pos['near'][[0,2]]],colliders)
    print('Near entrance minimum visual obstacle collider distance',round(clearance,3))
    assert clearance>1.7
    results=[]
    for path in legs:
        a=np.stack([pos[k][[0,2]] for k in path])
        length=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(a,axis=0),axis=1))]
        t=np.linspace(0.,length[-1],math.ceil(length[-1]/.045)+1)
        path_xz=np.stack([np.interp(t,length,c) for c in a.T],axis=-1)
        h=ground(*path_xz.T)
        grade=np.abs(np.gradient(h,t))
        clearance=clear(path_xz,colliders)
        print('Leg',path,'m',round(length[-1],2),'min clearance',round(clearance,3),'max grade',round(grade.max(),3))
        assert clearance>.42 and grade.max()<.36
        results.append(dict(path=path,m=round(length[-1],3),min_centre_to_collider=round(clearance,4),max_grade=round(grade.max(),4)))
    # Body-independent, ground-only, 0.25m cells. No claim of gameplay.
    report={'wet_area_m2':round(area,2),'dimensions_m':[round(float(np.ptp(x[wet])),3),round(float(np.ptp(z[wet])),3)],'bed_min':round(y.min(),4),'collision_overhang':round(gap.max(),4),'legs':results,'terrain_max_mesh_error':float(difference.max()),'scope':'Offline geometric analysis only, not Godot playtesting.'}
    (ROOT/'geometry_check.json').write_text(json.dumps(report,indent=2)+'\n')
    print('Geometry QA complete')
if __name__=='__main__':
    main(np.asarray([*map(float,sys.argv[2:5])]) if len(sys.argv)>1 and sys.argv[1]=='--where' else np.array([-546.,16.4,253.]))
