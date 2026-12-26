"""Fit two landward courtyards to the port. No moved house, pole or road.
The submerged inlet is handled separately by marina_joins. Preserve the true
edge under the ring when trimming the bank behind the north tile house.
"""
import numpy as np


def repair(g, mesh):
    key='IslandGround-col'
    p=g.read(key)
    initial=p[:,1].copy()
    ix=np.where((p[:,0]>=-22)&(p[:,0]<=14)&(p[:,2]>=-15)&(p[:,2]<=18))[0]
    lookup={(int(p[i,0]),int(p[i,2])):i for i in ix}
    def old(x,z):
        return float(initial[lookup[x,z]])
    def cut(x,z,height):
        idx=lookup[x,z]
        p[idx,1]=min(height,p[idx,1])
    # Remove the two accidental summits. Hold the perimeter of each original
    # cut fixed. A slight convexity leaves a planted knoll, not a flat void.
    west={(x,z) for x in range(-19,-11) for z in range(-12,-8)}
    west.update({(-12,-8),(-12,-7)})
    east={(x,z) for x in range(-4,2) for z in range(-13,-8)}
    for region,convex in [(west,.009),(east,.043)]:
        surface={k:old(*k) for k in region}
        for _ in range(95):
            surface={(x,z):min(old(x,z),convex+.25*sum(
                surface.get((x+u,z+v),old(x+u,z+v))
                for (u,v) in [(1,0),(-1,0),(0,1),(0,-1)]))
                for x,z in region}
        for (x,z),h in surface.items():
            # The west wood house abuts the cut at 7.76 m. Do not erode
            # its rear footing or bury the lowest sash in the earth.
            if -19<=x<=-13 and z==-9:h=max(7.687,min(7.878,h))
            cut(x,z,h)
    # Keep the south eaves behind the sash line; do not touch verandas,
    # the HarborLane1 ribbon or its entry posts.
    for x in range(-1,13):
        cut(x,16,(6.09 if x<6 else 4.62)+.318)
    # Just one vertex formerly climbed 1.06 m through the north tile wall.
    # Lowering it would leave part of the ring shoulder unsupported. Retain
    # the original bank on its uphill side and close it on the cut plane.
    index=lookup[6,-6]
    cut(6,-6,4.815)
    faces=g.read(key,'indices')
    source=faces[(faces==index).any(1)]
    verts=[];cells=[]
    def face(a,b,c,against):
        tri=np.array([a,b,c])[:,:3]
        n=np.cross(tri[1]-tri[0],tri[2]-tri[0])
        if np.linalg.norm(n)<1.e-8:return
        if np.dot(n,against)<0:tri=tri[::-1]
        cells.append([len(verts),len(verts)+1,len(verts)+2])
        verts.extend(tri)
    for ids in source:
        q=np.c_[p[ids].astype(float),p[ids,1]]
        q[:,1]=initial[ids]
        crest=[];joints=[]
        for a,b in zip(q,np.roll(q,-1,axis=0)):
            da,db=a[0]+a[2]+.487,b[0]+b[2]+.487
            if da<0:crest.append(a)
            if da*db<0:
                v=a+(b-a)*(da/(da-db))
                crest.append(v)
                joints.append(v)
        for i in range(2,len(crest)):
            face(crest[0],crest[i-1],crest[i],[0.,1.,0.])
        if len(joints)==2:
            a,b=joints
            u,v=a.copy(),b.copy()
            u[1],v[1]=u[3],v[3]
            face(a,b,v,[1.,0.,1.])
            face(a,v,u,[1.,0.,1.])
    assert len(cells)>=6
    mesh.add('Masonry_Niche-col',verts,cells,np.ones((len(verts),3))*.46)
    changed=initial!=p[:,1]
    # Preserve old normals outside one immediate ring of changed faces.
    close=np.unique(faces[changed[faces].any(1)])
    near=faces[np.isin(faces,close).any(1)]
    a,b,c=p[near].transpose(1,0,2)
    normals=np.zeros_like(p)
    n=np.cross(b-a,c-a)
    for col in near.T:np.add.at(normals,col,n)
    g.read(key,'NORMAL')[close]=normals[close]/np.maximum(1e-9,np.linalg.norm(normals[close],axis=1)[:,None])
    print('harbor courtyards fitted',changed.sum(),'vertices; largest removed spur',round(float(np.max(initial-p[:,1])),3))
