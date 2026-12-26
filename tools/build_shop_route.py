"""Shape the cove, lower lane and separate service ramp. Godot metres.
Build: OPENBLAS_NUM_THREADS=1 python tools/build_shop_route.py
Run against an unmodified VillageArt lane input for reproducibility.
"""
from pathlib import Path
import sys, json, math, random, struct
import numpy as np
from build_lane_grade import Meshes,grid_faces,profile
from lane_ground import GLB,sample,project,mix,smooth,ROOT,OUT
from shop_profile import LOWER,RAMP,SHED,POLES,HALF_WIDTH,RAMP_HALF,CAMERAS
import build_lane_upper as kit
from build_lane_upper import face,box,tube,beam,shade
kit.ORIGIN=np.zeros(3)
kit.ROT=np.eye(3)
R=random.Random(18719)
def route(r,w,bank=(-4.,-9.)):
    st,p,side=profile(r,.27)
    return st,p,side,w
A=route(LOWER,HALF_WIDTH); B=route(RAMP,RAMP_HALF)

def shore(x):return -340.825+.009*np.maximum(0.,x+474.)**2

def field(x,z):
    y=np.nan_to_num(sample(x,z),nan=-4.)
    fade=smooth(-498,-491,x)*smooth(-450,-457,x)*smooth(-346,-341.,z)*smooth(-274.35,-281.1,z)
    # Sculpt a complete fill behind the extended seawall rather than a
    # platform over ocean. Its seam dies off under the old apron.
    sea=smooth(-497,-489,x)*smooth(-456,-466,x)*smooth(-343.2,-339.82,z)
    sill=1.431+.022*np.sin(.7*x+.24*z)
    strip=np.maximum(0,np.abs(z+336.7)-3.55)
    beach=mix(y,sill,sea*(1.-smooth(.15,3.8,strip)))
    # Inhabited shelf; step out gently to a rocky shoulder on the east.
    pad=smooth(-494,-488,x)*smooth(-452,-458,x)*smooth(-322,-315,z)*smooth(-274.4,-279.8,z)
    minor=(.07*np.sin(.45*x-.37*z)+.06*np.cos(x*.64+z*.38))
    y=mix(beach,3.2+minor*(1.-smooth(-491,-488,x)*smooth(-457,-460,x)),pad)
    # A soft, climbable exterior and a distinctly cut pale wall above the ramp.
    crest=(6.08+2.73*smooth(-318,-331,z))+.36*np.sin(.44*x+z*.44)
    spur=smooth(-468.75,-460.,x)*smooth(-449.,-455.,x)*smooth(-339,-335.8,z)*smooth(-307,-315,z)
    y=np.maximum(y,mix(-4.,crest,spur))
    # Mid-bank under the branch, with lower main road independent.
    dr,hr=project(x,z,RAMP)
    al,hl=project(x,z,LOWER)
    y=mix(y,hr-.064,1.-smooth(2.03,5.35,dr))
    y=mix(y,hl-.053,1.-smooth(2.55,4.7,al))
    shedx,_,shedz=SHED
    yard=np.maximum(np.abs(x-shedx)-2.0,np.abs(z-shedz)-3.5)
    y=mix(y,2.74,1.-smooth(.26,1.35,yard))
    # Transition to the older coast before touching the original eye line.
    y=mix(beach,y,fade)
    # Raise the low hollow in the triangular ground inside the lower bend.
    # This previously exposed a patch of sea through a tiny hillside sink.
    bowl=smooth(-488,-481,x)*smooth(-469,-474,x)*smooth(-337,-332,z)*smooth(-322,-327,z)
    rise=2.80+.45*smooth(-334,-323,z)+.13*np.sin(x*.58+z*.39)
    y=np.maximum(y,mix(-4.,rise,bowl))
    # Inland shoulder wraps around the rear of the new street so the
    # buildings do not end against a thin shelf suspended over water.
    far=smooth(-475,-462,x)*smooth(-438,-447,x)*smooth(-325,-314,z)*smooth(-278,-288,z)
    knob=3.65+1.5*np.cos((z+302.5)*.12)+.29*np.sin(.35*x+.25*z)
    y=np.maximum(y,mix(-4.,knob,far))
    fade=np.maximum(fade,far)
    # Building footprint elevations from the separate LittleShop atelier.
    # Infill must support plinths, never penetrate floors or cover shutters.
    for xa,xb,za,zb in [(-467.98,-455.82,-302.67,-294.78),(-474.63,-466.85,-288.45,-282.94),(-475.42,-468.35,-283.11,-278.62),(-474.50,-465.21,-294.84,-287.73),(-476.6,-472.88,-315.13,-296.73),(-480.85,-476.61,-318.98,-315.75)]:
        rim=np.maximum.reduce([xa-x,x-xb,za-z,z-zb])
        f=1.-smooth(.06,1.58,rim)
        y=mix(y,3.2,f)
        fade=np.maximum(fade,f)
    # The offset veranda now joins the east side at ordinary road level.
    # Limit the new grading to its parcel, after the ramp merges. This
    # does not touch the branch, side street or older hill route.
    rim=np.maximum.reduce([-469.02-x,x+457.03,-311.7-z,z+301.47])
    cut=1.-smooth(.015,1.32,rim)
    y=mix(y,3.20,cut)
    fade=np.maximum(fade,cut)
    # Match the original quay's exact retaining face. No grass plane
    # may jut through the water-facing face under any nearby camera.
    edge=shore(x)
    patch=smooth(-510.,-505.,x)*smooth(-465.,-468.,x)
    clear=(patch>.0)&(z<edge+.20)
    face_y=mix(-3.12,1.44,smooth(edge+.055,edge+.22,z))
    y=np.where(clear,mix(y,np.minimum(y,face_y),patch),y)
    return y,fade

def patch_old():
    # Keep the primitive, collision mode and coordinates untouched outside
    # the cut. Update only vertices in the shop cove with an overlapping cap.
    for fname,name in [('LaneGrade.glb','LaneSoil-col'),('ground.glb','IslandGround-col')]:
        g=GLB(BASE/fname); p=g.read(name);x,z=p[:,[0,2]].T
        a=(x>-511)&(x<-438)&(z>-345.8)&(z<-274.4)
        y,f=field(x[a],z[a]); old=p[a,1].copy()
        p[a,1]=np.minimum(old,y-.18*f)
        print(fname,'local vertices lowered',int((old-p[a,1]>1.e-5).sum()))
        g.save(OUT/fname)

def open_terminal():
    g=GLB(BASE/'LaneLower.glb')
    for name in ('TerminalRopes','SeasideGuards-colonly'):
        i=g.read(name,'indices'); v=g.read(name)[i]
        branch=(v[:,:,0].min(1)>-494.50)&(v[:,:,0].max(1)<-494.01)&(v[:,:,2].min(1)>-340.506)&(v[:,:,2].max(1)<-336.7)
        keep=i[~branch].copy()
        i[:len(keep)]=keep
        acc=g.doc['accessors'][g.meshes[name]['indices']]
        acc['count']=keep.size;acc['min']=[int(keep.min())];acc['max']=[int(keep.max())]
        print('Opened eastern return',name,int(branch.sum()),'triangles removed')
    data=json.dumps(g.doc,separators=(',',':')).encode()
    data+=b' '*((-len(data))%4)
    blob=g.raw[g.bin-8:]
    hdr=struct.pack('<4sIII4s',b'glTF',2,len(data)+len(blob)+20,len(data),b'JSON')
    (OUT/'LaneLower.glb').write_bytes(hdr+data+blob)

def soil(m):
    xs=np.arange(-498,-438.0,.25)
    zs=np.arange(-346,-274.24,.25)
    x,z=np.meshgrid(xs,zs,indexing='ij');y,k=field(x,z)
    f=grid_faces(x.shape)
    valid=(k.ravel()[f].max(axis=1)>.001)&(y.ravel()[f].max(axis=1)>-3.8)
    slope=np.hypot(*np.gradient(y,xs,zs))
    stone=np.minimum(.87,smooth(.58,1.68,slope))*(1.-smooth(-340,-337,z))
    grass=np.stack([.219+0*x,.331+0*x,.147+0*x],axis=-1)
    color=mix(grass,np.array([.311,.293,.246]),stone[:,:,None])
    color*=(1+.11*np.sin(.43*x)*np.cos(.595*z)+.059*np.sin(.87*x+.61*z))[:,:,None]
    m.add('ShopBank-col',np.stack((x,y,z),axis=-1),f[valid],color)

def paving(m):
    v=[];f=[];c=[];uv=[]
    for name,chain,tone in [('lower',A,[.372,.357,.359]),('ramp',B,[.368,.36,.342])]:
        s,p,side,w=chain
        bands=np.unique(np.r_[np.linspace(-w,w,13),[-w+.076,-w+.175,w-.076,w-.175]])
        width_factor=np.ones_like(s)
        if name=='lower':
            width_factor=.76+.24*smooth(-481.0,-476.45,p[:,0])
        xz=p[:,None,::2]+side[:,None,:]*bands[None,:,None]*width_factor[:,None,None]
        x,z=xz.transpose(2,0,1)
        y=np.broadcast_to(p[:,1,None]+.026,z.shape)-.023*(abs(bands[None,:])/w)**1.65
        if name=='lower':
            # Retain the older concrete throughout the overlapping entrance.
            y=np.where((x< -494.)&(z< -336.77),y-.006,y)
        t=np.stack(np.broadcast_arrays(s[:,None],bands[None,:]/w),axis=2)
        tint=np.ones((*z.shape,3))*tone
        tint[:,0]*=1.09;tint[:,-1]*=1.09
        vv=np.stack([x,y,z],axis=2)
        ff=grid_faces(z.shape)
        trip=vv.reshape(-1,3)[ff]
        if np.median(np.cross(trip[:,1]-trip[:,0],trip[:,2]-trip[:,0])[:,1])<0:ff=ff[:,[0,2,1]]
        f.append(ff+sum(len(a) for a in v));v.append(vv.reshape(-1,3))
        c.append(tint.reshape(-1,3));uv.append(t.reshape(-1,2))
    m.add('ShopPaving-col',np.vstack(v),np.vstack(f),np.vstack(c),np.vstack(uv))

def P(chain,s,u=0.,h=0.):
    st,p,side,_=chain
    x,y,z=(float(np.interp(s,st,p[:,i])) for i in range(3))
    return (x+u*float(np.interp(s,st,side[:,0])),y+h,z+u*float(np.interp(s,st,side[:,1])))

def panel(g,col,x,z,l,w,h,dy,turn=0,hit=False):
    box(g,col,(x,dy+h*.5,z),(l,h,w),turn,hit)

def art():
    # Older coastal slope is densely wooded; rebuild only the new rocky
    # cove edge and ramp shoulder. Inherit original leaf spray material.
    points=[]
    trees=[(-489.1,-330.8,5.8),(-485.1,-328.7,5.1),(-481.8,-326.25,4.2),
        (-480.8,-318.18,4.4),(-477.4,-326.88,4.1),(-476.0,-327.08,5.5),
        (-478.3,-317.3,3.3),(-487.3,-334.63,4.55),(-491.9,-336.58,3.65),(-497.55,-336.37,3.82),(-493.20,-334.56,4.75),(-484.2,-335.65,4.02),
        (-458.4,-331.25,4.65),(-457.3,-325.55,5.1),(-457.0,-319.8,4.0),
        (-454.3,-314.5,4.4),(-455.17,-309.8,4.1),(-451.6,-305.2,4.3),
        (-481.66,-317.75,4.59),(-481.78,-318.37,3.46),(-482.67,-293.3,3.68),(-484.21,-293.1,4.9),(-486.6,-292.4,3.8),(-482.6,-285.5,4.9),(-478.7,-283.0,6.01),(-464.1,-282.6,3.31)]
    # Clustered willow and alder crowns along the toe of the elevated lane:
    # the lower footway remains 4.5m wide; all canopy stems are outside it.
    trees += [(-467.97,-305.26,1.36),(-466.96,-307.71,2.47),
        (-465.65,-309.22,4.31),(-464.53,-311.32,5.29),
        (-463.05,-312.68,5.83),(-462.31,-309.43,5.01),
        (-466.5,-304.76,1.14),(-463.32,-305.95,1.49),
        (-475.95,-326.26,8.17),(-474.42,-327.42,6.24),
        (-475.77,-329.78,5.86),(-479.78,-324.95,5.1),
        (-489.74,-334.78,4.94),(-491.18,-333.08,5.25),
        (-492.81,-334.41,6.14),(-486.22,-334.43,5.37),
        (-487.34,-331.62,5.96),(-494.36,-334.29,5.1),
        (-479.06,-322.44,6.45),(-478.76,-325.87,7.81),(-474.10,-329.84,4.16),
        (-475.57,-327.31,7.39),(-474.23,-326.10,5.31),
        (-464.59,-285.67,4.37),(-466.74,-280.02,5.48),
        (-467.48,-278.99,5.75),(-479.52,-281.87,5.73),
        (-479.42,-279.70,5.52),(-477.74,-281.27,4.84),
        (-475.95,-280.88,5.11),
        (-468.35,-278.66,5.57),(-469.69,-278.43,6.82),(-471.92,-278.44,5.62),
        (-473.65,-278.41,6.04),(-475.22,-278.43,6.03),
        (-466.18,-279.55,5.27),(-464.24,-281.8,4.71),
        (-467.14,-335.37,4.84),(-465.98,-335.88,5.36),
        (-474.63,-326.74,7.83),(-474.61,-325.92,6.62),(-474.16,-327.15,6.36)]
    def erode_crown(x,y,z,r,sy):
        for i in range(8):
            a=R.uniform(0.,6.283)
            off=R.uniform(.41,.83)*r
            rad=R.uniform(.54,1.02)*r
            points.append([x+math.cos(a)*off,y+R.uniform(-.36,.43)*sy,z+math.sin(a)*off,rad,rad*sy,rad*(.73+.36*R.random())])
        points.append([x,y+.32*sy,z,1.04*r,.84*r*sy,1.17*r])
    for x,z,H in trees:
        y=float(field(np.array([x]),np.array([z]))[0][0])
        top=(x+.49*R.uniform(-1.,1.),y+.7*H,z+.31*R.uniform(-1.,1.))
        tube('ShopTimber','87796a',(x,y-.24,z),top,H*.036,8,H*.011)
        for n in range(4):
            a=n*1.571+R.random();r=H*R.uniform(.19,.28)
            p=(top[0]+r*math.cos(a),top[1]+.21*H,top[2]+r*math.sin(a))
            tube('ShopTimber','89745f',(x,y+.46*H,z),p,H*.021,7,H*.006)
        erode_crown(*top,H*.247,1.32)
        if -469.<x<-461. and -314.<z<-304.:
            erode_crown(x,y+H*.317,z,H*.186,1.33)
            erode_crown(x+.37,y+H*.174,z+.11,H*.22,.91)
        if -476.<x<-467. and -279.23<z<-278.025:
            erode_crown(x,y+H*.40,z+.523,H*.254,1.11)
            erode_crown(x,y+H*.81,z+.823,H*.247,1.07)
        if -476.<x<-473.6 and -328.<z<-325.:
            erode_crown(x+1.63,y+H*.973,z+.39,H*.23,.87)
        if -494.<x<-485. and -335.<z<-332.:
            erode_crown(x,y+H*.171,z-.62,H*.268,.81)
    for i in range(245):
        lon=R.uniform(-494,-450); lat=R.uniform(-337.92,-278.3)
        west=(lon< -475.5 and lat< -326.5) or (lon< -483 and -303<lat< -286)
        east=(lon> -460.3 and lat< -317.1) or (lon> -457.8 and -317.1<lat< -301)
        south=-337.7<lat< -332.9 and lon< -476.9
        if not(west or east or south):continue
        dd,_=project(np.array([lon]),np.array([lat]),LOWER)
        rr,_=project(np.array([lon]),np.array([lat]),RAMP)
        if min(dd[0],rr[0])<3.38:continue
        yy=float(field(np.array([lon]),np.array([lat]))[0][0])
        if yy<1.45:continue
        r=R.uniform(.29,.7)
        erode_crown(lon,yy+.39*r,lat,r,.93)
    # Thin ivy masses wrap the lane-facing corner; these are behind
    # the original shed, not on the line between the shutter and freezer.
    foliage_state=R.getstate()
    for j in range(23):
        y=3.48+j*.183
        erode_crown(-476.62+R.uniform(-.08,.097),y,-316.012+R.uniform(-.115,.233),R.uniform(.245,.467),1.03)
    for j in range(13):
        erode_crown(-476.62,7.449+R.uniform(-.21,.14),-318.58+j*.213,.245,.89)
    R.setstate(foliage_state)
    (OUT/'shop_flora.json').write_text(json.dumps({"crowns":[[round(n,3) for n in row] for row in points]},separators=(',',':'))+'\n')

    # Along upper ramp facing downhill (inland): left diamond wall to east,
    # right steel crash barrier faces separately traversable RED shed lane.
    W='ShopDiamond'; C='ShopGuard'; T='ShopUtilities'; D='ShopDitch'
    floor=B[0][-1]
    end=floor-2.76
    def wh(t):
        return 3.86*(1.-float(smooth(14.2,end,t)))+.36
    def wp(t,h,offset=0.):
        return P(B,t,-2.071-h*.15+offset,h)
    # A socketed concrete crib. Each pressed diamond has a narrow deep
    # joint, a sunlit chamfer and a recessed centre rather than a decal.
    for i in range(math.ceil(end/.61)):
        lo=.018+i*.61;hi=min(end,lo+.61)
        if hi<lo+.018:continue
        a=wh(lo);b1=wh(hi)
        corners=[wp(lo,-.243),wp(hi,-.243),wp(hi,b1),wp(lo,a)]
        face(W,'867869',corners)
        face('HillsideLimits-colonly','67645b',corners)
        face(W,'c9bfaf',[wp(lo,a),wp(hi,b1),wp(hi,b1,-1.13),wp(lo,a,-1.13)])
        beam(W,'d2bd9e',wp(lo,a,.026),wp(hi,b1,.026),.165,.084)
        if hi<end-1.02:
            for h in [.035,.95]:
                beam(C,'5d6070',wp(lo,a+h,-.23+.15*h),wp(hi,b1+h,-.23+.15*h),.031,.034)
            for j in range(9):
                t=lo+(hi-lo)*j/9.;top=wh(t)
                beam(C,'414555',wp(t,top+.024,-.237),wp(t,top+1.03,-.087),.024 if j>0 else .045,.031)
        # Side drain formed in short bending spans, each grating is level
        # with the sloped pavement edge and includes the actual drain slot.
        u=-1.68
        face(D,shade('d8cebd',R.uniform(.92,1.06)),[P(B,lo,u-.23,.019),P(B,hi-.007,u-.23,.019),P(B,hi-.007,u+.161,.036),P(B,lo,u+.161,.036)])
        face(D,'655c55',[P(B,lo+.018,u-.095,.035),P(B,lo+.082,u-.095,.035),P(B,lo+.082,u+.039,.042),P(B,lo+.018,u+.039,.042)])
    for j in range(14):
        y=.108+.322*j
        for k in range(36):
            mid=.32+.61*k+.305*(j%2)
            if mid+.30>end or y+.31>wh(mid+.30)-.095:continue
            def diamond(scale,offset):
                return [wp(mid+du*.305*scale,y+dv*.322*scale,offset) for du,dv in [(-1,0),(0,1),(1,0),(0,-1)]]
            row=R.uniform(.92,1.09)
            prev=diamond(.981,.013)
            for rad,dist,colors in [(.926,.039,['e5ccac','d4c0a8','ac9784','b19780']),(.733,.041,['cbb398']*4),(.645,.016,['897565','897564','ecd2b4','dbc0a4']),(.214,.017,['c8af95']*4),(.165,.009,['8a7261']*4)]:
                cur=diamond(rad,dist)
                for r,c in enumerate(colors):
                    face(W,shade(c,row),[prev[r],prev[(r+1)%4],cur[(r+1)%4],cur[r]])
                prev=cur
            face(W,shade('866c59',row),prev)
    for n in range(math.ceil((floor-4.25)/1.52)):
        a=n*1.52+.33;b=min(a+1.52,floor-3.4)
        if b<=a:continue
        for u,h,t,col in [(1.95,.56,.087,'c1c4c0'),(1.983,.475,.088,'858e93'),(1.983,.645,.089,'dcdfd9')]:
            beam(C,col,P(B,a,u,h),P(B,b,u,h),.056,t)
        beam(C,'a8b0ab',P(B,a,2.02,-.23),P(B,a,2.02,.685),.058)
        beam('HillsideLimits-colonly','727d79',P(B,a,1.985,.53),P(B,b,1.985,.53),.061,.28)
    for x,by,z,hh in POLES:
        tube(T,'bcb9af',(x,by-.48,z),(x,by+hh,z),.116,12,.071)
        tube(T,'96938a',(x,by-.021,z),(x,by+.099,z),.137,10,.135)
        tube('HillsideLimits-colonly','85817a',(x,by-.21,z),(x,by+2.6,z),.116,9,.105)
        if z>-325.:
            tube(T,'414147',(x,by+.116,z),(x,by+.889,z),.126,10,.123)
            for k in range(6):
                a=k*math.tau/6.
                xx=x+math.cos(a)*.124;zz=z+math.sin(a)*.124
                beam(T,'e8af45',(xx,by+.148,zz),(xx,by+.858,zz),.048,.032)
        beam(T,'777472' ,(x-.652,by+hh-.52,z),(x+.652,by+hh-.52,z),.039)
        for o in [-.545,.0,.545]:
            tube(T,'e4e5d9',(x+o,by+hh-.53,z),(x+o,by+hh-.29,z),.043,7,.037)
    def tips(row):
        x,y,z,h=row
        return [(x+d,y+h-.31,z) for d in (-.545,0.,.545)]
    old=[(-526.44,y,-336.47) for y in (8.54,8.86,9.18)]
    shop=[(-469.55+dx,10.16,-288.38) for dx in (.29,-.03,-.386)]
    endpoints=[old]+[tips(p) for p in POLES]+[shop]
    for a,b in zip(endpoints,endpoints[1:]):
        for u,v in zip(a,b):
            for i in range(16):
                def wire(t):
                    return ((1-t)*u[0]+t*v[0],(1-t)*u[1]+t*v[1]-2.15*t*(1-t),(1-t)*u[2]+t*v[2])
                beam(T,'5c5652',wire(i/16),wire((i+1)/16),.014,.015)
    # Unpainted mirrored steel and burnt-orange mounting pipe near the fork.
    x,y,z=-468.36,2.985,-321.31
    tube(T,'bd7552',(x,y-.1,z),(x,y+2.63,z),.051,10,.043)
    for zz,xx in [(z-.081,x),(z+.081,x+.02)]:
        tube('ShopMirror','ad634a',(xx,y+2.635,zz-.027),(xx,y+2.635,zz+.018),.342,24,.341)
        tube('ShopMirror','a2b8b9',(xx,y+2.635,zz-.03),(xx,y+2.635,zz+.030),.308,24,.306)
    # Oxide-red corrugated annex, tile roof, muted steel sliding panels.
    S='ShopRedShed'; x,y,z=SHED; w=3.1; dep=5.4
    panel(S,'83574e',x,z,w,dep,2.34,y,hit=True)
    panel(S,'a9a398',x,z,w+.21,dep+.23,.158,y-.176)
    for ns in (-1,1):
        for j in range(47):
            t=z-dep/2.+(j+.5)*dep/47.
            box(S,shade('a36355',R.uniform(.88,1.09)),(x+ns*w*.5,y+1.18,t),(.037,2.35,.054))
    for j in range(27):
        t=z-1.92+(j+.5)*3.84/27
        box(S,shade('778586' if j>10 else 'b44e42',R.uniform(.85,1.09)),(x+w*.5+.086,y+1.115,t),(.063,2.14,.134))
    for sign in (-1,1):
        for j in range(25):
            zr=z+(j/24.-.5)*(dep+.62)
            beam('ShopRoof',shade('959da1',R.uniform(.86,1.13)),(x,y+3.05,zr),(x+sign*(w*.5+.28),y+2.352,zr),.087,.251)
    beam('ShopRoof','797b79',(x,y+3.107,z-dep*.57),(x,y+3.107,z+dep*.57),.136)
    # The oxidised gable's uphill door is only a half bay wide.
    for j in range(35):
        t=z-dep*.5+(j+.5)*dep/35
        box(S,shade('7b7776' if j>17 else 'a34142',R.uniform(.93,1.09)),(x+w*.5+.141,y+1.146,t),(.058,2.199,.151))
    panel(S,'8b7967',x+w*.5+.184,z,.113,dep+.06,.073,y+.021)
    for n in (-1,1):
        panel(S,'aa8a77',x+w*.5+.177,z+dep*.5*n,.104,.119,2.304,y)
    panel(S,'b6a69a',x+.676,z+dep*.5+.746,1.98,.135,1.325,y,hit=True)
    panel(S,'d3c1ae',x+.676,z+dep*.5+.746,2.06,.226,.085,y+1.325)
    panel(S,'c3b6a7',x+2.241,z+dep*.03,1.38,dep+.371,.147,2.636)
    # A narrow two-bay house at the foot of the fork, with a deep
    # overhanging floor; the approach to the foreground shed stays open.
    H='ShopPlaster';U='ShopTimber';K='ShopWindows'
    x,y,z=-478.71,3.195,-317.428
    panel(D,'948c80',x,z,4.081,2.947,.414,y-.367,hit=True)
    panel(H,'ded5c7',x-.04,z+.54,3.977,1.956,2.319,y,hit=True)
    panel(U,'664f49',x,z,3.705,2.899,.19,y+2.211)
    panel(H,'d6cab8',x,z,3.957,2.997,2.255,y+2.362,hit=True)
    for j in range(3):
        xx=x+1.79-j*1.759
        panel(U,'69534b',xx,z-1.346,.11,.136,2.263,y,hit=True)
    for j in range(20):
        xx=x-1.777+3.565*j/19
        panel(U,'795850',xx,z-.457,.166,.048,1.937,y+.10)
    for side in [-1,1]:
        for u in [1.09,-1.08]:
            panel(U,'6e5650',x+u,z+side*1.529,1.205,.093,1.227,y+2.841)
            panel(K,'8f97a5',x+u,z+side*1.581,1.102,.029,1.098,y+2.904)
            panel(U,'796359',x+u,z+side*1.614,.038,.037,1.197,y+2.862)
        panel(U,'836951',x,z+side*1.552,4.001,.073,.082,y+4.46)
        for u in (-.89,.63):
            panel(U,'725c58',x+side*2.031,z+u,.106,.94,1.273,y+2.858)
            panel(K,'9ba8ad',x+side*2.088,z+u,.034,.83,1.098,y+2.911)
            panel(U,'7e6a5e',x+side*2.112,z+u,.033,.044,1.154,y+2.88)
        face(H,'c3b9ab',[(x+side*1.981,y+4.55,z-1.5),(x+side*1.981,y+5.357,z),(x+side*1.981,y+4.55,z+1.5)])
        for i in range(23):
            xx=x-2.29+i*.207
            beam('ShopRoof',shade('a19d99',R.uniform(.89,1.16)),(xx,y+5.409,z),(xx,y+4.524,z+side*1.866),.104,.218)
        beam(U,'71645e',(x-2.362,y+4.463,z+side*1.866),(x+2.361,y+4.463,z+side*1.866),.131,.133)
    # Close the otherwise bare wedge between two poured thresholds.
    panel(D,'b5aba7',-475.074,-316.668,3.417,2.682,.116,3.121)
    # At the far turn the paved mouth widens up to the timber threshold.
    # A continuous concrete apron rather than disconnected garden pieces.
    panel(D,'baada2',-472.248,-292.616,4.928,8.621,.09,3.165,hit=True)
    panel(D,'b6ac9f',-467.719,-289.554,4.405,2.497,.09,3.165,hit=True)
    panel(D,'b7ada3',-473.594,-297.876,2.047,3.485,.09,3.165,hit=True)
    for zz in [-292.27,-294.88,-297.23]:
        beam(D,'94847e',(-474.517,3.256,zz),(-473.008,3.256,zz),.009,.012)
    # Concrete capping and a narrow red reflector near the far cross lane.
    x,y,z=-465.613,3.2,-291.475
    panel(D,'b1a693',x,z,1.964,.173,.92,y,hit=True)
    panel(D,'d0bea4',x,z,1.993,.212,.073,y+.92)
    tube(T,'c88b5c',(x-.79,y,z-.23),(x-.79,y+2.573,z-.23),.053,9)
    tube('ShopMirror','7f5a3f',(x-.79,y+2.323,z-.23),(x-.79,y+2.323,z-.362),.302,20)
    tube('ShopMirror','b0b4b1',(x-.79,y+2.323,z-.36),(x-.79,y+2.323,z-.38),.266,20)
    # Pacific quay wall carried around the cove with full-height concrete,
    # drip wear and continuous cables along the lip, no beach jump.
    Q='ShopSeawall'
    def coast(x):return float(shore(x))
    prev=None
    for i in range(18):
        a=-494.135+i*1.55;b=a+1.55
        z0,z1=coast(a),coast(b)
        face(Q,shade('c4beb3',R.uniform(.94,1.04)),[(a,-1.71,z0),(b,-1.71,z1),(b,1.495,z1),(a,1.495,z0)])
        face(Q,'c8c0b0',[(a,1.495,z0),(b,1.495,z1),(b,1.495,z1+.60),(a,1.495,z0+.60)])
        xx=a+.049
        box(Q,'b6a99b',(xx,.13,z0-.004),(.101,2.655,.058),.0)
        if i%2==0:
            xx=a+.78;q=(xx,1.49,coast(xx)+.192)
            tube(C,'565758',q,(q[0],q[1]+1.05,q[2]),.069,10,.054)
            box(C,'746d65',(q[0],q[1]+.023,q[2]),(.224,.061,.224))
            box(D,'f4d4bb',(xx,1.263,coast(xx)-.111),(.391,.489,.223))
            for vin in (-.12,.0,.102):
                span=R.uniform(.187,.62)
                face('ShopTimber','a15132',[(xx+vin-.024,1.06,coast(xx)-.019),(xx+vin+.017,1.06,coast(xx)-.019),(xx+vin+.009,1.06-span,coast(xx)-.019)])
            tube(C,'54504b',(xx,1.536,q[2]),(xx,2.543,q[2]),.079,11,.065)
            if prev:
                for h in (.365,.668,.974):
                    beam(C,'c9c5bd',(prev[0],prev[1]+h,prev[2]),(q[0],q[1]+h,q[2]),.014,.017)
                beam('HillsideLimits-colonly','727d79',(prev[0],prev[1]+.52,prev[2]),(q[0],q[1]+.52,q[2]),.083,.69)
            prev=q
    # Anonymous ramp is a short unmarked utility access, not a claimed story
    # connection. Picket gate at its true dead end (not before shutter route).
    a=P(B,.1,-1.78,.58);b=P(B,.1,1.88,.58)
    beam(C,'777c74',a,b,.093,.095)
    beam('HillsideLimits-colonly','777c74',a,b,.11,1.08)

if __name__=='__main__':
    BASE=Path(sys.argv[1]).resolve()/"assets/village" if len(sys.argv)>1 else OUT
    if "--orientation-ground-only" in sys.argv[2:]:
        m=Meshes();soil(m);paving(m);m.save(OUT/'ShopGround.glb')
        meta_path=OUT/'shop_route.json'
        d=json.loads(meta_path.read_text())
        d['routes']['entry']=[list(j) for j in LOWER]
        meta_path.write_text(json.dumps(d,indent=2)+'\n')
        raise SystemExit(0)
    patch_old()
    open_terminal()
    m=Meshes();soil(m);paving(m);m.save(OUT/'ShopGround.glb')
    art();kit.export(OUT/'ShopRoute.glb')
    road={k:[list(j) for j in v] for k,v in {'entry':LOWER,'ramp':RAMP}.items()}
    (OUT/'shop_route.json').write_text(json.dumps({'routes':road,'cameras':CAMERAS,'widths':{'entry':4.5,'ramp':3.58},'assumption':'Only lower route connects to shop. Ramp purpose and exact continuity unknown.'},indent=2)+'\n')
