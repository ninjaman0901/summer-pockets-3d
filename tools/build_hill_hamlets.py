"""MarketStreet. Rebuild only this kit: blender -b -t 2 --factory-startup --python-exit-code 1 -P tools/build_hill_hamlets.py
The project cottage has its entrance on +Z and fixed wall/porch collisions.
Each small volume is original geometry; there are no sampled reference textures.
"""
import json
import math
import random
import sys
from pathlib import Path
from math import cos, sin, tau

import bpy

BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / 'tools'))
import build_landmarks as kit

# wall, beams, clay tile, ridge height, roof profile, planting, stone height
DESIGN = {
    14: ('f3e7cc', '715047', '76777f', 1.18, 'gable', 'pine', .79),
    15: ('e0d8c6', '51423f', '646876', 1.51, 'hip', 'basket', .54),
    16: ('f0e4ce', '744c3d', '858285', 1.54, 'cross', 'bloom', .93),
    17: ('e3cfaa', '614739', '6a6872', 1.11, 'gable', 'leaf', .62),
    18: ('e4dfce', '614741', '737682', 1.34, 'hip', 'bloom', .53),
    19: ('f1e3c5', '53433e', '676a74', 1.44, 'cross', 'pine', .94),
    20: ('d6d7c6', '815b49', '878384', 1.07, 'gable', 'basket', .71),
    21: ('e2d4c1', '694b40', '6a7182', 1.25, 'hip', 'bloom', .65),
    22: ('d0d9d6', '61473c', '626673', 1.59, 'gable', 'leaf', .87),
}
DK = '3f3536'
SILL = '544343'
MORTAR = '786f69'
CY = '534e53'
Z0 = -.23


def tone(c, gain):
    return ''.join('%02x' % min(255, max(0, round(int(c[i:i+2],16)*gain))) for i in (0,2,4))


def box(c,x,y,z,w,h,d,a=0):
    kit.box(group,c,(x,y,z),(w,h,d),a)


def bar(c,a,b,w,d=None):
    kit.beam(group,c,a,b,w,d)


def tube(c,a,b,w,d=None,n=6):
    kit.tube(group,c,a,b,w,d,n)


def polygon(c,vertices):
    kit.pts(group,c,vertices,[tuple(range(len(vertices)))])


def ridge(p, q, c, w):
    tube(tone(c,.78), p,q,w,n=9)
    tube(tone(c,1.23), (p[0],p[1]+w*.67,p[2]),(q[0],q[1]+w*.67,q[2]),w*.53,n=8)


def roof(height, shape, rise, c, wall, wood):
    # Local U is along the ridge, V down the pitch. Turning the roof also
    # turns the upper gable, verge, drain and ridge tiles.
    turn = shape == 'cross'
    u, v = (2.94,3.28) if turn else (3.28,2.9)
    hip = 1.98 if shape == 'hip' else 0.
    peak = height+rise
    def p(x,y,z):
        return (z,y,Z0+x) if turn else (x,y,Z0+z)
    def face(verts, shade, rev=False):
        if rev != turn:
            verts = verts[::-1]
        polygon(shade,verts)
    for s in [-1,1]:
        r = u-hip
        # Continuous underside and roof with a layered metal fascia.
        a,b,c1,d = p(-r,peak,0),p(-u,height,s*v),p(u,height,s*v),p(r,peak,0)
        face([a,b,c1,d],c,s<0)
        face([(x,y-.12,z) for x,y,z in [a,b,c1,d]],DK,s>0)
        bar(DK,p(-u,height-.068,s*v),p(u,height-.068,s*v),.16,.15)
        tube(tone(c,1.25),p(-u,height+.026,s*v),p(u,height+.026,s*v),.061)
        # Rounded cap courses. Recessed alternating joins are geometry, not a decal.
        for i in range(1,11):
            k = i/11
            span = r + hip*k
            bar(tone(c,.87),p(-span,peak-rise*k+.011,s*v*k),p(span,peak-rise*k+.011,s*v*k),.034,.025)
        count = round(u/.134)
        for i in range(count+1):
            x = u*(2*i/count - 1)
            a0 = max(0, (abs(x)-r)/hip) if hip else 0
            if a0 >= .98:
                continue
            tube(tone(c,rng.uniform(1.05,1.15)),p(x,peak+.013-rise*a0,s*v*a0),p(x,height+.011,s*v),.043,n=6)
        for x in (-1,1):
            if hip:
                ridge(p(x*r,peak+.036,0),p(x*u,height+.028,s*v),c,.079)
            else:
                bar(wood,p(x*(u-.026),peak-.076,0),p(x*(u-.026),height-.076,s*v),.12,.18)
                tube(tone(c,1.23),p(x*u,peak+.012,0),p(x*u,height+.012,s*v),.071,n=7)
        # A hipped return or a plastered timber gable.
        if hip:
            vs = [p(s*u,height,-v),p(s*u,height,v),p(s*r,peak,0)]
            face(vs,tone(c,.96),s>0)
            face([(x,y-.115,z) for x,y,z in vs],DK,s<0)
            bar(wood,p(s*u,height-.07,-v),p(s*u,height-.07,v),.15,.14)
            for j in range(-9,10):
                z = v*j/10
                f = abs(j/10)
                tube(tone(c,1.08),p(s*(r+hip*f),peak+.013-rise*f,z),p(s*u,height+.017,z),.043)
        else:
            x = s*(2.14 if turn else 2.72)
            # Extend slightly under the roof faces, not into the tile courses.
            peak2 = peak - .114
            base = height - .07
            span = v*(1-.05/rise)
            face([p(x,base,-span),p(x,base,span),p(x,peak2,0)],wall,s>0)
            bar(DK,p(x,base,-span),p(x,base,span),.12,.14)
            for j in range(-2,3):
                z = v*j*.31
                bar(wood,p(x,base,z),p(x,peak2-rise*abs(z)/v,z),.105)
        for j in range(-6,7):
            x = j * (u-.25)/6
            bar(tone(wood,.9),p(x,height-.143,s*v),p(x,height+.184,s*(v-.67)),.071,.081)
    ridge(p(-r-.06,peak+.075,0),p(r+.06,peak+.075,0),c,.099)
    # Fill below hip on all sides to avoid sky holes from close in.
    box(DK,0,height-.044,Z0,5.82,.18,4.76)
    box(tone(wood,.85),0,height-.197,Z0,5.65,.131,4.54)


def window(x,y,z,width,height,n,wood,light,side=0,back=False,shade=False):
    # Raised slats frame recessed, amber/blue-gray panes, not mirror-blue walls.
    def trim(c,dx,dy,dz,w,h,d):
        if side:
            box(c,x+side*dz,y+dy,z+dx,d,h,w)
        else:
            box(c,x+dx,y+dy,z+(-dz if back else dz),w,h,d)
    trim(DK,0,0,.024,width+.16,height+.14,.09)
    trim(light,0,0,.076,width,height,.042)
    trim(tone(light,.75),0,height*.365,.105,width,height*.27,.023)
    trim(tone(wood,.87),0,-height*.5-.048,.1,width+.25,.094,.153)
    for j in range(n+1):
        u = width*(j/n-.5)
        trim(wood,u,0,.118,.072 if j in (0,n) else .035,height,.052)
    trim(wood,0,-height*.09,.122,width,.046,.061)
    if shade:
        top = height*.54
        drop = height*rng.uniform(.54,.88)
        x0 = width*.205
        trim(wood,x0,top+.012,.102,width*.59,.052,.183)
        trim('c2a579',x0,top-drop*.5,.165,width*.56,drop,.033)
        for j in range(13):
            trim('977d5c',x0,top-drop*j/12,.184,width*.56,.011,.015)
        for dx in [-.17,.17]:
            trim('7b604b',x0+width*dx,top-drop*.5,.194,.015,drop,.017)
        trim(wood,x0,top-drop,.19,width*.58,.058,.054)


def porch(index,c,wood):
    # Deep canopy with receding cedar tails, copper drip edge and a clear head.
    z1,z2 = 1.82, (3.08 if index%3 else 2.96)
    y1,y2 = 3.03,2.58
    x1,x2 = -2.92, 2.93
    bar(tone(c,.95),(0,y1,z1),(0,y2,z2),x2-x1,.107)
    for j in range(-11,12):
        x = j*.257
        tube(tone(c,1.16),(x,y1+.057,z1),(x,y2+.057,z2+.013),.047,n=6)
        if j%2 == 0:
            bar(wood,(x,y1-.085,z1),(x,y2-.085,z2),.087,.082)
    for i in range(1,5):
        k = i/5
        box(tone(c,.74),0,y1+(y2-y1)*k+.059,z1+(z2-z1)*k,x2-x1,.031,.042)
    box(DK,0,y2-.092,z2,5.91,.167,.094)
    box(wood,0,2.47,2.74,5.36,.131,.14)
    tube(CY,(-2.95,y2-.091,z2+.06),(2.95,y2-.091,z2+.06),.052)
    for sign in [-1,1]:
        x = 2.56*sign
        box(wood,x,1.26,2.74,.116,2.66,.116)
        box('908984',x,.078,2.74,.17,.31,.17)
        bar(wood,(x,2.094,2.74),(x-sign*.32,2.47,2.74),.085,.115)
    # Glazed timber-lattice door, inset rear panel and small sill.
    x = -1.39
    box('473735',x,1.28,1.942,1.86,2.55,.096)
    box(tone(wood,.92),x,.39,2.014,1.77,.45,.086)
    box('73858b' if index%3 else '9b9283',x,1.427,2.003,1.67,1.66,.047)
    for i in range(13):
        box(wood,x+(i-6)*.141,1.42,2.053,.038 if i%6 else .067,1.64,.046)
    for i in range(6):
        box(wood,x,.615+i*.321,2.055,1.76,.036,.043)
    for k in [-1,1]:
        box(wood,x+k*.902,1.275,2.021,.105,2.51,.142)
        box('bb996d',x+k*.059,1.175,2.107,.029,.22,.041)
    box('b6aca0',x,.044,2.168,1.95,.142,.49)
    box(tone(wood,.84),x,2.29,2.039,1.82,.115,.126)
    if index in (14,17,19,22):
        box('e8e0d4',-.244,1.685,1.963,.17,.31,.147)
        box('615a55',-.244,1.685,2.043,.08,.021,.012)
    if index in (14,21):
        box('984e3d',-.192,1.11,2.006,.395,.353,.232)
        box(DK,-.192,1.176,2.124,.316,.034,.015)
    if index in (14,16,19):
        tube('474143',(x,y1+(y2-y1)*(2.365-z1)/(z2-z1),2.365),(x,2.376,2.365),.019)
        tube('fff2c9',(x,2.23,2.365),(x,2.37,2.365),.055,.109,10)
        tube('fff2c9',(x,2.37,2.365),(x,2.435,2.365),.109,.048,10)
        tube(DK,(x,2.412,2.365),(x,2.439,2.365),.114,n=10)


def stone_run(x0,x1,y0,y1,z,rows,rng,side=False):
    # Planar ribbon of irregularly rounded fieldstones. Leave a dark recessed
    # backing in the joints; lean courses back slightly under the cap.
    palette = ['8a807d','aa9c8d','9a9489','aa9d8e','b3ada2','918779','bfb2a2']
    step = (y1-y0)/rows
    for row in range(rows):
        x = x0
        while x1-x>.07:
            w = rng.uniform(.23,.55)
            if x+w>x1-.18:
                w=x1-x
            y = y0+row*step
            d = rng.uniform(.024,.074)-row*.006
            d0,d1 = rng.uniform(.04,.082),rng.uniform(.036,.074)
            ring=[(.014,d0),(d1,.008),(w-d0,.007),(w-.013,d1),(w-.014,step-d0),
                  (w-d1,step-.01),(d0,step-.008),(.013,step-d1)]
            def stone(x,y,z):
                return (z,y,-x) if side else (x,y,z)
            vs = [stone(x+a,y+b,z+t) for t in [-.057,d] for a,b in ring]
            vs.extend(stone(x+w*.5,y+.53*step,z+d+.031) for _ in [0])
            faces=[(j,(j+1)%8,(j+1)%8+8,j+8) for j in range(8)]
            faces.extend((j+8,(j+1)%8+8,16) for j in range(8))
            kit.pts(group,rng.choice(palette),vs,faces)
            x+=w


def crown(x,y,z,rx,ry,rz,clr):
    # Small clipped pine pads; dark undersides, uneven rims, two-tone sun.
    phase=rng.random()*tau
    pts=[]
    n=8
    for j in range(n):
        t = phase+j*tau/n
        f = rng.uniform(.84,1.13)
        pts.append((x+rx*f*cos(t),y+ry*rng.uniform(-.25,.14),z+rz*f*sin(t)))
    pts += [(x+(u-x)*.67,y+ry*rng.uniform(.43,.78),z+(v-z)*.68) for u,_,v in pts]
    pts += [(x,y-ry*.63,z),(x+rx*.12,y+ry,z-rz*.04)]
    kit.pts(group,tone(clr,.73),pts,[(i,(i+1)%n,2*n) for i in range(n)])
    kit.pts(group,clr,pts,[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)])
    kit.pts(group,tone(clr,1.095),pts,[(i+n,2*n+1,(i+1)%n+n) for i in range(n)])


def garden(style,h,wood,index):
    x0,x1 = .082, 2.45
    front = 2.90 if index%2 else 2.814
    x = (x0+x1)/2
    box(MORTAR,x,(h-.48)/2,(1.90+front)/2,x1-x0,h+.48,front-1.90)
    stone_run(x0,x1,-.24,h-.06,front,round((h+.20)/.252),rng)
    if index in (16,19,22):
        box('71634d',x,h,2.332,2.15,.056,.506)
    else:
        box('a9a197',x,h,2.485,2.43,.066,.862)
    if style=='pine':
        # A trained tree with two visible bends; a lighter pad marks each branch.
        px = 1.2 if index == 14 else 1.58
        trunk=[(px,h-.105,2.451),(px+.196,h+.397,2.346),(px-.036,h+.812,2.52),(px-.005,h+1.189,2.567)]
        for i in range(3):
            tube('685340',trunk[i],trunk[i+1],.066-.013*i,.052-.014*i,n=7)
        for j in range(6):
            x0=trunk[j//2+1]
            end=(x0[0]+(-1)**j*(.62-j*.066),x0[1]+.104+.08*(j%2),2.584+.032*j)
            tube('665040',x0,end,.033,.018)
            for a in range(6):
                dx=.234*cos(tau*a/6)
                dy=rng.uniform(-.039,.089)
                dz=.151*sin(tau*a/6)
                crown(end[0]+dx,end[1]+dy,end[2]+dz,.24,.144,.198,rng.choice(['5e8434','729844','6c8a38','9db449']))
        for i in range(6):
            crown(.42+i*.33,h+.066,2.483,.28,.177,.19,rng.choice(['706e62','8e8b72','a39e93','678443']))
    if style in ['bloom','leaf']:
        for j in range(13):
            x = .31+.147*j
            k = .228+.08*cos(j*.545)+(.181 if style=='leaf' else 0)
            crown(x,h+k*.41,2.517+rng.uniform(-.093,.134),.224,k,.232,
                  rng.choice(['5a7d37','809c49','a4b34f','6d9249']))
            if style=='bloom' and j%2==0:
                for i in range(3):
                    crown(x+rng.uniform(-.06,.06),h+k*1.24,2.645+rng.uniform(-.08,.08),.072,.082,.069,
                          rng.choice(['7c8bad','96a3d8','b3b5d9']) if index==16 else rng.choice(['d7b6bf','eab7c9','e6dcd3']))
    if style=='basket':
        for x,r,c in ((.54,.21,'9b765e'),(1.08,.237,'80574b'),(1.95,.288,'67584a')):
            tube(c,(x,h+.012,2.598),(x,h+.386,2.598),r*.56,r)
            tube(tone(c,1.19),(x,h+.34,2.598),(x,h+.389,2.598),r*1.11,n=9)
            for i in range(7):
                angle=i*tau/7
                tip=(x+r*cos(angle),h+rng.uniform(.532,.747),2.598+r*sin(angle))
                tube('739442',(x,h+.32,2.598),tip,.044,.015)
                crown(tip[0],tip[1],tip[2],.101,.079,.084,rng.choice(['81a152','5c873f','98b144']))


def upper(index,wall,wood):
    if index in (15,21):
        box('544343',0,3.302,2.282,5.64,.131,.954)
        box(wood,0,4.083,2.664,5.486,.078,.086)
        for j in range(21):
            x = (j-10)*.265
            box(wood,x,3.698,2.664,.045,.751,.045)
        for x in (-2.65,2.65):
            box(wood,x,4.08,2.30,.079,.086,.806)
            for z in (2.21,2.431):box(wood,x,3.709,z,.051,.747,.046)
    if index==15:
        tube('686366',(-2.19,5.13,2.48),(1.8,5.13,2.48),.019)
        for x in (-2.19,1.8):
            tube('686366',(x,5.13,2.481),(x,5.914,2.481),.017)
        for j,(x,h,c) in enumerate([(-1.62,.54,'e2dbc8'),(-.866,.87,'b5cdd2'),(.45,.658,'ac9c92')]):
            box(c,x,5.11-h*.5,2.48,.58,h,.049)
            box(tone(c,.783),x,5.14-h,2.48,.58,.031,.06)
            for dx in (-.22,.22):box('bb997a',x+dx,5.134,2.48,.048,.088,.069)
    if index in (17,19,22):
        for j in range(14):
            x = 1.464+j*.091
            box(tone(wood, .9 if j%3 else 1),x,4.441,2.108,.074,2.11,.11)
    for x0 in (-1.301,1.307):
        r = 1.237 if index in (17,19,22) and x0>0 else 1.84
        center = .625 if r<1.5 else x0
        window(center,4.425,1.925,r,1.403,5,wood,'657477' if index!=21 else '758481',
               shade=index in (17,21) and x0<0)


def build(index,tall):
    wall,wood,c,rise,profile,plant,h=DESIGN[index]
    height=5.86 if tall else 3.56
    box(wall,0,height*.5,Z0,5.44,height,4.28)
    box(MORTAR,0,-.334,Z0,5.5,1.36,4.37)
    box(tone(wood,.92),0,.373,Z0,5.6,.116,4.43)
    box(tone(wood,.72),0,.789,Z0,5.457,.723,4.295)
    # Grain is interrupted by narrow joints; avoid an equally spaced twin
    # of the front wall on the rear or on both sides.
    for j in range(7):
        box(tone(wood,rng.uniform(.86,1.079)),0,.486+.104*j,Z0,5.467,.098,4.304)
    if index in (14,16,19,22):
        for sign in [-1,1]:
            box(wood,sign*2.514,1.782,1.939,.391,2.782,.071)
        for x in (-2.694,-.408,2.696):
            box(tone(wood,.844),x,height*.5,1.96,.121,height,.131)
        box(wood,0,2.975,1.956,5.525,.169,.131)
        if tall: box(wood,0,3.227,1.974,5.571,.134,.124)
    for sign in [-1,1]:
        # Existing sides facing the passage have full finishes and visible sills.
        box(tone(wood,.84),sign*2.699,height*.5,-2.333,.129,height,.139)
        window(sign*2.719,1.84,-.44,1.578 if index%3 else 2.188,1.14,4,wood,'687477',
               side=sign,shade=index%4==0 and sign>0)
        if tall: window(sign*2.719,4.375,.158,1.915,1.195,4,wood,'7d8182',side=sign)
        window(sign*1.344,1.832,-2.37,1.839,1.209,4,wood,'727877',back=True)
        if tall: window(sign*1.356,4.352,-2.37,1.731,1.303,4,wood,'747c7d',back=True)
        # Footing shadow boards on the side paths.
        box('817971',sign*2.745,.134,-.23,.068,.451,4.339)
    down = (-1 if index%2 else 1)*2.79
    tube('605959',(down,-.156,1.832),(down,height-.31,1.832),.046,n=8)
    tube('605959',(down,height-.31,1.832),(down,height-.125,2.605),.046,n=8)
    for y in (.424,2.28,height-.42):
        tube('948e85',(down,y,1.832),(down,y+.075,1.832),.057,n=8)
    window(1.124,1.745,1.953,2.103,1.369,(7 if index%2 else 4),wood,'666b65' if index%2 else '717d81',
           shade=index in (16,17,20))
    if index in (14,18,22):
        for j in range(13):
            box(wood,.034+j*.181,1.753,2.195,.034,1.534,.071)
        box(SILL,1.124,1.006,2.154,2.345,.111,.168)
    if tall:
        upper(index,wall,wood)
    porch(index,c,wood)
    garden(plant,h,wood,index)
    roof(height,profile,rise,c,wall,wood)


def emit():
    verts, faces, colours = kit.buckets[group]
    mesh = bpy.data.meshes.new(group)
    mesh.from_pydata(verts,[],faces)
    if mesh.validate(verbose=True):
        raise ValueError('Invalid mesh: '+group)
    attr=mesh.color_attributes.new(name='Surface',type='BYTE_COLOR',domain='CORNER')
    rgb={name:kit.col(name) for name in set(colours)}
    for face,c in zip(mesh.polygons,colours):
        for i in face.loop_indices:
            attr.data[i].color=rgb[c]
    mesh.materials.append(finish)
    obj=bpy.data.objects.new(group,mesh)
    bpy.context.scene.collection.objects.link(obj)
    # Record bounds in Godot coordinates before serialization.
    low,high = [tuple(round(op(row[i] for row in verts),4) for i in range(3)) for op in (min,max)]
    assert low[0]>=-3.451 and high[0]<=3.451 and low[1]>=-3.251, (low,high)
    print(group,len(verts),len(faces),'extents (Blender)',low,high)


bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version = 0
bpy.context.scene.unit_settings.system = 'METRIC'
finish=bpy.data.materials.new('Sunwashed plaster and cedar')
finish.use_nodes=True
nodes=finish.node_tree.nodes
principled=nodes.get('Principled BSDF')
principled.inputs['Roughness'].default_value=.928
vc=nodes.new('ShaderNodeVertexColor')
vc.layer_name='Surface'
finish.node_tree.links.new(vc.outputs['Color'],principled.inputs['Base Color'])
lots=json.loads((BASE/'assets/village/hamlets.json').read_text())
for index in DESIGN:
    group='Terrace_%02d' % index
    rng=random.Random(21443+index*53)
    build(index,lots[index]['id']=='Blue')
    emit()
out=BASE/'assets/village/HillHamlets.glb'
bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',export_yup=True,
                          export_vertex_color='MATERIAL',export_animations=False)
if '--save-blend' in sys.argv:
    # Lay out a readable working scene only in the optional source, not the GLB.
    for n,i in enumerate(DESIGN):
        bpy.data.objects['Terrace_%02d'%i].location=((n%3)*9,(n//3)*11,0)
    src=BASE/'source_blender/village/HillHamlets.blend'
    src.parent.mkdir(exist_ok=True,parents=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(src),compress=True)

