"""B14. Rebuild just the keeper's sea wall, grassy yard and approach edge.
Run: python tools/build_cape_landing.py --base /path/to/preview --out /path/to/staging.
No Blender, no video textures, no rerun of CapeWorks, no global terrain rebuild.
"""
from pathlib import Path
from math import cos,sin,pi,hypot
import argparse,json,random,sys
import numpy as np
a=argparse.ArgumentParser()
a.add_argument('--base',type=Path,required=True)
a.add_argument('--out',type=Path,required=True)
opt=a.parse_args(); src=opt.base/'assets/village'; dest=opt.out/'assets/village'
dest.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(opt.base/'tools'))
from ground_sampler import GLB,grid,XS,ZS,sample_field
from build_lane_grade import Meshes
ground=GLB(src/'ground.glb')
field=grid(ground.read('IslandGround-col'))
def height(x,z):return sample_field(field,XS,ZS,x,z)
cfg=json.loads((src/'terrain_contract.json').read_text())
path=np.array(cfg['lighthouse_spur_xyz'])
m=Meshes(); rng=random.Random(141230)
def ease(x):x=max(0.,min(1.,x));return x*x*(3.-2.*x)
def unit(p):return p/np.linalg.norm(p)
def p3(p,y):return np.array([p[0],y,p[1]])
def flt(a):return np.asarray(a,dtype=float)
def strip(name,rows,uv,base=(.5,.5,.5),reverse=False):
    v=np.array(rows);u=np.array(uv)
    faces=[]; n,k=v.shape[:2]
    for i in range(n-1):
        for j in range(k-1):
            a=i*k+j; b=a+k; d=a+1;c=b+1
            faces.extend([(a,d,c),(a,c,b)])
    f=np.array(faces)
    if reverse:f=f[:,::-1]
    m.add(name,v,f,np.tile(base,(n*k,1)),u)
# Right angle is replaced with two tangent runs and a quarter-circle;
# the outer face shares all its stations with the physical barrier.
def masonry():
    z0=317.0;z1=325.67; r=3.64
    path=[]; n=[]
    for z in np.linspace(z0,z1,39):
        u=(z-z0)/(z1-z0)
        x=-55.98-2.01*(1.-u)**3.12
        path.append([x,z]);n.append([1.,0.])
    cx=path[-1][0]-r
    for t in np.linspace(0.,pi/2,33)[1:]:
        path.append([cx+r*cos(t),z1+r*sin(t)]);n.append([cos(t),sin(t)])
    for x in np.linspace(cx,-73.,41)[1:]:
        path.append([x,z1+r]);n.append([0.,1.])
    path=flt(path); n=flt(n)
    lens=np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]
    lawn=[];low=[]; body=[];cap=[];sill=[];collision=[]
    uv_low=[];uv_body=[];uv_cap=[];uv_sill=[];uv_col=[];uv_lawn=[]
    # Front batter and stone coping return to the existing grade. At the
    # inland end of the sweep the old weathered slope remains uncovered.
    for i,(s,o,out) in enumerate(zip(lens,path,n)):
        width=.29 + 2.48*ease(s/3.55)
        # A narrower batter by the far shore where the soil already rises.
        width*=1.-.32*ease((s-12.)/3.1)
        def post(d,y):return p3(o+out*d,y)
        # The tapered section is anchored below native soil, never a flat
        # vertical card. Continuous UV distance is measured along its arc.
        low.append([post(.265+width,-.24),post(.265,4.00)])
        uv_low.append([[s,-.24],[s,4.]])
        body.append([post(.226,4.082),post(.226,5.269)])
        uv_body.append([[s,4.082],[s,5.269]])
        cap.append([post(.226,5.251),post(.279,5.274),post(.279,5.391),post(.258,5.407),post(-.258,5.407),post(-.279,5.391),post(-.279,5.274),post(-.218,5.251)])
        uv_cap.append([[s,v] for v in [0,.048,.165,.182,.698,.715,.833,.89]])
        sill.append([post(.262,3.975),post(.292,3.994),post(.292,4.091),post(.226,4.104)])
        uv_sill.append([[s,v] for v in (0.,.032,.13,.19)])
        # The grassy terrace is part of the physical shell, on grade from
        # x=-58.05 outward. It never bridges across the slip or the spur.
        inside=post(-.219,4.494)
        edge=post(-.219,5.27)
        # Fan lies 6 mm beneath old grade and appears only over the gap.
        lawn.append([inside,p3(flt([-60.23,323.91]),4.494)])
        uv_lawn.append([[o[0],o[1]],[-60.23,323.91]])
        collision.append([low[-1][0],post(.291,4.),post(.277,5.405),post(-.277,5.405),inside])
        uv_col.append([[s,0],[s,4.],[s,5.3],[s,5.4],[s,4.49]])
    strip('LandingBatter',low,uv_low)
    strip('LandingBaseline',sill,uv_sill)
    strip('LandingCoping',cap,uv_cap)
    strip('LandingSeawall',body,uv_body)
    inner=[ [v[0],p3(v[0][::2],5.277)] for v in lawn ]
    strip('LandingCourtyard',inner,uv_body,reverse=True)
    strip('LandingBarrier-colonly',collision,uv_col)
    # End faces seal all layers; no void at the two end stations.
    end=[];ff=[];uv=[]
    for j in [0,-1]:
        s=len(end);o=path[j]
        out=n[j]; edge=p3(o-.22*out,-.24)
        poly=[edge,*collision[j][:-1],p3(o-.277*out,4.494)]
        end.extend(poly);uv.extend([[np.dot(v[::2]-o,out),v[1]] for v in poly])
        for k in range(1,len(poly)-1):
            tri=[s,s+k,s+k+1]
            # first end of wall points to -Z; last end points to -X
            ff.append(tri[::-1] if j==0 else tri)
    m.add('LandingClosures',end,ff,np.tile([.5,.5,.5],(len(end),1)),uv)
    m.add('LandingClosures-colonly',end,ff,np.tile([.5,.5,.5],(len(end),1)),uv)
    c=np.array(lawn)[:,0]; ci=np.vstack([c,lawn[0][1]])
    f=np.array([(len(c),j+1,j) for j in range(len(c)-1)])
    # Collapse the inland portion under original turf. The seam is a
    # downward change of 6 mm, with neither step up nor guard interruption.
    m.add('KeeperGreen-col',ci,f,np.tile([.5,.5,.5],(len(ci),1)),ci[:,::2])
    print('wall arc m',round(lens[-1],3),'toe',np.min(low,axis=(0,1)),np.max(low,axis=(0,1)))
    return lawn,path,n
lawn,wpts,wdirs=masonry()

# Black-grey front boulders are removed by whole boulders (not triangles)
# together with their own secondary sprays. Keep the western shore, strand
# down-ramp, knoll and all original lighthouse trees unedited.
def offshore():
    old=GLB(src/'CapeForest.glb')
    v=old.read('Stone_Cape')
    idx=old.read('Stone_Cape','indices')
    cap=v[idx[4::5,1]]
    cuts=np.r_[0,np.where(np.any(np.diff(cap,axis=0)!=0,axis=1))[0]+1,len(cap)]
    assert np.isin(np.diff(cuts),[5,6,7,8]).all()
    chosen=[];skip=0
    for i,j in zip(cuts,cuts[1:]):
        t=idx[i*5:j*5]; verts=v[t].reshape(-1,3); x,y,z=verts.mean(0)
        if x>-61.15 and 316.<z<332.8 and (verts[:,1].max()>1.48 or x<-53.45):
            skip+=1
        else:chosen.append(t)
    print('boulders removed',skip,'retained',len(chosen))
    # Rewrite the selected surface, keeping all other buffer views byte
    # identical. This avoids changes to original ramp support or blade normals.
    if skip:
        chosen=np.vstack(chosen)
        fi=old.meshes['Stone_Cape']['indices']; acc=old.doc['accessors'][fi]
        old.read('Stone_Cape','indices')[:len(chosen)]=chosen
        acc['count']=chosen.size;acc['min']=[int(chosen.min())];acc['max']=[int(chosen.max())]
        raw=bytes(old.raw[old.bin:]); encoded=json.dumps(old.doc,separators=(',',':')).encode()
        import struct
        encoded+=b' '*((-len(encoded))%4)
        head=struct.pack('<4sIII4s',b'glTF',2,len(encoded)+len(raw)+28,len(encoded),b'JSON')
        (dest/'CapeForest.glb').write_bytes(head+encoded+struct.pack('<I4s',len(raw),b'BIN\0')+raw)
    elif src!=dest:(dest/'CapeForest.glb').write_bytes((src/'CapeForest.glb').read_bytes())
    sprays=json.loads((src/'cape_sprays.json').read_text())
    keep=[r for r in sprays if not (r[0]>-61.15 and 316.<r[2]<332.8 and r[1]<5.47)]
    print('sprays removed',len(sprays)-len(keep))
    (dest/'cape_sprays.json').write_text(json.dumps(keep,separators=(',',':'))+'\n')
offshore()
# A rust-spotted inverted hoop, outside of the tread and close to
# the last protective segment, not a barrier across the route.
def hoop():
    rail=flt([[-58.39,315.98],[-58.16,316.83]])
    y=4.5
    vec=unit(rail[1]-rail[0]); side=np.array([-vec[1],0.,vec[0]])
    stations=[(0.,-.18),(0.,.21),(0.,.405)]
    for t in np.linspace(0.,pi/2,7)[1:]:stations.append((.102*(1-cos(t)),.405+.102*sin(t)))
    stations.extend([(.22,.507),(.32,.507),(.53,.507),(.675,.507)])
    length=np.linalg.norm(rail[1]-rail[0])
    for t in np.linspace(pi/2,0.,7):stations.append((length-.102+.102*cos(t),.405+.102*sin(t)))
    stations.extend([(length,.29),(length,-.18)])
    stations=flt(stations); centres=flt([p3(rail[0]+vec*t,y+h) for t,h in stations])
    section=[];uv=[]
    for i,o in enumerate(centres):
        forward=unit(centres[min(i+1,len(centres)-1)]-centres[max(0,i-1)])
        right=np.cross(side,forward)
        section.append([o+.024*(cos(t)*side+sin(t)*right) for t in np.linspace(0.,pi*2,10)])
        uv.append([[i/len(centres),k/9.] for k in range(10)])
    strip('SaltHoop',section,uv,reverse=True)
    strip('SaltHoop-colonly',section,uv,reverse=True)
hoop()
def verge():
    pts=[]; faces=[];rgb=[]; uv=[]
    line=path[458:,::2]; s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(line,axis=0),axis=1))]
    def grass(x,z,w,h):
        g=float(height(x,z))
        if not np.isfinite(g) or g<2.9:return
        for _ in range(rng.randrange(4,8)):
            theta=rng.random()*2*pi;v=flt([cos(theta),sin(theta)])
            o=flt([x,z])+v*rng.uniform(0.,.08)
            W=w*rng.uniform(.5,1.35); H=h*rng.uniform(.58,1.15)
            ortho=np.array([v[1],0.,-v[0]])*W*.067
            q=p3(o,g-.044)
            b=q+p3(v*W*.29,H*.63)
            tip=q+p3(v*W*.82,H)
            j=len(pts); pts.extend([q-ortho,q+ortho,b+ortho*.46,b-ortho*.46,tip])
            faces.extend([[j,j+2,j+1],[j,j+3,j+2],[j+3,j+4,j+2]])
            t=rng.random(); shade=flt([.19+.12*t,.34+.12*t,.057+.052*t])
            rgb.extend([shade*.52,shade*.52,shade,shade,shade*1.14])
            uv.extend([(0.,0.),(1.,0.),(1.,.6),(0.,.6),(.52,1.)])
    for j in range(315):
        k=rng.uniform(.3,s[-1]-.15)
        r=int(s.searchsorted(k)-1); t=(k-s[r])/(s[r+1]-s[r])
        p=line[r]+t*(line[r+1]-line[r]);forward=unit(line[r+1]-line[r])
        n=flt([forward[1],-forward[0]])
        sign=1 if j%2 else -1
        offset=rng.uniform(.76 if k>3.8 else 1.08,1.33 if sign>0 else 2.3)
        p=p+n*offset*sign
        if np.linalg.norm(p-[-59.94,317.7])<.36 or p[1]>317.45:continue
        grass(*p,rng.uniform(.074,.25),rng.uniform(.075,.28))
    m.add('BentSward',pts,faces,rgb,uv)
verge()
# First exposed strata by the split are the island's own triangles;
# no traffic surface is rebuilt or widened. Sand-to-soil face only.
def chalk():
    v=ground.read('IslandGround-col')
    i=ground.read('IslandGround-col','indices')
    want=(v[:,0]>-60.)&(v[:,0]<-49.5)&(v[:,2]>307.8)&(v[:,2]<321.1)
    ids=i[want[i].any(1)]
    take=np.unique(ids)
    local=v[take].copy()
    local[:,1]+=.008
    ids=np.searchsorted(take,ids)
    m.add('WeatheredBank',local,ids,np.tile([.5,.5,.5],(len(local),1)),local[:,::2])
def sign():
    # A small plain, dark plate above the lintel. No invented inscription.
    vertices=[];faces=[]
    x=-62.59;z=319.865
    for depth in [0.,-.027]:
        for dx,h in [(-.201,-.068),(-.201,.068),(.201,.068),(.201,-.068)]:
            vertices.append([x+dx,6.992+h,z+depth])
    for a,b,c,d in [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:
        faces.extend([(a,b,c),(a,c,d)])
    m.add('KeeperSign',vertices,faces,np.tile([.5,.5,.5],(len(vertices),1)),np.array(vertices)[:,:2])
chalk()
sign()
m.save(dest/'CapeLanding.glb')
