"""Sea descent: guard rails, stone apron, cable posts, wooded banks and roof.
Run Blender from project root after the village grade:
 blender -b -t 2 --factory-startup --python-exit-code 1 -P tools/build_lane_lower.py
No frame or imported texture. Authored Godot world coordinates (metres).
"""
import bpy, math, random, sys, json
from pathlib import Path
from math import cos, sin, pi, tau, hypot, atan2, ceil, floor
from mathutils import Vector
import numpy as np
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
import build_landmarks as mesh
from build_landmarks import box as B, tube as T, beam as L, pts, colbox as C

rng = random.Random(493955)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version = 0
bpy.context.scene.unit_settings.system = 'METRIC'
assets = ROOT / 'assets/village'

def blend(a,b,t):
    return tuple(u + t*(v-u) for u,v in zip(a,b))

def color(c,f=1):
    return ''.join('%02x'%max(0,min(255,round(int(c[i:i+2],16)*f))) for i in (0,2,4))
def vary(c,d=.08):
    return color(c,rng.uniform(1-d,1+d))

def boxline(group,c,a,b,h,w,block=False):
    mid=blend(a,b,.5)
    length=hypot(b[0]-a[0],b[2]-a[2])
    yaw=atan2(b[2]-a[2],b[0]-a[0])
    if block:
        C(group,mid,(length+.018,h,w),yaw)
    else:
        B(group,c,mid,(length+.009,h,w),yaw)

def face(group,c,vertices,flip=False):
    vs=list(vertices)
    if flip: vs.reverse()
    pts(group,c,vs,[tuple(range(len(vs)))])

def both(group,c,vs):
    face(group,c,vs)  # two-sided by the material, no coplanar duplicates

def hull(group,c,bot,top):
    n=len(bot)
    idx=list(range(n))
    if (Vector(bot[1])-Vector(bot[0])).cross(Vector(bot[2])-Vector(bot[0])).y>0:
        idx.reverse()
    vs=list(bot)+list(top)
    ff=[tuple(idx),tuple(i+n for i in reversed(idx))]
    for u,v in zip(idx,idx[1:]+[idx[0]]):
        ff.append((u,u+n,v+n,v))
    pts(group,c,vs,ff)

def stinger(group,c,points,r,n=6):
    for a,b in zip(points,points[1:]):
        T(group,c,a,b,r,seg=n)

def rail(p,start,end,side,offset,pitch=3.2):
    """Continuous W-pressed silver blade with return lips and flared terminals.
    p(distance along grade, signed lateral offset, height over pavement).
    """
    n=max(1,round((end-start)/pitch))
    pitch=(end-start)/n
    def q(s,t,h): return p(s,side*(offset+t),h)
    profile=[(.026,.790),(-.046,.765),(-.066,.731),(.007,.659),
             (-.066,.582),(-.05,.519),(.025,.493)]
    tones=['e6e7df','c8cdd0','a4adb4','dde2e0','b6bec6','909baa']
    for j in range(n+1):
        s=start+pitch*j
        T('WhiteSteelUprights','a3acb6',q(s,.083,-.25),q(s,.083,.764),.058,.055,10)
        T('WhiteSteelUprights','8793a0',q(s,.083,.08),q(s,.083,.16),.066,seg=9)
        for h in [.58,.728]:
            T('WhiteSteelUprights','79818b',q(s,-.077,h),q(s,.028,h),.019,seg=6)
        if j==n:break
        steps=max(1,ceil(pitch/1.55))
        for k in range(steps):
            u,v=s+pitch*(k/steps),s+pitch*((k+1)/steps)
            k1=[q(u,*f) for f in profile]
            k2=[q(v,*f) for f in profile]
            for i,tone in enumerate(tones):
                both('PressedSteelW',tone,[k1[i],k1[i+1],k2[i+1],k2[i]])
            # Narrow aggregate curb, seated into the grade, and an invisible,
            # continuous, separately imported collision shape.
            data=[(u,-.11),(v,-.11),(v,.15),(u,.15)]
            sec=lambda h:[q(d,t,h) for d,t in data]
            hull('DrainLip',vary('b2aea2',.038),sec(-.24),sec(.103))
            hull('RailBarrier-colonly','CollisionProxy',sec(-.18),sec(.85))
    for s,sign in ((start,-1),(end,1)):
        pts1=[q(s+sign*.13*cos(t*pi/12),.022,.64+.149*sin(t*pi/12)) for t in range(-6,7)]
        pts2=[q(s+sign*.133*cos(t*pi/12),-.045,.64+.149*sin(t*pi/12)) for t in range(-6,7)]
        both('PressedSteelW','dadee0',pts1); both('PressedSteelW','c7cdd1',pts2)
        for i in range(len(pts1)-1):
            both('PressedSteelW','b1b9c2',[pts1[i],pts2[i],pts2[i+1],pts1[i+1]])

def wires(p,start,end):
    """The waterfront has dark stay-braced end posts and thin cable droppers,
    not the broad pale guardrail that protects the upper descent.
    """
    n=max(1,round(abs(end-start)/3.9))
    step=(end-start)/n
    g='TerminalRopes'
    for i in range(n+1):
        s=start+step*i
        T(g,'413e43',p(s,0,-.07),p(s,0,1.04),.092,.085,10)
        T(g,'50484c',p(s,0,1.03),p(s,0,1.059),.091,.090,10)
        T(g,'5d5754',p(s,0,.008),p(s,0,.082),.176,.15,8)
        if i in (0,n):
            sign=(1 if i==0 else -1)*(1 if step>0 else -1)
            sf=s+sign*.72
            T(g,'3e3b42',p(s,0,.84),p(sf,0,.053),.067,seg=9)
            T(g,'534b48',p(sf,0,.014),p(sf,0,.081),.125,seg=8)
        if i==n: break
        for h in (.35,.61,.872):
            T(g,'655e56',p(s,0,h),p(s+step,0,h),.0165,seg=6)
            for u in (.025,.094,.91,.975):
                T(g,'403c42',p(s+step*u,0,h),p(s+step*u+.072,0,h),.027,seg=7)
        T(g,'969795',p(s+step*.5,0,.295),p(s+step*.5,0,.926),.021,seg=6)
        for h in (.35,.61,.872):
            T(g,'504a49',p(s+step*.5,0,h-.022),p(s+step*.5,0,h+.022),.031,seg=7)
        boxline('SeasideGuards',None,p(s,0,.43),p(s+step,0,.43),1.2,.158,True)

def power(p,stations):
    g='BreakwaterUtility'
    pole_tops=[]
    for j,s in enumerate(stations):
        q=lambda t,h: p(s,t,h)
        height=7.58+.17*(j%2)
        T(g,'b2b4b5',q(0,-1.3),q(0,height),.136,.082,12)
        T(g,'989da2',q(0,.0),q(0,.5),.155,.139,10)
        T(g+'-colonly','CollisionProxy',q(0,-.16),q(0,2.45),.154,seg=9)
        for h in (.91,1.94,6.24,6.94):
            T(g,'6a7376',q(0,h),q(0,h+.059),.114 if h>4 else .137,seg=9)
        L(g,'7a888b',q(0,6.85),q(-.92,6.85),.067)
        L(g,'89979a',q(0,6.36),q(-.63,6.86),.043)
        T(g,'79868a',q(-.81,6.86),q(-.81,7.7),.032,seg=7)
        cross=[]
        for h in (6.99,7.31,7.63):
            L(g,'7d8991',q(-.81,h),q(-.94,h),.038)
            T(g,'e3dfd3',q(-.95,h),q(-1.048,h),.061,.042,7)
            cross.append(q(-1.03,h))
        pole_tops.append(cross)
    for pair in zip(pole_tops,pole_tops[1:]):
        for a,b in zip(*pair):
            def cable(k):
                x,y,z=blend(a,b,k/15)
                return (x,y-1.93*(k/15)*(1-k/15),z)
            stinger(g,'383c43',[cable(k) for k in range(16)],.013,5)

from lane_profile import down, quay, ROOF_PAD, DOWN_HALF, XD, YD
def cottage():
    """A single, light gray kawara roof, visible from the right upper rail.
    Tiered masonry sill, exposed posts, weatherboards, glass and muntins, gable
    braces and rain leaders also read from the opposite shore and in free view.
    """
    x,y,z,_,_=ROOF_PAD
    w,d=5.15,7.68
    roof_span=w*.5+.68
    roof_len=d*.5+.58
    eave,rise=3.61,1.45
    def p(u,v,t): return (x+u,y+v,z+t)
    g='HillsideCottage'
    B(g,'8e8a81',p(0,.09,0),(w+.31,.64,d+.33))
    B(g,'b4ada0',p(0,.45,0),(w+.37,.12,d+.41))
    B(g,'d5cbb6',p(0,2.07,0),(w,3.18,d))
    C('LowerCottage',p(0,2.4,0),(w+.08,5,d+.12))
    for side in (-1,1):
        u=side*w*.5
        for h in [.6,1.15,3.08,3.45]:
            B(g,'5d493e',p(u,h,0),(.156,.127,d+.18))
        for j in range(6):
            B(g,'635046',p(u,1.94,d*(j/5-.5)),(.137,3.08,.099))
        for t in (-2.5,-.11,2.0):
            frame='604b45'
            def sp(du,v,dt):return p(side*(w*.5+du),v,t+dt)
            B(g,'514a47',sp(.048,1.94,0),(.092,1.65,1.61))
            B(g,'607583',sp(.10,1.95,0),(.042,1.52,1.49))
            B(g,'768d98',sp(.126,2.49,0),(.023,.39,1.49))
            for dt in (-.76,-.384,0,.384,.76):
                B(g,frame,sp(.152,1.94,dt),(.046,1.61,.041))
            for v in (1.17,2.01,2.69):
                B(g,frame,sp(.157,v,0),(.049,.051,1.58))
            for v,c in ((2.78,'504345'),(1.075,'745d50')):
                B(g,c,sp(.084,v,0),(.29,.082,1.78))
        for k in range(36):
            B(g,vary('887265',.14),p(u+side*.06,.83,d*((k+.5)/36-.5)),(.045,.52,d/36-.01))
        # Gable-end timber frame over sun-bleached lime.
        end=side*d*.5
        both(g,'d4c9b0',[p(-w/2,eave,end),p(w/2,eave,end),p(0,eave+rise-.08,end)])
        for j in range(-3,4):
            u=j*.70
            h=rise*(1-abs(u)/roof_span)
            B(g,'655349',p(u,eave+h*.45,end),(.099,h,.159))
        for u in (-w/2,0,w/2):B(g,'625049',p(u,2,end),(.133,3.33,.181))
        for h in (.6,3.1,3.54):B(g,'5d493e',p(0,h,end),(w+.17,.101,.185))
        for j in (-1,1):
            B(g,'786456',p(j*1.35,1.65,end+side*.049),(1.92,2.2,.085))
            for i in range(12):
                B(g,'51463f',p(j*1.35+.158*(i-5.5),1.65,end+side*.11),(.058,2.22,.045))
        # Clay pan roof with alternating courses and rounded silver tile caps.
        gt='CeramicRidges'
        def roof(t,along,lift=0):
            return p(side*roof_span*t,eave+rise*(1.-t**.89)+lift,along)
        for k in range(9):
            a,b=k/9,(k+1)/9
            shape=[roof(a,-roof_len),roof(a,roof_len),roof(b,roof_len),roof(b,-roof_len)]
            both(gt,vary('89919b',.042),shape)
            L(gt,'747b87',roof(b,-roof_len,.007),roof(b,roof_len,.007),.023)
        for end in (-roof_len,roof_len):
            L(g,'524945',roof(0,end,-.06),roof(1,end,-.08),.155,.146)
            T(gt,'737981',roof(0,end,.058),roof(1,end,.052),.078,seg=8)
        for k in range(36):
            t=(k-17.5)*roof_len/18
            c=vary('9fa6ac',.034)
            for a,b in [(0,2/9),(2/9,5/9),(5/9,1)]:
                T(gt,c,roof(a,t,.023),roof(b,t,.023),.045,seg=6)
            T(gt,'7b818a',roof(.986,t,.022),roof(1.006,t,.022),.067,.055,9)
        for end in (-roof_len,roof_len):
            T(gt,'7c7c83',p(0,eave+rise+.109,end),p(0,eave+rise+.25,end),.125,.066,10)
        L(gt,'544847',roof(1,-roof_len,-.069),roof(1,roof_len,-.069),.137)
        T(g,'657070',roof(1.012,-roof_len,-.101),roof(1.012,roof_len,-.101),.053,seg=8)
        a=roof(1.012,-roof_len+.57,-.108)
        b=p(side*(w/2+.15),eave-.45,-roof_len+.57)
        T(g,'635e57',a,b,.047,seg=7)
        T(g,'656459',b,p(side*(w/2+.15),.38,-roof_len+.57),.046,seg=7)
    T(gt,'787d87',p(0,eave+rise+.072,-roof_len-.07),p(0,eave+rise+.072,roof_len+.07),.131,seg=10)
    L(gt,'acafb0',p(0,eave+rise+.18,-roof_len),p(0,eave+rise+.18,roof_len),.079)

def emit():
    """One sRGB-authored, linear-encoded vertex-color material and several
    independently culled groups, not hundreds of objects or unique draw calls.
    """
    finish=bpy.data.materials.new('Seaglass Lane | lime, cedar, tin and leaves')
    finish.use_nodes=True
    finish.use_backface_culling=False
    nodes=finish.node_tree.nodes
    bs=nodes.get('Principled BSDF')
    bs.inputs['Roughness'].default_value=.855
    vc=nodes.new('ShaderNodeVertexColor')
    vc.layer_name='Tint'
    finish.node_tree.links.new(vc.outputs['Color'],bs.inputs['Base Color'])
    total=0
    for k,(vs,fs,colors) in mesh.buckets.items():
        if not fs:continue
        if k.endswith('-colonly'):
            mesh.build_mesh(k)
            print(k, 'collision faces',len(fs))
            continue
        data=bpy.data.meshes.new(k)
        data.from_pydata(vs,[],fs)
        if data.validate(verbose=True): raise RuntimeError(k+' invalid geometry')
        attr=data.color_attributes.new(name='Tint',type='BYTE_COLOR',domain='CORNER')
        bank={c:mesh.col(c) for c in set(colors)}
        linear=np.array([bank[c] for c in colors],dtype='f')
        lengths=np.fromiter((len(f) for f in fs),dtype=np.int32)
        attr.data.foreach_set('color',linear.repeat(lengths,axis=0).ravel())
        data.materials.append(finish)
        obj=bpy.data.objects.new(k,data)
        bpy.context.collection.objects.link(obj)
        data.calc_loop_triangles()
        total+=len(data.loop_triangles)
        print(k,len(vs),'vertices',len(data.loop_triangles),'tris')
    print('TOTAL visible triangles:',total)
    bpy.ops.export_scene.gltf(filepath=str(assets/'LaneLower.glb'),export_format='GLB',export_yup=True,
                            export_vertex_color='MATERIAL',export_animations=False)

def puff(center,a,b,c,tones,nleaf=30,rock=False):
    """Small irregular side-lit crowns. Broken highlights brighten the leafy
    silhouette; shaded undersides keep layers legible behind the white steel."""
    x,y,z=center
    group=('InclineGranite' if rock else 'CrownNear' if a<1.3 else 'CrownWoodland')
    n=7 if not rock else 6
    phase=rng.random()*tau
    def sph(t,h,r):
        return (x+a*r*cos(t),y+b*h,z+c*r*sin(t))
    rings=[]
    for i,(h,r) in enumerate([(-.69,.62),(-.01,1.),(.62,.72)]):
        rings.append([sph(phase+tau*j/n+.27*i+rng.uniform(-.09,.09),
                         h+rng.uniform(-.13,.13),r*rng.uniform(.87,1.13)) for j in range(n)])
    lo=sph(phase,-.98,.12); hi=sph(phase+.52,.96,.23)
    for j in range(n):
        k=(j+1)%n
        face(group,vary(tones[0]),[lo,rings[0][j],rings[0][k]])
        for i in [0,1]:
            q=[rings[i][j],rings[i+1][j],rings[i+1][k],rings[i][k]]
            sh=vary(tones[i+1],.118)
            face(group,sh,q[:3]);face(group,vary(sh,.06),[q[2],q[3],q[0]])
        face(group,vary(tones[3]),[hi,rings[-1][k],rings[-1][j]])
    for j in range(nleaf):
        t=rng.random()*tau
        h=rng.uniform(-.6,1.1)
        r=rng.uniform(.77,.98)*cos(h)
        base=Vector(sph(t,.88*sin(h),r))
        spoke=Vector((cos(t),rng.uniform(-.55,.42),sin(t)))
        tangent=Vector((sin(t),0,-cos(t)))
        sz=min(1.3,(a+c)*.5)*rng.uniform(.16,.39)
        # A pointed folded rosette, not a flat silhouette card.
        sh=tones[min(3,max(0,round(1.65+1.48*h+rng.uniform(-.58,.5))))]
        for side in (-1,1):
            tip=base+sz*(spoke+tangent*side*rng.uniform(.35,.75))
            node=base.lerp(tip,.46)+Vector((0,.23*sz,0))
            d=tangent*.253*sz
            both(group,vary(sh,.105),[base,node+d,tip,node-d])

def tree(x,y,z,r,trunk,fac=1):
    browns=['635440','6c5e4a','756652']
    bark=rng.choice(browns)
    base=Vector((x,y-.29,z))
    fork=base+Vector((rng.uniform(-.21,.21),trunk*.7,rng.uniform(-.23,.23)))
    T('SlopeBark',bark,base,fork,.116*r,.072*r,7)
    T('SlopeBark-colonly','CollisionProxy',base,fork,.11*r,.08*r,7)
    tone=rng.choice(LEAVES)
    for j in range(5):
        a=tau*j/4+rng.uniform(-.36,.36)
        s=rng.uniform(.52,.95)*r if j<4 else .08
        node=base+Vector((s*cos(a),trunk+r*(rng.uniform(0,.44) if j<4 else .78),s*sin(a)))
        T('SlopeBark',bark,fork,node,.055*r,.018*r,6)
        puff(node,r*rng.uniform(.72,.96),r*rng.uniform(.60,.93),r*rng.uniform(.70,.95),tone,int(39*fac))

LEAVES=[('2f4e34','42622d','639238','97b253'),
        ('314f2f','4a6c35','66933d','8fae41'),
        ('315538','437240','639945','95b65b'),
        ('2b4935','3c6837','538736','81a83e'),
        ('334c31','456b34','668536','83ad52')]
ROCKS=[('605e54','777669','949180','a29c8a'),
       ('665d52','7b7568','979584','b2af9f'),
       ('665e4f','787369','999584','a5a294')]

def tuft(x,y,z,s):
    base=Vector((x,y-.058,z))
    for j in range(6):
        t=j*tau/6+rng.uniform(-.6,.6)
        h=s*rng.uniform(.62,1.40)
        v=Vector((h*cos(t),0,h*sin(t)))
        width=Vector((v.z,0,-v.x))*rng.uniform(.043,.092)
        arch=base+v*.39+Vector((0,h*.91,0))
        tip=base+v*.86+Vector((0,h*rng.uniform(.65,1.31),0))
        sh=rng.choice(['718b39','81953d','95a83e','688934','829e47'])
        vs=(base-width,base+width,arch+width*.64,arch-width*.64,tip)
        pts('BendGrass',sh,vs,[(0,1,2,3),(2,4,3)])

def wharf():
    # Cables stop and return at the two ends. The break frames the rise from
    # low water; a hidden stop prevents the walking controller being stranded.
    def along(x,t,h):return quay(x,-1.80+t,h)
    mid=-516.35
    for edge,sign in [(-587.75,1),(-494.25,-1)]:
        wires(along,edge,mid-1.22*sign)
        def ret(d,t,h):return quay(edge+t,-1.80+d,h)
        wires(ret,.11,3.59)
    C('LaunchGap',(mid,1.82,-340.595),(2.53,1.18,.146))
    # Pairs of light coping slabs meet at a recessed, darker cap in the gap.
    for edge,sign in [(-587.9,1),(-494.1,-1)]:
        n=math.ceil(abs(edge-mid)/2.62)
        r=(mid-sign*1.22-edge)/n
        for j in range(n):
            x=edge+r*(j+.5)
            B('TideCoping',vary('c7c0ae',.037),along(x,-.033,.014),(abs(r)-.012,.084,.339))
    B('TideCoping','938f85',along(mid,-.038,.008),(2.44,.034,.336))
    # A short run of two pale utility poles, against the cable rail, not
    # another set of street lamps. Both stay on the landward side of the quay.
    def posts(station,t,h):
        x,gy,z=station
        return (x+t,gy+h,z)
    power(posts,[(-536.95,terrain(-536.95,-326.2),-326.2),(-525.41,1.55,-336.47)])

def fringe():
    # Begin after the cross street. Right rail yields to the inside wooded
    # bank before the last bend. Open the outside rail into the western quay.
    rail(down,2.72,59,-1,DOWN_HALF+.045,3.04)
    rail(down,2.72,43.9,1,DOWN_HALF+.045,3.04)
    for k in range(22):
        a,b=(43.85+(62.7-43.85)*j/22 for j in (k,k+1))
        data=[(a,2.168),(b,2.168),(b,2.5),(a,2.5)]
        def sec(h): return [down(d,w,h) for d,w in data]
        hull('StoneBank-colonly','CollisionProxy',sec(-.27),sec(1.20))
    for i in range(39):
        d=43.85+i*.476
        x,road,z=down(d,rng.uniform(2.99,3.42))
        y=terrain(x,z)
        w=rng.uniform(.69,1.07)
        h=rng.uniform(.73,1.37)
        puff((x,min(road+.57,y+.24),z),w,h,w*.86,rng.choice(ROCKS),0,True)
        if i%3==0:
            puff((x,y+.73,z),.96,1.01,1.06,rng.choice(LEAVES),32)
    for i in range(156):
        d=rng.uniform(3.4,61.8)
        off=(1 if rng.random()<.55 else -1)*rng.uniform(2.34,2.83)
        x,y,z=down(d,off)
        if z< -336.45: continue
        tuft(x,terrain(x,z),z,rng.uniform(.18,.48))

from lane_ground import lane_grade as terrain
def wooded_banks():
    # Selective breaks serve three different sightlines: the patterned flank
    # above, the sea over the tiled roof, and the last bend looking back inland.
    def tuft_group(s,o,r,h):
        x,y,z=down(s,o)
        y0=terrain(x,z)
        puff((x,y0+.36*h,z),r,h,r*rng.uniform(.76,1.1),rng.choice(LEAVES),28)
    for side,start,stop in [(-1,20.3,54.2),(1,4.3,13.3),(1,29.0,59.9)]:
        for s in np.arange(start,stop,1.19):
            width=rng.uniform(.61,1.10)
            t=rng.uniform(2.97,3.50)
            tuft_group(s,side*t,width,rng.uniform(.71,1.34))
        for s in np.arange(start+.8,stop,2.04):
            r=rng.uniform(1.15,1.62)
            tuft_group(s+.32,side*rng.uniform(4.3,5.3),r,r*rng.uniform(1.17,1.72))
    # Woodland clusters and trunks follow the sculpted field exactly; use
    # narrower crowns at the turn so the route still frames the distant sea.
    woods=[(4.3,7.8,1.50,2.86),(6.8,4.9,1.51,1.73),(10.6,6.5,2.12,1.81),
           (12.6,5.7,1.42,1.36),(13.9,8.1,1.82,1.39),
           (16.4,-10.9,1.56,2.21),(20.2,-6.5,1.38,2.27),
           (23.2,-7.3,2.43,2.28),(26.3,-5.4,1.75,2.17),
           (29.5,-7.1,2.13,2.69),(32.2,-5.9,1.93,3.26),
           (36.4,-5.3,1.94,2.42),(39.8,-8.1,2.58,3.35),
           (43.1,-5.8,1.64,2.34),(46.3,-9.2,2.61,2.43),
           (48.4,-5.7,1.93,2.15),(51.6,-6.4,1.51,1.95),
           (28.5,7.12,1.51,1.97),(29.6,11.2,2.16,2.35),
           (32.1,6.4,2.31,3.13),(34.5,11.8,2.54,2.85),
           (36.2,5.3,1.88,2.65),(38.2,8.9,2.24,2.28),
           (41.5,5.45,1.61,2.24),(43.5,11.2,2.58,1.91),
           (46.0,5.80,1.76,2.21),(49.2,7.41,2.09,2.08),
           (51.7,5.17,1.62,1.76),(54.2,7.51,1.74,1.93),
           (57.8,5.58,1.66,1.72),(60.2,6.25,1.93,1.71),
           (62.7,6.33,1.81,1.66)]
    for s,o,r,h in woods:
        x,y,z=down(s,o)
        tree(x,terrain(x,z),z,r,h,.67)
    for x,z,r,h in [(-514.14,-291.9,1.32,2.20),(-523.61,-300.44,1.06,1.65),
                  (-523.48,-292.86,1.17,1.80),(-511.57,-307.05,2.07,2.24),
                  (-515.61,-321.65,2.46,2.24),(-512.70,-328.21,1.99,2.30),
                  (-517.84,-330.45,1.51,1.89),(-509.71,-330.45,1.95,2.27),
                  (-542.93,-323.47,2.03,2.75),(-545.87,-329.11,1.82,1.88)]:
        tree(x,terrain(x,z),z,r,h,.53)
    for i in range(10):
        x=-541.25-1.2*i
        z=-332.6+rng.uniform(-.47,.43)
        y=terrain(x,z)
        puff((x,y+.37,z),1.05,.81,1.14,rng.choice(LEAVES),24)
    for i in range(22):
        x=-516.92+.78*i
        z=-333.29+rng.uniform(-.86,.71)
        y=terrain(x,z)
        puff((x,y+.26,z),1.02,.83,1.22,rng.choice(LEAVES),18)
        if i%2:
            puff((x,y-.1,z-.65),.91,.68,.81,rng.choice(ROCKS),0,True)

def embankment():
    """A faceted return of the upper retaining wall. Relief runs around the
    outside corner; the thick back is hidden in the stepped vegetated bank."""
    g='EmbankmentReturn'
    panels=[(-535.2,21.58,-276.35),(-537.07,21.44,-280.26),
            (-539.50,21.14,-284.85),(-541.12,20.49,-289.23),(-542.88,17.57,-292.79)]
    for a,b in zip(panels,panels[1:]):
        span=hypot(a[0]-b[0],a[2]-b[2])
        n=max(1,round(span/1.20))
        def at(t,h=0,r=0):
            x,y,z=blend(a,b,t)
            return x+.115*h+r,y-h,z-.046*h
        for i in range(n):
            u=i/n;v=(i+1)/n
            bot=[at(u,8.83),at(v,8.83),at(v,8.83,-2.92),at(u,8.83,-2.92)]
            top=[at(u),at(v),at(v,0,-1.58),at(u,0,-1.58)]
            hull(g,'a9a597',bot,top)
            hull(g+'-colonly','CollisionProxy',bot,top)
            hull(g,'b9b3a6',[at(u,.39,.12),at(v,.39,.12),at(v,.39,-.23),at(u,.39,-.23)],
                 [at(u,0,.12),at(v,0,.12),at(v,0,-.23),at(u,0,-.23)])
            for j in range(7):
                if at(v,.35+j*1.155)[1] < terrain(at(v)[0]+1.10,at(v)[2])-.65:break
                def node(k,t,r):return at((i+k)/n,.42+1.155*(j+t),r)
                def diamond(delta,r):
                    return [node(delta,.5,r),node(.5,delta,r),node(1-delta,.5,r),node(.5,1-delta,r)]
                lo=diamond(.015,.022);hi=diamond(.11,.079);inner=diamond(.19,.074)
                sh=vary('c1bdaf',.057)
                both(g,color(sh,.745),lo)
                for k in range(4):
                    both(g,color(sh,.89),[lo[k-1],lo[k],hi[k],hi[k-1]])
                    both(g,sh,[hi[k-1],hi[k],inner[k],inner[k-1]])
        for t in (0.,.49):
            x,y,z=at(t,0,-1.15)
            puff((x,y+.12,z),.85,.64,1.08,rng.choice(LEAVES),22)
    # Dark stump vegetation conceals the open valley end at the last panel.
    x,y,z=panels[-1]
    tree(x-1.8,terrain(x-1.8,z),z,1.82,2.48)
    for j in range(6):
        x=panels[-1][0]-rng.uniform(-.94,1.79)
        z=panels[-1][2]-rng.uniform(-.12,1.2)
        puff((x,terrain(x,z)+1.36,z),1.1,2.43,1.53,rng.choice(LEAVES),32)

cottage()
wharf()
fringe()
wooded_banks()
embankment()
emit()
