"""Model the pool's existing raised platform as a closed, terraced wall.

Reads only project-local build utility. Outward is +Z at the sea-facing
edge; coordinates in campus metres. Keep the measured deck, chain-link
and climbing anchors unchanged. A new pool is not generated.
"""
from pathlib import Path
import json,math,struct,random
import build_lane_upper as kit
from build_lane_upper import face,beam,tube,shade
import numpy as np
A=Path('assets/village')
TOP=.157
F='PoolWallFace'
P='PoolWallPockets'
B='PoolWallBands'
T='PoolWallStructure-colonly'
R=random.Random(2026122404)
# Left, chamfered front and short internal return. Bottom elevations
# are generous underground embedment, not another exposed deck.
chain=[[-44.15,5.20,-7.15],[-44.15,28.55,-7.27],[-17.20,28.55,-6.68],[-14.18,25.72,-5.94],[-14.18,19.98,-2.46]]
cap_width=.168; thickness=.76; slope=.115
X=np.asarray(chain,dtype=float)[:,:2];bottom=np.asarray(chain,dtype=float)[:,2]
tan=np.diff(X,axis=0);lens=np.linalg.norm(tan,axis=1);tan/=lens[:,None]
norm=np.column_stack((-tan[:,1],tan[:,0]))
miters=np.r_[norm[:1],(norm[:-1]+norm[1:])/(1.+(norm[:-1]*norm[1:]).sum(axis=1))[:,None],norm[-1:]]
def v(i,y,out=0.0):
    x,z=X[i]+miters[i]*(out+slope*(TOP-y))
    return (x,y,z)
def f(i,u,y,out=0.0):
    a,b=v(i,y,out),v(i+1,y,out);t=u/lens[i]
    return tuple(p+(q-p)*t for p,q in zip(a,b))
def qs(i,a,b,y0,y1,out=0.0):
    return [f(i,a,y0,out),f(i,b,y0,out),f(i,b,y1,out),f(i,a,y1,out)]
def skin(group,c,points):
    face(group,c,points)
def carcass(i):
    j=i+1
    lo0,lo1=bottom[i],bottom[j]
    a,b,c,d=v(i,lo0),v(j,lo1),v(j,TOP),v(i,TOP)
    a0,b0,c0,d0=v(i,lo0,-thickness),v(j,lo1,-thickness),v(j,TOP,-thickness),v(i,TOP,-thickness)
    # Exterior is visibly monolithic; the collision follows the same front
    # plane. The segmented bends have matched vertices even below grade.
    for c0i,face_points in [
        ('bdb49f',(a,b,c,d)),('b2aa9b',(a0,d0,c0,b0)),
        ('a9a091',(a,a0,b0,b)),('c9c1b4',(d,c,c0,d0))]:
        skin(F,c0i,face_points);skin(T,'444444',face_points)
    if i==0:
        p=(a,d,d0,a0)
        skin(F,'b5aca2',p);skin(T,'444444',p)
    if i==len(lens)-1:
        p=(b,b0,c0,c)
        skin(F,'b2aaa1',p);skin(T,'444444',p)
def cornice(i):
    j=i+1
    # Silhouette band has a real beveled profile and shared miter ring.
    profile=[(.078,-.081),(.135,-.043),(.151,.025),(.111,.063),(.048,.091),(-.069,.089),(-.107,.019)]
    for k in range(len(profile)-1):
        u,y=profile[k];w,Y=profile[k+1]
        p=(v(i,y,u),v(j,y,u),v(j,Y,w),v(i,Y,w))
        skin(B,['aaa29b','c5baac','d1c6b7','ddd3c5','cec5b8','b2aa9c'][k],p)
    # Buried base line is a low keyed foundation, no surface ringing.
    for y0,y1,o,col in [(-.090,-.117,.02,'9f988c'),(-.117,-.158,.005,'b5ab9c')]:
        if min(bottom[i],bottom[j])>y1:continue
        skin(B,col,[v(i,y1,o),v(j,y1,o),v(j,y0,o),v(i,y0,o)])
def pockets(i):
    L=lens[i];wx=.732;hy=.354
    # Interlock each course. At a miter the unstamped seam is intentional
    # solid concrete, not mismatched pieces over the bend.
    for row,y in enumerate(np.arange(-.473,min(bottom[i],bottom[i+1]),-hy)):
        for u in np.arange(.370+wx*.5*(row%2),L-.26,wx):
            top=y+.352;bot=y-.352;lr=wx*.496
            if u-lr<.018 or u+lr>L-.018:continue
            if bot<bottom[i]+(bottom[i+1]-bottom[i])*u/L+.075:continue
            rail=[(u-lr,y),(u,bot),(u+lr,y),(u,top)]
            # Every pocket is elevated above the base to avoid z-fighting.
            # Individual cast surfaces are real wedge geometry, with a
            # non-overlapping dim inner plane above the structural face.
            profiles=[(1.0,.002),(.927,.036),(.817,.048),(.666,.009)]
            rings=[]
            for sc,d in profiles:rings.append([f(i,u+(x-u)*sc,y+(Y-y)*sc,d) for x,Y in rail])
            colors=[['bcb3a6','b0a699','c3bbaf','cfcbbe'],['d9cfc1','cfc5b8','e1d8cb','e4dbce'],['9a9188','ada196','aba199','c1b7ab']]
            rand=R.uniform(.91,1.075)
            for q in range(3):
                a,b=rings[q:q+2]
                for k in range(4):
                    j=(k+1)%4
                    skin(P,shade(colors[q][k],rand),[a[k],a[j],b[j],b[k]])
            skin(P,shade('c9bca6',rand),rings[-1])
def weep(i):
    for t in (.139,.309,.493,.682,.853):
        if lens[i]<3.0:break
        y=-1.16-1.65*t if i==1 else -2.38
        if y<min(bottom[i],bottom[i+1])+.19:continue
        u=lens[i]*t;z=f(i,u,y,.073);q=f(i,u,y,.088)
        tube(B,'918c83',z,q,.043,9)
        tube(B,'615d54',q,f(i,u,y,.089),.027,9)
def build():
    kit.ORIGIN=np.zeros(3);kit.ROT=np.eye(3);kit.groups.clear()
    for i in range(len(lens)):
        carcass(i);cornice(i);pockets(i);weep(i)
    dst=A/'CampusPoolWall.glb'
    kit.export(dst)
    raw=dst.read_bytes();n=struct.unpack_from('<I',raw,12)[0]
    j=json.loads(raw[20:20+n]);k=raw[20+n:]
    # Compatibility renderer: reveal both sides of cast facets, while all
    # physics is carried by the distinct non-rendered platform solid.
    for mat in j['materials']:mat['doubleSided']=True
    j['asset']['generator']='Bird White Island school: continuous pool platform'
    s=json.dumps(j,separators=(',',':')).encode();s+=b' '*(-len(s)%4)
    dst.write_bytes(struct.pack('<4sIII4s',b'glTF',2,20+len(s)+len(k),len(s),b'JSON')+s+k)
    (A/'campus_pool_wall.json').write_text(json.dumps({'top':TOP,'backing':thickness,'batter':slope,'chain':[i[:2] for i in chain],'bedrock':bottom.tolist(),'foot_xz':[[v(i,y)[0],v(i,y)[2]] for i,y in enumerate(bottom)],'upper_deck':.16,'nominal_pool_water':.022},indent=2)+'\n')
if __name__=='__main__':build()
