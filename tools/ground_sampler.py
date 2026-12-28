"""Read-only surface sampler for the original and regraded island. Python + NumPy.
Coordinates are Godot east (X), up (Y), south (Z), metres. Returns nan offshore
outside the original island mesh. No runtime physics, road paint or decorations.
"""
from pathlib import Path
import numpy as np
import json, struct

XS = np.array([*range(-790,-38,2),*range(-38,60),*range(60,147,2)])
ZS = np.array([*range(-344,-20,2),*range(-20,32),*range(32,381,2)])

class GLB:
    def __init__(self, file):
        self.file=Path(file)
        self.raw=bytearray(self.file.read_bytes())
        n=struct.unpack_from('<I',self.raw,12)[0]
        self.doc=json.loads(self.raw[20:20+n])
        self.bin=n+28
        self.meshes={a['name']:self.doc['meshes'][a['mesh']]['primitives'][0] for a in self.doc['nodes'] if 'mesh' in a}
    def access(self,idx):
        a=self.doc['accessors'][idx]
        v=self.doc['bufferViews'][a['bufferView']]
        assert not v.get('byteStride')
        typ={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']]
        n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
        return np.frombuffer(self.raw,typ,a['count']*n,self.bin+v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,n)
    def read(self,name,kind='POSITION'):
        m=self.meshes[name]
        return self.access(m['indices']).reshape(-1,3) if kind=='indices' else self.access(m['attributes'][kind])
    def save(self, file):
        path=Path(file)
        path.parent.mkdir(exist_ok=True,parents=True)
        path.write_bytes(self.raw)

def grid(vertices):
    out=np.full((len(XS),len(ZS)),np.nan)
    out[np.searchsorted(XS,vertices[:,0]),np.searchsorted(ZS,vertices[:,2])]=vertices[:,1]
    return out

def sample_field(field,xs,zs,x,z):
    x,z=np.broadcast_arrays(np.asarray(x,float),np.asarray(z,float))
    i=(xs.searchsorted(x,'right')-1).clip(0,len(xs)-2)
    j=(zs.searchsorted(z,'right')-1).clip(0,len(zs)-2)
    u=(x-xs[i])/(xs[i+1]-xs[i]);v=(z-zs[j])/(zs[j+1]-zs[j])
    outside=(u<0)|(v<0)|(u>1)|(v>1)
    odd=(i+j)&1
    right=np.where(odd,u+v>1,u>v);down=np.where(odd,u+v>1,u<=v)
    i,j=i+right,j+down
    u,v=np.abs(u-right),np.abs(v-down)
    def mul(f,w):return np.where(abs(w)<1.e-10,0.,f*w)
    out=mul(field[i,j],1-u-v)+mul(field[i+1-2*right,j],u)+mul(field[i,j+1-2*down],v)
    return np.where(outside,np.nan,out)

class GroundSampler:
    def __init__(self,project,overlay=None):
        before=Path(project)/'assets/village/ground.glb'
        after=Path(overlay)/'assets/village/ground.glb' if overlay is not None else before
        self.base=grid(GLB(before).read('IslandGround-col'))
        self.redo=grid(GLB(after).read('IslandGround-col')) if before!=after else self.base
        with np.load(Path(project)/'source_blender/village/mountain_heights.npz') as npz:
            self.mountain=npz['raised']
            x0,z0,step=npz['extent']
        self.mx=x0+step*np.arange(len(self.mountain))
        self.mz=z0+step*np.arange(self.mountain.shape[1])
        # Coordinates where the authored mountain soil triangle has been pruned
        # are never used as ground for decorations, even if the base is lowered.
        xy=GLB(Path(project)/'assets/village/MountainTrail.glb').read('MountainEarth-col')
        pos=xy[:,[0,2]]+[-150.,130.]
        key=np.rint((pos-[x0,z0])/step).astype(int)
        valid=np.zeros_like(self.mountain,dtype=bool)
        valid[key[:,0],key[:,1]]=True
        self.mountain=np.where(valid,self.mountain,np.nan)
    def _sample(self,field,x,z):
        raw=sample_field(field,XS,ZS,x,z)
        above=sample_field(self.mountain,self.mx,self.mz,x,z)
        out=np.fmax(raw,above)
        return float(out) if out.ndim==0 else out
    def old(self,x,z):
        return self._sample(self.base,x,z)
    def new(self,x,z):
        return self._sample(self.redo,x,z)
