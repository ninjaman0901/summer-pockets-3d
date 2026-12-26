"""Sample structural clumps for the local leaf clusters. Standalone, no Blender required."""
import json, struct, math, random, pathlib
import numpy as np
ROOT=pathlib.Path(__file__).resolve().parents[1]
V=ROOT/'assets/village'
def canopy_records(source):
    raw=(V/source).read_bytes()
    n=struct.unpack_from('<I',raw,12)[0]
    glb=json.loads(raw[20:20+n])
    def read(key):
        acc=glb['accessors'][key]; view=glb['bufferViews'][acc['bufferView']]
        dtype={5126:'<f4',5123:'<u2',5125:'<u4'}[acc['componentType']]
        size={'VEC3':3,'SCALAR':1}[acc['type']]
        return np.frombuffer(raw,dtype,count=acc['count']*size,offset=20+n+8+view.get('byteOffset',0)+acc.get('byteOffset',0)).reshape(-1,size)
    for mesh in glb['meshes']:
        if mesh['name'] not in ('Canopy','CrownNear','CrownWoodland'): continue
        q=mesh['primitives'][0]
        p=read(q['attributes']['POSITION'])
        faces=read(q['indices']).reshape(-1,3)
        # Join only identical points; detached tiny sprig triangles are not a second tree.
        p, remap=np.unique(np.round(p,4),axis=0,return_inverse=True)
        f=remap[faces]
        label=np.arange(len(p))
        for j in range(40):
            minimum=label[f].min(axis=1)
            a=label.copy()
            np.minimum.at(a,f.ravel(),minimum.repeat(3))
            a=a[a]
            if (a==label).all(): break
            label=a
        groups,cnt=np.unique(label,return_counts=True)
        print(mesh['name'],np.unique(cnt,return_counts=True),flush=True)
        for k in groups[cnt>=15]:
            pts=p[label==k]
            lo=pts.min(axis=0); hi=pts.max(axis=0)
            radius=(hi-lo)*.5
            c=(hi+lo)*.5
            if (radius<.013).any():continue
            yield list(map(lambda x:round(float(x),3),[*c,*radius]))
def headland():
    """Round bushes and fine hanging vines against the two rock faces.
    Sample the exported grade directly so creepers hug the sloping strata.
    Keep an open margin to the rail, walkable descent and the turn."""
    from lane_ground import sample,project
    from lane_profile import down,run
    rng=random.Random(76491)
    def send(x,z,r,h,d,offset):
        return [x,z,r,h,d,offset]
    points=[]
    R=rng.uniform
    for x,z,scale in ((-526.2,-286.5,1.54),(-523.3,-286.1,1.54),
            (-520.8,-287.9,1.12),(-517.9,-286.3,1.66),(-514.7,-286.2,1.42),
            (-511.6,-286.3,1.54),(-510.2,-287.9,1.51),(-507,-286.3,1.82),
            (-504,-286.9,1.96),(-517,-288.4,1.14),(-512.3,-288.8,1.47),
            (-510.7,-289.6,1.21),(-512.1,-332.2,1.0),(-514.7,-332.3,.81),
            (-517.2,-332.3,.74),(-518.9,-331.45,.67),(-521.,-330.2,.77),
            (-518.4,-329.5,.86),(-514.2,-330.5,.79)):
        for j in range(6):
            a=j*2.4
            r=scale*R(.48,.8)
            points.append(send(x+.59*scale*math.cos(a),z+.32*scale*math.sin(a),r,r*R(.85,1.45),r*.78,.2*r))
    # One zone has a vertical shoulder and a second much smaller, moist bank
    # at the outside of the bend. Let gaps show the rock beneath.
    for lo,hi,z0,count,span,sz in [(-525.,-510.,-286.15,24,2.34,.42),
                                    (-521.3,-513.7,-329.78,14,2.68,.25)]:
        for n in range(count):
            x=R(lo,hi); z=z0+R(-.41,.25)
            length=R(.22,1.)*span
            if z0< -300.: z+=(x-lo)*(-.154)+.72
            sway=R(-.52,.52)
            for i in range(10):
                t=i/10.
                r=sz*R(.61,1.34)*(1.-.62*t)
                points.append(send(x+sway*t+.119*math.sin(t*6.+x),z-t*length,r,r*1.63,r,.12*r))
    x,z,r,h,d,f=np.array(points).T
    y=sample(x,z)+f
    dr,_=project(x,z,[down(t) for t in run(0,64.8,.66)])
    safe=(dr>np.maximum(r,d)+2.68)&(z-d> -336.4)
    return np.round(np.stack([x,y,z,r,h,d],1)[safe],3).tolist()

if __name__=='__main__':
    data={'Headland':headland()}
    for k in ('Upper','Lower'):
        c=list(canopy_records('Lane'+k+'.glb'))
        data[k]=c
        print('Puffs',k,len(c),np.percentile(np.array(c),[0,5,50,95,100],axis=0))
    (V/'lane_bowers.json').write_text(json.dumps(data,separators=(',',':'))+'\n')
