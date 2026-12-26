"""Fitting the 17 legacy dinghy-berth steps to the higher rim.
The dock, ferries, boats, original lamps and the 17 terraces are immutable.
No stage geometry or paint in this file is used in the lighthouse cove.
"""
from pathlib import Path
import numpy as np
from ground_sampler import GLB
from build_lane_grade import grid_faces

def foundation(source,dest,walk,mesh):
    # Remove the inherited angled turf wedge beneath the sea-face of the
    # boat wall, not visible ground inland. The same mesh drives collision.
    g=GLB(source/'ground.glb')
    old=g.read('IslandGround-col')
    edge=walk.cross[:,0]
    section=edge[(edge[:,0]>31.5)&(edge[:,0]<109.5)&(edge[:,1]<-13)&(edge[:,1]>-40.)][::-1]
    assert np.all(np.diff(section[:,0])>0.)
    x,y,z=old.T
    # Submerge the toe. Allow a full triangle *under* the deck, so a sloping
    # native triangle between samples cannot show above water on the seaward side.
    limit=np.interp(x,*section.T)
    reach=(x>=34)&(x<=106)&(z<=-15.)&(z>=limit-np.where(x<60.,1.64,2.12))&(y>-.57)
    y[reach]=-.578
    import cape_lots
    cape_lots.repair(g,mesh)
    g.save(dest/'ground.glb')
    print('occluded native mud vertices below basin:',np.count_nonzero(reach))

def inlet(m,a):
    # Caulk the joint against the EXACT live seaward edge, no competing slab
    # over its top. Panels butt against the backs of the stepped granite caps.
    wet=a.cross[:,0]
    deck=a.deck[:,0]
    mask=(wet[:,0]>41.)&(wet[:,0]<101.)&(wet[:,1]<-18.)&(wet[:,1]>-35.)
    edge=np.c_[wet[mask,0],deck[mask],wet[mask,1]][::-1]
    assert np.min(np.diff(edge[:,0]))>0
    verts=[];tri=[]
    def push(v):
        cells=grid_faces(v.shape[:2])
        vt=v.reshape(-1,3)
        p,q,r=vt[cells].transpose(1,0,2)
        valid=np.linalg.norm(np.cross(q-p,r-p),axis=1)>1.e-7
        tri.extend(cells[valid]+len(verts))
        verts.extend(vt)
    end=None
    for i,(lo,hi,level) in enumerate([(45.36,52.76,2.605),(52.76,53.74,2.605),(53.74,71.38,4.296),(71.38,96.58,2.782)]):
        # Each station along the deck is shared, including the crown bends.
        x=np.r_[lo,edge[(edge[:,0]>lo)&(edge[:,0]<hi),0],hi]
        y,z=[np.interp(x,edge[:,0],k) for k in edge.T[1:]]
        # Closed west haunch joins the perpendicular terminal bank. Tuck away
        # 4cm beneath the existing cap, never two coplanar roofs.
        if i==0:heel=np.interp(x,[lo,hi],[-21.072,-22.235])
        if i==1:heel=x*0.-24.257
        if i==2:heel=-27.94-.706*(x-55.)/2.52+.412
        if i==3:heel=x*0.-31.225
        assert min(heel-z)>.145,(i,min(heel-z))
        spine=np.stack([x,y,z],-1)
        joint=np.stack([x,0.*x+level,heel],-1)
        sill=spine.copy();sill[:,1]-=.157
        v=np.stack([spine,sill,joint],axis=1)
        push(v[:,1:])
        # End cheek joins to existing massive faces. No vertical at the road.
        if i==0 or i==1:
            low=joint.copy();low[:,1]=-1.085
            push(np.stack([joint,low],axis=1)[:,::-1])
        # Each radial cheek occupies just the higher tier. Adjacent panels
        # meet along one diagonal at the crown. Vertical sides are opaque.
        if end is None:
            foot=sill[0].copy();foot[1]=-1.085
            u=joint[0].copy();u[1]=foot[1]
            push(np.array([[foot,sill[0]],[u,joint[0]]]))
        else:
            if i==1:
                q=joint[0].copy();q[1]=-1.085
                r=end.copy();r[1]=-1.085
                push(np.array([[end,r],[joint[0],q]]))
            p=joint[0].copy();q=end.copy()
            if i!=1:
                # One vertical closure under the high cap, ending at the
                # lower surface, without putting two faces through each other.
                p,q=(p,q) if p[1]>q[1] else (q,p)
                mid=q.copy();mid[2]=p[2]
                mid[1]=sill[0,1]+(q[1]-sill[0,1])*(p[2]-sill[0,2])/(q[2]-sill[0,2])
                push(np.array([[sill[0],sill[0]],[p,mid]]))
            else:push(np.array([[sill[0],sill[0]],[p,q]]))
        end=joint[-1].copy()
    foot=sill[-1].copy();foot[1]=-1.085
    u=end.copy();u[1]=foot[1]
    push(np.array([[end,u],[sill[-1],foot]]))
    m.add('Masonry_Berth-col',verts,tri,np.ones((len(verts),3))*.52)
