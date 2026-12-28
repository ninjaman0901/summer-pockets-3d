"""Repair visible yard edges, portals and occupied ground.
Only the immutable copies packaged inside the independent Natural Walk
preview are used. Real fronts and main transport paths are left in situ.
"""
from island_floors import *
from kato_houses import wall,lots,local as builder
from anime_mesh_lib import MeshBuilder
STREET=get(A,"kato_walk")
T=get(A,'terrain_contract')
dock=get(A,'dock_homes')
NATIVE=C.parent/'tmp'/'banks'/'ground.glb'
def yards():
    m=GLB(NATIVE);key='IslandGround-col';v=m.read(key)
    X,Y,Z=v.T
    old=Y.copy()
    for i in (5,6,9,10,11,12):
        x,y,z,w,d,h=dock[i]
        b=(X>=np.floor(x-d*.5-.56))&(X<=x)&(Z>=np.floor(z-w*.5-.52))&(Z<=np.ceil(z+w*.5+.52))
        Y[b]=np.minimum(Y[b],y+h-.31)
        if i in (10,11):
            b=(X>=np.floor(x-.97))&(X<=x)&(abs(abs(Z-z)-w*.5)<1.065)
            Y[b]=np.minimum(Y[b],y+.91)
    for x,z0,z1,y in [(-18,-9,-3,6.86),(-18,5,11,6.22)]:
        b=(X==x)&(Z>=z0)&(Z<=z1)
        assert b.sum()==7
        Y[b]=np.maximum(Y[b],y)
    q=(X>=-22)&(X<=-16)&(Z>=28)&(Z<=29)
    Y[q]=np.maximum(Y[q],5.55)
    q=(X>=-4)&(X<=-3)&(Z>=41)&(Z<=42)
    Y[q]=np.minimum(Y[q],4.22)
    q=(X>=-376)&(X<=-374)&(Z>=-52)&(Z<=-48)
    Y[q]=np.minimum(Y[q],4.46)
    Y[(Z==42)&(X>=-20)&(X<=-14)]=4.25
    Y[(X==-14)&(Z>=44)&(Z<=56)]=4.25
    Y[(X==-15)&(Z==56)]=4.25
    q=(Z==-278)&(X>=-476)&(X<=-468)
    Y[q]=np.minimum(Y[q],3.16)
    # Both mountain rice beds built from actual dimensions. Let their outer
    # field boundary hold the high side. No reseating of the adjacent tracks.
    q=(X>=-76)&(X<=-60)&(Z>=36)&(Z<=48)
    Y[q]=np.minimum(Y[q],10.408)
    changed=abs(Y-old)>.00001
    print('native adjustments',int(changed.sum()))
    ix=m.read(key,'indices')
    one=np.zeros(len(v),bool);one[ix[changed[ix].any(1)]]=True
    remesh(m,key,one)
    save(m,{m.meshes[key]['attributes']['POSITION']:v},DST/'ground.glb')
    lane=model('LaneGrade')
    p=lane.read('LaneSoil-col')
    q=(p[:,2]>=-279.5)&(p[:,2]<=-278.49)&(p[:,0]>=-476)&(p[:,0]<=-468)
    p[q,1]=np.minimum(p[q,1],3.165)
    finish(lane,['LaneSoil-col'])
    m=model('B01_Office')
    for k in ['Court','Edging']:
        q=m.read(k)
        q[:,0]*=5.98/6.70
        q[q[:,2]<0,2]*=4.98/5.37
    finish(m,['Court','Edging'])
    m=model('berth')
    for k in ['Terraces','TerraceFooting-colonly']:
        q=m.read(k).reshape(36,24,3)
        for i,height in [(24,23.9),(33,3.90)]:
            p=q[i]
            x,y,z,w,d,h=dock[i]
            assert abs(29+p[:,2].mean()-x)<.31
            p[np.isclose(p[:,1],p[:,1].min()),1]=height-2.
    cut_recess(m)
    return grid(v)
def lower_lots(dat):
    L=lambda x,z:sample_field(dat,XS,ZS,x,z)
    m=model('PortHillsideAlleys')
    B='SplitStone';C='PortAlleysSolids-colonly'
    S='Stonework';P='PlasterWall';W='TimberWood';K='KawaraRoof'
    panels=m.read(B)[:4*STREET['retaining_panels']].reshape(-1,4,3)
    feet=panels[:,2:4,:].reshape(-1,3).copy()
    newy=np.minimum(feet[:,1],L(feet[:,0],feet[:,2])-.82)
    change=feet[:,1]-newy>.0001
    repl={tuple(row):yy for row,yy in zip(feet[change],newy[change])}
    panels[:,2:4,1]=newy.reshape(-1,2)
    col=m.read(C)
    col[:,1]=[repl.get(tuple(p),p[1]) for p in col]
    print('longer wall toes',len(repl))
    D=builder(20261228)
    discard={B:[(14504,14528),(15176,15200),(14864,14888),(14840,14864)],
             C:[(27092,27116),(28268,28292),(27452,27476),(27428,27452)],
             P:[(3882,3906),(4002,4026)],W:[(117552,117576),(124776,124800)],
             S:[(72224,73008),(65456,66200)],K:[(86730,87432),(94674,95586)]}
    wall(D,L,(-265.29,1.59),(-266.9871,2.0219),1.45,'clay')
    wall(D,L,(-302.13,30.96),(-302.1901,31.396),.785,'stone')
    wall(D,L,(-289.68,11.96),(-289.1533,11.8078),1.23,'clay')
    wall(D,L,(-286.9361,11.167),(-285.77,10.83),1.23,'clay')
    skip={11,12,13,14,15,16,90,91,92,93,94,117}
    entries=[]
    for i,(x,z,y,nx,nz,w,d,levels,kind) in enumerate(lots(T)):
        if not i:continue
        R=np.array([nz,-nx]);N=np.array([nx,nz]);O=np.array([x,z])+R*w*.241*(1 if i%2 else -1)
        dh=y-L(*(O+N*.96));n=int(np.clip(ceil((dh+.08)/.18),1,6));grade=min(.743,(dh+.086)/(n*.237))
        half=.70 if i in (6,8) else .84;first=.401;top=y+.086;end=first+n*.237
        for it in range(31):
            if top-grade*(end-first)<=min(L(*(O+N*end+R*side)) for side in np.linspace(-half,half,17))-.028:break
            end+=.02
        assert it<=30 and grade<.745
        def at(t,h,k):
            u,v=O+N*t+R*k
            return [u,h,v]
        raw=[]
        for t,h in ((.011,top),(.401,top),(end,top-grade*(end-first))):
            raw.extend([at(t,h,k) for k in (-half,half)])
        for a,b,c in [(0,2,3),(0,3,1),(2,4,5),(2,5,3)]:
            f=np.array([raw[a],raw[b],raw[c]])
            assert np.cross(f[1]-f[0],f[2]-f[0])[1]>0
            D.face(C,'808080',f)
        entries.append([i,at(first,top,0),at(end+.16,float(L(*(O+N*(end+.16)))),0),float(grade)])
    print('Kato alleys',len(entries),'approaches',round(max(e[-1] for e in entries),3))
    dump(DST/'kato_doors.json',entries)
    # Terrace fold stairs are generated by the final placement pass.
    if (PTH:=globals().get('fold_stairs')):PTH(m,D,discard,skip)
    stitch(m,D,discard,'PortHillsideAlleys.glb',[B,C])
    plants=getsrc('port_alleys_sprays')
    dump(DST/'port_alleys_sprays.json',[row for i,row in enumerate(plants) if i not in skip])
def shore_posts():
    f=field_for_stage()
    cols=[]
    for group,arr in [('port',read(A/'harbor.json')['lots']),('h',read(A/'hamlets.json'))]:
        for i,row in enumerate(arr):
            if row['id'] not in ['Blue','Tile']:continue
            x,y,z=row['p'];axis=transform(row['yaw'])
            for ux in (-2.56,2.56):
                if group=='h' and 14<=i<=22 and (i!=17 or ux<0):continue
                width=.068
                q=np.array([[ux+u,2.74+v] for u in [-width,width] for v in [-width,width]])@axis+[x,z]
                h=f(q)
                if min(h)>y-.012:continue
                c=np.array([ux,2.74])@axis+[x,z];lo=min(h)-.064;top=y+.04
                cols.append({'source':group+str(i),'p':[float(c[0]),float((top+lo)/2),float(c[1])],'yaw':row['yaw'],'size':[.136,float(top-lo),.136]})
    print('posts with new feet',len(cols))
    dump(DST/'column_feet.json',cols)
def fold_stairs(m,D,discard,skip):
    """Set landings into each lot. Keep the public terrace walk & silhouette intact."""
    from kato_grade import TIERS
    H='PortAlleysSolids-colonly'
    S='Stonework'
    # Remove individual stair faces and their now-obsolete sloped beams.
    # These ranges belong to the frozen baseline, not to later exports.
    for i,u,v,p in [(1,14160,14280,25412),(7,14592,14688,25532),(12,14976,15048,25652),
        (14,15072,15192,25700),(15,15240,15360,25724),(20,15888,16008,25844),
        (21,16008,16128,25868),(24,16224,16392,25916),(25,16392,16512,25940),
        (26,16560,16680,25964),(27,16728,16848,25988),(28,16848,16968,26012),(29,16968,17064,26036)]:
        discard[S].append((u,v));discard[H].append((p,p+24))
    # Shift two door assemblies to usable grades within the same frontage.
    for k,o1,o2,n in [('TimberWood',744,15648,648),('WindowGlass',96,1920,96),
                     ('MetalTrim',10356,11460,48),('KawaraRoof',200,4800,200)]:
        v=m.read(k)
        for t,i,dz in [(o1,1,1.34),(o2,24,2.68)]:
            part=v[t:t+n]
            assert abs((part[:,2].min()+part[:,2].max())*.5-dock[i][2]+1.34)<.62,(k,i)
            part[:,2]+=dz
    skip.add(8)
    def stone(x0,x1,z0,z1,lo,hi):
        assert x0<x1 and z0<z1 and lo<hi
        D.box(S,D.tint('9d9989',.046),((x0+x1)*.5,(lo+hi)*.5,(z0+z1)*.5),(x1-x0,hi-lo,z1-z0),bot_ao=.67)
    def strip(p,q,width=.49):
        v=np.asarray(q)-p
        T=np.array([-v[2],0,v[0]])/np.linalg.norm(v[::2])*width
        D.face(H,'808080',[p-T,p+T,q+T,q-T])
        assert np.cross(T,v)[1]>0
    def plinth(x0,x1,z0,z1,h):
        strip((x0,h,(z0+z1)*.5),(x1,h,(z0+z1)*.5),(z1-z0)*.5)
    touch=[]
    for i,z1 in {7:-39.913,14:-36.056,15:-27.978,20:-38.139,21:-29.897,26:-37.158,27:-28.797,28:-19.814}.items():
        x,y,z,w,d,h=dock[i];j=next(j for j,b in enumerate([7,14,20,26,30]) if i<b)
        line=np.array(TIERS[j][::-1]);a=x+d*.5+.96
        top=y+.115;front=z-1.34
        lane=float(np.interp(z1,line[:,1],line[:,0]));ly=float(np.interp(z1,line[:,1],line[:,2]))
        assert abs(ly-top)<.007
        end=max(a+.005,lane-.68)
        plinth(a-.94,a+.005,front-.485,z1+.465,top-.004)
        if end>a+.007:
            stone(a+.001,end,z1-.461,z1+.461,top-.62,top-.003)
            plinth(a+.005,end,z1-.46,z1+.46,top-.004)
        # Approach on the low side rather than dropping out of the lane gradient onto a flat sill.
        zl=z1-.126
        touch.append([i,[[float(np.interp(zl,line[:,1],line[:,0])),float(np.interp(zl,line[:,1],line[:,2])),zl],[a-.314,top,zl],[a-.314,top,front]]])
    for i,z1,mid,ly in [(6,15.916,-20.30975,5.20075),(22,-19.724,-45.59858,23.39977)]:
        x,y,z,w,d,h=dock[i]
        top=y+.115;a=x+d*.5+.96
        plinth(a-.94,a-.18,z1-.50,z1+.50,top-.003)
        end=mid-.477
        stone(a+.001,end-.165,z1-.495,z1+.495,top-.665,top-.005)
        strip([a-.18,top-.003,z1],[end,ly+.002,z1],.50)
        touch.append([i,[[mid,ly,z1-(.117 if i==22 else 0.)],[a-.296,top,z1]]])
    # High door looks onto a narrow, folded stair parallel to the facade;
    # the lower landing is sloped to exactly match the local street.
    xt=-46.79;hi=32.484;lo=30.56
    stone(-47.256,-46.32,-1.82,-.75,30.035,hi-.003)
    plinth(-48.19,-46.32,-1.82,-.75,hi-.004)
    strip([xt,hi-.004,-1.82],[xt,lo-.008,-4.75],.47)
    strip([xt,lo-.008,-4.75],[xt,lo-.008+.89*.358,-5.64],.47)
    for j in range(11):
        z=-1.82-(4.75-1.82)/11*j
        stone(-47.269,-46.32,z-2.93/11-.002,z,lo-.55,hi-(hi-lo)*(j+.38)/11)
    for j in range(3):
        z=-4.75-.89*j/3
        stone(-47.269,-46.32,z-.89/3-.002,z,lo-.47,lo+.358*.89*(j+.42)/3)
    touch.append([24,[[-45.644,30.725,-5.212],[xt,30.72,-5.21],[xt,lo,-4.75],[xt,hi,-1.82],[xt,hi,-1.334],[-47.574,hi,-1.334]]])
    for i,z,a,b,hi,lo in [(1,-28.067,-22.05,-20.9403,9.534,8.8087),(12,3.523,-30.0255,-29.1842,14.31,13.8978),
            (25,4.407,-47.728,-46.08,25.571,24.58),(29,-9.765,-55.6025,-54.5378,31.735,31.0894)]:
        n=ceil((hi-lo)/.175)
        for j in range(n):
            t=(b-a)/n
            stone(a+t*j-.003,a+t*(j+1),z-.545,z+.545,lo-.42,hi-(hi-lo)*(j+.29)/n)
        strip([a,hi-.008,z],[b,lo-.026,z],.535)
        strip([b,lo-.026,z],[b+.09,lo-.084,z],.535)
        touch.append([i,[[b+.445,lo,z],[a+.331,hi-(hi-lo)*.331/(b-a),z]]])
    dump(DST/'dock_entries.json',sorted(touch))
def cut_recess(m):
    # Preserve the old full landing elsewhere. Move the stone front into
    # the available plinth footprint before re-using the run for new treads.
    patch={}
    for node in m.doc['nodes']:
        if node.get('name')!='Terraces':continue
        for p in m.doc['meshes'][node['mesh']]['primitives']:
            mat=m.doc['materials'][p['material']]['name']
            if mat not in ('StoneShadow','GraniteWarm','GraniteCool','SillStone','GraniteEdge'):continue
            key=p['attributes']['POSITION'];v=m.access(key);xx=29+v[:,2];zz=5-v[:,0];yy=2+v[:,1]
            for i in [1,12,25,29]:
                x,y,z,w,d,h=dock[i];a=x+d*.5+.96
                mask=(xx>a-.235)&(xx<a+.10)&(abs(zz-z)<w*.5+.5)&(yy<y+.116)
                if mat=='StoneShadow':assert mask.sum()==12,(mat,i,mask.sum())
                v[mask,2]-=.7
            patch[key]=v
    for k in ['Terraces','TerraceFooting-colonly']:
        remesh(m,k);patch[m.meshes[k]['attributes']['POSITION']]=m.read(k)
    save(m,patch,DST/'berth.glb')
if __name__=='__main__':
    dat=yards();lower_lots(dat);shore_posts()
