#!/usr/bin/env python3
"""VillageWeave 05 | two courts on A02; generate from verified 04, not an old island.
Usage from project root: python3 -B tools/weave/kato_courts.py ORIGINAL04 STAGE
ORIGINAL04: the eight modified files extracted from rollback-05-courts.delta.
STAGE must be separate. Next compare resulting hashes with 05-checks/SHA256.md.
This local generator never runs the game, writes to the project, or reads media.
"""
from collections import defaultdict
import sys, math, json, random, hashlib
from pathlib import Path
from math import sin, cos, pi, tau, hypot
import numpy as np
ROOT=Path.cwd().resolve()
sys.path[0:0]=[str(ROOT/'tools'),str(ROOT/'tools/weave')]
import kato_house as four
from anime_mesh_lib import MeshBuilder, shade, mix_rgb, rgb
from ground_sampler import GLB
src=four.source
A=four.A
B='scripts/main_island.gd'
L=four.L
D='scripts/site_repairs.gd'
J='assets/village/harbor_ridge_study.json'
VS='tests/verify_site_loops.gd'
VT='tests/verify_terrace_walk.gd'
VK='tests/verify_kura_turn.gd'
HASH={
 A:'a6190c839d3ee36e1b42bfd5377f41959d0b003cca737a03bab6a02034440312',
 B:'a8ff1d986f580de53f1fbc75e96057a282900bebddd85b93cde5ad0b59aaee61',
 L:'c8c1498cd9b24e83e47ce78159c8f3fa5ae2a6624e22b175853479b35a70d191',
 D:'d77880ee08b57bb256972ebd75ed104f65e00341fc65f258a9ce9264b0e9e9bf',
 J:'0878cf84264e3ce097b4685373b951ae3fc6815ba6572b68319c4ffa85bd4ef9',
 VS:'8b9914e7105daf49e3bee70a8f9357021d1995f9428b4043a80504c5fbf7e0ce',
 VT:'56c4993db09870d0df5c908b95e7f76c35bc1ec77c684204556747b0f2a4e70d',
 VK:'d6a4474a17837040e8f93d51cd89c54b5d59cab58e98eeba95bc7432fa7808e0'}
CODE={
 'tools/build_kato_residence.py':'698d81e2f54e542aa5f99042949f3e4d0f74c16946a43495d4a8d9e0273a00d4',
 'tools/weave/kato_house.py':'fc27fbaed1065b16a57fcb4cf7e789ff7c45d4165cfdd52ef0238f6130c653df',
 'tools/anime_mesh_lib.py':'94f9f1730915315fe556b3e22a23f03ab168f5119f4a97b694cf89bbc99849cc'}
# No numerical values below are a scale recovered from an animation.
HOUSE=(-3.125,0.,4.48)
KURA=(3.67,0.,-.5)
FIX=(0.,0.,0.)
BASIN=(-1.16,0.,4.56)
W,S,G,T,F,P,R,LUX=four.W,four.S,four.G,four.T,four.F,four.P,four.R,four.LUX
C=four.C
E='EarthRock'
M=MeshBuilder(seed=51229,col_name=C)
b=M.box
t=M.tube
beam=M.beam
rand=random.Random(20260508)
canopies=[]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def slide(x,z,m):return round(x+m[0],6),round(z+m[2],6)

def provenance(mod,stages):
    """Regenerate only a per-triangle address map, always take geometry from the accepted asset."""
    faces=defaultdict(list)
    mesh=mod.M
    orig=mesh.face
    def trace(g,*args,**kwargs):
        f=sys._getframe(1)
        while f.f_code.co_name not in stages:f=f.f_back
        v=mesh.groups[g][3]
        j=len(v)
        orig(g,*args,**kwargs)
        faces[g].extend([f.f_lineno]*((len(v)-j)//3))
    mesh.face=trace
    for stage in stages:getattr(mod,stage)()
    mesh.face=orig
    return faces

def addresses():
    s3=provenance(src,('build_main_house','build_right_projecting_wing','build_kabukimon_gate_and_wall',
                       'build_kura_storehouse','build_courtyard_fence_and_roadside'))
    s4=provenance(four,('genkan','home','court','kura','endcard'))
    # Exact source cuts made by 04. Preserve every interior, not merely vertices in a guessed AABB.
    purge=[(162,162),(216,223),(226,236),(246,382),(426,428),(447,463),(473,486),
           (587,588),(592,592),(594,598),(613,618),(629,649),(652,653),(657,723)]
    tags={}
    for key in list(s3)+[x for x in s4 if x not in s3]:
        ls=np.asarray(s3[key],dtype=int)
        if len(ls):
            v=src.M.groups[key]
            ps=np.asarray(v[0])[np.asarray(v[3]).reshape(-1,3)]
            assert len(ls)==len(ps)
            drop=(ls==169)&(np.abs(ps[:,:,2]-1.88)<.10).all(1)
            drop|=(ls==788)&(ps[:,:,0].min(1)>1.)&(ps[:,:,2].max(1)<0.)
            for a,d in purge:drop|=(ls>=a)&(ls<=d)
            ls=ls[~drop]
        tags[key]=np.r_[ls,1000+np.asarray(s4[key],dtype=int)]
    return tags

def retain(old):
    tags=addresses()
    assert set(tags)==set(old.meshes)
    checked=[]
    for key in old.meshes:
        triangles=old.read(key,'indices')
        ls=tags[key]
        assert len(ls)==len(triangles),(key,len(ls),len(triangles))
        # Prior main roof above the existing 3.12 m ceiling is the only house cut.
        house=((ls<506)&~((ls>=185)&(ls<=195)))|((ls>=1118)&(ls<1465))|((ls>=1530)&(ls<=1540))|(ls>=1897)
        kura=((ls>=561)&(ls<730))|((ls>=1579)&(ls<1876))
        front=((ls>=506)&(ls<=560))|((ls>=770)&(ls<=775))|(ls==790)|(ls==798)
        front|=((ls>=1525)&(ls<=1529))|((ls>=1541)&(ls<=1557))|((ls>=1876)&(ls<1897))
        # Retain the four stepping stones from the public gully to inside the gate.
        pavers=np.flatnonzero(ls==788)
        if len(pavers):
            assert len(pavers)%12==0
            front[pavers[:48]]=True
        basin=(ls>=792)&(ls<=797)
        for name,mask,shift in [('Kura',kura,KURA),('House',house,HOUSE),('Front',front,FIX),('Basin',basin,BASIN)]:
            sel=triangles[mask]
            if len(sel)==0:continue
            assert (mask.astype(int)+0).sum()==len(sel)
            ids,tr=np.unique(sel,return_inverse=True)
            v,n,c,idx=M.groups[key]
            checked.append((name,key,len(idx)//3,sel,np.array(shift)))
            idx.extend((len(v)+tr).ravel().tolist())
            v.extend((old.read(key)[ids].astype(float)+shift).tolist())
            n.extend(old.read(key,'NORMAL')[ids].tolist())
            c.extend((old.read(key,'COLOR_0')[ids,:3].astype(float)/255.).tolist())
        assert (house.astype(int)+kura+front+basin).max()<=1
    return checked

def verify_rigid(old,new,checks):
    report={}
    for name,key,start,orig,offset in checks:
        ix=new.read(key,'indices')[start:start+len(orig)]
        for kind in ('COLOR_0','NORMAL'):
            assert np.array_equal(new.read(key,kind)[ix],old.read(key,kind)[orig]),(name,key,kind)
        d=np.abs((new.read(key)[ix].astype(float)-offset)-old.read(key)[orig])
        assert np.all(d<1.1e-6),(key,name,d.max())
        q=report.setdefault(name,dict(faces=0,collision=0,max_m=0.))
        q['faces']+=len(ix)
        q['collision']+=len(ix) if key==C else 0
        q['max_m']=max(float(d.max()),q['max_m'])
    print('VERIFIED_04_RIGID',json.dumps(report))
    return report

def roof():
    # Hipped ends over a conserved ceiling and fascia, with ribs that stop at the four hips.
    # Left-hand hip is visible in E18 ED 23:23; matching far hip is a design choice.
    x,z=slide(-2.4,1.4,HOUSE)
    ridge=5.525
    across=3.42
    hip=2.928
    rise=2.25
    tile='808c97';crest='aab3b8'
    dark='48362c'
    def p(a,h,d):return (x+a,3.60+h,z+d)
    for end in [-1,1]:
        slope=[p(-across,0,end*ridge),p(0,rise,end*(ridge-hip)),p(across,0,end*ridge)]
        M.face(R,shade(tile,.966),slope if end<0 else slope[::-1])
        M.face(W,'4b392f',[(u,h-.091,v) for u,h,v in slope])
        beam(W,dark,p(-across,-.061,end*ridge),p(across,-.061,end*ridge),.115,.13)
        for side in [-1,1]:
            a=p(side*across,.038,end*ridge)
            d=p(0,rise+.038,end*(ridge-hip))
            beam(R,'a2aab1',a,d,.167,.185)
            t(R,crest,(a[0],a[1]+.095,a[2]),(d[0],d[1]+.095,d[2]),.061,9)
            beam(W,dark,p(side*across,-.079,end*ridge),p(0,rise-.081,end*(ridge-hip)),.155,.116)
            # Broad side plane and its even parallel glazed roll tiles.
        a,pitch=end*across,2*ridge/50
        plane=[p(a,0,-ridge),p(a,0,ridge),p(0,rise,ridge-hip),p(0,rise,-ridge+hip)]
        M.face(R,tile,plane if end<0 else plane[::-1])
        M.face(W,'4b392f',[(u,h-.086,v) for u,h,v in plane])
        beam(W,dark,p(a,-.049,-ridge),p(a,-.049,ridge),.116,.122)
        beam(W,dark,p(a*.93,-.143,-ridge),p(a*.93,-.143,ridge),.082,.119)
        for i in range(1,50):
            u=-ridge+i*pitch
            v=min(1.,(ridge-abs(u))/hip)
            t(R,M.tint(tile,.06),p(a,.037,u),p(a*(1-v),rise*v+.039,u),.032,6)
            t(R,M.tint(crest,.06),p(a+end*.041,.027,u),p(a-end*.059,.046,u),.044,7)
            if i%2:beam(W,M.tint(dark,.09),p(a,-.114,u),p(a*.86,-.115+.14*rise,u),.058,.067)
        for i in range(1,31):
            a0=-across+i*2*across/31
            v=1-abs(a0)/across
            t(R,M.tint(tile,.064),p(a0,.035,end*ridge),p(a0,rise*v+.034,end*(ridge-v*hip)),.033,6)
            t(R,crest,p(a0,.035,end*(ridge+.042)),p(a0,.043,end*(ridge-.046)),.041,7)
            if i%2:beam(W,dark,p(a0,-.11,end*ridge),p(a0,-.11+.14*rise,end*(ridge-.14*hip)),.055,.069)
        for j in range(1,14):
            k=j/14; r=ridge-hip*k; y=rise*k+.017; ax=across*(1-k)
            beam(R,shade(tile,.78),p(end*ax,y,-r),p(end*ax,y,r),.026,.036)
            beam(R,shade(tile,.79),p(-ax,y,end*r),p(ax,y,end*r),.023,.032)
    rp=ridge-hip
    for j,(dh,sz,c) in enumerate([(.05,.28,'707a89'),(.13,.216,'8895a2')]):
        beam(R,c,p(0,rise+dh,-rp-.057),p(0,rise+dh,rp+.057),.105,sz)
    t(R,crest,p(0,rise+.232,-rp-.099),p(0,rise+.232,rp+.099),.088,9)
    for side in [-1,1]:
        for w,h,y,c in [(.315,.265,.212,'919ca8'),(.183,.154,.406,'b7bdc1'),(.374,.081,.159,'758592')]:
            b(R,c,p(0,rise+y,side*(rp+.068)),(w,h,.123))

def fence(x0,z0,x1,z1,h,spacing=.021,cedar='927554'):
    """Low slatted boundary around the back yard; no slab-wall closing the view."""
    assert x0==x1 or z0==z1
    if x1<x0 or z1<z0:x0,z0,x1,z1=x1,z1,x0,z0
    along=x1-x0
    across=z1-z0
    length=along+across
    def q(u,y):return (x0+u*along/length,y,z0+u*across/length)
    def sz(w,dy,d):return (w,dy,d) if along else (d,dy,w)
    b(S,'827b69',q(.5*length,.091),sz(length,.212,.159),bot_ao=.61)
    for yy in [.381,h-.221]:
        b(W,shade(cedar,.68),q(.5*length,yy),sz(length,.074,.104))
    n=max(2,round(length/.162))
    for i in range(n):
        height=h+rand.uniform(-.023,.018) if spacing>.03 else h
        b(W,M.tint(cedar,.113),q((i+.50)*length/n,.098+height*.5),
          sz(length/n-spacing,height-.194,.061),bot_ao=.707)
    posts=max(1,round(length/1.481))
    for j in range(posts+1):
        b(W,'5a4434',q(j*length/posts,.524*h),(.105,h*1.047,.118))
    if spacing<=.03:
        b(W,'564739',q(.5*length,h+.029),sz(length+.10,.077,.159))
    M.colbox(q(length*.5,.5*h),sz(length,h,.155))

def perimeter():
    # The road and its drainage are retained. Low rear fence behind the pale side yard.
    fence(-8.,-9.96,4.85,-9.96,1.45,.038,'9e825f')
    fence(-8.,-9.96,-8.,-4.52,1.393,.037,'a48667')
    fence(-9.275,-4.52,-8.,-4.52,1.414,.041,'947653')
    fence(-9.275,-4.52,-9.275,-.217,1.255,.046,'9d825c')
    fence(-9.275,-.217,-9.275,12.685,1.59,.012,'876b50')
    b(S,'776958',(-9.201,-.037,-2.341),(.194,.209,4.318),bot_ao=.75)
    fence(-9.275,12.685,2.15,12.685,1.64,.014,'957255')
    fence(2.15,7.58,2.15,12.685,1.42,.018,'8d6c4b')
    fence(4.85,-9.96,4.85,-.49,1.896,.012,'765540')
    # Fresh plinth below the new sunken west edge, merging into the live soil.
    # No change to the terrain beyond the site or to the walking probe behind the fence.
    # Existing flat shelf ends at x=-7.75. Only a 1.525 m strip requires support.
    M.colbox((-8.4725,-1.395,4.0825),(1.645,2.79,17.205))
    for z0,z1,base in [(-4.56,-1.06,-.53),(-1.06,3.01,-1.),(3.01,6.17,-1.05),(6.17,8.16,-1.61),(8.16,12.76,-2.34)]:
        M.nojura_ishigaki(E,-9.254,z0,-9.254,z1,base,-base+.070,.245,False,1)
    for x0,x1,h in [(-9.34,-8.76,2.21),(-8.76,-8.28,1.153),(-8.28,-7.86,.44)]:
        M.nojura_ishigaki(E,x0,12.63,x1,12.63,-h,h+.057,.22,False,1)
    b(E,'655d48',(-8.559,-.291,-4.47),(1.42,.586,.161))
    # Cap inside the former projecting wing and preserve the lateral public wire:
    # it now meets a narrow cedar service post instead of ending in air.
    b(W,'674a37',(3.48,1.143,-.016),(.116,2.29,.122),hit=True)
    b(S,'8e8c7e',(3.48,.121,-.016),(.196,.251,.20))
    for yy in [1.797,2.211]:
        b(T,'444741',(3.48,yy,-.016),(.136,.041,.145))
    beam(T,'413c38',(3.481,2.235,-.016),(1.776,2.326,-.021),.027,.031)

def sat(v):return max(0.,min(1.,v))
def dseg(x,z,x0,z0,x1,z1):
    u=x1-x0;v=z1-z0
    a=sat(((x-x0)*u+(z-z0)*v)/(u*u+v*v))
    return hypot(x-x0-u*a,z-z0-v*a)

# Enter past the preserved gate and bend gently right at the sliding door, never across the lawn.
lane=[(5.22,2.48),(4.22,2.622),(3.33,2.95),(2.613,3.83),(1.916,4.600),(.821,4.989),(.044,4.894),(.044,4.424)]
def surface(x,z):
    mow=.105*sin(5.03*x+z*.61)+.119*sin(4.002*z+.85*x)+.049*sin(13.07*x+7.81*z)
    shadefield=.5+.14*sin(1.42*x+.304*z)+.172*cos(.827*x+.733*z)+.145*cos(2.15*z-.637*x)+mow*.43
    # One continuous grass surface from the veranda to the standing stone group.
    lawn=sat(min(z-4.53,12.45-z,x+1.557)*3.1+mow)
    if 1.54<z<5.97 and x>-1.41:
        near=min(dseg(x,z,*a,*d) for a,d in zip(lane,lane[1:]))
        lawn*=sat((near-.475+mow*.383)*2.67)
    # Second court is mostly pale earth, a green edge by its trees and posts.
    if z<.25:
        reach=min((x+7.491)*1.3,(z+9.405)*.67,(4.52-x)*1.13,(hypot(x+5.25,z+8.72)-.96)*.7)
        border=sat((.823-reach+mow)*1.62)
        verge=sat((.54-min(abs(z+1.046),abs(z-.812),abs(x-1.81))+mow)*2.)
        lawn=max(lawn,border,.39*verge) if x>-8.4 else lawn
    if x<-1.45 and z>10.919:
        lawn=max(lawn,sat((z-11.356)*1.99+mow))
    if x<1.5 and z>6.34:lawn=max(lawn,sat((x+1.6)*1.77+mow)*sat((z-6.34)*2.))
    colsoil=mix_rgb('c4b78f','ad9e78',sat(shadefield*1.05))
    light=sat((-z+1.42)*.624)*sat((z+6.51)*.809)
    colsoil=mix_rgb(colsoil,mix_rgb('f1e1c0','d7c5a2',shadefield),light*.95)
    colgrass=mix_rgb('6e8c42','a8bc5e',sat(shadefield))
    col=mix_rgb(colsoil,colgrass,lawn)
    # Contact darkening below the eaves. Soft, not a straight painted rim.
    shade1=sat(min((x+1.65)*1.34,1+(z-5.0)*.92)) if z>4.71 else 1.
    if x<-1.53:shade1=1.
    deep=sat((1-min(abs(x-2.15) if z>7.58 else 9.,abs(z-7.57) if x>2.14 else 9.,abs(x-4.75),abs(z+9.95),abs(z-12.66)))*.798)
    f=(.849+.151*shade1)*(1.-.32*deep)*(.991+.025*sin(16.4*x+11.31*z)+.018*cos(27.22*x-23.91*z))
    return shade(col,f),lawn

def ground():
    # One indexed grid cut at fence returns and at the gully. Finish sits just above
    # the native flat soil; the stone plinth behind the main building carries the short extension.
    X=[-9.275,-8.,-1.42,2.15,4.85,5.04]; Z=[-9.96,-5.96,-4.52,-.48,4.29,7.58,12.69]
    def mesh(a,ds):
        return np.r_[np.concatenate([np.linspace(u,v,max(2,round((v-u)/ds)),endpoint=False) for u,v in zip(a,a[1:])]),a[-1]]
    xs=mesh(X,.153);zs=mesh(Z,.151)
    vertices={}
    def vertex(i,j):
        if (i,j) in vertices:return vertices[i,j]
        x,z=xs[i],zs[j]
        if x not in X:x+=rand.uniform(-.039,.039)
        if z not in Z:z+=rand.uniform(-.033,.033)
        h=.0135+.0017*sin(5*x+z)*sin(7*z+x)
        if x>4.55 and -5.96<=z<7.59:
            h+=.015*sat((x-4.55)*9.0)
        col,green=surface(x,z)
        pts,n,cols,ix=M.groups[E]
        k=len(pts)
        pts.append((x,h,z));n.append((0,1,0));cols.append(rgb(col))
        vertices[i,j]=k
        return k
    for i in range(len(xs)-1):
        for j in range(len(zs)-1):
            x,z=(xs[i]+xs[i+1])/2,(zs[j]+zs[j+1])/2
            if (x<-8. and z<-4.52) or (z>7.58 and x>2.15) or (x>4.85 and not -.48<z<4.29):continue
            # Native floors and roofed subfloors already conceal these interiors.
            if (-8.08<x<-2.975 and 1.23<z<10.55) or (-2.39<x<1.48 and -.79<z<3.67) or (-2.73<x<1.69 and -9.35<z<-5.55):continue
            a,d,c,f=(vertex(*p) for p in [(i,j),(i,j+1),(i+1,j+1),(i+1,j)])
            M.groups[E][3].extend([a,d,c,a,c,f] if (i+j)%2 else [a,d,f,d,c,f])
    # Grain and tiny blades in patches throughout, not identical stripes.
    for i in range(2075):
        x=rand.uniform(-1.125,4.57);z=rand.uniform(4.388,12.612)
        if z>7.465 and x>1.99:continue
        col,lawn=surface(x,z)
        if lawn<.716 or rand.random()<.22+.18*sin(5*x-2*z)+.108*sin(2.7*x+5*z):continue
        h=rand.uniform(.022,.066)
        for k in range(3):
            a=rand.random()*tau
            d=rand.uniform(.01,.038)
            px=x+d*cos(a);pz=z+d*sin(a)
            w=rand.uniform(.007,.016)
            tip=(px+.7*h*cos(a),.011+h*rand.uniform(.8,1.35),pz+.75*h*sin(a))
            root=shade(col,.792); lit=shade(col,rand.uniform(1.14,1.39))
            M.face(E,col,[(px+w,.01,pz+.003),(px-w,.01,pz-.003),tip],n=(0,1,0),vcols=[root,root,lit])
    for i in range(289):
        x=rand.uniform(-7.96,4.68);z=rand.uniform(-5.04,.51)
        r=rand.uniform(.008,.026)
        M.face(E,'b19e7c',[(x,.017,z),(x+r,.017,z+r),(x+r*1.69,.017,z)],n=(0,1,0),
               vcols=['918467','aea083','b7ae98'])

def pad(x,z,w,d,yaw=0,light=1.):
    # Only low stones here: the controller walks over the same soil without grabbing a rim.
    n=8;top=[];bt=[]
    for k in range(n):
        theta=tau*(k+.13+rand.uniform(-.097,.097))/n
        e=rand.uniform(.878,1.062)
        u=w*.5*math.copysign(abs(cos(theta))**.63,cos(theta))*e
        v=d*.5*math.copysign(abs(sin(theta))**.53,sin(theta))*e
        a=u*cos(yaw)-v*sin(yaw);c=v*cos(yaw)+u*sin(yaw)
        top.append((x+a,.041,z+c))
        bt.append((x+a*1.086,.007,z+c*1.086))
    M.face(E,shade(M.tint('b7b49f',.085),light),top[::-1],n=(0,1,0))
    for i in range(n):M.face(E,'797462',[bt[i-1],bt[i],top[i],top[i-1]])

def approach():
    for p in [(4.206,2.558,.748,.524,-.076),(3.503,2.819,.708,.591,-.327),
              (3.006,3.285,.631,.652,-.327),(2.638,3.855,.746,.613,.118),
              (2.12,4.369,.675,.607,-.287),(1.544,4.81,.655,.644,-.359),(.837,4.988,.641,.586,0.),
              (.139,4.866,.672,.492,.022)]:
        pad(*p)
    # A few stones lead off towards the guest side; never bisect the view from the table.
    for x,z,w,d in [(-.612,8.77,.671,.417),(-.34,9.489,.458,.631),(.187,9.982,.577,.42),(.54,10.431,.42,.411),
                    (-4.74,11.67,.72,.53),(-5.61,11.69,.62,.499),(-6.29,11.46,.537,.573)]:
        pad(x,z,w,d,rand.uniform(-.32,.34),.956)
    for i in range(112):
        u=rand.random()*3.221
        z=11.74+rand.uniform(-.31,.33);x=-7.01+u
        if abs(z-11.68)<.20:continue
        col=rand.choice(['928b7b','bcb39a','847561'])
        M.sphere(E,col,(x,.012,z),.038,.039,.043,seg=5,rings=3)

def sidecourt():
    # E08 15:27: natural timber facade on the left, eave posts and an
    # open, pale forecourt at the store. Do not reset any interior faces.
    b(W,'452f27',(-.601,2.333,-1.041),(4.636,1.687,.036))
    for i in range(28):
        x=-2.888+(i+.5)*.164
        b(W,M.tint('765540',.14),(x,2.318,-1.066),(.160,1.595,.034),bot_ao=.773)
        if i%2==0:
            b(W,'473227',(x-.079,2.305,-1.086),(.026,1.599,.022))
    for x in (-2.855,-1.907,-.596,.711,1.642):
        b(W,'57402d',(x,1.712,-1.078),(.089,3.194,.078),bot_ao=.68)
    for yy in (.243,1.473,2.743,3.204):
        b(W,'553f2e',(-.61,yy,-1.084),(4.618,.087,.062))
    for x in (-2.105,1.448):
        b(S,'a89f89',(x,.074,-4.879),(.171,.148,.171))
        b(W,'704932',(x,1.423,-4.879),(.106,2.59,.104),hit=True)
        b(W,'58412e',(x,2.608,-4.879),(.162,.13,.129))
    # Follow the lower bearing under the beam without changing any 04 tiles.
    b(W,'64452f',(-.329,2.648,-4.876),(4.186,.067,.103))
    t(T,'746955',(-2.486,2.741,-4.819),(1.819,2.741,-4.819),.035,9)
    # A planted strip hugs the rear fence; routes, thresholds and centre stay clear.
    tree(-7.133,-3.527,3.748,1.016,.268)
    for x,z,r in [(-8.617,-3.72,.53),(-7.791,-3.767,.479),(-8.733,-1.694,.55),
                  (-8.739,-2.292,.65),(-6.377,-3.971,.49),(-8.872,-2.989,.59),(-8.491,-3.182,.533)]:
        canopies.append([x,r*.351,z,r*1.535,r*1.327,r*1.176,x*.75+z])
        t(W,'645235',(x,.006,z),(x-.057,r*.484,z),.022,6,r2=.009)
    # Cover the lower bevel which the 04 side approach lacked.
    b(S,'948f82',(-1.562,.028,-3.988),(.715,.115,.725),bot_ao=.67)
    b(S,'a59c87',(-1.568,.081,-4.177),(.663,.139,.386),bot_ao=.7)

    b(S,'aea699',(-.318,.05,-3.712),(1.884,.119,.373),bot_ao=.735)
    b(S,'b4ad9c',(-.318,.104,-4.136),(1.882,.229,.472),bot_ao=.733)
    b(S,'c2b9a8',(-.318,.110,-3.874),(1.819,.009,.047))

def tree(x,z,height,spread=1.,yaw=0.):
    # Curving stem, forked/scaffold boughs, distinct cloud prunings.
    def q(u,y,v):return (x+spread*(u*cos(yaw)-v*sin(yaw)),height*y,z+spread*(v*cos(yaw)+u*sin(yaw)))
    trunk=[q(0,0,0),q(.055,.12,-.078),q(.225,.27,-.253),q(.136,.536,-.114),q(.033,.739,.132),q(-.176,.916,.187)]
    for j,(a,d) in enumerate(zip(trunk,trunk[1:])):
        u=.143-.021*j
        t(W,'584331',a,d,u*spread,9,r2=(u-.02)*spread)
    for k in range(6):
        a=tau*k/6
        t(W,'553f2b',q(.026,.085,0),q(.353*cos(a),.003,.299*sin(a)),.051*spread,6,r2=.022*spread)
    M.colbox(q(.077,.234,-.061),(.285*spread,.469*height,.309*spread))
    for j,(start,u,y,v,r,h,d) in enumerate([(2,-.54,.373,.05,.89,.36,.66),(2,.373,.469,-.794,.846,.431,.696),
                                            (3,-.528,.576,.53,.85,.40,.697),(3,-.774,.646,-.34,.89,.352,.708),
                                            (3,.44,.687,-.486,.873,.42,.714),(4,-.341,.818,-.148,.971,.399,.817),
                                            (4,.423,.832,.509,.621,.39,.548),(5,-.122,.979,.169,1.119,.536,.833)]):
        c=q(u,y,v);a=trunk[start]
        f=tuple((k+m)*.5-.097*(i==1) for i,(k,m) in enumerate(zip(c,a)))
        t(W,'594432',a,f,.056,7,r2=.033)
        t(W,'664937',f,c,.041,7,r2=.02)
        for k in [-1,1]:
            tip=q(u-.139,y+.019,v+k*.27)
            t(W,'70503b',f,tip,.027,6,r2=.011)
        canopies.append([*c,r*spread,h*height/3.,d*spread,.93*j+.193])
    for dx,dz in [(.256,-.21),(-.23,.136)]:
        canopies.append([x+dx,.294,z+dz,.58,.68,.49,yaw])

def cycad(x,z,f):
    t(W,'594836',(x,0.,z),(x-.051,.389*f,z),.129*f,8,r2=.159*f)
    for j in range(19):
        a=j*2.39996
        length=f*rand.uniform(.56,.874)*(1.-(j%4)*.061)
        height=f*(.568+.162*(j%4))
        def p(u,d=0.,dy=0.):
            reach=u*length
            return (x-.047+reach*cos(a)-d*sin(a),f*.326+height*(1.53*u-u*u)+dy,z+reach*sin(a)+d*cos(a))
        for i in range(7):
            t(E,'789336',p(i/7),p((i+1)/7),.0095*f,4,r2=.007*f,caps=False)
        color=M.tint('437232',.19)
        for i in range(1,16):
            u=i/16
            for side in (-1.,1.):
                d=(.039+sin(u*pi)*.075)*f*side
                tip=p(u+.087,d,.043)
                M.face(E,color,[p(u-.043),tip,p(u+.014)],n=(0,1,0),
                       vcols=[shade(color,.67),shade(color,1.57),color])
    canopies.append([x,.106,z,.55,.314,.43,1.2])

def planting():
    # Sunlit stone group at the far side of the grass. No collision or hedge through its middle.
    for x,z,u,v,w,d,col in [
        (3.173,6.806,.365,.601,.402,-.116,'b3ac98'),(2.83,6.528,.343,.321,.332,.415,'928e7c'),
        (2.997,7.117,.276,.424,.258,-.528,'b7af91'),(3.83,5.082,.211,.217,.228,.203,'9f9c88'),
        (1.657,9.041,.272,.225,.228,.354,'919075'),(-5.52,-8.981,.515,.314,.373,.723,'8f897a')]:
        M.fieldstone_boulder(E,col,(x,v*.541,z),u,v,w,d,9)
        M.colbox((x,v*.583,z),(u*1.5,v*1.25,w*1.45))
    cycad(2.345,7.233,.93)
    cycad(1.685,10.077,.727)
    tree(3.977,4.49,2.89,.753,.231)
    tree(-5.662,-8.473,4.605,1.537,-.743)
    tree(1.456,11.738,2.913,.733,1.72)
    # Keep the centre of both courts free; greenery ends on soil, not a translated leaf card.
    for x,z,r in [(1.814,8.063,.464),(1.671,8.757,.582),(1.874,9.48,.536),(1.792,11.236,.553),
                  (3.34,6.225,.486),(3.58,7.13,.614),(-4.54,-9.51,.82),(-7.352,-8.31,.754),(-6.74,-9.378,.696),
                  (-7.412,-5.861,.622),(-7.658,-6.832,.57),(-5.092,-9.611,.742),(4.343,-7.84,.595)]:
        canopies.append([x,r*.307,z,r*1.323,r*1.117,r*1.079,x+z])
        t(W,'514333',(x,.006,z),(x-.076,r*.417,z),.027,5,r2=.013)
    # Grass and fern-edge detail between posts and rocks.
    for j in range(365):
        x=rand.uniform(1.156,4.154);z=rand.uniform(4.18,11.998)
        if (z>7.52 and x>2.06) or x< (1.507 if z>7.52 else 3.072):continue
        for i in range(6):
            a=.77*i+j;d=rand.uniform(.057,.17)
            u=x+.075*cos(a);v=z+.081*sin(a)
            M.face(E,'617731',[(u-.037,.013,v),(u+.034,.013,v+.008),(u+d*cos(a),d+.04,v+d*sin(a))],
                   vcols=['365926','47581e',rand.choice(['a5b544','8eab42','a0bd4a'])],n=(0,1,0))

def modify_script(base,dst):
    txt=(base/L).read_text()
    j=txt.index('\t\t"A02_Kato":')
    k=txt.index('\t\t"B02_Shop":',j)
    part=txt[j:k]
    def offset(a,x,y,z,d):
        old='Vector3('+x+', '+y+', '+z+')'
        if old not in a:old=old.replace(' ','')
        assert a.count(old)==1,old
        px,pz=slide(float(x),float(z),d)
        return a.replace(old,'Vector3('+str(px)+', '+y+', '+str(pz)+')')
    for x,y,z in [('-1.79','2.10','1.84'),('-3.68','2.20','1.85'),('-2.20','2.25','-1.65'),('-2.13','2.28','4.93'),('2.73','2.46','-2.49'),('2.35','1.65','2.75')]:
        part=offset(part,x,y,z,HOUSE)
    part=offset(part,'-4.12','2.91','-6.88',KURA)
    a=part.index('\t\t\t\t[-6.66,')
    d=part.index('\t\t\t\t[5.25,',a)
    sprays=''.join('\t\t\t\t'+str([round(v,4) for v in c])+',\n' for c in canopies)
    part=part[:a]+sprays+part[d:]
    save(dst/L,txt[:j]+part+txt[k:])
    txt=(base/B).read_text()
    for line in txt.splitlines():
        if '"katoliving":' in line:
            v=offset(line,'-105.3','19.21','-19.3',HOUSE)
            nxt=offset(v,'-107.2','20.2','-20.5',HOUSE)
        elif '"katokura":' in line:
            v=offset(line,'-109.0','19.19','-27.2',KURA)
            nxt=offset(v,'-109.2','20.4','-29.8',KURA)
        else:continue
        txt=txt.replace(line,nxt)
    save(dst/B,txt)
    txt=(base/D).read_text()
    s='\troot.name="WestKuraStep"'
    assert txt.count(s)==1
    txt=txt.replace(s,s+'\n\t# A02 · 05: keep the west turning stone at the translated doorway.\n\troot.position=Vector3(3.67,0.,-.5)')
    old='for xx:float in [-6.125,-4.963,-3.237]:'
    assert txt.count(old)==1
    txt=txt.replace(old,'# Keep the west turn continuous; do not leave a vertical stop on its front.\n\tfor xx:float in [-6.125,-4.963,-3.237]:')
    old='\t\t\tpts.append(Vector3(xx,-.087,zz))'
    txt=txt.replace(old,old+'\n\t\tpts.append(Vector3(xx,-.003,-2.931))\n\t\tpts.append(Vector3(xx,-.087,-2.931))')
    save(dst/D,txt)

def save(path,s):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(s)

def shrubs(base,dst,glb):
    # Five low ferns had roots inside the expanded lawn and under the shifted rooms.
    # Keep the trees, leave the protected routes, slope data, and every neighbour byte-for-byte.
    text=(base/J).read_text()
    p=json.loads(text)
    asjson=lambda a:json.dumps(a,separators=(',',':'))
    old=p['bracken'][67:72]
    new=[]
    for i,(x,z) in enumerate([(-6.87,13.34),(-4.89,13.58),(-2.78,13.46),(-1.05,13.55),(.89,13.51)]):
        new.append([x-105.,18.66,z-22.,old[i][3]])
    assert text.count(asjson(old)[1:-1])==1
    text=text.replace(asjson(old)[1:-1],asjson(new)[1:-1])
    pts=np.vstack([glb.read(k) for k in glb.meshes])
    bounds=[[round(float(v),5) for v in fn(pts,axis=0)] for fn in (np.min,np.max)]
    assert text.count(asjson(p['house_aabb']))==1
    text=text.replace(asjson(p['house_aabb']),asjson(bounds))
    p['bracken'][67:72]=new
    p['house_aabb']=bounds
    assert p==json.loads(text)
    print('A02_LOCAL_AABB',bounds)
    save(dst/J,text)

def at(path,d):
    return [[*q[:1],v[1],q[1]] for v in path for q in [slide(v[0],v[2],d)]]
def array(q):return json.dumps(q,separators=(',',':'))

# Distinct ordinary approaches, not respawn points.
entry=[[5.15,0,2.52],[4.31,0,2.612],[3.318,0,2.947],[2.731,0,3.686],[2.144,0,4.484],[1.538,0,4.865],
       [.878,0,5.011],[.12,0,4.938],[.058,0,4.718],[.06,.11,3.898],[.022,.109,2.669]]
kstep=at([[-6.08,0,-3.635],[-5.82,0,-3.68],[-5.575,.025,-3.887],[-5.37,.065,-4.033],[-4.89,.20,-4.06],
          [-4.,.258,-4.06],[-4.,.44,-5.20],[-4.,.44,-6.6],[-4.035,.44,-7.27]],KURA)
side=[[2.646,0,3.651],[2.696,0,1.617],[2.594,0,-.377],[2.498,0,-1.939],[.34,0,-2.798],[-2.327,0,-3.107]]
porch=entry[:7]+[[.713,0,6.113],[.127,0,7.333],[-.278,0,7.43]]
room=at([[1.15,.45,3.10],[-.30,.46,3.15],[-.75,.46,2.10],[-1.10,.46,4.35]],HOUSE)
back=[room[0],[-.303,0,7.437],[.208,0,7.602],[-.021,0,9.23],[-.235,0,11.354],[-.903,0,11.862],
      [-8.216,0,11.787],[-8.79,0,11.388],[-8.806,0,10.55],[-8.811,0,.823],[-8.63,0,-.07],[-7.981,0,-.516],[-3.888,0,-2.732],[-2.62,0,-3.62]]+kstep

def scripts(base,dst):
    def patch(text,key,raw):
        tag='var '+key+':Array='
        assert text.count(tag)==1
        i=text.index(tag)+len(tag)
        return text[:i]+array(raw)+text[text.index('\n',i):]
    for file in (VT,VS):
        text=(base/file).read_text()
        begin=([[7.5,0,2.20]] if file==VS else [])
        text=patch(text,'porch',begin+porch)
        text=patch(text,'room',room)
        text=patch(text,'to_shed',back)
        save(dst/file,text)
    text=(base/VK).read_text().replace('Vector3(-105.,18.75,-16.)','Vector3(-105.,18.75,-22.)')
    i=text.index('            var p:=global_path')
    q=[[-3.673,0,-1.96],[-3.471,0,-3.155]]+kstep[:-1]
    s=','.join('[%s,%s,%s%s]'%(x,y,v,'+z' if 4<=i<=7 else '') for i,(x,y,v) in enumerate(q))
    text=text[:i]+'            var p:=global_path(home,['+s+'])'+text[text.index('\n',i):]
    save(dst/VK,text)

def main(old,dst):
    if dst==old or dst.is_relative_to(ROOT) or dst.is_relative_to(old):
        sys.exit('Use separate staging and 04 source folders outside the game.')
    for srcpath,entries in [(old,HASH),(ROOT,CODE)]:
        for key,v in entries.items():
            if sha(srcpath/key)!=v:sys.exit('Unexpected baseline '+key)
    before=GLB(old/A)
    protected=retain(before)
    roof()
    perimeter()
    ground()
    approach()
    planting()
    sidecourt()
    M.export(dst/A)
    after=GLB(dst/A)
    verified=verify_rigid(before,after,protected)
    modify_script(old,dst)
    shrubs(old,dst,after)
    scripts(old,dst)
    for file in HASH:print(sha(dst/file),file)
    save(dst/'checks.json',json.dumps(verified,indent=2))
if __name__=='__main__':
    if len(sys.argv)!=3:sys.exit(__doc__)
    main(*[Path(f).resolve() for f in sys.argv[1:]])
