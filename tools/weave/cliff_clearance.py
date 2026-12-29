#!/usr/bin/env python3
"""Batch 06: trim the crossing end of the drystone cheek, grade its verge.
Use from project root with original (or recovered) GLBs in SOURCE. Only writes
to a fresh OUT directory. Never runs the full-island terrain generator.
"""
from pathlib import Path
import argparse
import hashlib
import json
import struct
import numpy as np

ASSETS = Path("assets/village")
DIGEST = {
    "WeaveDetails.glb":"fcfde1a5c3de31f3a13e52f3d5e0503562a79b36b55dc5591e18fe34f49344d6",
    "SewnEarth.glb":"02f4960ce7e4d64853225436b1694e8f7505d054086d62bcbb0d09c755e12888",
    "coast_walk.json":"92d0658b9404704487a6f3cc6ed49e60b5e20ee0d0332364deb5464e52ff66a5",
    "woven.json":"cedfb5d580ef0f46b100acda79236a443b36e065c4f38139f2caf39547f5e402",
}

def checked(folder, name):
    b = (folder / name).read_bytes()
    if hashlib.sha256(b).hexdigest() != DIGEST[name]:
        raise ValueError("Not a batch 05 input; refusing to modify: " + name)
    return b

def decode(data):
    size = struct.unpack_from("<I",data,12)[0]
    doc = json.loads(data[20:20+size])
    arrays = []
    # Both inputs use contiguous unstrided accessors, one per bufferView.
    for i,a in enumerate(doc["accessors"]):
        bv = doc["bufferViews"][a["bufferView"]]
        assert i == a["bufferView"] and not a.get("byteOffset",0) and not bv.get("byteStride")
        arrays.append(np.ndarray((a["count"],dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4)[a["type"]]),
             dtype={5126:"<f4",5121:"u1",5125:"<u4"}[a["componentType"]],buffer=data,
             offset=28+size+bv.get("byteOffset",0)))
    return doc,arrays

def repack(doc, arrays):
    blob = bytearray()
    for a,v,m in zip(doc["accessors"],doc["bufferViews"],arrays):
        a["count"] = len(m)
        if "min" in a:
            a["min"] = m.min(0).tolist()
            a["max"] = m.max(0).tolist()
        v.update(byteOffset=len(blob),byteLength=m.nbytes)
        blob.extend(m.tobytes())
        blob.extend(bytes(-len(blob)%4))
    doc["buffers"][0]["byteLength"]=len(blob)
    header = json.dumps(doc,separators=(",",":")).encode()
    header += b" "*(-len(header)%4)
    return (struct.pack("<4sIII4s",b"glTF",2,28+len(header)+len(blob),len(header),b"JSON")
            + header + struct.pack("<I4s",len(blob),b"BIN\0") + blob)

def project(q, line):
    a,b = line[:-1,(0,2)],line[1:,(0,2)]
    v,delta = b-a,q[:,None]-a
    t = np.clip((v*delta).sum(2)/(v*v).sum(1),0,1)
    d2 = ((delta-v*t[:,:,None])**2).sum(2)
    i,j = np.arange(len(q)),d2.argmin(1)
    k = t[i,j]
    return np.sqrt(d2[i,j]),line[j,1]+k*(line[j+1,1]-line[j,1]),j+k

def smooth(x,a,b):
    t=np.clip((x-a)/(b-a),0,1)
    return t*t*(3-2*t)

def recalc(pos,norm,tri,affected):
    # Only rewrite the vertices in the edited one-ring, using all adjacent triangles.
    tri = tri.reshape(-1,3)
    ring = np.zeros(len(pos),bool)
    ring[tri[affected[tri].any(1)].ravel()]=True
    tri=tri[ring[tri].any(1)]
    p,q,r = pos[tri].astype(np.float64).transpose(1,0,2)
    face=np.cross(q-p,r-p)
    assert np.all(np.linalg.norm(face,axis=1)>1e-10)
    total=np.zeros_like(pos,dtype=np.float64)
    for column in tri.T:
        np.add.at(total,column,face)
    result=total[ring]
    norm[ring] = result/np.linalg.norm(result,axis=1)[:,None]

def earth(source,cliff,branches):
    data=bytearray(checked(source,"SewnEarth.glb"))
    doc,(pos,normals,colors,uv,tri)=decode(data)
    assert doc["nodes"][0]["name"]=="SewnEarth-col"
    local=np.where(np.linalg.norm(pos[:,(0,2)]-cliff[33,(0,2)],axis=1)<12.)[0]
    xz = pos[local][:,(0,2)].astype(np.float64)
    d,y,t = project(xz,cliff[18:52])
    t+=18
    residential,uphill = (project(xz,line[:22])[0] for line in branches)
    branch = np.minimum(residential,uphill)
    # Restore the original HeadlandFootpath (its finish sits 59 mm above the
    # waypoints). Through the junction, lower the 1–2 cm lip of dirt
    # that interrupted the gray path. Retain the rising trail itself and
    # blend toward the two branch centres instead of hollowing them out.
    width=.95+.32*smooth(t,29.47,31.80)+.28*(1-smooth(t,28.12,29.50))
    width=np.where(residential<uphill,1.26,width)
    x=np.maximum(0,d-width)
    shoulder=np.where(x<.18,x*x/.36,x-.09)
    # The two diagonals meet here. At the fork the lateral fall matters as
    # much as the ramp itself; allow a gentler bank until clear of the split.
    fade=smooth(t,30.65,32.15)
    ceiling=y+.014+.012*(1-smooth(t,29.35,30.7))+(.52+.57*fade)*shoulder
    # Rounded min, monotonic removal only; do not touch the previous island mesh.
    original=pos[local,1].copy()
    delta=original-ceiling
    cut=np.maximum(delta,0)+np.maximum(.095-np.abs(delta),0)**2/(4*.095)
    gain=smooth(t,26.,26.65)*(1-smooth(t,38.53,40.22))
    limit=.056+(1-fade)*.45*np.maximum(0,branch-.07)+fade*1.28*branch**1.55
    cut=np.minimum(cut,limit)
    gain*=1-smooth(d,2.14,2.6)
    pos[local,1]=original-gain*cut
    touched=np.zeros(len(pos),bool)
    touched[local]=pos[local,1]!=original
    assert touched.any() and (original-pos[local,1])[branch<=.006].max()<.057
    recalc(pos,normals,tri,touched)
    print("SewnEarth vertices cut:",touched.sum(),"max drop:",float((original-pos[local,1]).max()),
          "limits:",np.round(pos[touched].min(0),3),np.round(pos[touched].max(0),3))
    return data

def cheek(source):
    data=bytearray(checked(source,"WeaveDetails.glb"))
    doc,arrays=decode(data)
    assert [n["name"] for n in doc["nodes"]]==["WeaveGranite","Cheek-colonly","WeaveMetal","WeaveDaily","WeaveFlowers"]
    # Retire 3 crossing blocks, five staggered courses, coping and matching
    # drainage hardware / trailing plants as complete objects, not hidden faces.
    ranges = [
        [(210,213),(222,227),(241,246),(259,264),(278,283),(297,303),(316,319)],
        [(14,17)], [(12,15)], [(168,171),(180,225)], [(104,134)]
    ]
    for n,spans in enumerate(ranges):
        start=4*n
        p,normal,color,ind=arrays[start:start+4]
        keep=np.ones(len(p),bool)
        for low,high in spans:
            keep[low*24:high*24]=False
        edited=np.zeros(len(p),bool)
        def trim(block, fraction=0, depth=0):
            # End quads: interpolate their four corners along the course. Lower
            # only footing corners; no transverse movement of the upper run.
            obj=p[block*24:block*24+24]
            corners,indices=np.unique(obj,axis=0,return_inverse=True)
            assert len(corners)==8
            replacement=corners.copy()
            for a,b in ((4,0),(5,1),(6,2),(7,3)):
                replacement[a]+=fraction*(corners[b]-corners[a])
            replacement[::2,1]-=depth
            obj[:]=replacement[indices.reshape(-1)]
            edited[block*24:block*24+24]=True
        if n in (0,1):
            trim(213 if n==0 else 17,.29,.42)
            trim(214 if n==0 else 18,0,.22)
            if n==0:
                trim(319,.56)
                for stone,amount in ((227,.34),(246,.20),(283,.38),(303,.10)):
                    trim(stone,amount)
            recalc(p,normal,ind,edited)
        # Compact vertices as well as indices. No zero-area faces, invisible
        # colliders or reintroduced draw calls.
        triangles = ind.reshape(-1,3)
        group = keep[triangles]
        assert np.all(group.all(1)==group.any(1))
        remap=np.cumsum(keep)-1
        new_ind=remap[triangles[group.all(1)]].astype(ind.dtype).reshape(-1,1)
        assert len(np.unique(new_ind))==keep.sum()
        arrays[start:start+4]=[p[keep],normal[keep],color[keep],new_ind]
        print(doc["nodes"][n]["name"],"removed triangles:",(len(ind)-len(new_ind))//3)
    return repack(doc,arrays)

def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("source",type=Path)
    cli.add_argument("out",type=Path)
    a=cli.parse_args()
    cliff = np.asarray(next(l["points"] for l in json.loads(checked(ASSETS,"coast_walk.json"))["loop"] if l["key"]=="cliff"))
    woven=json.loads(checked(ASSETS,"woven.json"))
    result = {"SewnEarth.glb":earth(a.source,cliff,[np.asarray(woven[k]) for k in ("street","hill")]),
              "WeaveDetails.glb":cheek(a.source)}
    a.out.mkdir()
    for name,data in result.items():
        (a.out/name).write_bytes(data)
        print(hashlib.sha256(data).hexdigest(),name)

if __name__ == "__main__":
    main()
