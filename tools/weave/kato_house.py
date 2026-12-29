#!/usr/bin/env python3
"""VillageWeave 04 · rebuild only A02 in a scratch folder from verified 03.
Run from project root: python3 -B tools/weave/kato_house.py OLD_ROOT STAGING_ROOT
Input: assets/village/{KatoResidence,PortHillsideAlleys}.glb and scripts/anime_landmarks.gd under OLD_ROOT.
No scene media, external dependencies besides the project's NumPy and mesh helpers,
nor writes into the game. Distances are design dimensions, not film measurements.
"""
import hashlib, math, random, sys
from pathlib import Path
from collections import defaultdict
import numpy as np
ROOT=Path.cwd().resolve()
sys.path.insert(0,str(ROOT/'tools'))
from anime_mesh_lib import MeshBuilder, shade, mix_rgb
from ground_sampler import GLB
import build_kato_residence as source
A='assets/village/KatoResidence.glb'
L='scripts/anime_landmarks.gd'
B='tools/build_kato_residence.py'
HASH={A:'9ae61dc98d007b4bcfef1a902aefcb4984c782a917cb9d380d5daa7db539bef2',
      L:'3f2af725d0298939a9d2437d088ba98285cce6e272c3b3ce071909f811fe6b26',
      B:'698d81e2f54e542aa5f99042949f3e4d0f74c16946a43495d4a8d9e0273a00d4'}
C='KatoSolids-colonly'
W,S,G,T,F,P,R,LUX=source.W,source.S,source.GL,source.MT,source.CL,source.PL,source.R,source.LG
tim='573d30';brown='6e4d39'; dark='3b2a22';rim='966d49'; iron='3b4146'; paper='c0b8a4'
M=MeshBuilder(seed=41229,col_name=C)
rnd=random.Random(121818)
b=M.box
t=M.tube
beam=M.beam

def prepare(old):
    # Regenerate *only a face provenance index*. The matching accepted mesh,
    # not the legacy builder, supplies all retained colours and positions.
    refs=defaultdict(list)
    previous=source.M.face
    def mark(g,*args,**kwargs):
        frame=sys._getframe(1)
        while frame.f_code.co_name not in funcs:
            frame=frame.f_back
        count=len(source.M.groups[g][3])
        previous(g,*args,**kwargs)
        refs[g].extend([frame.f_lineno]*((len(source.M.groups[g][3])-count)//3))
    funcs=['build_main_house','build_right_projecting_wing','build_kabukimon_gate_and_wall',
           'build_kura_storehouse','build_courtyard_fence_and_roadside']
    source.M.face=mark
    for name in funcs:getattr(source,name)()
    source.M.face=previous
    remove=[
        (162,162), # pier ahead of newly opened connector
        (216,223), (226,236), (246,382), # living, screened partition, kitchen, alcove
        (426,428),(447,463), # opaque blue doors, unrelated decoration
        (473,486), # solid wing and false door only, no roofs, gutters or gate
        (587,588),(592,592),(594,598),(613,618),(629,649),(652,653),(657,723), # cut upper windows; shelves and contents
    ]
    survive={}
    for key in old.meshes:
        indices=old.read(key,'indices')
        assert np.array_equal(np.asarray(source.M.groups[key][3]).reshape(-1,3),indices),key
        lines=np.asarray(refs[key])
        assert len(indices)==len(lines)
        drop=np.zeros(len(lines),bool)
        for lo,hi in remove:drop|=(lines>=lo)&(lines<=hi)
        pos=old.read(key)
        # Reveal a wide door at the veranda; no load path rests on a mid-opening post.
        drop|=(lines==169)&(np.abs(pos[indices][:,:,2]-1.88)<.10).all(1)
        # Old stepping pads bored through the former solid wing; leave the street and jars.
        drop|=(lines==788)&(pos[indices][:,:,0].min(1)>1.)&(pos[indices][:,:,2].max(1)<0.)
        kept=indices[~drop]
        ids,tri=np.unique(kept,return_inverse=True)
        survive[key]=kept
        attrs=old.read(key,'COLOR_0')[ids]
        assert (attrs[:,3]==255).all()
        M.groups[key]=[pos[ids].tolist(),old.read(key,'NORMAL')[ids].tolist(),
                       (attrs[:,:3].astype(float)/255).tolist(),tri.ravel().tolist()]
        print(key,'baseline',len(indices),'retained',len(kept))
    return survive

def timber(x0,x1,y0,y1,z0,z1,col=tim,solid=False,material=W):
    assert x1>x0 and y1>y0 and z1>z0
    b(material,col,((x0+x1)*.5,(y0+y1)*.5,(z0+z1)*.5),(x1-x0,y1-y0,z1-z0),
      hit=solid,bot_ao=.81,top_ao=.975)

def panel(axis,at,u0,u1,y0,y1,width,cols,rows,glass=paper,wood=tim,bottom=.0):
    # axis is normal, u follows the wall. Timber is proud of the infill on both faces.
    def part(g,c,a,l,d,y,h):
        mid=(at,y,a) if axis=='x' else (a,y,at)
        dim=(d,h,l) if axis=='x' else (l,h,d)
        b(g,c,mid,dim,bot_ao=.90)
    u=(u0+u1)*.5;mid=(y0+y1)*.5;h=y1-y0;l=u1-u0
    for k in (u0+.022,u1-.022):part(W,wood,k,.044,width,mid,h)
    for k in (y0+.026,y1-.026):part(W,wood,u,l-.086,width,k,.052)
    if bottom:
        part(W,brown,u,l-.08,width*.48,y0+.02+bottom*.5,bottom-.037)
        for j in range(1,6):part(W,tim,u0+l*j/6.,.012,width*.73,y0+.02+bottom*.5,bottom-.04)
        y0+=bottom
        part(W,wood,u,l-.08,width,y0,.072)
    if glass:
        part(F,glass,u,l-.077,width*.20,(y0+y1)*.5,y1-y0-.080)
    for k in range(1,cols):part(W,wood,u0+l*k/cols,.016,width*.65,(y0+y1)*.5,y1-y0-.072)
    for k in range(1,rows):part(W,wood,u,l-.08,width*.60,y0+(y1-y0)*k/rows,.02)

def vase(x,y,z,r,h,col,glaze='c2ae8c'):
    # Revolved ceramic profile with interior shadow, rolled lip and glaze band.
    spec=[(0,.59),(.055,.63),(.12,.65),(.34,.93),(.51,1.),(.70,.94),(.80,.74),(.87,.52),(.94,.51),(.95,.61),(.995,.61)]
    for j,((v0,a),(v1,d)) in enumerate(zip(spec,spec[1:])):
        tint=glaze if j in (1,6,9) else shade(col,.63+.41*v0)
        t(P,tint,(x,y+h*v0,z),(x,y+h*v1,z),r*a,14,r2=r*d,caps=False)
    t(W,'332f2b',(x,y+.966*h,z),(x,y+.984*h,z),r*.609,14)

def ledge(x0,x1,z0,z1,ylo,yhi,direction,mat,col,hit=True):
    # visual + collision match; ramp is for ease of play, not an inferred filmed slope.
    hi=(yhi if direction=='x' else ylo)
    M.solid(mat,col,[(x0,-.023,z0),(x1,-.023,z0),(x1,hi,z0),(x0,ylo,z0),
                     (x0,-.023,z1),(x1,-.023,z1),(x1,yhi,z1),(x0,ylo if direction=='x' else yhi,z1)],bot_ao=.68)
    if hit:ledge(x0,x1,z0,z1,ylo,yhi,direction,C,'888888',False)

def genkan():
    # Preserve the eaves (original roof rests at 3.42). Street (+X) side
    # reads as old sun-aged cedar/clapboard, with two deeply set window bays.
    timber(.35,4.86,-.03,.104,-5.53,-.56,'787872',True,S)
    timber(4.68,4.85,.104,3.42,-5.50,-.55,'d5c5ae',True,P)
    timber(.2,4.68,.10,3.42,-5.50,-5.35,'afa083',True,P)
    timber(.20,.37,.1,3.42,-5.35,-3.5,'b9aa93',True,P)
    timber(.24,.4,.46,3.62,-3.5,-2.77,paper,True,P)
    timber(.24,.4,.46,3.62,-.74,-.05,paper,True,P)
    timber(.24,.4,2.65,3.62,-2.77,-.74,paper,True,P)
    for z in (-2.77,-.74): b(W,tim,(.33,1.54,z),(.21,2.18,.11),hit=True)
    b(W,dark,(.34,2.64,-1.755),(.23,.14,2.19))
    panel('x',.447,-3.34,-2.73,.48,2.56,.051,3,7,'aeaa98',tim,.46)
    panel('x',.407,-2.70,-.82,2.74,2.99,.047,13,1,'87745f',dark)
    # Low masonry perimeter, inset shade, shallow rain guard and interleaved end battens.
    timber(4.82,4.93,.01,.41,-5.54,-.53,'878781',False,S)
    M.wood_planks(W,4.876,-5.50,4.876,-.55,.404,1.124,'745039',.14,.057)
    for z0,z1 in [(-5.50,-4.90),(-3.43,-3.15),(-1.14,-.55)]:
        b(P,'ddd0b8',(4.856,1.789,(z0+z1)/2),(.043,1.341,z1-z0))
    for z in (-5.48,-4.9,-3.43,-3.15,-1.14,-.61):
        b(W,dark,(4.865,1.90,z),(.129,3.02,.095),bot_ao=.75)
    for y in (.43,1.08,2.46,3.30):
        b(W,shade(tim,.8),(4.872,y,-3.02),(.16,.095,5.04))
    for z0,z1 in [(-4.875,-3.465),(-3.105,-1.18)]:
        for i in range(2):
            s=z0+(z1-z0)*i*.5
            panel('x',4.912+i*.009,s,s+(z1-z0)*.5,1.127,2.414,.061,2,3,'657377',dark)
        b(W,brown,(4.989,1.12,(z0+z1)/2),(.205,.066,z1-z0+.105))
        for z in np.linspace(z0+.102,z1-.102,7):
            b(W,tim,(5.029,1.39,z),(.037,.51,.033))
        b(W,brown,(5.033,1.65,(z0+z1)*.5),(.06,.052,z1-z0+.09))
    panel('x',4.883,-4.875,-3.465,2.52,3.09,.066,12,1,'80745d',dark)
    panel('x',4.883,-3.112,-1.157,2.52,3.09,.066,16,1,'80745d',dark)
    b(T,iron,(4.903,1.343,-.858),(.069,.227,.312))
    b(T,'b6b6aa',(4.944,1.343,-.858),(.019,.086,.174))
    b(T,dark,(4.961,1.343,-.858),(.022,.035,.128))
    b(W,tim,(4.91,3.142,-3.002),(.128,.10,4.84))
    M.wood_planks(W,.19,-5.517,4.68,-5.517,.13,1.52,'563f31')
    for z in (-5.52,-4.55,-3.59):b(W,dark,(.225,1.81,z),(.128,3.22,.129))
    b(W,tim,(.207,1.32,-4.47),(.103,.115,1.92))
    # Real secondary door. 1.55 m clear on the streetward flank of two stowed leaves.
    timber(.37,2.32,.11,2.45,-.70,-.56,tim,True)
    timber(3.99,4.78,.11,2.45,-.70,-.56,tim,True)
    timber(.37,4.77,2.45,3.42,-.70,-.55,'b09d7c',True,P)
    for x in (.44,1.34,2.31,3.99,4.78):
        b(W,dark,(x,1.76,-.578),(.112,3.32,.20),bot_ao=.75)
    for y in (2.48,3.07,3.381): b(W,dark,(2.55,y,-.50),(4.58,.12,.135))
    for j,(u0,u1) in enumerate([(.5,1.295),(1.39,2.25),(4.05,4.715)]):
        panel('z',-.521,u0,u1,.137,2.421,.065,6,2,'bcc9c9',tim,.48)
        for side in [.085,u1-u0-.085]:
            b(T,iron,(u0+side,1.147,-.473),(.027,.18,.021))
    panel('z',-.446,1.45,2.255,.143,2.414,.062,6,2,'d0d7d4',tim,.48)
    b(T,iron,(2.176,1.115,-.401),(.028,.192,.021))
    panel('z',-.508,.512,4.69,2.541,3.012,.065,22,1,'969585',dark)
    b(W,dark,(3.13,.119,-.557),(1.689,.04,.197))
    for z in (-.612,-.511): b(T,'8b7857',(3.132,.141,z),(1.65,.012,.012))
    # Eave with interlocking tile ribs and lath ends, well above head clearance.
    for j in range(14):
        x=2.11+.152*j
        beam(R,M.tint('646a70',.07),(x,2.82,-.438),(x,2.532,.24),.045,.159)
        t(R,'808283',(x-.074,2.851,-.438),(x-.074,2.568,.248),.026,7)
        if not j%2:beam(W,tim,(x,2.75,-.51),(x,2.45,.2),.060)
    b(W,dark,(3.101,2.466,.193),(2.22,.10,.068))
    for x in (2.14,4.05):beam(W,tim,(x,2.12,-.45),(x,2.457,.088),.06)
    # Tiled landing and narrow pale stone sill, weathered mixed gravel in the reveal.
    for j in range(7):
        for k in range(7):
            b(S,M.tint('76848e',.067),(2.24+(j+.5)*.35,.102,-.67-(k+.5)*.369),(.343,.021,.362))
    ledge(2.31,4.00,-.54,.101,.12,.028,'z',S,'b6b4a3')
    for x in (2.14,4.17):
        b(S,'a59f8a',(x,.085,-.255),(.297,.129,.50))
    timber(1.375,2.36,.02,.447,-5.382,-3.165,brown,True)
    timber(2.355,4.71,.02,.448,-5.382,-3.165,brown,True)
    timber(.414,1.39,.02,.447,-5.384,-.698,brown,True)
    for j in range(22):
        z=-.715-(j+.5)*.21
        xmax=4.65 if z<-3.21 else 1.39
        b(W,M.tint('89634b',.085),((.462+xmax)/2,.447,z),(xmax-.462,.023,.205))
    ledge(1.331,2.39,-3.175,-.73,.452,.108,'x',W,'936944')
    for a in np.linspace(1.43,2.29,5):
        b(W,rim,(a,.453-(a-1.33)*.325,-1.94),(.024,.018,2.38))
    # A shallow shoe cupboard, low storage and a rear run of wooden sliding screens.
    timber(4.21,4.66,.155,1.122,-2.916,-.946,'6a4835',True)
    for edge in [-2.73,-1.129]:b(W,dark,(4.43,.146,edge),(.341,.119,.096))
    b(W,'996943',(4.403,1.131,-1.94),(.543,.064,2.06),bot_ao=.65)
    for j in range(3):
        z=-2.88+j*.635
        panel('x',4.191,z,z+.629,.214,1.045,.052,8,1,'715239',tim)
        b(T,'43382d',(4.146,.72,z+.54),(.019,.127,.034))
    b(W,'4b392c',(4.644,1.974,-1.903),(.072,1.29,2.206))
    panel('x',4.595,-2.945,-.891,1.427,2.558,.045,6,4,'b7b6a0',tim)
    for j in range(4):
        x=.485+j*1.034
        panel('z',-5.299,x,x+1.028,.477,2.581,.072,4,7,'b7af95',tim,.436)
    for y in (.469,2.61):b(W,dark,(2.543,y,-5.239),(4.25,.084,.14))
    for z in (-3.357,-4.41,-5.30): b(W,tim,(4.655,1.772,z),(.073,2.652,.087))
    b(W,'694936',(2.534,3.107,-3.031),(4.28,.061,4.77))
    for j in range(12):
        b(W,'543927',(2.558,3.046,-.782-j*.410),(4.185,.073,.043))
    for x in (.984,2.254,3.531):b(W,dark,(x,3.036,-3.03),(.081,.083,4.708))
    # Return wall receives bevelled boards opposite the storage door.
    timber(-5.179,.152,.46,2.758,-3.519,-3.498,'432c21')
    M.wood_planks(W,-5.18,-3.512,.155,-3.512,.456,2.782,'704e38',.126,.057,.69,.975)
    for y in (.535,2.748):b(W,tim,(-2.51,y,-3.557),(5.397,.061,.041))

def mats(x0,x1,z0,z1,rows,cols):
    dx=(x1-x0)/cols
    dz=(z1-z0)/rows
    edge='516452'
    for i in range(cols):
        for j in range(rows):
            x=x0+dx*(i+.5);z=z0+dz*(j+.5)
            color=M.tint('bbbc94',.057)
            b(F,color,(x,.466,z),(dx-.005,.030,dz-.007))
            for sign in (-1,1):
                b(F,edge,(x,.471,z+sign*(dz/2-.015)),(dx-.006,.026,.028))
            # Slightly darker reed wash at the far edge, not a dotted line pattern.
            b(F,shade(color,.86),(x+dx/2-.019,.481,z),(.027,.003,dz-.059))

def doors():
    # Pull both panels into a wide pocket; line of sight passes through real air.
    for z0,z1 in ((.018,3.583),(3.793,5.64)):
        for y in (.459,2.614): b(W,tim,(.422,y,(z0+z1)/2),(.155,.061,z1-z0))
        for x in (.386,.457):b(T,'866c47',(x,.492,(z0+z1)/2),(.014,.01,z1-z0))
    for x,a,d in [(.459,.051,.796),(.412,.795,1.550),(.502,.72,1.471),(.457,5.033,5.653),(.391,4.975,5.596)]:
        panel('x',x,a,d,.486,2.57,.046,3,5,'d9d3be',tim,.628)
        b(T,'3c3330',(x+.028,1.431,d-.065),(.016,.12,.022))
    b(W,dark,(.412,2.692,2.916),(.16,.102,5.827))
    for z in (.024,1.495,3.620,4.923,5.722):
        b(W,brown,(.452,2.922,z),(.086,.390,.063))
    # Fine transoms, dark edge, pale tenons under the veranda.
    for a,d in ((.10,1.397),(1.55,3.534),(3.788,4.883),(4.983,5.65)):
        panel('x',.444,a,d,2.758,3.013,.062,max(4,int((d-a)/.159)),1,'978464',tim)
    # Real side leaves, now with blocking, and a clear unaffected center route.
    M.colbox((.414,1.539,.811),(.127,2.136,1.473))
    M.colbox((.423,1.539,5.301),(.121,2.136,.652))
    for z in (3.708, -.055):
        b(W,tim,(-2.366,2.594,z),(5.422,.119,.161))
        b(W,brown,(-2.366,2.671,z),(5.429,.037,.169))
        b(W,brown,(-2.38,.466,z),(5.232,.053,.116))
    # Stow the room divider by the alcove side, keeping a wide relationship
    # between the two tatami rooms with their own independent garden doors.
    timber(-4.99,-2.939,.454,3.123,3.681,3.755,'c6bdab',True,P)
    timber(-2.945,-.426,2.549,3.123,3.674,3.752,'c9bfa8',False,P)
    for x in (-2.929,-.423):b(W,tim,(x,1.806,3.714),(.098,2.657,.121),hit=True)
    for z in (3.808,3.633):
        for i in range(2):
            x=-4.959+.984*i
            panel('z',z,x,x+.972,.485,2.527,.043,1,1,'cec4ae',tim)
            t(T,'393533',(x+.89,1.419,z-.03),(x+.89,1.419,z+.03),.033,10)
    # Fill the former short gap to the edge post. West partition ends clear of dining.
    timber(-.39,.269,.455,2.64,3.678,3.759,'cabea6',True,P)
    timber(-4.993,.224,2.648,3.119,-.095,-.01,'c4bb9c',True,P)
    timber(-4.987,-4.31,.46,2.58,-.125,.007,'c6bd9f',True,P)
    for x in (-4.305,.185):
        b(W,tim,(x,1.566,-.046),(.106,2.209,.12),hit=True)
    for z in (-3.267,6.062):
        for y in (.5,2.615,3.035):b(W,tim,(-2.38,y,z),(5.28,.089,.078))
        for x in (-4.973,-3.21,-1.06,.157):
            b(W,tim,(x,1.786,z),(.079,2.641,.085))
    for y in (.506,2.614,3.031):b(W,tim,(-4.96,y,1.27),(.075,.077,9.217))
    for z in (-3.257,-.12,1.675,3.73,6.081):
        b(W,brown,(-4.948,1.789,z),(.091,2.65,.092))
    # An unambiguous header and finely joined quarter panels at the north opening.
    panel('z',-.105,-4.238,.076,2.712,3.023,.043,23,1,'9d907a',tim)

def kitchen():
    # E01 04:40 and 15:30: straight glimpse from the open east engawa over
    # the low table to the sink. Leave a real aisle beside the cupboards.
    timber(-4.97,-4.418,.46,1.235,.018,3.56,'695236',True)
    for j in range(6):
        z=.315+.582*j
        b(W,M.tint('a08965',.072),(-4.398,.883,z),(.051,.67,.567),bot_ao=.78)
        b(W,'705848',(-4.364,1.005,z),(.018,.013,.563))
        for y in (.963,1.13):
            b(T,'a2a29b',(-4.33,y,z),(.032,.018,.138))
            for sg in (-1,1):
                b(T,'474b47',(-4.349,y,z+.061*sg),(.036,.022,.014))
    for a,d in ((.026,1.782),(2.529,3.571)):
        b(T,'4f5656',(-4.652,1.266,(a+d)*.5),(.677,.07,d-a))
    for x,dx in ((-4.913,.156),(-4.36,.094)):
        b(T,'848b86',(x,1.266,2.155), (dx,.07,.747))
    b(T,'303d3d',(-4.639,1.239,2.155),(.494,.02,.739))
    # Backing tiles at left; white vertical louvers and an aged paper-white pipe box behind the sink.
    for j in range(4):
        for i in range(7):
            b(P,M.tint('aeb7ab',.057),(-4.891,1.41+i*.205,.134+j*.224),(.033,.202,.221))
    b(F,'d7d2ba',(-4.913,2.002,2.231),(.071,1.441,2.602))
    for z in np.linspace(.932,3.537,22):
        b(W,'b8b297',(-4.86,2.016,z),(.028,1.381,.017))
    for z in (.942,2.14,3.523):b(W,tim,(-4.831,2.014,z),(.052,1.411,.054))
    for y in (1.357,2.728): b(W,brown,(-4.814,y,2.231),(.06,.056,2.636))
    b(T,'9b998e',(-4.805,2.207,2.133),(.184,.564,.464))
    b(P,'e1dacf',(-4.705,2.221,2.133),(.055,.518,.452))
    b(T,iron,(-4.675,2.326,2.133),(.015,.028,.131))
    for z in (2.037,2.223):
        t(T,'686c69',(-4.69,2.057,z),(-4.643,2.057,z),.054,12)
        t(P,'c9bfae',(-4.645,2.057,z),(-4.629,2.057,z),.043,12)
        b(T,iron,(-4.623,2.057,z),(.012,.042,.011))
    def pipe(nodes,r,col):
        for a,d in zip(nodes,nodes[1:]): t(T,col,a,d,r,8)
        for p in nodes[1:-1]:M.sphere(T,col,p,r,r,r,seg=7,rings=4)
    pipe([(-4.811,1.302,2.21),(-4.811,1.534,2.21),(-4.771,1.592,2.21),(-4.606,1.592,2.21),(-4.589,1.521,2.21)],.021,'b5bbb2')
    pipe([(-4.738,1.958,2.069),(-4.738,1.73,2.069),(-4.738,1.71,2.332),(-4.738,1.946,2.332)],.011,'afa797')
    pipe([(-4.805,1.934,2.172),(-4.806,1.882,2.097),(-4.786,1.875,1.95),(-4.72,1.802,1.905),(-4.618,1.606,1.905)],.018,'c8c4b4')
    for z in (2.049,2.37):
        t(T,'717b73',(-4.819,1.311,z),(-4.819,1.385,z),.031,9)
        b(P,'d2cfc2',(-4.819,1.391,z),(.047,.031,.092))
    # Pale tile return behind the dining table. Kitchen details stay in the two
    # views in which the front counter and side profile can actually be seen.
    timber(-4.958,-4.611,.462,1.163,-2.764,-.194,'937953',True)
    b(T,'777c7a',(-4.77,1.188,-1.478),(.428,.065,2.609))
    for i in range(12):
        z=-2.661+.213*i
        for j in range(5):b(P,M.tint('8e999a',.047),(-4.901,1.318+j*.218,z),(.046,.213,.208))
    for j in range(4):
        z=-2.429+.631*j
        b(W,M.tint('987c50',.065),(-4.601,.836,z),(.029,.611,.619))
        b(T,iron,(-4.567,1.048,z),(.045,.032,.099))
    # Rounded kettle, two small wash bottles, stacked bowls, an unmarked rack.
    t(T,'949791',(-4.624,1.303,.475),(-4.624,1.451,.475),.151,18,r2=.122)
    t(T,'737979',(-4.624,1.451,.475),(-4.624,1.485,.475),.13,18,r2=.041)
    t(T,iron,(-4.624,1.485,.475),(-4.624,1.502,.475),.031,12)
    t(T,'999c90',(-4.624,1.362,.362),(-4.624,1.454,.221),.041,8,r2=.023)
    pipe([(-4.624,1.407,.344),(-4.624,1.577,.373),(-4.624,1.607,.424),(-4.624,1.607,.539),(-4.624,1.565,.588),(-4.624,1.407,.6)],.017,'302b27')
    b(T,'76756b',(-4.737,1.55,3.098),(.351,.033,.765))
    for z in (2.751,3.453): b(T,iron,(-4.834,1.424,z),(.022,.253,.02))
    for j,z in enumerate([1.509,1.646,2.811,2.978,3.105,3.27]):
        y=1.302 if j<2 else 1.569
        h=[.189,.236,.167,.154,.223,.19][j]
        c=['637e64','bdd0bb','ac856b','9e694f','8baca8','b0a276'][j]
        x=-4.712
        t(T,c,(x,y,z),(x,y+h*.77,z),.049,9)
        t(T,c,(x,y+h*.77,z),(x,y+h,z),.049,9,r2=.027)
        t(P,'cbbca6',(x,y+h,z),(x,y+h+.025,z),.028,9)
        t(F,'e3dec5',(x,y+.052,z),(x,y+.095,z),.051,9)
    # From the TV side of the living room this screen frames the opening, not a wall to cross.
    for z in (.025,3.581): b(W,tim,(-3.197,1.539,z),(.088,2.144,.083))
    b(W,tim,(-3.197,2.57,1.799),(.09,.122,3.65))
    panel('x',-3.202,.072,1.271,.497,2.535,.064,1,1,'c3bba6',dark)
    M.colbox((-3.202,1.514,.676),(.065,2.03,1.193))
    t(T,'2b292a',(-3.253,1.434,1.16),(-3.151,1.434,1.16),.035,12)
    # Very pale utility room behind the living room. Retain the old front door sight line.
    b(F,'c6bba2',(-2.366,.452,-1.685),(5.203,.019,3.092))
    for x in (-3.221,-1.508):b(W,'ae9f82',(x,.464,-1.715),(.018,.007,3.078))
    for j in range(3):
        x=-3.306+.967*j
        panel('z',-3.198,x,x+.947,.514,2.587,.052,3,6,'cdc3a8',brown,.355)
    b(W,tim,(-1.873,2.622,-3.197),(2.956,.071,.1))
    # A small yellow-wood table and two backs, offset from the centre of circulation.
    b(W,'bd9058',(-3.921,1.176,-1.716),(1.197,.065,.742),hit=True)
    for s in (-1,1):
        for q in (-1,1):b(W,'99713f',(-3.921+.524*s,.814,-1.716+.318*q),(.065,.714,.067))
        z=-1.716+s*.582
        b(W,'b38750',(-3.774,.901,z),(.453,.051,.415),hit=True)
        for k in (-1,1):
            b(W,'966739',(-3.774+.187*k,.676,z-s*.165),(.048,.435,.051))
            beam(W,'af7940',(-3.774+.187*k,.464,z+s*.147),(-3.774+.187*k,1.37,z+s*.219),.048)
        for y in (1.185,1.306):
            b(W,'bd8b51',(-3.774,y,z+s*.21),(.443,.099,.042))
    # CRT, low lattice cabinet and four unlabelled panes, facing the long axis of the low table.
    timber(-1.11,.181,.49,2.615,-.128,-.012,'cfc7af',True,P)
    b(W,tim,(-1.108,1.539,-.016),(.092,2.149,.137))
    timber(-1.026,.081,.487,.936,.02,.585,'7e5338',True)
    b(W,'ac7949',(-.471,.939,.291),(1.165,.042,.61))
    b(W,'4b382f',(-.571,.714,.594),(.821,.282,.021))
    b(T,'575350',(-.659,.663,.613),(.536,.117,.035))
    b(T,'2c302f',(-.661,.681,.634),(.331,.034,.01))
    for j in range(4):b(W,'996b3f',(-.137,.572+.087*j,.616),(.227,.046,.047))
    b(T,'888983',(-.47,1.249,.286),(.712,.582,.468))
    b(T,'b0ad9e',(-.47,1.266,.518),(.782,.573,.066))
    b(T,'383836',(-.47,1.292,.557),(.698,.472,.037))
    b(G,'657375',(-.47,1.294,.584),(.639,.437,.026),bot_ao=.61)
    b(T,'333738',(-.224,1.027,.558),(.113,.014,.014))
    panel('z',.023,-.949,.025,1.79,2.224,.053,4,1,'d1c7b2',tim)

def home():
    doors()
    mats(-3.195,.213,.03,3.633,4,2)
    for j in range(15):b(W,M.tint('88644a',.056),(-4.097,.448,.139+.237*j),(1.776,.024,.234))
    b(W,tim,(-3.212,.469,1.833),(.033,.045,3.604))
    # E18 12:55: wine-red low table, four violet seat pads on the two long sides.
    cx=-1.932;cz=1.927
    b(W,'582e23',(cx,.798,cz),(.888,.067,1.385),hit=True)
    b(W,'743933',(cx,.837,cz),(.858,.014,1.349))
    M.colbox((cx,.614,cz),(.745,.257,1.203))
    for s in (-1,1):
        b(W,'562719',(cx+s*.351,.743,cz),(.06,.079,1.174))
        b(W,'653222',(cx,.743,cz+s*.597),(.711,.079,.061))
        for end in (-1,1):
            b(W,'592b22',(cx+s*.353,.613,cz+end*.582),(.075,.278,.082))
            x=cx+.785*s;z=cz+.35*end
            b(F,'675073',(x,.512,z),(.529,.063,.517),bot_ao=.58)
            b(F,'765583',(x,.542,z),(.478,.015,.466))
            for q in (-1,1):b(F,'91698a',(x+.246*q,.545,z),(.009,.007,.447))
            b(F,'55385d',(x,.552,z),(.021,.006,.018))
    kitchen()
    mats(-4.903,.228,3.801,6.075,2,3)
    # The display, alcove and side ledge form an L. E01 05:00 and E08 14:25;
    # only the relative grouping is evidenced. Keep an empty, walkable foreground.
    timber(-4.964,-4.229,.483,.597,3.81,6.061,'5f392a',True)
    timber(-4.98,-4.919,.597,2.636,3.808,6.08,'8d8257',False,P)
    timber(-4.98,-4.275,2.578,3.11,3.809,6.075,'a58a65',False,P)
    b(W,tim,(-4.253,2.586,4.953),(.146,.104,2.288))
    for z in (3.848,4.873,6.035):t(W,'573927',(-4.267,.493,z),(-4.267,2.61,z),.055,11,r2=.049)
    for lo,hi,count in [(.597,1.154,2),(2.179,2.536,4)]:
        timber(-4.908,-4.372,lo,hi,4.879,6.047,'705136',True)
        for j in range(count):
            z=4.922+j*1.08/count
            panel('x',-4.329+j%2*.018,z,z+1.089/count,lo,hi,.046,1,1,'d5ccb9',dark)
            t(T,'372825',(-4.336,(lo+hi)*.5,z+.081),(-4.274,(lo+hi)*.5,z+.081),.021,9)
    b(W,'80543b',(-4.566,1.17,5.46),(.618,.066,1.142))
    # Standing blue plate on a wood support, small nonfigurative framed keepsake alongside.
    b(W,tim,(-4.63,1.224,5.193),(.12,.056,.181))
    for x,r,c in [(-4.64,.161,'d1ddcd'),(-4.624,.148,'669594'),(-4.608,.135,'d1ded1'),(-4.592,.11,'9daea1'),(-4.576,.104,'c3d2c4')]:
        t(P,c,(x,1.371,5.193),(x+.017,1.371,5.193),r,28)
    b(W,dark,(-4.633,1.418,5.772),(.055,.429,.319))
    b(F,'b1936a',(-4.595,1.423,5.772),(.026,.379,.27))
    b(F,'7b7055',(-4.577,1.424,5.772),(.019,.313,.218))
    # Silk and ink: original, unlettered abstract brushwork. No borrowed lettering.
    b(F,'55514b',(-4.875,1.692,4.349),(.039,1.585,.455))
    b(F,'cfc6ad',(-4.851,1.694,4.349),(.019,1.16,.375))
    for y in (.9,2.489):t(W,tim,(-4.866,y,4.093),(-4.866,y,4.605),.021,10)
    for j in range(5):
        for k in range(9):
            a=4.209+.03*k; y=1.36+j*.124+.065*math.sin(k*.659+j*1.23)
            d=4.209+.03*(k+1); y1=1.36+j*.124+.065*math.sin((k+1)*.659+j*1.23)
            beam(F,['56685c','798076','71785e','ad9b77','7f8271'][j],(-4.832,y,a),(-4.832,y1,d),.013,.009)
    # Brushed mounting roller and a small dark tray: low contrast, no legible text.
    b(W,'563124',(-4.423,.644,4.631),(.277,.091,.313))
    b(W,'70442d',(-4.421,.695,4.629),(.298,.036,.339))
    for x,z,w,d,h in [(-4.463,4.004,.29,.198,.654),(-4.488,4.226,.31,.211,.681),(-4.104,5.738,.225,.227,.159),(-4.115,5.485,.209,.2,.143),(-4.164,5.214,.171,.182,.267)]:
        y=.597 if x<-4.3 else .483
        b(F,'ac8858',(x,y+h*.5,z),(w,h,d),bot_ao=.763)
        b(F,'c2a071',(x,y+h-.01,z),(w+.009,.023,d+.009))
        b(F,'c8ae7c',(x,y+h+.004,z),(w,.007,.041))
        b(F,'776044',(x+w*.5,y+h*.616,z),(.012,.021,d*.278))
    timber(-4.194,-3.075,.482,.879,3.834,4.14,'754a32',True)
    b(W,'885537',(-3.637,.896,3.976),(1.177,.043,.354))
    panel('z',3.847,-4.098,-3.425,.922,2.364,.045,4,8,'aba68f',tim)
    vase(-3.848,.92,4.00,.107,.457,'d4d3c9','babca9')
    vase(-3.353,.92,4.004,.136,.256,'658d8e','d5cfb6')
    for a in (-3.122,-2.137,-1.144):b(W,brown,(a,1.812,6.151),(.051,1.685,.047))
    for y in (1.018,2.645):b(W,brown,(-2.138,y,6.104),(2.164,.063,.161))
    M.wood_planks(W,-3.13,6.140,-1.13,6.140,.488,1.,'846447',.148)
    M.colbox((-2.14,1.765,6.19),(2.072,1.59,.056))

def court():
    # The long through street is not part of this dirt-and-gravel yard.
    # Thin irregular stepping stones on a packed-earth bed, ending shy of old J seams.
    # A continuous patch of packed earth whose outer edge follows each
    # stepping-stone and eases back to the older yard tone. Two-dimensional
    # jitter changes only the pigment boundary, never the playable floor.
    earth='EarthRock'
    sand=random.Random(20261229)
    def paving(i,j):
        x=1.78+(3.063/18)*i
        z=-.352+(3.735/22)*j
        if i not in (0,18):x+=sand.uniform(-.036,.036)
        if j not in (0,22):z+=sand.uniform(-.036,.036)
        edge=2.923+.175*math.sin(x*3.1)+.129*math.sin(x*6.8)+.266*(x-3.05)
        cover=min(1.,max(0.,(edge-z+.15)*1.7))
        tide=min(1.,max(0.,min(.398-x+4.763,x-1.737)+sand.uniform(-.037,.037))*3.93)
        xfade=1.-min(1.,max(0.,(4.804-x)*1.852))
        wet=min(1.,max(0.,.41*math.sin(3.14*x+z*1.33)+.331*math.cos(2.22*z+.16*x)+.39))
        c=mix_rgb('b8a786','ab9d81',wet)
        c=mix_rgb('b9af97',c,tide*cover*(1-xfade))
        c=shade(c,sand.uniform(.957,1.039))
        y=.0283+.0017*wet
        return ((x,y,z),c)
    surface=[[paving(i,j) for j in range(23)] for i in range(19)]
    for i in range(18):
        for j in range(22):
            quad=[surface[i][j],surface[i][j+1],surface[i+1][j+1],surface[i+1][j]]
            M.face(earth,'b5a68e',[p0 for p0,_ in quad],n=(0.,1.,0.),vcols=[col for _,col in quad])
    for x,z,dx,dz,yaw in [(3.904,2.127,.752,.459,.15),(3.484,1.581,.637,.46,.08),
                          (3.185,1.014,.707,.452,-.045),(3.079,.465,.832,.466,-.09)]:
        b(S,M.tint('b8b3a0',.072),(x,.036,z),(dx,.031,dz),yaw=yaw,bot_ao=.63)
        for k in range(3):
            xx=x+dx*rnd.uniform(-.4,.3); zz=z+.28
            for h in (-.049,.046,.024):
                M.face(F,rnd.choice(['727541','768042','818548']),[(xx-.022,.025,zz),(xx+.023,.025,zz+.01),(xx+h,.081+rnd.uniform(-.005,.016),zz-.03)])
    for j in range(68):
        x=sand.choice([1.886,2.117,4.334,4.63])+sand.uniform(-.22,.22)
        z=sand.uniform(-.25,2.363)
        r=sand.uniform(.007,.021)
        t(earth,sand.choice(['8d7b62','ab9a7f','bca88c']),(x,.026,z),(x+.013,.041,z),r,5,r2=.55*r)
        if j%4==1:
            for q in range(5):
                dz=sand.uniform(-.07,.07);dx=sand.uniform(-.045,.045)
                M.face(F,sand.choice(['7b8943','7b8245','72783b']),[(x+dx,.028,z+dz),(x+dx+.02,.028,z+dz+.018),(x+dx+.024,.07+sand.uniform(0,.053),z+dz+.03)])
    for x,z,dx,dz in [(3.46,.734,.191,.109),(2.799,.831,.129,.161),(4.074,1.867,.136,.091),(3.768,2.411,.12,.15)]:
        M.fieldstone_boulder(S,'a39f8d',(x,.023,z),dx,.031,dz,yaw=.43,sides=7)
    # Raked gravel bands to left and right of the inlet and near the inner wall.
    for side,x in enumerate((2.037,4.463)):
        width=.374 if not side else .46
        for idx in range(23):
            z=-.307+idx*.103
            reach=(1.-max(0.,idx-13)*.078)*width*sand.uniform(.79,1.13)
            center=x+(.5 if side else -.5)*(width-reach)
            a,z1=center-reach*.5,z+.104
            M.face(earth,'958b75',[(a,.0306,z),(a,.0306,z1),(a+reach,.0306,z1),(a+reach,.0306,z)],vcols=[shade('988b72',sand.uniform(.91,1.032)) for m in range(4)])
        for i in range(95):
            xx=x+rnd.uniform(-.49,.49)*width;zz=-.266+2.311*rnd.random()**1.57
            rad=rnd.uniform(.009,.031)
            t(S,rnd.choice(['a8977d','8c897a','827961','b0a892']),(xx,.027,zz),(xx+.005,.038+rad*.34,zz),rad,5,r2=rad*.65)
    # Keep the single existing lattice to the left of the gate and a distinct solid right partition.
    for x,z,size,h,depth,c in [(4.33,4.673,.416,.59,.496,'afa78c'),(4.255,5.049,.307,.439,.313,'c0bca1'),
                               (4.15,6.153,.413,.857,.34,'c7bdab'),(3.53,4.38,.221,.176,.291,'b6ad9a'),
                               (3.997,4.223,.235,.236,.185,'9f9d85')]:
        M.sphere(S,c,(x,.66*h,z),size,h,depth,seg=9,rings=6,fuzz=.196)
        M.colbox((x,.63*h,z),(1.44*size,1.25*h,1.4*depth))
    b(W,'99764c',(4.382,1.179,-1.566),(.284,.029,.672))
    for j,z in enumerate((-1.713,-1.417)):
        b(P,'d2d0bd',(4.375,1.262,z),(.188,.141,.168))
        b(P,'e8e3d5',(4.375,1.33,z),(.206,.027,.191))
        b(F,'584635',(4.375,1.347,z),(.162,.01,.153))
        for k in range(9):
            ang=k*.699
            px=4.375+.081*math.cos(ang);pz=z+.078*math.sin(ang);py=1.432+.061*j+.079*rnd.random()
            t(W,'506538',(4.375,1.346,z),(px,py,pz),.005,5)
            M.sphere(F,M.tint('537641',.219),(px,py-.026,pz),.037,.045,.028,seg=6,rings=4)
            if j:M.sphere(F,rnd.choice(['bd5350','bd8881','cd7469']),(px,py+.027,pz),.021,.024,.024,seg=6,rings=4)
    for z in (1.29,3.729):
        sign=1 if z<2 else -1
        for i in range(3):
            b(W,shade(brown,.91-i*.09),(5.21,2.293+i*.119,z+sign*(.043+.053*i)),(.344+.086*i,.099,.25+.094*i))
        b(T,'514d42',(5.15,.452,z),(.184,.102,.185))
    # Faint stiles and a metal ridge glint on the front face.
    for j in range(7):
        b(W,tim,(5.251,1.306,-.434+j*.241),(.041,1.843,.022),bot_ao=.70)
    for x,z,y1,y2 in [(3.996,6.862,1.416,1.96),(4.031,6.865,1.59,2.381),
                       (4.152,6.963,2.317,2.767),(4.266,7.029,2.925,3.352)]:
        # Branch ends overlap the live native spray meshes, including the layered canopy.
        q=(x+.46*(y2<2.8)-.41*(y2>=2.8),y2,z-.60)
        t(W,'594736',(x,y1,z),q,.055,7,r2=.023)
        t(W,'62503b',q,(q[0]-.24,q[1]+.123,q[2]-.08),.026,6,r2=.008)
    # Broadening the room-side understory, not the width of the old west alley.
    for j in range(5):
        t(W,'5b4835',(4.49,.025,4.77+j*.245),(4.483-j*.034,1.087,4.813+j*.245),.031,7,r2=.018)
    # Keep the western elbow free. Only a leaf tuft beyond the doorway is in
    # evidence; it grows beside the planks, not in the eye line to the upper grille.
    for j in range(4):
        t(W,'604a3a',(-3.011,.014,-3.639),(-2.99+j*.063,1.129-.076*j,-3.685),.021,6,r2=.008)
def crate(x,floor,z,w,h,d,ink,yaw=0.,bound=False):
    def case(c,a,dy,dz,sx,sy,sz,grp=W):
        rot=math.cos(yaw);q=math.sin(yaw)
        b(grp,c,(x+a*rot-dz*q,floor+dy,z+a*q+dz*rot),(sx,sy,sz),yaw=yaw,bot_ao=.738)
    case(ink,0,h*.475,0,w*.969,h*.949,d*.972)
    case(shade(ink,1.17),0,h*.931,0,w,h*.14,d)
    case(shade(ink,.61),0,h*.782,d*.488,w*.984,.014,.013)
    if bound:
        for s in (-1,1):
            case('998567',s*w*.285,h*.5,0,.018,h+.006,d+.009,F)
    else:
        for s in (-1,1):
            case(shade(ink,.787),s*w*.412,h*.443,d*.489,.033,h*.741,.019)
            case(shade(ink,.787),w*.484,h*.434,s*d*.374,.022,h*.744,.032)
        case('413d36',0,h*.617,d*.492,w*.258,.024,.01,T)
        case('443d33',w*.49,h*.583,0,.013,.022,d*.343,T)

def kura():
    # E01 05:53, E26 15:46/18:23. The tiled gable belongs over the *door*.
    # The recess, shutters and rear 4x4 grille are cut; no glowing plane over a solid wall.
    clay='d4ccba'
    timber(-1.96,-1.7,.44,4.135,-8.887,-4.77,clay,True,P)
    timber(-6.705,-6.438,4.051,4.135,-9.15,-4.75,clay,False,P)
    for s in (-1,1):
        a=-4.00 if s>0 else -4.20
        wall=-4.75 if s>0 else -9.15
        back=wall-.26*s
        lo,hi=sorted([wall,back])
        base=2.52 if s>0 else .44
        foot=3.174 if s>0 else 2.926
        head=4.113 if s>0 else 3.87
        u0,u1=(-4.76,-3.24) if s>0 else (-6.70,-1.70)
        timber(u0,a-.542,base,4.06,lo,hi,clay,True,P)
        timber(a+.542,u1,base,4.06,lo,hi,clay,True,P)
        timber(a-.542,a+.542,base,foot,lo,hi,clay,True,P)
        if head<4.06:timber(a-.542,a+.542,head,4.06,lo,hi,clay,True,P)
        if s>0:
            timber(-6.7,a-.542,4.055,4.13,lo,hi,clay,False,P)
            timber(a+.542,-1.7,4.055,4.13,lo,hi,clay,False,P)
        else:timber(-6.7,-1.7,4.055,4.13,lo,hi,clay,False,P)
        # Closed gable and the dark inner triangular wall. Ridge points along Z.
        for z,color,forward in [(wall,'d1cbbf',s),(back,'624d38',-s)]:
            tri=[(-6.7,4.121,z),(-1.7,4.121,z),(-4.20,5.624,z)]
            M.face(P,color,tri if forward>0 else tri[::-1])
        for k in (-1,1):beam(P,'e2dace',(-4.20,5.51,wall+.043*s),(-4.20+k*2.5,4.068,wall+.043*s),.123,.094)
        panel('z',wall-.084*s,a-.541,a+.541,foot,head,.109,4,4,False,'352a22')
        if s<0:
            b(LUX,'d7d8cc',(a,(foot+head)*.5,wall+.032),(1.043,head-foot-.056,.018))
            for q in (-.537,.537):b(W,brown,(a+q,3.397,-8.907),(.073,.976,.158))
            for y in (foot,head):b(W,brown,(a,y,-8.907),(1.173,.079,.161))
    for x in (-6.698,-1.703):
        b(P,clay,(x,4.139,-6.95),(.055,.071,4.395))
    # Heavy, open white-grey shutters set on stepped plaster surrounds with strap hinges.
    for k in (-1,1):
        x=-4.+k*.599
        b(P,'ede2ce',(x,3.655,-4.65),(.138,1.088,.267))
        mid=-4.0+k*.965
        for j,(w,h,c) in enumerate([(.535,1.021,'aea899'),(.459,.931,'ddd5c7'),(.371,.816,'b9afa0'),(.309,.741,'e6ddca')]):
            b(P,c,(mid,3.659,-4.635+j*.037),(w,h,.079))
        for y in (3.36,3.946):
            b(T,'62594c',(mid+k*.052,y,-4.473),(.073,.064,.033))
            b(T,'524f45',(x+k*.057,y,-4.493),(.135,.041,.071))
        if k==1:
            for s in (.0,.086):
                y=3.163-s
                b(P,'d7c9b7',(-4.,y,-4.661),(1.428-s,.066,.352-s))
    for j in range(9):
        xx=-4.772+j*.19
        beam(R,M.tint('69737c',.073),(xx,4.384,-4.767),(xx,4.201,-4.271),.063,.185)
        t(R,'979793',(xx-.092,4.416,-4.767),(xx-.092,4.229,-4.268),.024,7)
    for z in np.linspace(-8.725,-5.03,5):
        for x,sgn in ((-1.704,1),(-6.696,-1)):
            t(T,iron,(x,3.017,z),(x+.102*sgn,3.005,z),.018,8)
            t(T,iron,(x+.101*sgn,3.002,z),(x+.135*sgn,3.080,z),.018,8)
    # The lower canopy must clear a ground-level line of sight to the clerestory.
    for j in range(21):
        xx=-6.+.20*j
        beam(R,M.tint('68727b',.066),(xx,2.976,-4.767),(xx,2.794,-4.342),.057,.187)
        t(R,'9d9e9a',(xx-.09,3.01,-4.767),(xx-.09,2.818,-4.342),.027,7)
        if j%2==0:beam(W,tim,(xx,2.891,-4.74),(xx,2.735,-4.363),.048)
    for s in (-1,1):
        xx=-4.+s*1.756
        beam(W,dark,(xx,2.32,-4.727),(xx,2.713,-4.39),.085)
        b(W,tim,(xx,2.538,-4.677),(.084,.756,.086))
    b(W,tim,(-4.,2.711,-4.377),(4.239,.106,.083))
    M.kawara_roof_stier(R,W,-4.20,4.05,-6.95,span_along_ridge=4.54,span_across=5.,
                         rise=1.62,ridge_axis='z',tile_color='6f7982',ridge_color='a2a5a5',eave_wood='443126',
                         pitch_overhang=.362,gable_overhang=.193,tile_pitch=.209,rafter_pitch=.423)
    b(W,dark,(-4.20,5.44,-6.95),(.156,.169,4.342))
    for z in (-8.53,-6.935,-5.281):
        b(W,'4c3827',(-4.2,4.003,z),(4.754,.189,.155))
        b(W,'4f3c2a',(-4.2,4.719,z),(.152,1.319,.139))
        for k in (-1,1):beam(W,tim,(-4.20,5.421,z),(-4.20+k*2.37,4.072,z),.136,.109)
    for a,d in ((-6.674,-4.848),(-3.158,-1.718)):
        timber(a,d,.446,1.606,-4.755,-4.718,'392819')
    for x in (-6.708,-1.694):timber(x-.015,x+.015,.45,1.609,-9.134,-4.764,'38251d')
    timber(-6.671,-1.718,.449,1.602,-9.175,-9.145,'402b21')
    for a,d in [(-6.68,-4.845),(-3.16,-1.709)]:
        M.wood_planks(W,a,-4.721,d,-4.721,.443,1.615,'564137',.145)
        b(W,tim,((a+d)/2,1.605,-4.698),(d-a,.061,.091))
    M.wood_planks(W,-6.692,-9.171,-1.708,-9.171,.443,1.615,'503c30',.141)
    for x,sign in [(-6.721,-1),(-1.676,1)]:
        M.wood_planks(W,x,-9.15,x,-4.75,.443,1.615,'563f31',.143)
        for h in (.494,.985,1.625):b(W,dark,(x+.026*sign,h,-6.95),(.063,.048,4.41))
        for z in (-9.135,-4.794): b(W,tim,(x,1.073,z),(.09,1.16,.077))
    interior_start={key:len(grp[0]) for key,grp in M.groups.items()}
    # Plank lining darkens towards the truss; exteriors stay white.
    for x in (-6.415,-1.984):
        b(P,'a1947d',(x,1.497,-6.943),(.027,2.151,3.89))
        for z in (-8.817,-7.994,-6.571,-5.043):b(W,tim,(x,2.243,z),(.137,3.638,.109))
        for y in (.521,2.518,3.776):b(W,tim,(x,y,-6.936),(.147,.109,3.874))
    M.wood_planks(W,-6.392,-8.856,-1.998,-8.856,.45,2.58,'735a43',.165)
    for h in (.54,1.46,2.547,3.83):
        b(W,tim,(-4.2,h,-8.792),(4.47,.093,.105))
    for x in (-6.299,-5.645,-4.962,-3.366,-2.71,-2.119):
        b(W,dark,(x,2.19,-8.815),(.099,3.527,.121))
    for z in (-8.551,-7.366,-6.515,-5.379):
        b(W,brown,(-4.2,3.853,z),(4.579,.138,.109))
        for x,sgn in ((-6.302,1),(-2.11,-1)):
            beam(W,tim,(x,3.198,z),(x+.515*sgn,3.855,z),.081,.104)
    for a,d in ((-6.39,-4.78),(-3.622,-2.017)):
        timber(a,d,2.589,3.812,-8.873,-8.857,'77644e',False,P)
    timber(-4.762,-3.645,2.589,2.855,-8.886,-8.862,'806c55',False,P)
    for z in (-8.57,-6.98,-5.42):
        for x in (-6.297,-2.144):b(W,'453124',(x,3.352,z),(.131,1.399,.154))
    b(W,tim,(-4.265,2.272,-8.516),(1.793,.058,.481))
    for k in (-1,1):
        beam(W,tim,(-4.26+.683*k,2.072,-8.774),(-4.26+.683*k,2.243,-8.364),.071)
    for i in range(10):
        x=-5.051+.072*i
        h=.198+rnd.random()*.127
        b(F,M.tint('8b7768',.267),(x,2.303+h/2,-8.503),(.062,h,.253))
        b(F,'d8c59e',(x,2.372,-8.373),(.058,.021,.02))
    for i in range(3):crate(-3.94,2.303+.11*i,-8.573,.508,.109,.313,'877355',yaw=.009*i)
    # Tall rack along the left side, split bays with irregular loads.
    b(W,'423327',(-6.312,1.778,-6.947),(.067,2.627,3.527))
    M.colbox((-5.946,1.778,-6.947),(.775,2.627,3.527))
    for i in range(3):
        z=-8.117+1.17*i
        b(W,'34281f',(-6.253,1.826,z),(.033,2.515,1.096))
    # Storage depth comes from
    # actual open shelves rather than a row of flat square labels.
    for z in [-8.699,-7.532,-6.363,-5.198]:
        b(W,brown,(-5.622,1.94,z),(.083,2.91,.086))
    for j,h in enumerate([.535,1.175,1.781,2.368,2.963]):
        b(W,M.tint('73533b',.073),(-5.859,h,-6.933),(.692,.069,3.594),bot_ao=.676)
        for k,z in enumerate([-8.117,-6.954,-5.781]):
            if j==4:
                if k!=1:crate(-5.88,h+.035,z,.535,.426,.779,'715744',yaw=.032*(k+1))
            elif (j,k) in ((0,2),(2,0),(1,1),(2,2)):
                for s in (-1,1):vase(-5.841,h+.035,z+s*.239,.148+.027*(s>0),.318+.115*(s>0),['7f6b4c','416164','825e44','626659'][j])
            elif (j+k)%2==0:
                for s in (-1,1): crate(-5.87,h+.035,z+.24*s,.50,.321+.117*(s>0),.421,rnd.choice(['9a7752','906242','856145']),yaw=.026*s,bound=(s>0))
            else:
                crate(-5.91,h+.035,z,.507,.231,.794,'825839',yaw=.026,bound=True)
                crate(-5.88,h+.269,z-.069,.427,.213,.649,'a68a65',yaw=-.045)
    # Right wall shelf and landing: stair starts *behind* the aisle display.
    # Rail, balusters and step faces establish where the gallery is; no invented upstairs.
    b(W,'876143',(-2.537,2.526,-6.315),(1.112,.108,2.395),hit=True)
    for z in (-5.162,-6.271,-7.467):
        b(W,tim,(-3.058,1.558,z),(.122,2.249,.119))
        b(W,tim,(-3.042,2.988,z),(.085,.856,.085))
    for y in (2.811,3.328):
        b(W,'896745',(-3.038,y,-6.307),(.089,.064,2.305))
    for x in (-2.957,-2.321):
        beam(W,brown,(x,.46,-6.811),(x,2.563,-8.569),.103,.087)
    for j in range(9):
        f=(j+.51)/9.
        b(W,M.tint('95714d',.085),(-2.64,.467+2.05*f,-6.806-1.746*f),(.659,.063,.205))
    M.colbox((-2.64,1.478,-7.648),(.699,2.043,1.761))
    for j,h in enumerate((.55,1.072,1.672,2.116,2.579)):
        if j!=4:b(W,'674933',(-2.484,h,-5.899),(.874,.046,1.489))
        for k in range(2):
            x=-2.488;z=-6.261+.719*k
            if j==4:
                crate(x,h+.002,z,.584,.417+.078*k,.545,['7e5937','94784d'][k],yaw=.023*(-1)**k,bound=(k==1))
            elif (j,k) in ((2,0),(1,1)):
                vase(x,h+.026,z,.137,.305+.048*k,'566958' if j==2 else '936568')
            elif (j,k) in ((1,0),(2,1)):
                for q in range(12):
                    r=.024+q*.049
                    ht=.175+.118*rnd.random()
                    b(F,rnd.choice(['b6a98d','687477','9d7b6f','b0a891']),(x-.157,h+.023+ht*.5,z+r-.294),(.288,ht,.046))
                    b(F,'ded3a5',(x-.304,h+.079,z+r-.294),(.012,.031,.046))
            else:
                crate(x,h+.027,z,.537,.282,.573,'816445',yaw=.018*(j-1),bound=(k==0))
    M.colbox((-2.478,1.415,-5.799),(.851,1.92,1.526))
    # Shelved paper and scroll bundles on the rear wall; near counter at right beneath the mask.
    timber(-3.499,-2.952,.461,1.214,-6.331,-5.257,'5d402d',True)
    b(W,'9e724d',(-3.225,1.234,-5.806),(.594,.065,1.147))
    panel('x',-3.509,-6.278,-5.302,.54,1.161,.047,3,1,'808886',brown)
    for q in range(4):
        t(F,'bdb391',(-3.218,1.272+q*.032,-5.667),(-3.218,1.312+q*.032,-5.667),.175,17,r2=.205)
    vase(-3.213,1.27,-6.048,.122,.206,'9c8361')
    for q in range(6):
        b(F,M.tint('d0c29e',.097),(-3.61,.525+q*.079,-7.214),(.261,.077,.319),yaw=rnd.uniform(-.049,.049))
        b(F,'806952',(-3.739,.553+q*.079,-7.214),(.012,.019,.303))
    b(W,'775338',(-2.519,2.361,-5.18),(1.065,.118,.093))
    # Ribbed white paper lantern hung from its own beam.
    x,z=-3.254,-5.372
    t(T,iron,(x,3.85,z),(x,3.315,z),.01,7)
    for i in range(16):
        a=math.pi*(i+.83)/17.66;d=math.pi*(i+1.83)/17.66
        t(F,'ded5bf',(x,3.035-.312*math.cos(a),z),(x,3.035-.312*math.cos(d),z),.189*math.sin(a),12,r2=.189*math.sin(d),caps=False)
        t(W,'927a52',(x,3.03-.312*math.cos(a),z),(x,3.04-.312*math.cos(a),z),.193*math.sin(a),12)
    for y in (2.724,3.314):t(T,'383531',(x,y,z),(x,y+.036,z),.091,10)
    # Lacquered ceremonial lion mask, a prop on the upper right beam, not a character.
    x,y,z=-3.169,2.566,-6.179
    b(W,'4b362b',(x+.071,y,z),(.174,.367,.624))
    for j in range(11):
        theta=(j-5.)*.477
        M.sphere(F,['793325','d0a348','648065'][j%3],(x-.036,y+.295*math.cos(theta),z+.243*math.sin(theta)),.091,.107,.077,seg=8,rings=5)
    M.sphere(W,'a33025',(x-.139,y,z),.164,.218,.218,seg=14,rings=9)
    for side in (-1,1):
        M.sphere(W,'755431',(x-.248,y+.073,z+.112*side),.06,.077,.07,seg=9,rings=6)
        t(T,'c4a44f',(x-.277,y+.065,z+.111*side),(x-.322,y+.065,z+.111*side),.059,10)
        t(T,'2a221d',(x-.325,y+.065,z+.111*side),(x-.332,y+.065,z+.111*side),.028,9)
        M.sphere(W,'8e3021',(x-.302,y-.009,z+.044*side),.057,.057,.067,seg=8,rings=5)
    b(W,'432623',(x-.302,y-.106,z),(.068,.069,.301))
    for k in range(6):b(T,'dfbd6c',(x-.341,y-.086,z+.047*(k-2.5)),(.012,.021,.039))
    b(W,'952c1d',(x-.283,y-.153,z),(.092,.047,.284))
    # Broader, quieter rear cabinet with paired iron handles; flank it asymmetrically.
    timber(-5.043,-3.56,.464,1.65,-8.73,-8.136,'53382b',True)
    b(W,'77513c',(-4.3,1.669,-8.435),(1.569,.061,.677))
    for j in range(4):
        y=.637+j*.274
        b(W,M.tint('875b3e',.083),(-4.303,y,-8.131),(1.406,.253,.065),bot_ao=.672)
        for x in (-4.671,-3.936):
            b(T,'4a4437',(x,y+.019,-8.095),(.178,.083,.022))
            for a in (-.063,.063):t(T,'9d8258',(x+a,y+.015,-8.086),(x+a,y-.025,-8.022),.012,6)
            t(T,'836842',(x-.066,y-.025,-8.021),(x+.066,y-.025,-8.021),.012,6)
    crate(-4.611,1.701,-8.455,.574,.257,.472,'927149',yaw=.06,bound=True)
    vase(-3.937,1.701,-8.426,.146,.354,'47605d')
    # A dark wooden spoked wheel between the drum group and the rear cupboard.
    x,y,z=-5.427,1.091,-6.771
    for k in range(28):
        a,d=k*math.tau/28,(k+1)*math.tau/28
        for r,c,wd in [(.556,'966a44',.041),(.597,'493c30',.012)]:
            t(W,c,(x,y+math.sin(a)*r,z+math.cos(a)*r),(x,y+math.sin(d)*r,z+math.cos(d)*r),wd,7)
    for k in range(12):
        a=k*math.tau/12
        beam(W,brown,(x,y,z),(x,y+.55*math.sin(a),z+.55*math.cos(a)),.039,.042)
    t(W,'74502c',(x-.054,y,z),(x+.112,y,z),.094,12)
    t(T,'4e4333',(x+.11,y,z),(x+.131,y,z),.061,10)
    M.colbox((x,y,z),(.178,1.162,1.084))
    # Tapered hide drums, woven tension laces around turned wood.
    for x,z,h,r in [(-5.344,-5.407,.881,.226),(-4.931,-5.723,.558,.181),(-5.295,-5.974,.688,.211),(-4.901,-5.244,.488,.166)]:
        y=.458
        t(W,'88623c',(x,y,z),(x,y+h*.52,z),r*.82,14,r2=r*.51)
        t(W,'9d633a',(x,y+h*.52,z),(x,y+h,z),r*.51,14,r2=r)
        t(F,'e4d6b5',(x,y+h-.02,z),(x,y+h+.017,z),r*1.021,16)
        t(W,'534238',(x,y+h-.084,z),(x,y+h-.052,z),r*.987,16)
        for j in range(18):
            a,d=j*math.tau/18,(j+1)*math.tau/18
            r0=r*(1.0 if j%2 else .68);r1=r*(.68 if j%2 else 1.)
            t(F,'cdb583',(x+math.cos(a)*r0,y+h*(.955 if j%2 else .663),z+math.sin(a)*r0),
                        (x+math.cos(d)*r1,y+h*(.663 if j%2 else .955),z+math.sin(d)*r1),.006,5)
        M.colbox((x,y+h*.5,z),(r*1.5,h,r*1.52))
    # E26 16:58 a brass horn and wood base, not a playable recording.
    x,z=-5.157,-7.98
    crate(x,.457,z,.638,.65,.597,'775237')
    crate(x,1.11,z,.548,.463,.548,'765238',bound=True)
    M.colbox((x,1.018,z),(.643,1.111,.61))
    b(W,'633521',(x,1.679,z),(.452,.207,.43))
    t(T,'4b443a',(x,1.783,z),(x,1.807,z),.174,15)
    t(T,'8f7341',(x+.101,1.792,z-.13),(x+.101,1.961,z-.13),.026,9)
    t(T,'b79950',(x+.101,1.953,z-.13),(x+.099,2.089,z+.014),.026,9,r2=.062)
    t(T,'c9a461',(x+.099,2.089,z+.014),(x-.058,2.291,z+.254),.063,14,r2=.214,caps=False)
    t(T,'816032',(x+.055,2.146,z+.087),(x-.050,2.271,z+.236),.091,14,r2=.193,caps=False)
    # Crockery and paper stacks on the floor. Keep x=-4.0 clear along the whole route.
    for x,z,h,c in [(-3.519,-7.857,.385,'825e3b'),(-4.745,-7.43,.283,'8b6a46'),(-4.865,-6.943,.456,'775436')]:
        crate(x,.458,z,.463,h,.491,c,yaw=.021)
        M.colbox((x,.458+.5*h,z),(.477,h,.503))
        for j in range(4):
            b(F,M.tint('c4b499',.104),(x,.49+h+j*.068,z),(.345,.054,.399),yaw=rnd.uniform(-.102,.102))
            b(F,['755c4b','3f4b4d','875340'][j%3],(x,.519+h+j*.068,z),(.362,.012,.418))
    for q in range(4):
        for j in range(3):
            z=-6.692-q*.112; yy=3.064+j*.107
            t(F,'b4a978',(-5.995,yy,z),(-5.563,yy,z),.058,8)
            t(W,'7b6448',(-5.897,yy,z),(-5.874,yy,z),.062,8)
            t(W,'635338',(-5.57,yy,z),(-5.554,yy,z),.028,8)
    # Reddish round talisman and ochre ceramic raccoon sit low on the right.
    x,z=-3.374,-6.998
    b(W,'866043',(x,.567,z),(.366,.219,.349))
    M.sphere(F,'ad372b',(x,.858,z),.179,.199,.168,seg=14,rings=10)
    M.sphere(F,'e6ceb4',(x-.11,.923,z+.077),.093,.091,.109,seg=10,rings=7)
    for k in (-1,1):M.sphere(W,dark,(x-.181+.019*k,.932,z+.123+.041*k),.017,.022,.018,seg=8,rings=5)
    x,z=-3.421,-6.581
    M.colbox((x,.855,z),(.439,.812,.391))
    M.sphere(S,'856247',(x,.78,z),.209,.309,.191,seg=15,rings=9)
    M.sphere(S,'c7b797',(x-.127,.762,z+.054),.118,.246,.158,seg=13,rings=8)
    M.sphere(S,'6f4c39',(x,1.123,z),.194,.173,.183,seg=14,rings=8)
    for q in (-1,1):
        M.sphere(S,'47392e',(x-.136+.028*q,1.148,z+.064+.071*q),.062,.063,.068,seg=9,rings=7)
        M.sphere(S,'c4baa7',(x-.173+.027*q,1.149,z+.076+.071*q),.033,.045,.039,seg=8,rings=5)
        M.sphere(S,'312c27',(x-.191+.028*q,1.148,z+.088+.071*q),.021,.027,.021,seg=7,rings=4)
        M.sphere(S,'784d34',(x-.089,.506,z+.07+.093*q),.092,.057,.074,seg=8,rings=5)
    M.sphere(S,'332b27',(x-.194,1.084,z+.085),.033,.029,.042,seg=8,rings=6)
    t(W,'ba9157',(x,1.23,z),(x,1.353,z),.266,18,r2=.118)
    for j in range(17):
        a=math.tau*j/17
        t(W,'987346',(x+.26*math.cos(a),1.232,z+.26*math.sin(a)),(x+.122*math.cos(a),1.357,z+.122*math.sin(a)),.006,6)

    # A slight baked shade under the gallery and towards the highest racks.
    # Exclude glass, metal and the doorway. Do not recolour retained geometry.
    for key in (W,P,F):
        xyz,_,col,_=M.groups[key]
        for i in range(interior_start[key],len(xyz)):
            x,y,z=xyz[i]
            amount=.80-.098*min(1.,abs(x+4.25)*.429)-.097*min(1.,max(0.,y-1.21)*.492)
            col[i]=shade(tuple(col[i]),amount)


def endcard():
    # E18 ending 22:28. Original tapered monoline strokes in a pair of 100-unit boxes,
    # not a font, subtitle, texture or frame. Use the existing gate's unlettered board.
    b(W,'705039',(5.270,1.56,1.32),(.006,.28,.125),bot_ao=.85)
    for z in (1.262,1.378):b(W,'6a4930',(5.273,1.56,z),(.002,.269,.003))
    for sign in (-1,1):
        b(W,'563922',(5.272,1.56+sign*.137,1.32),(.004,.004,.121))
    add=[[(6,31),(27,29),(45,27),(42,67),(39,83),(34,89),(23,81)],
         [(27,7),(26,32),(22,54),(15,74),(4,89)],
         [(58,26),(60,81)],[(58,29),(92,26),(88,79)],[(60,76),(89,73)]]
    fuji=[[(6,17),(91,13)],[(32,4),(34,24)],[(68,2),(65,22)],
          [(13,28),(13,57),(11,79),(6,93)],[(13,30),(32,28),(31,90),(28,94),(20,90)],
          [(13,49),(31,46)],[(13,66),(31,63)],[(47,28),(52,36)],[(82,24),(74,35)],
          [(40,42),(88,38)],[(37,55),(94,51)],[(65,23),(60,43),(51,57),(37,68)],
          [(69,40),(78,55),(87,62),(96,65)],[(64,56),(64,91),(61,96),(53,90)],
          [(48,65),(55,72)],[(53,79),(39,88)],[(82,64),(73,72)],[(72,79),(83,84),(91,90)]]
    for dy,strokes,r in [(.064,add,.00296),(-.061,fuji,.00219)]:
        for j,stroke in enumerate(strokes):
            def pt(u,v):return (5.2737+.000065*(j%4),1.56+dy+(.050-.001*v),1.32+(.050-.001*u))
            for i,(a,d) in enumerate(zip(stroke,stroke[1:])):
                t(W,'241811',pt(*a),pt(*d),r*(.78 if i==0 else 1.),6,r2=r*(.64 if i==len(stroke)-2 else 1.))
    # E02/E08 ending 23:27-30 and E18 ending 22:38. Dark fan head, pale foot;
    # a side position lets the central garden opening stay clear in play.
    x,z=.006,1.137
    foot='bdbdae';teal='425b58';net='57726e'
    t(T,'63675e',(x,.482,z),(x,.513,z),.185,22)
    t(T,foot,(x,.513,z),(x,.559,z),.19,22,r2=.144)
    t(T,foot,(x+.067,.559,z),(x+.08,.777,z),.054,15,r2=.031)
    t(T,'98a49a',(x+.08,.764,z),(x+.083,1.066,z),.023,12)
    t(T,'bbc4b9',(x+.147,1.071,z),(x+.046,1.071,z),.067,14,r2=.102)
    for j in range(3):
        b(T,teal,(x-.088,.56,z-.046+j*.046),(.026,.013,.029))
    def tip(a,r,depth):return x+depth,1.071+r*math.cos(a),z+r*math.sin(a)
    for k in range(4):
        a=math.tau*k/4
        pts=[tip(a+.01,.021,.017),tip(a+.02,.138,.014),tip(a+.11,.169,.019),tip(a+.48,.171,.020),
             tip(a+.89,.158,.014),tip(a+1.021,.118,.012),tip(a+1.02,.088,.009),tip(a+.51,.022,.013)]
        # Blade faces both ways. Hub masks the root connections.
        M.face(T,'45736f',pts);M.face(T,'436261',pts[::-1])
    for d,r in [(-.029,.19),(.051,.19),(-.066,.102)]:
        for j in range(28):
            a=j*math.tau/28
            t(T,net,tip(a,r,d),tip(a+math.tau/28,r,d),.006 if r>.15 else .0027,5,caps=False)
    for k in range(24):
        a=math.tau*k/24
        t(T,net,tip(a,.048,-.074),tip(a,.19,-.029),.0022,5,caps=False)
        if k%2==0:
            t(T,net,tip(a,.19,-.029),tip(a,.19,.052),.0024,5,caps=False)
            t(T,net,tip(a,.19,.052),tip(a,.063,.068),.0024,5,caps=False)
    t(T,teal,(x-.088,1.071,z),(x-.065,1.071,z),.053,14)
    t(T,'a9b7aa',(x-.092,1.071,z),(x-.088,1.071,z),.036,14)
    M.colbox((x,.856,z),(.301,.755,.346))
    # E18: folded wicker panel near the right-hand edge of the low table.
    # Folded against the existing divider, not a new room or a blocked exit.
    folds=[(-.331,3.596),(-.153,3.458),(.012,3.593),(.204,3.458)]
    for j,((x0,z0),(x1,z1)) in enumerate(zip(folds,folds[1:])):
        def ed(u,h):return x0+(x1-x0)*u,h,z0+(z1-z0)*u
        for u in (0.,1.):
            t(W,'a07548',ed(u,.483),ed(u,1.495),.014,7)
        for h in (.576,1.249):t(W,'b28656',ed(0,h),ed(1,h),.017,7)
        for k in range(7):
            uu=k/6;v=(k+1)/6
            h=lambda u:1.494+.043*math.sin(u*math.pi)
            t(W,'af824c',ed(uu,1.241),ed(uu,h(uu)),.0054,5)
            if k<6:t(W,'b68a56',ed(uu,h(uu)),ed(v,h(v)),.016,6)
        for k in range(17):
            beam(W,'a98051' if k%2 else '977550',ed(0,.589+k*.038),ed(1,.589+k*.038),.034,.014)
        for k in range(1,7):
            u=k/7
            t(W,'bc9869',ed(u,.588),ed(u,1.248),.009,5)
    M.colbox((-.061,.993,3.526),(.528,1.023,.153))

D='assets/village/PortHillsideAlleys.glb'
HASH[D]='9ebd62c161593cffe4bf8d4c1ed47aad4edfe926eb4f4a6a841f9d6fa08a3933'

def remove_false_windows(old_file,new_file):
    """The old wing overlay was baked in a separate streetscape by revision E.
    Unreference only its visible faces. No vertex, channel cover or collider move.
    No bounds-only selection: the two stamp calls must match both positions
    (translated by J's -6 m) and triangle indices exactly.
    """
    import json,struct
    import episode_frontages as legacy
    from kato_houses import local
    world=GLB(old_file)
    inserts=local(4156)
    calls=[]
    stamp=legacy.stamp
    def stamp_only(dst,src,*args):
        calls.append(args)
        stamp(dst,src,*args)
        if len(calls)==2:
            for k,(_,_,_,ids) in dst.groups.items():size[k]=len(ids)
    size={}
    legacy.stamp=stamp_only
    try:legacy.gate(inserts,type('DummyKit',(),{'spray':lambda *args:None}))
    finally:legacy.stamp=stamp
    assert len(calls)==2 and set(size)=={W,G,T,R}
    expected={W:(195048,197832),G:(14064,14304),T:(84354,84594),R:(212184,212896)}
    raw=world.raw
    for k,(i,j) in expected.items():
        p,_,_,tri=inserts.groups[k]
        ii=np.array(tri[:size[k]],dtype=np.int64).reshape(-1,3)
        assert len(np.unique(ii))==j-i
        assert np.array_equal((np.array(p[:j-i])+[0,0,-6]).astype('f'),world.read(k)[i:j])
        orig=world.read(k,'indices')
        within=(orig>=i)&(orig<j)
        assert (within.any(1)==within.all(1)).all()
        rem=within.all(1)
        assert np.array_equal(orig[rem],ii+i)
        keep=orig[~rem]
        print(k,'old exterior stencil retired',rem.sum(),'triangles, kept',len(keep))
        orig[:len(keep)]=keep
        acc=world.doc['accessors'][world.meshes[k]['indices']]
        acc['count']=int(keep.size)
        if 'min' in acc:acc['min']=[int(keep.min())];acc['max']=[int(keep.max())]
        view=world.doc['bufferViews'][acc['bufferView']]
        view['byteLength']=int(keep.nbytes)
    chunk=raw[world.bin:]
    meta=json.dumps(world.doc,separators=(',',':'),ensure_ascii=False).encode()
    meta+=b' '*(-len(meta)%4)
    head=struct.pack('<4sIII4s',b'glTF',2,28+len(meta)+len(chunk),len(meta),b'JSON')
    new_file.write_bytes(head+meta+struct.pack('<I4s',len(chunk),b'BIN\0')+chunk)
    before=GLB(old_file);after=GLB(new_file)
    assert before.meshes==after.meshes
    for k in before.meshes:
        for att in before.meshes[k]['attributes']:
            assert np.array_equal(before.read(k,att),after.read(k,att))
        old_indices=before.read(k,'indices')
        if k in expected:
            i,j=expected[k]
            old_indices=old_indices[~((old_indices>=i)&(old_indices<j)).all(1)]
        assert np.array_equal(old_indices,after.read(k,'indices'))
    print('PortHillsideAlleys: all vertex positions, normals, colours and other triangles unchanged')

def set_lights(base,dst):
    txt=base.read_text()
    a=txt.index('\t\t"A02_Kato":')
    d=txt.index('\t\t"B02_Shop":',a)
    sub=txt[a:d]
    for old,new in [
        ('Vector3(-1.45, 2.40, 1.85), 7.5, Color("ffe8be"), 0.95','Vector3(-1.79, 2.10, 1.84), 5.2, Color("ffe9ce"), 0.63'),
        ('Vector3(-2.30, 2.40, -1.70), 6.5, Color("ffe8be"), 0.85','Vector3(-2.20, 2.25, -1.65), 4.6, Color("fff2db"), 0.67'),
        ('Vector3(-2.20, 2.45, 4.92), 6.0, Color("ffe5b8"), 0.85','Vector3(-2.13, 2.28, 4.93), 4.9, Color("ffe8c8"), 0.61'),
        ('Vector3(-3.80, 2.35, 1.85), 6.0, Color("ffe4b4"), 0.80','Vector3(-3.68, 2.20, 1.85), 4.62, Color("ffe8c5"), 0.46'),
        ('Vector3(-4.20, 2.95, -6.75), 7.5, Color("ffdf9c"), 1.05)','Vector3(-4.12, 2.91, -6.88), 4.12, Color("ffe7c9"), 0.34)\n\t\t\t_add_interior_light(node, Vector3(2.73, 2.46, -2.49), 4.85, Color("ffebce"), 0.76)'),
        ('[4.92, 1.88, 5.05, 1.38, 1.28, 1.38, 0.3]','[4.86, 1.73, 5.15, 1.20, 0.93, 1.16, 0.3]'),
        ('[4.96, 2.08, 5.75, 1.56, 1.40, 1.52, 1.1]', '[4.89, 1.96, 5.77, 1.32, 0.94, 1.27, 1.1]'),
        ('[4.20, 3.45, 7.00, 2.05, 1.28, 1.92, 0.4]', '[4.19, 3.55, 6.91, 2.11, 0.85, 1.68, 0.4]'),
        ('[4.55, 3.88, 6.85, 1.52, 0.98, 1.45, 3.8]','[4.41, 3.83, 6.93, 1.56, 0.64, 1.39, 3.8]'),
        ('[0.45, 0.52, 6.65, 1.34, 1.12, 1.28, 0.9]', '[3.74, 0.31, 4.95, 0.72, 0.55, 0.57, 0.9]'),
        ('[-0.85, 0.58, 6.85, 1.46, 1.24, 1.38, 1.8]', '[4.42, 0.34, 4.11, 0.67, 0.63, 0.53, 1.8]'),
        ('[3.05, 0.48, 6.82, 1.25, 1.08, 1.22, 2.7]', '[3.84, 0.52, 6.69, 0.86, 1.02, 0.79, 2.7]'),
        ('[-5.85, 0.68, 4.50, 1.58, 1.38, 1.52, 0.6]', '[-6.66, 0.24, 4.50, 0.44, 0.42, 0.66, 0.6]'),
        ('[-6.05, 0.65, -4.55, 1.48, 1.32, 1.42, 1.5]', '[-6.48, 0.41, -4.55, 0.74, 0.77, 0.59, 1.5],\n\t\t\t\t[-3.01, 1.11, -3.72, 0.61, 0.87, 0.45, 0.65],\n\t\t\t\t[-2.78, 0.43, -3.81, 0.75, 0.87, 0.58, 1.85]')]:
        assert sub.count(old)==1,old
        sub=sub.replace(old,new)
    dst.parent.mkdir(exist_ok=True,parents=True)
    dst.write_text(txt[:a]+sub+txt[d:])

def main(base,dst):
    if dst==ROOT or dst==base or dst.is_relative_to(ROOT):
        sys.exit('Supply a scratch output separate from the source and game')
    for key,digest in HASH.items():
        if hashlib.sha256(((ROOT if key==B else base)/key).read_bytes()).hexdigest()!=digest:sys.exit('Unexpected source '+key)
    old=GLB(base/A)
    survive=prepare(old)
    genkan();home();court();kura();endcard()
    M.export(dst/A)
    check=GLB(dst/A)
    for key,orig in survive.items():
        cur=check.read(key,'indices')[:len(orig)]
        for att in ('POSITION','NORMAL','COLOR_0'):
            assert np.array_equal(check.read(key,att)[cur],old.read(key,att)[orig]),(key,att)
    print('All protected A02 surfaces and collision faces match 03')
    remove_false_windows(base/D,dst/D)
    set_lights(base/L,dst/L)
    for key in (A,L,D):print(hashlib.sha256((dst/key).read_bytes()).hexdigest(),key)
if __name__=='__main__':
    if len(sys.argv)!=3:sys.exit(__doc__)
    main(*[Path(k).resolve() for k in sys.argv[1:]])
