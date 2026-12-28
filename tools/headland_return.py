"""H mainland coastal walk. Reproducible from G + the fitted north-shore pine file.
Coordinates are authored metres; episode frames do not define island distances.
Run: SEAWALL_FIELD_MODULE=/absolute/path.so python3 -B tools/headland_return.py G_PROJECT NORTH_TREE_DIR /tmp/NEW
Do not bake over the input. The original wharfwest cut pier/embankment is retired
completely under the cave bay. The railway, cave and camp are not loop edges.
"""
import os,sys,json,numpy as np
from pathlib import Path
from seawall_surface import Field
from ground_sampler import GLB,grid,XS,ZS,sample_field
import struct
def save(mesh,patch,dest):
    # Repack only the affected views. Preserve metadata and all unaffected
    # accessors byte-for-byte, including the native collider and its normals.
    binary=bytearray()
    doc=mesh.doc
    data={}
    for key,arr in patch.items():
        acc=doc['accessors'][key]
        assert not acc.get('byteOffset',0)
        assert acc['bufferView'] not in data
        data[acc['bufferView']]=arr.tobytes()
        acc.update(count=len(arr),min=arr.min(0).tolist(),max=arr.max(0).tolist())
    for i,view in enumerate(doc['bufferViews']):
        lo=mesh.bin+view.get('byteOffset',0)
        piece=data[i] if i in data else mesh.raw[lo:lo+view['byteLength']]
        binary+=b'\0'*(-len(binary)%4)
        view.update(byteOffset=len(binary),byteLength=len(piece))
        binary+=piece
    binary+=b'\0'*(-len(binary)%4)
    doc['buffers'][0]['byteLength']=len(binary)
    s=json.dumps(doc,separators=(',',':')).encode()
    s+=b' '*(-len(s)%4)
    dest.write_bytes(struct.pack('<4sIII4s',b'glTF',2,len(s)+len(binary)+28,len(s),b'JSON')+s+struct.pack('<I4s',len(binary),b'BIN\0')+binary)
SRC=Path(sys.argv[1]).resolve(strict=True);NORTH=Path(sys.argv[2]).resolve(strict=True)
A=SRC/'assets/village';O=Path(sys.argv[3]).resolve()
assert Path('/tmp') in O.parents and O!=NORTH and O!=SRC
O.mkdir(exist_ok=True,parents=True)
def read(s,P=A):return json.loads((P/(s+'.json')).read_text())
def dump(k,obj):(O/(k+'.json')).write_text(json.dumps(obj,ensure_ascii=False,separators=(',',':'))+'\n')
def stat(q):return np.r_[0.,np.cumsum(np.linalg.norm(np.diff(q[:,::2],axis=0),axis=1))]
def smooth(a,b,v):
 t=np.clip((v-a)/(b-a),0.,1.)
 return t*t*(3-2*t)
def fade(a,b,v):return 1-smooth(a,b,v)
def xz(q):return q[:,[0,-1]]
def tidy(v):return np.round(v,5).tolist()
sea=read('coast_walk');t=read('terrain_contract');xwalk=read('woodlane')
old=sea['loop'][-1];assert old['key']=='wharfwest'
c=np.array(old['points']);s=stat(c);assert len(s)==1654
m=np.array(read('mountain_route')['centerline']);F=np.array(xwalk['forest']);R=np.array(t['ring_centerline_xyz']);W=np.array(t['trails']['WestRoad'])
R[xwalk['s']:xwalk['d']+1]=np.array(xwalk['lane'])[::-1]
a,b=136,450
sw=GLB(A/'Seawall.glb');finish=GLB(NORTH/'SeawallFinish.glb');gr=GLB(A/'ground.glb');mt=GLB(A/'MountainTrail.glb')
G=Field(A,'ground');native=Field(A,'ground MountainTrail')
S0=sw.read('Surf_wharfwest-col').reshape(-1,14,3);Y0=sw.read('Fill_wharfwest-col').reshape(-1,8,3)
def nearest(pos,carriage):
 # Equispaced samples along a smooth, short route. Keep queries bounded.
 ix=[];diff=[]
 for start in range(0,len(pos),720):
    q=pos[start:start+720]
    d=(q[:,0,None]-carriage[None,:,0])**2+(q[:,-1,None]-carriage[None,:,-1])**2
    j=d.argmin(1);ix.extend(j);diff.extend(np.sqrt(d[np.arange(len(q)),j]))
 return np.array(ix,dtype='i4'),np.array(diff)
def sweep(raw):
 # Smooth local changes of bearing and retain both ends exactly.
 q=np.array(raw,float);q=np.vstack([q[0]*2-q[1],q,q[-1]*2-q[-2]])
 pieces=[]
 for v0,v1,v2,v3 in zip(q,q[1:],q[2:],q[3:]):
    r=np.linspace(0.,1.,max(4,int(np.ceil(np.linalg.norm(v2-v1)*12.))),endpoint=False)[:,None]
    pieces.append(.5*(2*v1+r*(v2-v0+r*(2*v0-5*v1+4*v2-v3+r*(3*(v1-v2)-v0+v3)))))
 return np.vstack([*pieces,q[-2]])
# Shallow rise inland through the *existing* amphitheatre. Finish before the
# older trail turns onto the mountain. No branch enters the railway right of way.
end=124
raw=[c[a],[-163.23,2.216,191.94],[-165.26,2.586,187.93],[-166.36,3.21,183.72],
 [-166.68,3.82,180.14],[-168.49,4.57,176.39],[-170.92,5.35,173.63],[-172.18,6.13,170.48],[-172.56,6.78,167.41],
 [-174.24,7.63,164.62],[-178.15,8.37,162.37],[-181.48,9.14,160.75],[-184.52,9.83,158.42],[-185.92,10.68,155.45],
 [-186.81,11.67,151.93],[-189.46,12.72,149.03],[-191.87,13.91,146.1],[-192.80,15.20,142.69],
 [-193.63,16.53,138.63],[-193.43,16.99,136.68],[-192.35,17.24,134.73],m[end]]
line=sweep(raw);h=stat(line);back=sweep(list(c[a-12:a+1:3]))
dense=np.vstack([back[:-1],line]);position=stat(dense);position-=position[len(back)-1]
def tune(p,hill=False):
 initial=p.copy();x,y,z=p.T
 near=(x>-204)&(x<-151)&(z>121)&(z<205)
 it=np.where(near)[0];v=p[near]
 idx,d=nearest(v,dense);along=position[idx]
 w=fade(1.57,5.38+.54*np.sin(along*.19),d)*smooth(-9.,-.7,along)*fade(h[-1]-3.,h[-1]+1.,along)
 # Stop at the exact pre-existing mountain trail, not above or below it.
 mm,dm=nearest(v,m[:202])
 w*=smooth(1.77,3.97,dm)
 # Keep the mossy boulder and its adjacent hedge grounded, follow their west side.
 w*=smooth(.83,1.89,np.linalg.norm(xz(v)-[-191.64,136.95],axis=1))
 ia=np.maximum(idx-1,0); ib=np.minimum(idx+1,len(dense)-1)
 delta=xz(dense[ib])-xz(dense[ia]);along_delta=np.sum((xz(v)-xz(dense[idx]))*delta,axis=1)/np.maximum((delta*delta).sum(axis=1),1e-8)
 target=dense[idx,1]+along_delta*(dense[ib,1]-dense[ia,1])
 target=target+(.103*np.sin(v[:,0]*.91+v[:,2]*.33)+.056*np.sin(v[:,2]*1.24+v[:,0]*.11))*smooth(1.1,2.93,d)
 # Native support stays below the extra summit mesh. Away from that
 # compatible edge there is *only* the original terrain, not a floating deck.
 if not hill:
    target-=np.minimum(.172,np.maximum(0.,native(v)-G(v)))
 else:
    target-=np.minimum(.155,np.maximum(0.,G(v)-v[:,1]))
 # The coastal end of the trail meets the last remaining concrete section.
 # Clamp inland under the last few old paving rows and knit it up on approach.
 k=np.where(along<2.75)[0]
 station=(xz(v[k])-c[a,::2])@((c[a,::2]-c[a-1,::2])/np.linalg.norm(c[a,::2]-c[a-1,::2]))
 target[k]=np.minimum(target[k],c[a,1]-.038+.018*station+.022*np.maximum(0.,station-1.5))
 # Established slopes are sculpted directly. Preserve dormant below-sea samples
 # except where they must become the last two landward shoulders.
 y[it]=v[:,1]+w*(target-v[:,1])
 if not hill:
    # Ease the other end of the old wall to the orchard path, no concrete stump.
    ok=(x>-403)&(x<-381)&(z>119)&(z<144)
    u=c[b+1,::2]-c[b,::2];u=u/np.linalg.norm(u)
    xy=p[ok][:,::2]-c[b,::2];st=xy@u;ac=xy@np.array([-u[1],u[0]])
    keep=fade(1.42,4.2,abs(ac))*smooth(-8.4,-.8,st)*fade(.34,5.1,st)
    toe=c[b,1]-.061-.031*st-.173*np.maximum(-st-1.,0.)
    y[ok]=np.maximum(y[ok],y[ok]+(toe-y[ok])*keep)
 change=abs(p[:,1]-initial[:,1])>1e-6
 return change
def normpatch(g,key,p,changed):
 tr=g.read(key,'indices')
 at=np.unique(tr[changed[tr].any(1)])
 zone=np.zeros(len(p),bool);zone[at]=True
 adj=tr[zone[tr].any(1)]
 v=p[adj].astype(float);norm=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]);adj_norm=np.zeros_like(p,dtype=float)
 for j in range(3):np.add.at(adj_norm,adj[:,j],norm)
 out=g.read(key,'NORMAL');new=adj_norm[at]/np.maximum(np.linalg.norm(adj_norm[at],axis=1,keepdims=True),1e-8)
 orient=np.sign((new*out[at]).sum(1));orient[orient==0]=1
 # Surface winding, not local angle of deformation, defines the up direction.
 out[at]=new*np.sign(np.median(orient))
 print('terrain',key,'changed',sum(changed),'normals',len(at),'lowest normal.y',out[at,1].min())
def shaping():
 for g,key,offset in [(gr,'IslandGround-col',np.zeros(3)),(mt,'MountainEarth-col',np.array([-150.,0.,130.]))]:
    p=g.read(key).astype(float)+offset
    d=tune(p,g is mt)
    q=g.read(key);q[d]=p[d]-offset
    normpatch(g,key,p,d)
    # The overlay's fine stone paint must not stand in the air. Keep its own
    # physical support in the same place where the existing trail is unedited.
    if g is mt:
        for id_ in ('WornStone','WoodlandFringe'):
            v=g.read(id_).astype(float)+offset
            dd=tune(v,True);g.read(id_)[dd]=v[dd]-offset;print('trail paint',id_,sum(dd))
    g.save(O/g.file.name)
p00='Surf_wharfwest-col'
def cutting():
    # Each visible surface is also its physical mesh. Trim edges by original
    # row IDs, not bounds, so rear/ramp/collision cannot survive alone.
    patch={}
    for key,n in [('Surf_wharfwest-col',14),('Form_wharfwest',7),('Fill_wharfwest-col',8),('Rail_wharfwest-colonly',2),('RailRear_wharfwest-colonly',2)]:
        idx=sw.read(key,'indices');r=idx//n+(7 if 'Rail' in key else 0)
        keep=(r.max(1)<=a)|(r.min(1)>=b)
        assert not np.any((r.max(1)-r.min(1))>1)
        patch[sw.meshes[key]['indices']]=idx[keep].reshape(-1,1)
        print('retired',key,sum(~keep),'triangles')
    save(sw,patch,O/'Seawall.glb')
    # Retire matching hardware by the immutable original 118m batches.
    # _03 is kept at the west return only. Keep each rod/stone whole.
    patch={};gone=[]
    for key,mesh in finish.meshes.items():
        if '_wharfwest_' not in key:continue
        group,_,rank=key.split('_');j=int(rank)
        if j in [1,2]:
            gone.append(key);continue
        if j==3 and group=='Pine':
            assert len(finish.read(key))==11*96
            idx=finish.read(key,'indices')
            keep=idx.min(1)>=3*96
            assert np.all(idx[~keep]<3*96)
            patch[mesh['indices']]=idx[keep].reshape(-1,1)
            continue
        if j!=3 or group not in ('Pipes','Stone'):continue
        q=finish.read(key);idx=finish.read(key,'indices')
        component=np.arange(len(q))
        for uu,vv,ww in idx:
            while component[uu]!=uu:uu=component[uu]
            while component[vv]!=vv:vv=component[vv]
            while component[ww]!=ww:ww=component[ww]
            component[uu]=component[vv]=component[ww]=min(uu,vv,ww)
        for _ in range(18):component=component[component]
        centers=np.zeros_like(q);np.add.at(centers,component,q)
        ids,counts=np.unique(component,return_counts=True)
        centers[ids]/=counts[:,None]
        points=centers[component[idx[:,0]]]
        rr=nearest(points,c[397:551])[0]+397
        keep=rr>=b
        patch[mesh['indices']]=idx[keep].reshape(-1,1)
        print('trim component',key,sum(~keep))
    doc=finish.doc;nodes=doc['nodes'];scene=doc['scenes'][0]
    assert len(doc['scenes'])==1 and not any(r.get('children') for r in nodes)
    ids=[i for i,n in enumerate(nodes) if n['name'] not in gone]
    # Reindex retained nodes and mesh map; never expose removed surfaces to import.
    saved={}
    for i in ids:n=nodes[i];n['mesh']=saved.setdefault(n['mesh'],len(saved))
    doc['nodes']=[nodes[i]for i in ids];doc['meshes']=[doc['meshes'][i] for i in saved]
    scene['nodes']=list(range(len(ids)))
    # Leave old, unreferenced accessors only until saving. Native vertex/UV
    # data for retained batches are never rebuilt from quantized coordinates.
    save(finish,patch,O/'SeawallFinish.glb')
    check=GLB(O/'SeawallFinish.glb');assert not (set(gone)&set(check.meshes))
    brushes=read('shoreside',NORTH)
    old_poles=brushes['poles'];brushes['poles']=[r for r in old_poles if not (-368<r[0]<-174 and r[2]>122)]
    assert len(brushes['poles'])==len(old_poles)-6
    shrub=np.array(brushes['sprays'])
    ss=nearest(shrub[:,:3],c[:575])
    delrow=(ss[0]>a)&(ss[0]<b)&(ss[1]<22.)
    print('brush coverage',shrub[delrow,:3].min(0),shrub[delrow,:3].max(0))
    # 7 leaf sprays for each of the 39 removed pine trunks. The retained
    # west-orchard trunks and crowns finish as whole trees together.
    pine=np.r_[4646:4744,4800:4954,5087:5108]
    assert delrow[pine].all() and not delrow[5108:5164].any()
    print('linked pine crowns',len(pine),'retained west crowns',8*7)
    brushes['sprays']=shrub[~delrow].tolist()
    dump('shoreside',brushes)
    print('removed',len(gone),'dressing batches, 6 poles and',delrow.sum(),'sprays')
def smallpath(q,step=.43):
    z=stat(q);t=np.linspace(0.,z[-1],int(np.ceil(z[-1]/step))+1)
    return np.stack([np.interp(t,z,row)for row in q.T],axis=-1)
def dry():
    bare=Field(O,'ground MountainTrail')
    all_=Field(O,'ground MountainTrail Seawall')
    now=np.array(line); now[:,1]=all_(line)
    grad=np.diff(now[:,1])/np.diff(h)
    for i in range(0,len(h),80):
        j=i+np.argmax(np.abs(grad[i:i+80]));print('contour', round(h[j],2),now[j].round(2),'old',native(line[j]).round(2) if hasattr(native(line[j]),'round')else round(native(line[j]),2),'max',round(grad[j],3))
    print('joins',now[0],now[-1],m[end])
    print('old ground over deck',round(float(np.max(bare(S0[:a+1].reshape(-1,3))-S0[:a+1,:,1].ravel())),4))
    spur=sea['spurs'].pop(0)
    assert spur['key']=='orchards'
    def mark(tag,title,p,degree=1.45,reused=True):
        return dict(key=tag,name=title,old=reused,width=degree,length=round(stat(p)[-1],3),points=tidy(p))
    chosen=[mark('wharfwest','岬角西岸 · 步道转林口',c[:a+1],3.045,False),
     mark('headland_bank','顺山坳上行',smallpath(now),1.59,False),
     mark('old_slope','原林间山径',smallpath(m[:end+1][::-1]),2.9),
     mark('forestpass_walk','林间公用步道 · 不进旧轨',F[96:],1.68),
     mark('courtyard_west','山脚西巷',R[375:412],2.31),
     mark('naruse_orchard','西村至果园',W[:109],1.91),
     spur,mark('homecoast','西湾 · 西外岬 · 北岸旧堤西口',np.vstack([np.array(spur['points'][-1]),c[452:]]),3.045,False)]
    print('join gaps',[(r['key'],np.linalg.norm(np.asarray(r['points'][-1])-np.array(t1['points'][0])).round(3))for r,t1 in zip(chosen,chosen[1:])])
    sea['loop']=sea['loop'][:-1]+chosen
    print('old retired road',s[b]-s[a],'new return',sum(r['length']for r in chosen[1:-1]),'new circuit',sum(stat(np.array(q['points']))[-1]for q in sea['loop']))
    dump('coast_walk',sea)
    dump('headland_return',dict(previous=[a,b],retired_m=round(s[b]-s[a],4),poles=6,names=[q['key'] for q in chosen],approach=tidy(smallpath(now)),exit=tidy(c[452]),note='Terrain design only. Follows mainland walking land. No plotted rail shortcut, cave, ship or water in this circuit.'))
def brush():
    # Preserve the moss outcrop and the trees on that bend. Retire only
    # complete sprays/tufts of former hedgerow across this one-foot entrance.
    mg=GLB(A/'MountainGrove.glb');patch={}
    for key in ('HedgeSprays','LayeredHedge','SwordGrass'):
        v=mg.read(key)+[-146.,0.,130.]
        ii=mg.read(key,'indices')
        cull=(v[:,0]>-196.)&(v[:,0]<-190.2)&(v[:,2]>132.)&(v[:,2]<138.)&(v[:,1]<18.7)
        sel=np.where(cull)[0]
        near=nearest(v[sel],line)[1]<1.14
        cull[sel]=near
        while True:
            old=sum(cull)
            cull[ii[cull[ii].any(axis=1)]]=True
            if sum(cull)==old:break
        assert cull.sum()<=3100 and not np.any(cull&((v[:,2]>139.7)|(v[:,2]<130.)|(v[:,1]>19.9)))
        patch[mg.meshes[key]['indices']]=ii[~cull[ii].any(1)].reshape(-1,1)
        print('hedge return',key,'fully retired triangles',int(cull[ii].all(1).sum()))
    save(mg,patch,O/'MountainGrove.glb')
def pigment():
    # 10 samples per metre, world space on BOTH sides of the old terrain border.
    # R is the path wear; G gently ties hue at a wider shoulder. No overlaid
    # floating mesh and absolutely no height data in either brush channel.
    gridp=np.stack(np.meshgrid(np.linspace(-202,-152,501),np.linspace(122,204,821)),axis=-1)
    flat=gridp.reshape(-1,2);mask=np.zeros((len(flat),2),np.uint8)
    for i in range(len(raw)-1):
        lo=np.minimum(raw[i],raw[i+1])[::2]-7.2;hi=np.maximum(raw[i],raw[i+1])[::2]+7.2
        hit=np.where(((flat>=lo)&(flat<=hi)).all(1))[0]
        anchor=np.argmin(np.sum((line-np.array(raw[i]))**2,1))
        q=line[max(0,anchor-30):anchor+107]
        ix,span=nearest(flat[hit],q);s0=h[max(0,anchor-30)+ix]
        asym=np.sin(.911*s0+1.58)*.045+.035*np.sin(s0*.72)+.07*np.sin(.209*s0)
        footprint=fade(.235+asym,1.027+asym,span)*fade(h[-1]-1.12,h[-1]+.29,s0+span)
        verge=fade(1.01,5.38,span)*fade(h[-1]-1.63,h[-1]+.85,s0+span)
        g=np.stack([footprint,verge],-1)
        mask[hit]=np.maximum(mask[hit],np.rint(g*255).astype(np.uint8))
    mask.tofile(O/'headland_wear.dat')
def knolls():
    # Two angular legacy boulders had no collider: head-on walking passed
    # straight through the first. Preserve the stones as partly buried lateral
    # outcrops rather than let a physics-only test conceal the problem.
    natural=Field(O,'ground MountainTrail')
    g=GLB(A/'AnimeTerrainDressing.glb');key='Stonework'
    V=g.read(key);ii=g.read(key,'indices');ids=np.unique(V.round(4),axis=0,return_inverse=True)[1]
    for seed,x0,z0,sx,sy,sz in [(735,-196.16,141.18,.426,.41,.442),(830,-184.50,149.17,.49,.56,.58)]:
        use=np.zeros(len(V),bool);use[ii[seed]]=True
        while True:
            old=use.sum();use=np.isin(ids,np.unique(ids[use]));use[ii[use[ii].any(1)]]=True
            if use.sum()==old:break
        assert use.sum()==63 and np.sum(use[ii].any(1))==33
        q=V[use];pivot=(q.min(0)+q.max(0))*.5
        w=(q-pivot)*[sx,sy,sz]+[x0,0.,z0]
        # Bury the apron and follow the slope at the outcrop, without a
        # floating edge on the uphill side or in the road's clearance.
        loc=natural(w);w[:,1]+=loc-.061
        V[use]=w
        _,distance=nearest(w,line)
        tr=ii[use[ii].all(1)];tri=V[tr];fn=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
        n=np.zeros_like(V)
        for j in range(3):np.add.at(n,tr[:,j],fn)
        n=n[use];surface=g.read(key,'NORMAL');n/=np.maximum(np.linalg.norm(n,axis=1)[:,None],1e-8)
        surface[use]=n*np.sign(np.median((n*surface[use]).sum(1)))
        assert distance.min()>=1.19
        print('outcrop',seed,'recess',float((w[:,1]-loc).min()),'minimum stone vertex to walked center',float(distance.min()))
    g.save(O/'AnimeTerrainDressing.glb')
if __name__=='__main__':shaping();cutting();brush();pigment();knolls();dry()
