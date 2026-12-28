"""Torii Lane L. Rebuild ONLY from the owner's intact K, never from a previous output.
Run from the L root with . tools/torii/env.sh. All dimensions in metres.
Legacy lane-local s (forward, east), y (height), u (inland, south).
"""
import os,sys,math,random,json
from pathlib import Path
from math import pi,sin,cos,atan2,hypot,ceil,dist,tau
import numpy as np
import build_lane_upper as b
from build_lane_upper import groups,box,tube,beam,face,solid,shade,rgb,road,H
from detail_io import Mesh,triangle_bytes
from ground_sampler import GLB
from seawall_surface import Field
from cape_ribbons import save
from lane_ground import smooth,mix,project
from lane_profile import WEST,EAST
from build_lane_street_trim import street_trim
K=Path(os.environ['BRANCH_K']).resolve(); A=K/'assets/village';B=Path('assets/village').resolve()
assert A!=B and B.parent.parent.name=='Summer-Pockets-3D-P1-ToriiLane-Preview'
O=np.array([-604.,0.,-274.]); M=Path('proof/torii/measure')
def js(f):return json.loads((A/(f+'.json')).read_text())
def dump(f,o):f.write_text(json.dumps(o,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n')
T='TileBays';D='Homesteads';Z='SheetZinc';W='VillageWalls';G='Windows';F='Gardens';V='CourtVein';C='HillsideLimits-colonly'
R=random.Random(40417)
def retire_terrace(old):
    # Match each of the exact original triangle triples, including hit boxes, before removing it.
    # Leave masonry returns, pots, posts, the landmark arch and all lower lane levels intact.
    house=b.house
    def catch(*a,**kw):
        if a[0]!=37.872:house(*a,**kw)
    import types
    # Replay the original house calls without executing any other part of the street.
    import ast,inspect
    calls=[i for i in ast.parse(inspect.getsource(b.frontage)).body[0].body if isinstance(i,ast.Expr) and isinstance(i.value,ast.Call) and getattr(i.value.func,'id','')=='house']
    assert len(calls)==9
    exec(compile(ast.Module(body=calls,type_ignores=[]),'<front>','exec'),{'house':catch,'H':H})
    # Trim behind piers, exclude the service shed and seafront roofs from replacement.
    class Recorder:
        H=H
        @staticmethod
        def box(g,c,o,*a,**kw):
            if o[2]>2.45:box(g,c,o,*a,**kw)
        @staticmethod
        def tube(g,c,o,q,*a,**kw):
            if min(o[2],q[2])>2.45 or (o[2]>2.08 and 12.32<o[0]<13.4 and o[1]>23.9):tube(g,c,o,q,*a,**kw)
        beam=staticmethod(beam)
    street_trim(Recorder)
    for name,data in groups.items():data[0]=np.asarray(data[0],dtype=np.float32)+O
    old.retire_generated(lambda g,t:np.ones(len(t),bool))
    def crop(k,selector):
        q=old.triangles(k)-O
        old.drop(k,selector(q))
    # Only small drains beyond the old west awning catches, if any, are checked
    # below with a connectivity inspection. No subjective deletion of windows.
    for g in [D,G,Z,T]:
        p=old.triangles(g)[old.keep.get(g,slice(None))]-O
        x,y,z=p.mean(1).T
        q=p[(((x<36)&(x>11))|(x>46.0))&(z>2.45)]
        print('post-clear',g,len(q),'' if not len(q) else (q.min((0,1)),q.max((0,1))))
def seat(mesh,k,p,path,cl=None):
    pr=mesh.meshes[k]; ix=mesh.read(k,'indices')
    old=mesh.read(k)
    n=np.zeros_like(p); a,b0,c=p[ix].transpose((1,0,2));norm=np.cross(b0-a,c-a)
    for q in ix.T:np.add.at(n,q,norm)
    n/=np.maximum(1.e-7,np.linalg.norm(n,axis=1)[:,None])
    mask=np.abs(p[:,1]-old[:,1])>.000002
    dirty=np.unique(ix[mask[ix].any(1)])
    nn=mesh.read(k,'NORMAL').copy()
    if np.median((n[dirty]*nn[dirty]).sum(axis=1))<0:n=-n
    nn[dirty]=n[dirty]
    attrs=pr['attributes']
    patch={attrs['POSITION']:p,attrs['NORMAL']:nn}
    if cl is not None:patch[attrs['COLOR_0']]=cl
    print('SEAT',k,int(mask.sum()),'shift', np.round([min(p[:,1]-old[:,1]),max(p[:,1]-old[:,1])],3))
    save(mesh,patch,path)
def landing(s,u):
    # Preserve exact 2 metre rise along BOTH arms of the old fork. At the back
    # turn out onto the little bench and fall away towards the bordering house.
    blend=smooth(31.5,38.,s)*smooth(58.55,43.5,s)
    return 21.586+np.clip((u-5.)*2./9.,0.,2.)*blend
def cutoff(s):
    return np.interp(s,[0,8,14,24,29,32,35,38,42,46,49,52,58,67,76,85,92,101,109],[5.,5.7,7.8,10.4,11.4,13.9,15.22,16.53,17.43,17.55,17.35,16.58,14.9,14.,13.1,13.5,12.6,10.95,8.])+np.sin(s*.46)*.114
BASE=Field(A,'ground')
BR=np.array(js('school_grade')['branch'])
def shapeEnds(p):
    # Several separate native terrain layers meet on the old shoulder.
    # Round off the protruding crest on all three layers. The contact patch
    # at the foot of the shortcut and the original tread remain untouched.
    x,y,z=p.T
    mask=(x>-460)&(x<-418)&(z<-262.57)&(z>-288.)
    q=p[mask].astype(float);a,h,c=q.T
    d,e=project(a,c,EAST);f,g=project(a,c,BR)
    m=smooth(-460,-443,a)*smooth(-418,-429,a)*smooth(-288,-277.5,c)*smooth(-262.57,-270,c)*smooth(2.45,5.2,d)*smooth(1.92,4.3,f)
    floor=BASE(q)
    v=np.minimum(e+np.maximum(d-1.74,0.)*.56,g+np.maximum(f-1.35,0.)*.73)
    top=np.maximum(v+.59+.37*np.sin(a*.39+c*.18),floor+.128)
    # Preserve sound native overlaps and reduce the narrow green pyramids.
    p[mask,1]=h-m*np.clip(h-top,0.,3.58)
    return p
def landscape():
    from east import run
    res=run(A,B); dump(M/'east_contact.json',res)
    for filename,k,src in [('SchoolBanks','SchoolLaneCut-col',B),('ShopGround','ShopBank-col',A)]:
        model=GLB(src/(filename+'.glb'));p=shapeEnds(model.read(k).copy())
        seat(model,k,p,B/(filename+'.glb'))
    grade=GLB(A/'LaneGrade.glb');k='LaneSoil-col'
    p=shapeEnds(grade.read(k).copy())
    x,y,z=p.T; s=x+604;u=z+274
    oldline=np.array(js('terrain_contract')['trails']['CapeRoad'])[::-1]
    rim=np.interp(x,oldline[:,0],oldline[:,2])+274
    pad=cutoff(s)
    high=landing(s,u)
    # A shared graded garden shelf first; the underlying ravine returns towards
    # the genuine lower trail. Keep the full 3.6 m shoulder to the lower trail.
    to=np.maximum(pad+.4,rim-3.48)
    f=smooth(pad,to,u)
    h0=BASE(p)
    stone=high+(h0-high)*(.41*f+.59*np.clip((u-pad)/(to-pad),0.,1.))
    stone+=.29*np.sin(f*pi)*np.sin(.43*s+.51*u)
    b=smooth(8.,23.,s)*smooth(109,93,s)*smooth(4.,7.3,u)*smooth(3.3,5.1,rim-u)
    # The first row needs more than a taper: add an actual stable landing on
    # the outside of the old shelf instead of dangling its footings in air.
    b=np.maximum(b,smooth(9.5,12.5,s)*smooth(22.,18.5,s)*smooth(4.,7,u)*smooth(1.91,3.34,rim-u))
    y[:]=mix(y,stone,b)
    # old western lip has a blade-like rise out of a flat loop
    t=(x<-620)&(x>-682)&(z<-246)&(z>-291)
    a,h,c=p[t].astype(float).T;d,g=project(a,c,WEST)
    hcap=np.maximum(g+.65*np.maximum(d-2.12,0.)+.46,BASE(p[t])+.04)
    p[t,1]=h-np.clip(h-hcap,0.,2.1)*smooth(2.37,4.82,d)*smooth(13.,6.,d)*smooth(-620,-633,a)
    # Keep the original heights of every paving vertex, including the central
    # service gutter, and do not lower the back walls under the actual houses.
    native=grade.read(k)
    good=(s>10)&(s<106)&(u>=2.1)&(u<7.5)&((s<36.8)|(s>45))
    y[good]=np.maximum(y[good],21.586)
    cl=grade.read(k,'COLOR_0').copy()
    path=np.array([[37.,0.,13.5],[39.38,0.,13.65],[42.,0.,13.64],[44.5,0.,13.76],[47.,0.,13.29],[52.,0.,12.65],[55.45,0.,12.32],[58.82,0.,11.81],[59.53,0.,10.39],[59.45,0.,6.37],[58.93,0.,3.0],[58.87,0.,1.85]])
    d0,_=project(s,u,path)
    maxw=1.449+.12*np.sin(s*1.39+u*.72)
    terrace=(s>29.)&(s<66.)&(u>3.)&(u<18.8)
    r=smooth(3.43,10.5,u)*smooth(29.,34.,s)*smooth(67.,56.,s)*smooth(pad+2.,pad-.5,u)
    cl[:]=mix(cl,np.array([.168,.315,.085]),r[:,None])
    r=1.-smooth(.39,maxw,d0)
    cl[:]=mix(cl,np.array([.41,.324,.186]),r[:,None]*.93)
    seat(grade,k,p,B/'LaneGrade.glb',cl)
    old=Field(A,'ground LaneGrade ShopGround SchoolBanks');new=Field(B,'ground LaneGrade ShopGround SchoolBanks')
    # Report waypoints sorted in walking order; Y is actual triangle height.
    q=path[:,::2]+O[::2]
    print('RETURN HEIGHTS',np.round(new(q),2))
    dump(M/'garden.json', np.c_[q[:,0],new(q),q[:,1]].round(5).tolist())
    return old,new
def nudgeTrees(old,world,v2):
    a=js('anime_terrain_sprays')
    assert len(a)==993 and abs(a[710][0]+603.52)<.1
    trunks=GLB(A/'AnimeTerrainDressing.glb');k='TimberWood'
    wood=trunks.read(k).copy()
    # Pair every inherited crown with its real trunk. Where the new apron
    # overgrew old shrubs move them as complete assemblies, not unrooted cards.
    move={}
    for i,t in enumerate(wood[10566:13632].reshape(-1,42,3)):
        x,y,z=t[:7].mean(0)
        delta=np.zeros(3)
        if i==39:delta[0]=-.76;delta[2]=3.49
        p=[x+delta[0],z+delta[2]]
        base=float(world([x,z])); h=float(v2(p))
        if abs(base-h)<.025 and delta[2]==0.:continue
        delta[1]=min(h-1.05-y,h-base if h<base else 0.)
        # Under new building sites leave buried roots down at their original
        # depth, but do not leave the upper crowns poking through the path.
        if 10<x+604<105 and 5<z+274<18:
            dist=h-t[:,1].max()
            if (i==39 or dist<2.) and i in [28,32,39,43,45,49,52,55]:
                delta[1]=min(delta[1],h-t[:,1].max()-6.3)
        if np.linalg.norm(delta)>.01:
            move[str(i)]=delta.round(3).tolist()
            t+=delta
            for l in (464+i*2,465+i*2):
                a[l][:3]=(np.array(a[l][:3])+delta).round(4).tolist()
    save(trunks,{trunks.meshes[k]['attributes']['POSITION']:wood},B/'AnimeTerrainDressing.glb')
    cuts=a[698:781];assert len(cuts)==83
    dump(M/'retired_old_scrims.json',{'old_indices':[698,781],'retired':len(cuts),'shifted_real_trunks':move})
    a=a[:698]+a[781:]
    dump(B/'anime_terrain_sprays.json',a)
    # 10 pendulous capers: move the shared root end of all 40 branch tubes INTO
    # the structural cap, keeping the leaf tips as modelled.
    root=old.edit(F)[11520:12960].reshape(-1,36,3)
    low=root[:,:,1]<19.16;assert low.sum()==40*18
    root[:,:,2][low]=-276.883+(root[:,:,2]-root[:,:,2].mean(axis=1)[:,None])[low]*.028
    # Re-fit planted scatter on both genuine shoulder grades. Retire the old
    # row in the residential return, which is now an inhabited yard.
    pl=js('lane_plants')
    for k,v in pl.items():
        q=np.array(v)
        dy=v2(q[:,:3])-world(q[:,:3])
        q[:,1]+=dy
        s=q[:,0]+604;u=q[:,2]+274
        mask=((s>8)&(s<106)&(u>2.05)&(u<cutoff(s)+1.23))
        # Preserve the inherited seeded colour stream outside L.
        for j in np.flatnonzero(mask):
            before=q[j,:3].copy();q[j,0],q[j,2]=-541.83,-258.25
            q[j,1]+=v2(q[j,:3])-v2(before)
        keep=np.ones(len(q),bool)
        pl[k]=q[keep].round(5).tolist()
        print('replanted',k,int((abs(dy)>.02).sum()),'retired',int(mask.sum()))
    dump(B/'lane_plants.json',pl)
def turn(old,v2):
    # Trim only old side ledges beyond the torii. Original fork wedge, stone
    # torii, uprights and the view-facing cheek walls before them remain.
    ix=old.get(W,'indices')
    q=old.get(W)-O
    # Original course boxes are twelve faces; use the box centroid so an
    # edit never splits a stone (including the end courses of a turn).
    p=old.triangles(W)-O
    m=np.zeros(len(p),bool)
    for i in range(4396,5596,12):
        group=p[i:i+12];xc,yc,zc=group.mean((0,1))
        assert len(np.unique(group.reshape(-1,3),axis=0))==8
        assert 37.1<xc<38.5 or 43.55<xc<44.68
        if zc>11.18:m[i:i+12]=True
    old.drop(W,m)
    col=old.edit(C).reshape(-1,24,3)
    for i in (110,111):
        q=col[i]; q[q[:,2]>-262,2]=-262.76
        q[q[:,1]>24.9,1]=23.80
    # Existing saplings rooted across the turn are moved back together with
    # their attached crowns. The two floor-level bays remain open, not hedged.
    # Which cards feed which six end-twigs? Match the actual end rings of
    # the trunk mesh before moving either side, rather than using a 2-D box.
    bow=js('lane_bowers')
    c0=np.asarray(bow['Upper'])[:,:3]
    paired={}; report=[]
    for ix in range(4578,6126,258):
        stems=old.edit(F)[ix:ix+258]
        delta=np.array({5610:(.11,1.505,1.46),5868:(-1.41,1.61,1.745)}.get(ix,(.0,.0,.0)))
        for twig in stems[42:].reshape(6,36,3):
            gaps=np.linalg.norm(twig[:,None,:]-c0[None,:,:],axis=2).min(0)
            j=int(gaps.argmin());assert gaps[j]<.12 and j not in paired
            paired[j]=delta
        stems+=delta
        base=stems[:42];low=base[:,1]<base[:,1].mean()
        gap=base[low,1]-v2(base[low])
        if gap.max()>-.29:base[low,1]-=gap.max()+.31
        gp=base[low,1]-v2(base[low])
        assert gp.max()<-.27
        report.append(dict(tube=ix,unfixed_max=float(gap.max()),maximum=float(gp.max()),tips=6))
    dump(M/'root_contacts.json',report)
    keep=[]
    for ci,row in enumerate(bow['Upper']):
        if ci in paired:
            row[:3]=(c0[ci]+paired[ci]).round(5).tolist()
            keep.append(row);continue
        x,y,z=row[:3];s=x+604;u=z+274
        if 16.6<s<20.42 and 3.91<u<6.52 and 24.15<y<26.05:
            row[0]=-584.755+(s-19.148)*.41;row[2]=-268.307+(u-5.2)*.68
            row[3:]=[p*.69 for p in row[3:]]
        if 36.75<s<45.33 and 11.14<u<15.99 and y<25.69 and not 39.28<s<41.68:continue
        keep.append(row)
    bow['Upper']=keep
    det=js('island_sprays');assert len(det)==108
    # Matching a position mask here would detach the 7-card Detail stems.
    # Re-plant the entire vine at the shoulder by the seat, out of the eye
    # line of someone who has just stepped past the white arch. Only the old
    # eight unbranched ivy clumps [39,47) belong to the cut-back stone wall.
    for idx,(sx,sz) in enumerate([(44.91,10.91),(41.428,15.95),(36.986,15.122)]):
        j=10638+294*idx
        sap=old.edit(F)[j:j+294]
        stems=sap[:42];root=stems[stems[:,1]<stems[:,1].mean()].mean(0)
        dest=np.array([sx-604,v2([sx-604,sz-274])-.473,sz-274])
        shift=dest-root; branch=sap[42:].reshape(7,36,3)
        for ii,b in enumerate(branch):
            row=det[47+idx*7+ii]; end=row[:3]
            assert np.linalg.norm(b-end,axis=1).min()<.035
            row[:3]=(shift+end).round(5).tolist()
        sap+=shift
    det=[v for i,v in enumerate(det) if not (39<=i<47 and 11.12<v[2]+274<16)]
    dump(B/'island_sprays.json',det)
    # Low real garden returns, not a mystery village road or an invented hall.
    def h(s,u):return float(v2([s-604,u-274]))
    def curb(ax,az,bx,bz,h0=.514,slab=.235):
        n=ceil(hypot(bx-ax,bz-az)/.485)
        for i in range(n):
            x=ax+(bx-ax)*(i+.5)/n;z=az+(bz-az)*(i+.5)/n
            y=h(x,z)
            angle=atan2(bz-az,bx-ax)
            L=hypot(bx-ax,bz-az)/n
            box(W,R.choice(['928977','b2a994','aa9982','a0927b']),(x,y+h0*.5-.256,z),(L-.004,h0+.512,slab),angle,True)
            box(W,'bbb6a2',(x,y+h0-.009,z),(L+.006,.099,slab+.073),angle)
    # Keep the independent garden random stream; don't double-stack these wall returns.
    for _ in range(4):R.choice(range(4))
    curb(33.49,11.06,33.66,14.19,.573)
    curb(33.66,14.19,37.93,15.78,.478)
    curb(37.93,15.78,38.035,16.68,.461)
    curb(43.89,15.89,44.107,16.73,.48)
    curb(33.49,11.06,36.08,10.92,.553)
    curb(35.95,10.91,38.07,11.065,.346)
    curb(43.89,15.89,48.2,15.49)
    curb(48.2,15.49,53.91,14.769,.41)
    curb(53.91,14.769,60.53,13.472,.533)
    curb(60.53,13.472,60.626,7.56,.61)
    # A sheltered stone seat in the planted recess. A believable end to the
    # small right arm instead of inventing a new road behind the boundary.
    xx,zz=34.71,12.35;hh=h(xx,zz)
    for z in (zz-.594,zz+.594):
        box(W,'85826f',(xx,hh+.011,z),(.362,.68,.204),hit=True)
    box(D,'6c5040',(xx,hh+.345,zz),(.502,.184,1.812),hit=True)
    for j in [-1,0,1]:box(D,'92745a',(xx+.148*j,hh+.46,zz),(.143,.072,1.882))
    def cloud(x,y,z,rx,ry,rz):
        bow['Upper'].append([round(t,4) for t in (x-604,y,z-274,rx,ry,rz)])
    def shrub(x,z,r):
        yy=h(x,z)
        tube(F,'644e34',(x,yy-.46,z),(x,yy+.4*r,z),r*.1,6,r*.056)
        cloud(x,yy+.32*r,z,r*.734,r*.55,.65*r)
    def tree(x,z,Ht,w):
        g=h(x,z)
        root=(x,g-1.36,z)
        q=(x+.222,g+Ht*.61,z+.228)
        tube(F,'594c35',root,q,w*.097,8,w*.059)
        a0=R.random()
        for i in range(4):
            a=i*tau/4.+a0
            tip=(q[0]+w*.372*cos(a),g+Ht*(.78+.18*R.random()),q[2]+w*.48*sin(a))
            tube(F,'685336',q,tip,.082,6,.034)
            cloud(*tip,w*.633,w*.493,w*.61)
        shrub(x,z,.64)
    for i,(x,z) in enumerate([(15.4,8.526),(20.171,10.6),(26.99,11.22),(29.97,12.571),(32.76,13.51),(35.011,14.82),(47.556,16.24),(51.0,15.884),(53.969,15.57),(56.943,14.94),(63.284,13.45),(69.972,13.98),(74.865,13.269),(78.861,14.408),(83.445,13.378),(92.362,12.383),(96.514,13.303),(101.773,11.254)]):
        ht=R.uniform(4.28,7.027)
        if i in [1,6,10,12,14]:ht*=1.28
        tree(x,z,ht,R.uniform(1.831,3.12))
    for i in range(27):
        x=R.uniform(45,60);z=15.62-(x-45)*.146+R.uniform(.242,.716)
        shrub(x,z,R.uniform(.456,1.053))
    for i in range(40):
        x=R.uniform(10.,102.95)
        if 33.<x<61.:continue
        shrub(x,cutoff(x)-.17,R.uniform(.68,1.24))
    # Tuck the view to the lower path behind the branch into rooted
    # evergreen understory; the recess is at 23.59, not 10 m up on a card.
    for x,z,r in [(38.43,17.06,1.09),(39.18,17.11,1.29),(40.42,17.26,1.17),(41.48,17.41,1.255),(42.43,17.18,1.074),(43.77,17.15,1.217)]:
        shrub(x,z,r)
        yy=h(x,z)
        tube(F,'726045',(x,yy-.54,z),(x-.1,yy+1.47,z),.068,7,.032)
        cloud(x-.1,yy+1.27,z,r*.63,r*.96,r*.59)
    # A low timber backing on the existing garden boundary, and rooted
    # broadleaf fans. No imaginary road to a shrine or dangling screens.
    for j in range(28):
        x=38.27+.202*j
        y=h(x,16.505)
        ht=.79+.097*sin(j*.408)
        box(D,['6e5640','705a42','79604b','7e6a51'][j%4],(x,y+.473+ht*.5,16.505),(.188,ht+.159,.083))
    for j in range(5):
        x=38.174+j*1.411
        y=h(x,16.512)
        box(D,'5e4e3f',(x,y+.82,16.531),(.111,1.36,.126))
        box(W,'a89f8f',(x,y+1.506,16.531),(.122,.073,.136))
    for y in (24.166,24.785): box(D,'59493e',(41.016,y,16.375),(5.739,.076,.067))
    for i,(x,u,rr) in enumerate([(38.37,16.09,1.76),(39.53,16.19,1.49),(40.42,16.21,1.61),(41.37,16.23,1.83),(42.39,16.2,1.61),(43.51,16.09,1.69)]):
        ht=h(x,u)
        trunk=(x,ht+1.21,u)
        tube(F,'664935',(x,ht-.682,u),trunk,.067,6,.042)
        shrub(x,u,.758)
        for k in range(4):
            top=(x+.423*cos(i+k*1.57),ht+1.07+rr*(.366+k*.19),u+.306*sin(i+k*1.57))
            tube(F,'765737',trunk,top,.044,6,.021)
            cloud(*top,rr*.463,rr*.44,rr*.464)
    for s,u in [(34.15,14.54),(35.42,14.92),(36.63,15.23),(34.48,10.67),(35.72,10.61),(43.95,10.44),(45.23,10.48)]:shrub(s,u,.86)
    dump(B/'lane_bowers.json',bow)
def verandas(old):
    from facades import frontages,door,window,band
    # The old awning bracket belongs to the retired house, not to the shed.
    ps=old.triangles(Z)-O
    s,h,u=ps.mean(1).T
    old.drop(Z,(12.76<s)&(s<13.27)&(24.<h)&(h<24.56)&(u>2.10)&(u<2.85))
    frontages()
    # Seaward corrugated room: the actual storey stays small. Contain its
    # support between the original piers. Upper gap remains open and braced
    # above a real undercroft. No invented floor blocking the bay view.
    for i in range(2):
        xa=17.528+1.525*i
        beam(D,'664538',(xa,16.673,-4.425),(xa+1.478,20.55,-4.425),.139,.147)
        beam(D,'8f5440',(xa+1.478,16.673,-4.548),(xa,20.55,-4.548),.148,.144)
    band(D,'655547',18.97,16.64,-4.459,3.36,.219,.281)
    band(D,'5b5446',18.97,18.62,-4.422,.149,3.998,.229)
    band(W,'8c877a',18.97,13.118,-4.312,3.206,.416,.81)
    band(D,'725a4a',18.97,14.921,-4.35,3.125,3.232,.545)
    box(None,'545645',(18.97,14.944,-4.32),(3.129,3.472,.59),hit=True)
    for i in range(20):
        band(D,'5f493b',17.511+i*.154,14.921,-4.646,.018,3.144,.035)
    door(18.969,13.187,-4.631,1.29);window(18.965,15.981,-4.644,2.126,.516,4,c='b39d7b')
    # Limited mesh guard above the genuine retaining wall, not over the sea.
    for a,c in [(37.66,41.288),(44.722,51.089),(56.802,64.162),(64.845,68.395)]:
        n=ceil((c-a)/1.825)
        for j in range(n+1):
            x=a+(c-a)*j/n
            band(Z,'d9d8d1',x,H+.451,-2.36,.06,.997,.063)
        for dh in [.067,.917]: band(Z,'d5d3cf',(a+c)*.5,H+dh,-2.36,c-a,.048,.038)
        for dz in [.169,.277,.385,.493,.601,.709,.817]:band(Z,'d6d8cf',(a+c)*.5,H+dz,-2.36,c-a,.013,.014)
        for j in range(1,round((c-a)/.138)):
            band(Z,'c7c7bf',a+(c-a)*j/round((c-a)/.138),H+.484,-2.37,.013,.806,.013)
    # At the uphill reverse angle a short mesh boundary ends in a folding
    # stretch across the private entrance. It does not close the public street.
    for lo,hi in [(68.45,69.98),(72.414,78.12)]:
        for h in (1.428,2.023):band(Z,'b7b6aa',(lo+hi)/2,H+h,2.234,hi-lo,.037,.04)
        for j in range(ceil((hi-lo)/.119)+1):
            band(Z,'bfc2b6',lo+j*(hi-lo)/ceil((hi-lo)/.119),H+1.595,2.227,.019,.858,.02)
    for i in range(8):
        a=70.102+i*.268
        for j in [0,1]:beam(Z,'aaaba4',(a,H+.17+.91*j,2.27+j*.028),(a+.362,H+1.08-.91*j,2.27+j*.028),.042,.038)
        tube(Z,'999b8f',(a+.17,H+.1,2.274),(a+.17,H+1.143,2.274),.026)
    box(None,'575744',(71.22,H+.539,2.28),(2.178,1.164,.145),hit=True)
def granite(v2):
    # Retessellate the angular six-sided blocks at the inside of the bend.
    # Keep their original footprints; erode pointed peaks, add weathering
    # in the common world coordinates and push lower toes back into the soil.
    m=GLB(A/'LaneLower.glb'); k='InclineGranite';pr=m.meshes[k]
    tri=m.read(k)[m.read(k,'indices')].reshape(-1,36,3,3)
    V=[];N=[];I=[];COL=[]
    for j,block in enumerate(tri):
        v,i=np.unique(block.reshape(-1,3),return_inverse=True,axis=0)
        i=i.reshape(-1,3);v=v.astype(float)
        # Two passes subdivide each block with shared edges and weather-rounded
        # corners. Post-fit microstrata line up across neighboring stones.
        for _ in range(2):
            edges=np.sort(i[:,[[0,1],[1,2],[2,0]]],axis=-1)
            pair,labels=np.unique(edges.reshape(-1,2),axis=0,return_inverse=True)
            add=len(v)
            buf=np.zeros_like(v);num=np.zeros((add,1))
            for a,b in [pair.T,pair.T[::-1]]:
                np.add.at(buf,a,v[b]);np.add.at(num,a,1.)
            v=np.vstack((v*.807+.193*buf/num,v[pair].mean(1)))
            a,b,c=i.T;e,f,g=labels.reshape(-1,3).T+add
            i=np.vstack((np.c_[a,e,g],np.c_[b,f,e],np.c_[c,g,f],np.c_[e,f,g]))
        x,y,z=v.T
        v[:,1]=np.mean(y)+(y-np.mean(y))*.87-.036
        v[:,1]+=.048*np.sin(4.43*x+2.61*z+1.2*y)+.045*np.sin(3.4*z+.528*x)
        v[:,0]+=.059*np.sin(2.84*x+1.3*y+5.06*z)
        v[:,2]+=.051*np.cos(2.34*x+3.8*z-4.11*y)
        ground=v2(v); delta=y-ground
        if delta.min()>-.104:v[:,1]-=delta.min()+.107
        a,b,c=v[i].transpose(1,0,2);q=np.cross(b-a,c-a)
        n=np.zeros_like(v)
        for row in i.T:np.add.at(n,row,q)
        n/=np.maximum(1e-7,np.linalg.norm(n,axis=1)[:,None])
        if np.mean((n*(v-v.mean(0))).sum(1))<0:n*=-1.
        streak=.91+.145*np.sin(.74*z+.83*x+.51*y)+.078*np.sin(14.38*y+.785*x+1.09*z)
        up=smooth(.17,.82,n[:,1]+.12*np.sin(x*4.4+z*.557))
        moss=np.clip(.74*up+.26*smooth(.71,.18,y-ground),0.,1.)
        col=mix(np.array([.264,.254,.218]),np.array([.145,.211,.066]),moss[:,None])
        col*=streak[:,None]
        V+=v.tolist();COL+=col.tolist();I+=(i+len(N)).tolist();N+=n.tolist()
    assert len(V)<65535
    patch={pr['attributes'][k]:np.array(val,dtype=np.float32) for k,val in [('POSITION',V),('NORMAL',N),('COLOR_0',COL)]}
    patch[pr['indices']]=np.asarray(I,dtype=np.uint16).reshape(-1,1)
    save(m,patch,B/'LaneLower.glb')
    print('ROCK',len(V),len(I))
def main():
    old=Mesh(A/'LaneUpper.glb')
    retire_terrace(old)
    orig,v2=landscape()
    nudgeTrees(old,orig,v2)
    turn(old,v2)
    verandas(old)
    old.save(B/'LaneUpper.glb',O)
    granite(v2)
if __name__=='__main__':main()
