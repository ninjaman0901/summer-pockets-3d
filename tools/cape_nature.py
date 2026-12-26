"""Local repairs only. Renew the *existing* beach slipway on its old grade,
fit a continuous low stone toe, and blend natural stone and forest litter on
top of the old deformable island. No road, rail, barrier or seawall generator.
The contact grass and sand below use geometry, not sourced pixels.
"""
from seawall_route import *
from build_seawall import matrix,xyz
from build_lane_grade import Meshes
from seawall_finish import Tile,pigment
from math import tau
import random
rand=random.Random(391799);U=rand.uniform
m=Meshes()
def ramp():
    p=horizontal(d['trails']['LanternBeach'])
    path=smooth(even(p,.099),7.17)
    s=arc(path);n=norm(path)
    forward=unit(np.gradient(path,axis=0))
    k=(np.gradient(forward,axis=0)*n).sum(-1)/np.gradient(s)
    # Pull the tight inner corner back before rolling over the bevel.
    half=.941-.139*ease((s-8.1)/3.6)+.049*np.cos(s*1.36)
    half=np.minimum(half,.879/np.maximum(.0001,abs(k)))
    active=(1.-ease((s-9.64)/1.26))*ease((s-3.33)/.84)
    off=np.r_[-1.,-.982,-.933,-.908,-.891,-.86,-.738,-.56,-.36,-.19,0.,.19,.36,.56,.738,.86,.891,.908,.933,.982,1.]
    lift=np.r_[.012,.084,.094,.081,.018,.005,.002,.001,.0,.0,.0,.0,.0,.001,.002,.005,.018,.081,.094,.084,.012]
    q=path[:,None,:]+n[:,None,:]*half[:,None,None]*off[None,:,None]
    h=field(q)+(.034-.015*ease((s-10.58)/1.25))[:,None]+lift[None,:]*active[:,None]
    # A single native triangle ridge falls between two samples at the toe.
    # The feather is 12 mm at most; the original ground remains unchanged.
    h+=.012*(1.-ease((np.linalg.norm(q-[-49.710,308.],axis=-1)-.137)/.59))
    tu=np.stack(np.broadcast_arrays(s[:,None],off[None,:]),-1)
    matrix(m,'SandSlip',xyz(q,h),[.36,.39,.4],tu,True)
    # Finish the rollover with joined faces at both outside edges, and
    # feather the exit onto sand without a floating end card.
    curvature=float(np.max(np.abs(k)))
    for k,j in enumerate([0,-1]):
        points=np.repeat(q[:,[j]],2,axis=1)
        ys=np.stack([h[:,j],h[:,j]-.19],-1)
        uv=np.stack(np.broadcast_arrays(s[:,None],np.ones((1,2))*.94),-1)
        matrix(m,'SandLip_'+str(k),xyz(points,ys),[.51,.53,.54],uv)
    xx=np.repeat(q[[-1]],2,axis=0)
    yy=np.stack([h[-1],h[-1]-.13],0)
    matrix(m,'SandLip_end',xyz(xx,yy),[.47,.48,.44],np.repeat(tu[[-1]],2,axis=0))
    print('existing beach slip',len(path),'corresponding rows, maximum curvature',curvature)
def raw_rock():
    # The existing keeper's wall has a hard silhouette and should not have
    # a row of detached boulders. Rock is bedded under actual grade; the
    # southern sand tongue and door approach remain free.
    bank=Tile();cover=[]
    def slabs(x,z,r,height,wide,accent=False):
        p=np.array([x,field([x,z]),z])
        if p[1]<-.24 or p[1]>4.66:return
        y=p[1]
        p[1]-=height*.31
        bank.boulder(p,r,height*.856,wide,.966,U(.831,1.062))
        if accent and y>1.817:
            for j in range(4):
                off=np.array([U(-.324,.324)*r,U(.105,.314)*height,U(-.362,.36)*r])
                sz=U(.28,.706)*r
                cover.append(np.r_[p+off,sz,sz*U(.81,1.21),sz*.86])
    for x,z,w,h in [(-56.8,318.33,1.11,1.07),(-57.34,320.95,1.36,1.19),(-56.11,322.61,1.27,1.92),
                    (-56.02,324.04,1.43,1.83),(-56.69,326.01,1.44,1.50),(-57.11,328.06,1.58,1.55),
                    (-57.28,329.61,1.38,1.41),(-59.64,330.29,1.91,1.31),(-62.81,330.78,1.88,1.05),
                    (-66.22,331.09,2.03,1.06),(-69.71,330.88,1.71,1.35),(-71.11,331.53,1.78,1.06),
                    (-74.39,332.27,1.73,1.47),(-76.71,332.46,1.98,1.49),(-79.36,332.36,1.85,1.14),
                    (-83.65,331.75,1.78,1.25),(-85.87,330.96,1.59,1.38),
                    (-49.43,295.12,1.92,1.84),(-48.81,292.03,1.98,2.21),
                    (-49.46,288.57,2.28,2.09),(-50.69,285.17,2.06,1.89),(-51.44,281.64,2.42,1.58),
                    (-52.65,278.42,1.75,1.94),(-53.89,277.11,2.28,2.05)]:
        direct=1 if z<329 else 0
        slabs(x,z,w,h,U(.75,1.13),True)
        for i in range(6):
            r=U(.21,.77)*w
            angle=U(.0,tau)
            dx=w*cos(angle)*U(.74,1.17);dz=w*sin(angle)*U(.72,1.21)
            if direct and x+dx< -57.59:continue
            if z>=329 and z+dz<329.42:continue
            slabs(x+dx,z+dz,r,r*U(1.051,1.71),U(.71,1.18),i%3==0)
    # Low tide: groups of smaller, partly buried outcrops, not a continuous
    # barrier. Leave a gap across the entire beach ramp and sea horizon.
    for u,v in [(-47.24,297.64),(-49.53,293.02),(-52.68,324.87),(-55.52,328.17),
                (-60.51,334.33),(-69.78,334.76),(-76.7,335.),(-84.62,333.61)]:
        for i in range(13):
            x=u+U(-1.71,1.71);z=v+U(-1.48,1.48)
            r=U(.083,.633)
            slabs(x,z,r,r*U(.81,1.17),U(.84,1.293))
    bank.save(m,'Stone_Cape')
    # New foliage follows every original terminal twig and hedgerow root.
    # All three pre-existing BayBark trunks and their collisions remain.
    canopy=[(-57.2,7.89,307.4,1.43),(-56.1,8.34,308.03,1.31),(-58.3,6.82,307.84,1.66),
        (-59,8.51,306.33,1.66),(-60.2,6.96,306.11,1.58),(-59.39,6.36,305.46,1.25),
        (-57.15,6.27,305.4,1.22),(-56.27,6.69,305.2,.92),(-58.31,9.17,305.54,1.42),
        (-60.3,6.45,308.5,1.24),(-58.33,5.59,306.43,1.1),
        (-59.6,7.57,327.54,1.41),(-59.9,8.95,326.4,1.45),(-58.4,9.34,327.3,1.07),
        (-59.2,8.27,325,1.32),(-58.1,7.47,326.3,1.4),(-60.3,7.93,326.4,1.06),
        (-59.72,8.16,320.1,1.21),(-60,7.3,319.1,1.15),(-58.42,7.78,320.5,1.31),
        (-59.4,8.7,319.6,.92),(-58.7,7.1,318.8,.98)]
    for a,c,h,r in [(-55.76,304.9,.91,.84),(-55.6,305.4,1.29,.89),(-56.1,306.2,1.68,1.18),
        (-56,306.64,1.27,.86),(-56.19,307.45,1.42,1.1),(-57.15,305,1.65,1.4),
        (-57.88,306.66,2.4,1.2),(-56.8,306.07,2.3,.91),(-56.46,304.79,2.38,1.01),
        (-57.65,308.49,1.6,1.16),(-59.07,309.19,.86,.74)]:
        canopy.append((a,field([a,c])+h,c,r))
    for x,y,z,r in canopy:
        p=np.array([x,y,z])
        cover.append(np.r_[p,r*1.04,r*.754,r*.96])
        for j in range(8):
            a=j*2.39996+U(-.317,.317)
            v=U(-.424,.664)
            w=U(.402,.72)*r
            offset=np.array([cos(a)*.704,v,sin(a)*.701])*r
            cover.append(np.r_[p+offset,w,w*.779,w*.912])
    # Native grasses and shrubs in the wooded saddle: differing heights in
    # both directions with space left between clumps to see the tree roots.
    trail=next(r for r in plan() if r.key=='cape_wood')
    for j in range(47):
        t=U(2.33,24.35)
        side=1 if j%2 else -1
        x,y,z=trail.point(t,U(2.8,6.14)*side)
        g=field([x,z])
        if g<.7:continue
        w=U(.477,1.22)
        for k in range(4):
            ox=x+U(-.47,.47)*w;oz=z+U(-.427,.424)*w
            r=w*U(.41,.93)
            cover.append(np.array([ox,field([ox,oz])+r*.26,oz,r,r*U(.55,1.13),r*.9]))
    (BASE/'cape_sprays.json').write_text(json.dumps(np.round(cover,4).tolist(),separators=(',',':'))+'\n')
    print('cape tips',len(cover))
def litter():
    data=next(r for r in plan() if r.key=='cape_wood')
    n=256
    zz,xx=np.indices((n,n))
    p=np.stack([xx,zz],-1)*(48./n)+np.array([-129.,263.])+.5*48./n
    radius=np.full((n,n),11.)
    # A soft, variable patch on actual terrain. No second elevation, cut,
    # invisible road, collision surface or trail line in the lighthouse area.
    for j,(a,b) in enumerate(zip(data.q,data.q[1:])):
        ab=b-a
        t=clamp((p-a)@ab/(ab@ab))
        d=np.linalg.norm(p-a-t[:,:,None]*ab,axis=-1)
        radius=np.minimum(radius,d/(1.07+.18*sin(j*.67)))
    arr=np.clip((1.-ease((radius-.27)/1.84))*255,0,255).astype('u1')
    (BASE/'cape_litter.dat').write_bytes(arr.tobytes())
def reeds():
    plot=Tile()
    trail=next(r for r in plan() if r.key=='cape_wood')
    # Angled blades and seed heads to break up the turf, small enough not
    # to block the eye. Ground samples are per tuft, not a hovering lattice.
    spur=horizontal(d['lighthouse_spur_xyz'])[359:]
    beach=horizontal(d['trails']['LanternBeach'])
    def grass(x,z,w,h):
        a=np.array([x,z])
        if any(np.min(np.linalg.norm(line-a,axis=1))<r+w*1.16 for line,r in ((spur,1.684),(beach,1.15),(trail.q,1.38))):return
        y=field([x,z])
        if y<=.9:return
        p=np.array([x,y-.041,z])
        for j in range(rand.randint(6,11)):
            a=U(0,tau);d=np.array([cos(a),0,sin(a)])
            thick=np.array([d[2],0.,-d[0]])*.055*w
            r=U(.55,1.2)*h
            base=p+d*U(.0,.286)*w
            elbow=base+d*.165*w+[0,r*.64,0]
            tip=base+d*U(.48,1.07)*w+[0,r,0]
            color=pigment(rand.choice(['648338','7d913c','456e35','497c38','6e9038','9eab4a','869951']),U(.72,1.08))
            plot.add([base-thick,base+thick,elbow+thick*.68,elbow-thick*.68,tip],[(0,2,1),(0,3,2),(3,4,2)],color)
    for j in range(375):
        t=U(.38,25.65);side=1 if j%2 else -1
        q=trail.point(t,side*U(1.2,4.16))
        w=U(.129,.41);h=U(.098,.327)
        grass(q[0],q[2],w,h)
    for a,b,w,h in [(-57.6,302.4,1.66,3.64),(-58.41,308.04,1.37,1.98),
                   (-61.83,309.79,1.68,2.96),(-73.24,312.18,1.94,3.04),
                   (-77.01,318.19,2.37,3.39),(-78.21,326.32,1.12,2.68)]:
        for j in range(61):
            x=a+U(-w,w);z=b+U(-h,h)
            grass(x,z,U(.139,.46),U(.113,.368))
    plot.save(m,'Leaf_Knoll')
ramp()
raw_rock()
litter()
reeds()
m.save(BASE/'CapeForest.glb')
