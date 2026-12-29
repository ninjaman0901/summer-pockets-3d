"""Local-only, deterministic reference rebuild. Never runs the old cove generator.
Usage: python3 tools/reach/rebuild_cove_ship.py SOURCE_BASE OUTPUT --reverse
SOURCE_BASE contains the original asset/script/test paths from VillageWeave.
Writes only an explicitly separate staging folder, never to the live project.
"""
from pathlib import Path
import argparse, json, math, random, re, struct, sys
import numpy as np
P=Path.cwd()
sys.path.insert(0,str(P/'tools'))
from ground_sampler import GLB
from anime_mesh_lib import MeshBuilder, shade, mix_rgb
import build_kamome_cove as legacy
R=random.Random(632091)
A='assets/village/KamomeCove.glb'
C='KamomeSolids-colonly'; W='TimberWood'; E='EarthRock'; T='MetalTrim'; L='LampGlow'; F='PaintedCloth'
S=191.5; Y=3.85; Q=6.55
groups={W:(12842,17555),T:(2400,3756),L:(720,1584),C:(11508,12480),F:(96,4860)}
# Deck plank running longer than the actor's stride. Old square board ends and
# white trim are replaced, while the structural grade remains invariant.
wood=['655147','5e4940','6b5445','684f41','735849','59483d','6d594e','594a42','605048']
old=MeshBuilder(6383,col_name=C)
shore=MeshBuilder(6385,col_name=C)

def render_ship():
    # Near-water keel and increasing flare at top. Stations drive broad, gently
    # rising strakes: no toy facets, bump-map image, floating boards or seams.
    sx=[-297.5,-296.5,-294.7,-292,-289,-285,-281,-277.1,-273.9,-271.3,-269.6,-268.9]
    half=[2.90,3.15,3.45,3.61,3.74,3.82,3.81,3.68,3.37,2.71,1.34,.19]
    top=[6.95,6.85,6.77,6.69,5.22,4.96,4.91,4.98,5.28,5.64,6.18,6.61]
    xs=np.unique(np.r_[sx,np.arange(-297.5,-268.85,.54),[-282.76,-279.60]])
    opening=(-282.76,-279.60)
    def u(x,f,sgn):
        h=np.interp(x,sx,half); t=np.interp(x,sx,top)
        yy=-.38+(t+.38)*f
        # The hull meets the deck at full width and tapers near water.
        z=h*np.interp(f,[0.,.08,.21,.39,.60,.80,1.],[.10,.38,.73,.91,1.00,1.0,.95])
        return (x,yy,S+sgn*z)
    strakes=24
    for sgn in (-1,1):
        for n in range(strakes):
            v0,v1=n/strakes,(n+1)/strakes
            for j,(a,b) in enumerate(zip(xs,xs[1:])):
                pts=[u(a,v0,sgn),u(b,v0,sgn),u(b,v1,sgn),u(a,v1,sgn)]
                # The deck opening is only an upper railing gap; bottom hull persists.
                if sgn==-1 and opening[0]-.01<=a<b<=opening[1]+.01 and sum(p[1] for p in pts)/4>Y-.05:continue
                panel=(j+((n*7)%11))//11
                color=wood[(n+panel*2+(n*13+panel)%3)%len(wood)]
                color=shade(color,(.69+.31*v1)*R.uniform(.94,1.05))
                if sgn==-1:pts.reverse()
                old.face(W,color,pts)
            # A continuous recessed backing yields real dark seams, not holes.
            if n%3==0 and n>2:
                for a,b in zip(xs[::3],xs[3::3]):
                    if sgn==-1 and a<opening[1] and b>opening[0] and u((a+b)/2,v0,sgn)[1]>Y:continue
                    old.beam(W,shade(wood[n%len(wood)],.78),u(a,v0,sgn),u(b,v0,sgn),.035,.065)
        for a,b in zip(xs[::2],xs[2::2]):
            if sgn==-1 and a<opening[1] and b>opening[0]:continue
            old.tube(W,'4d3830',u(a,1.,sgn),u(b,1.,sgn),.093,sides=7)
        # Ladder anchoring shelf, curved on its ends with visible supporting knees.
        for xx in [-285.1,-278.1,-273.5]:
            zz=u(xx,.75,sgn)[2]
            y=4.85 if xx<-275 else 5.32
            old.box(W,'5a4638',(xx,y,zz+sgn*.32),(1.95,.135,.48))
            for j in (-.72,0.,.72):
                old.beam(W,'534037',(xx+j,y-.43,zz-sgn*.08),(xx+j,y-.04,zz+sgn*.51),.105,.12)
            for j in (-.68,.68):
                old.beam(F,'a39072',(xx+j,y+.85,zz),(xx+j,y-.54,zz+sgn*.48),.03,.03)
            for k in range(5):
                yy=y+.70-.30*k
                zo=zz+sgn*(.05+k*.107)
                old.beam(F,'90795d',(xx-.68,yy,zo),(xx+.68,yy,zo),.024,.027)
        # Dark rubbing strake, above water and well below the gangway.
        for a,b in zip(xs,xs[1:]):
            old.tube(W,'46352e',u(a,.38,sgn),u(b,.38,sgn),.038,sides=5)
    # Aft transom without fabricated bright windows, rounded bow stem through the stem head.
    for n in range(strakes):
        f0=n/strakes;f1=(n+1)/strakes
        pts=[u(sx[0],f0,-1),u(sx[0],f0,1),u(sx[0],f1,1),u(sx[0],f1,-1)]
        old.face(W,wood[n%len(wood)],pts);old.face(W,shade(wood[n%len(wood)],.75),pts[::-1])
    old.tube(W,'47372e',(-270.35,2.7,S),(-268.86,6.66,S),.23,10,r2=.24)
    old.tube(W,'564133',(-270.2,5.56,S),(-263.,8.60,S),.24,10,r2=.12)
    old.tube(W,'45352d',(-269.13,6.45,S),(-268.56,6.80,S),.28,12,r2=.205)
    for k in range(6):
        xx=-269.90+.082*k; yy=5.69+.042*k
        old.tube(F,'938066',(xx-.035,yy-.022,S),(xx+.035,yy+.022,S),.264,12,r2=.264)
    for sgn in [-1,1]:
        old.beam(F,'978366',(-265.75,7.50,S),(-274.0,5.18,S+sgn*2.18),.038)
        old.beam(F,'76634c',(-271.9,5.50,S+sgn*2.48),(-262.95,8.59,S),.033)
    # A small (continuous) double overlay mixed with enduring deck structure.
    # The raised rim of a grate is never the platform it's rendered over.
    for i in range(27):
        zz=S-3.29+i*.246
        ss=[-296.77,-293.6+(i%3)*.39,-290.13+(i%4)*.34,-286.9+(i%5)*.22,-282.95+(i%3)*.45,-279.30+(i%4)*.44,-274.8+(i%5)*.38,-270.5]
        for j,(x1,x2) in enumerate(zip(ss,ss[1:])):
            if j==6:x2=min(x2,-269.95-max(0.,abs(zz-S)-1.05)*1.14)
            x1=max(x1,-287.985)
            if not (x1<x2):continue
            old.box(W,wood[(i+3*j)%len(wood)],((x1+x2)*.5,Y+.009,zz),(x2-x1-.012,.014,.239))
    for bx in [-281.4,-277.9,-275.05]:
        bz=S+.32
        old.box(W,'332a26',(bx,Y+.021,bz),(1.62,.025,2.06))
        for i in range(8):
            old.box(W,'766052',(bx-.72+.206*i,Y+.056,bz),(.073,.065,2.10))
        for i in range(11):
            old.box(W,'6d5545',(bx,Y+.057,bz-1+.20*i),(1.65,.064,.073))
        for z in [bz-1.065,bz+1.065]:
            old.box(W,'4d3c33',(bx,Y+.062,z),(1.79,.084,.11))
        for x in [bx-.89,bx+.89]:
            old.box(W,'574437',(x,Y+.061,bz),(.113,.082,2.13))
    for x,base in [(-292.6,Q),(-283.2,Y),(-275.4,Y)]:
        for i in range(9):
            old.tube(F,['a08969','9e8b72','8b755b'][i%3],(x,base+.32+i*.060,S),(x,base+.369+i*.060,S),.364,13,r2=.364)
        for y,high in [(base+12.8,x<-278)]:
            if high and x>-290:
                old.tube(W,'554139',(x,y,S),(x,y+.62,S),.83,12,r2=1.03)
                for i in range(12):
                    q=i*math.tau/12
                    a=(math.sin(q),math.cos(q))
                    old.beam(W,wood[i%len(wood)],(x+a[0]*.78,y-.14,S+a[1]*.78),(x+a[0]*.98,y+.70,S+a[1]*.98),.057,.072)
    for x,z in [(-286.3,S-2.70),(-273.5,S+2.49)]:
        for row in range(4):
            for i in range(18):
                a,b=i*math.tau/18,(i+1)*math.tau/18
                def pt(a):return (x+(.32-.027*row)*math.sin(a),Y+.07+row*.058,z+(.46-.019*row)*math.cos(a))
                old.tube(F,'9e8869',pt(a),pt(b),.033,6)
    # Standing rigging follows triangular shrouds instead of regular panels.
    for x,base,h,lw in [(-292.6,Q,15.2,3.0),(-283.2,Y,23.2,3.37),(-275.4,Y,18.8,2.9)]:
        y=base+h*.58
        for sgn in [-1,1]:
            lines=[((x+dx,base+.86,S+sgn*lw),(x+dx*.22,y,S+sgn*.72)) for dx in [-1.05,-.37,.37,1.05]]
            for a,b in lines:old.beam(F,'9c896b',a,b,.026,.029)
            for j in range(1,16):
                t=j/17
                ends=[[a[k]+(b[k]-a[k])*t for k in range(3)] for a,b in [lines[0],lines[-1]]]
                old.beam(F,['917c60','a59175','8e795f'][j%3],*ends,.023,.027)
    for a,b in [((-292.6,Q+14.53,S),(-283.2,Y+22.4,S)),((-283.2,Y+22.4,S),(-275.4,Y+18.1,S)),((-275.4,Y+18.1,S),(-263.04,8.55,S)),((-292.6,Q+12.90,S),(-297.10,6.96,S+.54))]:
        old.beam(F,'8d7c68',a,b,.040)
    # Raised deck with a genuine (collider-backed) opening and an inclined sash.
    # Keep the former roof collision at the walking elevation, around the glass.
    xa,xb=-294.72,-292.48
    za,zb=192.81,194.07
    for i in range(22):
        z=188.215+i*.30
        chunks=[(-297.50,-288.10)] if (z+.148<za or z-.148>zb) else [(-297.5,xa),(xb,-288.1)]
        for a,b in chunks:
            old.box(W,wood[i%len(wood)],((a+b)/2,Q-.084,z),(b-a-.009,.168,.296))
    pts=[(xa,Q+.44,za),(xb,Q+.44,za),(xb,Q+.09,zb),(xa,Q+.09,zb)]
    for k,a in enumerate(pts):
        old.beam(W,'514133',a,pts[(k+1)%4],.079,.085)
    for k in [.33,.67]:
        x=xa+(xb-xa)*k;old.beam(W,'827264',(x,Q+.44,za),(x,Q+.09,zb),.048,.049)
    old.beam(W,'756151',(xa,Q+.264,(za+zb)/2),(xb,Q+.264,(za+zb)/2),.049,.049)
    for d in [-.035,.035]:
        old.beam(W,'3b3029',(xa,Q+.19+d,zb-.028),(xb,Q+.19+d,zb-.028),.038,.036)
    # A working room rather than an illuminated exhibition. Rebuild only
    # verified visible shapes; omit invented nautical display props.
    # Split the old unbroken deck collider around the cabin: the playable
    # interior is 31 cm lower, with three timber treads over a gentle support.
    def walkpad(x0,x1,z0,z1,y0,y1):
        q=[(x0,y0,z0),(x0,y0,z1),(x1,y1,z1),(x1,y1,z0)]
        old.face(C,'808080',q)
    walkpad(-288.00,-270.41,S-3.39,S+3.39,Y,Y)
    for zl,zh in [(S-3.39,S-.82),(S+.82,S+3.39)]:
        walkpad(-289.17,-288.0,zl,zh,Y,Y)
    walkpad(-289.17,-288.0,S-.82,S+.82,Y-.31,Y)
    walkpad(-297.47,-289.17,S-3.38,S+3.38,Y-.31,Y-.31)
    # Backing under the short stair treads and deck plank seams. The
    # descending plane needs a closed wood surface, not a view of the sea
    # through millimetre gaps. This does not touch the tested collider.
    stair=[(-289.28,Y-.366,S-.832),(-289.28,Y-.366,S+.832),(-287.94,Y-.052,S+.832),(-287.94,Y-.052,S-.832)]
    old.face(W,'554237',stair)
    old.box(W,'49372e',(-293.27,Y-.331,S),(8.48,.036,6.64))
    # Enclose the upper frame around the shift. Room joinery below is sunk
    # together with the actual lower platform; glazing stays at old roof height.
    for i in range(3):
        x=-288.18-.395*i
        ground=Y-.31*(max(0.,-288.0-x))/1.17
        old.box(W,wood[3+i],(x,ground-.028,S),(.382,.056,1.64))
        old.box(W,wood[4+i],(x-.170,ground-.06,S),(.042,.105,1.65))
    room_before={k:len(v[0]) for k,v in old.groups.items()}
    for i in range(21):
        zz=188.51+i*.295
        old.box(W,wood[(i//2)%len(wood)],(-292.87,Y+.007,zz),(8.32,.013,.286))
    for x in [-296.48,-294.84,-292.86,-290.91,-289.12]:
        for side in [-1,1]:
            z=S+side*3.06; yy=5.05
            old.box(W,'503d34',(x,yy+.16,z),(1.71,2.94,.113))
            old.box(W,'41342e',(x,yy,z-side*.062),(1.32,2.13,.052))
            for dx in [-.68,.68]:
                old.box(W,'645047',(x+dx,yy,z-side*.105),(.065,2.10,.08))
            for y in [4.19,5.94]:
                old.box(W,'5f4a3e',(x,y,z-side*.105),(1.40,.077,.068))
    # Sofa cushions, lower reading table, unlettered twine bundles and books.
    for i in range(3):
        x=-293.65+i*.84
        old.box(W,'493528',(x,Y+.25,S-2.42),(.855,.50,.90),hit=True)
        old.box(F,'393c39',(x,Y+.53,S-2.37),(.816,.153,.81))
        old.box(F,'343737',(x,Y+.87,S-2.77),(.818,.68,.18))
    for x in [-294.01,-291.61]:
        old.box(W,'46362b',(x,Y+.54,S-2.35),(.21,.37,.79))
    old.box(W,'654b37',(-292.60,Y+.56,S), (1.81,.09,1.18),hit=True)
    old.box(W,'4f392d',(-292.60,Y+.44,S), (1.69,.14,1.04))
    for x in [-293.35,-291.85]:
        for z in [S-.46,S+.46]:
            old.tube(W,'47372c',(x,Y+.03,z),(x,Y+.53,z),.052,8,r2=.071)
    for j,(x,z,a) in enumerate([(-293.19,191.77,.15),(-292.98,191.24,-.22),(-292.61,191.53,.06),(-292.36,191.79,.27),(-292.66,191.87,-.07),(-292.21,191.44,-.10)]):
        yy=Y+.609; w=.22+.024*(j%3); d=.16+.019*(j%4)
        for k in range(4+j%3):
            old.box(F,['cfb985','d7c5a6','bfa985','ddc8a2'][k%4],(x+R.uniform(-.011,.011),yy+.006*k,z+R.uniform(-.009,.009)),(w,.0057,d),yaw=a)
        h=yy+.006*(4+j%3)
        old.box(F,'8e7853',(x,h,z),(w*.99,.006,.009),yaw=a)
        old.box(F,'8e7853',(x,h+.002,z),(.009,.006,d*.99),yaw=a)
        old.tube(F,'977d55',(x-.027,h+.004,z),(x+.025,h+.021,z+.009),.007,6)
    lx,lz=-291.98,191.11; ly=Y+.605
    old.tube(T,'405257',(lx,ly,lz),(lx,ly+.060,lz),.106,12,r2=.096)
    old.tube(T,'53696a',(lx,ly+.051,lz),(lx,ly+.139,lz),.055,12,r2=.038)
    old.tube(T,'4e6263',(lx,ly+.172,lz),(lx,ly+.207,lz),.090,13,r2=.082)
    # Stylised blue glass silhouette, not a fake area light.
    old.sphere(F,'516f75',(lx,ly+.196,lz),.063,.109,.064,seg=14,rings=8)
    old.tube(T,'3b5158',(lx,ly+.29,lz),(lx,ly+.388,lz),.027,11,r2=.034)
    old.tube(F,'779194',(lx,ly+.354,lz),(lx,ly+.388,lz),.031,11,r2=.034)
    for i in range(5):
        old.box(F,['534634','465358','635548','776752','475a62'][i],(-294.84,Y+.93+.051*i,S-2.79),(.33,.044,.21),yaw=.13*(i-1))
    old.box(W,'604838',(-295.13,Y+.45,S+1.87),(.61,.89,.47),yaw=-.15,hit=True)
    for z in [S+1.72,S+2.01]:
        old.box(W,'45362e',(-295.13,Y+.48,z),(.626,.069,.066),yaw=-.15)
    # All room furniture and floor batches, but not upper beams/window, follow
    # the new platform. Lower wall members overlap the black waterproof hull.
    for k,l in old.groups.items():
        vs=l[0]
        for i in range(room_before.get(k,0),len(vs)):
            x,y,z=vs[i]; vs[i]=(x,y-.31,z)

def rebuild_shore():
    xs=[-305,-302.5,-299,-295,-291,-287,-283,-279,-275,-271,-267,-262.5,-259.3]
    near=[177,174.7,172.3,172.15,171.9,172.0,172.20,172.51,172.4,172.4,173.2,174.75,177.3]
    wet=[188.3,189.0,190.2,190.85,190.44,189.2,187.5,186.95,187.75,189.3,189.1,187.75,185.1]
    # near bridge remains at exactly prev square y. End ranges naturally dip to sea,
    # filling rather than retaining a concrete-like 2.3 m vertical outside edge.
    def point(i,j):
        x=xs[i]; z=near[i]+(wet[i]-near[i])*j/10
        plateau=2.30
        end=(max(0., 1.-(x+302)/3) if x<=-302 else max(0.,1.-(-262.8-x)/3.5) if x>=-262.8 else 0.)
        if z>183.75:
            f=(z-183.75)/(wet[i]-183.75)
            plateau-=2.48*min(1.,max(0.,f))**1.37
        if end>0.:
            plateau-=.83*end
        if -283.2<=x<=-277.9 and z<=184.7:plateau=2.30
        return (x,plateau,z)
    sand=['d5c8ad','cdbfa4','dbcdb0','cbbda1','d3c6a7','c7b89d','cfc2a9']
    for i in range(len(xs)-1):
        for j in range(10):
            a,b,d,c=point(i,j),point(i,j+1),point(i+1,j),point(i+1,j+1)
            tone=shade(sand[(i+2*j)%len(sand)],.78+.22*min(1.,max(0.,(a[1]+c[1])*.5)/2.30))
            for tri in [(a,b,d),(b,c,d)]:
                shore.face(E,tone,tri)
                shore.face(C,'808080',tri)
    # Continuous inner buttress at the right edge of the sea opening.
    # Builds off the existing landward cliff, preserving thin scrub and the
    # top crest. Its toe dies into submerged stone, not into the boat path.
    stripe=['bfb3a0','cec1a7','b6a995','d2c5ac','aea697']
    hx=[(-297.7,-1.5),(-296.3,1.2),(-295.8,3.2),(-294.7,5.7),(-294.2,8.5),(-294.7,10.45),(-293.4,12.6),(-292.2,14.15),(-292.4,15.8),(-291.3,17.40),(-289.6,18.65)]
    zz=[208.9,210.5,212.0,213.6,215.2,216.5,217.8,219.35,221.0]
    def rr(i,j):
        x,y=hx[i];z=zz[j];delta=abs(4-j)
        return (x-0.50*delta**1.48+.34*math.sin(j*1.60+.7*i),y+.49*math.sin(i*1.39+j*.6),z+.26*math.cos(j+.54*i))
    for i in range(len(hx)-1):
        for j in range(len(zz)-1):
            a,b,c,d=rr(i,j),rr(i+1,j),rr(i+1,j+1),rr(i,j+1)
            shade0=shade(stripe[(i+j//3)%len(stripe)],.87+.08*R.random())
            for tri in [(a,b,c),(a,c,d)]:
                shore.face(E,shade0,tri)
                shore.face(C,'808080',tri)
    for j in [0,len(zz)-1]:
        for i in range(len(hx)-1):
            a,b=rr(i,j),rr(i+1,j)
            end0,end1=(a[0]-14.0,a[1]-1.0,a[2]+(.8 if j else 3.4)),(b[0]-14.0,b[1]-.55,b[2]+(.8 if j else 3.4))
            q=[a,b,end1,end0]
            if j: q.reverse()
            shore.face(E,stripe[i%len(stripe)],q)
            shore.face(C,'808080',q)
    # Irregular shallow-rock skirts at the foot of the right bluff, out of the
    # boarding corridor, tying the high limestone to the low sand horizon.
    for x,y,z,rx,ry,rz in [(-304,2.5,180.6,2.7,.80,2.1),(-302.7,2.47,183.7,2.35,.62,1.73),(-305.9,3.47,185.6,2.7,1.04,2.8),(-307.1,4.35,188.05,2.7,1.36,2.6),(-305.1,2.38,189.05,1.56,.68,2.41)]:
        shore.fieldstone_boulder(E, R.choice(['c6b99f','c2b69d','cbbfa7']),(x,y,z),rx,ry,rz,yaw=R.randrange(180),sides=10)

def pack(m,tables,target):
    # Keep all bytes and metadata for untouched accessors.
    binary=bytearray()
    doc=m.doc
    data={}
    for key,arr in tables.items():
        acc=doc['accessors'][key]
        assert not acc.get('byteOffset',0)
        assert acc['bufferView'] not in data
        data[acc['bufferView']]=arr.tobytes()
        acc.update(count=len(arr),min=arr.min(0).tolist(),max=arr.max(0).tolist())
    for i,view in enumerate(doc['bufferViews']):
        lo=m.bin+view.get('byteOffset',0)
        piece=data[i] if i in data else m.raw[lo:lo+view['byteLength']]
        binary+=b'\0'*(-len(binary)%4)
        view.update(byteOffset=len(binary),byteLength=len(piece))
        binary+=piece
    binary+=b'\0'*(-len(binary)%4)
    doc['buffers'][0]['byteLength']=len(binary)
    head=json.dumps(doc,separators=(',',':'),ensure_ascii=False).encode()
    head+=b' '*(-len(head)%4)
    target.parent.mkdir(parents=True,exist_ok=True)
    target.write_bytes(struct.pack('<4sII',b'glTF',2,28+len(head)+len(binary))+struct.pack('<I4s',len(head),b'JSON')+head+struct.pack('<I4s',len(binary),b'BIN\0')+binary)

def prep(base,dst,mirror):
    m=GLB(base/A)
    assert len(m.read(W))==22955 and len(m.read(C))==27335
    legacy.build_colossal_pirate_galleon()
    render_ship()
    rebuild_shore()
    # Original ship matrices, with near-perfect coordinate lineage in current
    # source. Mask is vertex-index bounded and rejects any ambiguous triangle.
    take={W:[(1385,3021),(3777,4713)],
          C:[(24,312),(720,972)],T:[],L:[],F:[]}
    # Find actual appended cabin rear bulkhead/floor reinforcement, not the
    # immediate next shapes from unrelated revisions.
    lip={}
    for k in (W,C):
        ll=m.read(k); ii=m.read(k,'indices')
        lo,hi=groups[k]
        pp=ll[ii]
        test=(ii.min(1)>=hi)&(pp[:,:,0].min(1)>-297.60)&(pp[:,:,0].max(1)<-296.72)&(pp[:,:,2].min(1)>188.30)&(pp[:,:,2].max(1)<194.64)&(pp[:,:,1].min(1)>3.55)&(pp[:,:,1].max(1)<6.30)
        lip[k]=set(np.where(test)[0].tolist())
        print('Rear reinforcement',k,len(lip[k]))
    edits={}
    for key in [W,T,L,F,E,C]:
        para=m.meshes[key]
        inds=m.read(key,'indices')
        attrs={att:m.access(i).copy() for att,i in para['attributes'].items()}
        mask=np.zeros(len(inds),bool)
        change=np.zeros(len(inds),bool)
        mark=lambda lo,hi: ((inds>=lo)&(inds<hi)).all(1)
        if key in groups:
            a,b=groups[key]
            src=np.array(legacy.M.groups[key][0],np.float32)
            rate=(abs(attrs['POSITION'][a:b]-src)<1.e-4).all(1).mean()
            assert rate>.98-0.001,(key,rate)
            scope=mark(a,b)
            assert np.array_equal(scope,((inds>=a)&(inds<b)).any(1)),key
            mask|=scope
            for r,s in take[key] if key in take else ():
                use=mark(a+r,a+s)
                mask[use]=False;change|=use
            if key in lip:
                change[list(lip[key])]=True
        if key==W:
            # Free the sand-side half of the long approach from former railings.
            # Leave the last bridge and its real walking faces at the same datum.
            clean=((inds>=12148)&(inds<12842)).all(1)
            verts=attrs['POSITION'][inds]
            lowz=verts[:,:,2].max(axis=1)<183.34
            changed=clean&lowz&(verts[:,:,2].min(axis=1)>178.3)&(verts[:,:,1].max(axis=1)>3.0)
            mask|=changed
        if key==F:mask|=mark(0,48)
        if key==E:
            # Dark faceted undersides of the two *outer* brows above the
            # beach-facing cave mouth. Their visible triangles are measured;
            # blend only their normals, leave the closed cave and collision intact.
            ids=np.arange(61988,62054)
            p0=attrs['POSITION'][ids]
            n0=attrs['NORMAL'][ids].astype(float)
            hit=(n0[:,1]<-.49)&(p0[:,2]>172.74)&(p0[:,2]<182.)&(p0[:,1]>10.4)
            subset=ids[hit]; assert 18<len(subset)<60,len(subset)
            shift=n0[hit]*.34+np.stack([n0[hit,0]*.82,np.full(len(subset),-.22),np.full(len(subset),.95)],axis=1)*.66
            attrs['NORMAL'][subset]=shift/np.linalg.norm(shift,axis=1,keepdims=True)
            attrs['COLOR_0'][subset,:3]=np.clip(attrs['COLOR_0'][subset,:3].astype(float)*1.13,0.,255.)
        if key in (C,E):
            aa,bb=(11436,11460) if key==C else (14982,15006)
            # Confirm wrapper vertices represent only the legacy box.
            p=attrs['POSITION'][aa:bb]
            assert len(np.unique(p,axis=0))==8 and set(np.round(p[:,0],4))=={-302.,-262.},(key,p)
            mask|=mark(aa,bb)
        if key==C:
            # Drop the one old invisible guide panel extending past the portal
            # onto the wider open sand. Preserve the opposing edge and all
            # cave-interior guides; this panel begins beyond the cave apron.
            panel=attrs['POSITION'][15634:15638]
            assert np.allclose(panel[:,2],[181.154,181.154,179.37,179.37],atol=.003)
            selected=mark(15634,15638)
            assert selected.sum()==2
            mask|=selected
        if key in (W,C) and change.any() and mirror:
            ids=np.unique(inds[change])
            assert not np.isin(inds[~change&~mask],ids).any(),key
            attrs['POSITION'][ids,0]=-562.40-attrs['POSITION'][ids,0]
            if 'NORMAL' in attrs:attrs['NORMAL'][ids,0]*=-1.
            use=inds.copy();use[change]=use[change][:,[0,2,1]]
        else:use=inds
        result=[use[~mask]]
        for mech in [old,shore]:
            if key not in mech.groups:continue
            p,n,col,i=mech.groups[key]
            p=np.array(p,float); n=np.array(n,float); col=np.array(col,float); i=np.array(i,dtype=np.int64).reshape(-1,3)
            if mech is old and mirror:
                p[:,0]=-562.40-p[:,0]
                n[:,0]*=-1.
                i=i[:,[0,2,1]]
            result.append(i+len(attrs['POSITION']))
            newvals={'POSITION':p,'NORMAL':n,'COLOR_0':col}
            for att, ar in attrs.items():
                add=newvals[att]
                if ar.shape[1]!=add.shape[1]:add=np.column_stack((add,np.ones(len(add))))
                if ar.dtype==np.uint8:add=np.clip(np.round(add*255),0,255)
                attrs[att]=np.vstack([ar,add]).astype(ar.dtype)
        rf=np.vstack(result)
        assert int(rf.max())<np.iinfo(inds.dtype).max, (key,rf.max(),inds.dtype)
        edits[para['indices']]=rf.flatten().astype(inds.dtype).reshape(-1,1)
        for a,j in para['attributes'].items():edits[j]=attrs[a]
        print(key,'drop',mask.sum(),'flip',change.sum() if mirror else 0,'add',len(rf)-int((~mask).sum()))
    pack(m,edits,dst/A)
    # Coincident untouched triangles, position/color/normal attributes and winding.
    dl=GLB(dst/A)
    pristine=GLB(base/A)
    for key in m.meshes:
        if key not in [W,T,L,F,E,C]:
            for att in ['POSITION','indices']: assert np.array_equal(dl.read(key,att),pristine.read(key,att)), (key,att)
    print('All unchanged mesh accessors identical')

def work_args(base,dst,mirror):
    paths=['assets/village/kamome_cove_local.json','scripts/anime_landmarks.gd']
    for p in paths:
        t=(base/p).read_text()
        if p.endswith('.json'):
            data=json.loads(t)
            # Area under the transparent inclined pane and a lower contrast fill.
            data['cabin_center']=[-293.61,6.24,193.42]
            data['cabin_stern']=[-292.58,5.06,191.88]
            if mirror:
                for k in ['cabin_center','cabin_stern']:data[k][0]=round(-562.4-data[k][0],4)
            t=json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n'
        else:
            diff={'24.0, Color("ffdfa0")':'24.0, Color("ffdfa0")',
                 '11.5, Color("ffe8b2"), 1.45':'2.0, Color("b7d3ee"), 3.40',
                 '8.5, Color("ffdf9c"), 1.10':'0.65, Color("f0ddbf"), 2.30'}
            for a,b in diff.items():
                assert t.count(a)==1,a
                t=t.replace(a,b,1)
        f=dst/p;f.parent.mkdir(parents=True,exist_ok=True);f.write_text(t)
    if not mirror:return
    p='scripts/main_island.gd'
    t=(base/p).read_text()
    a='Vector3(-501.20000,3.86000,337.50000),Vector3(-508.00000,5.20000,337.50000)'
    b='Vector3(-485.20000,3.57000,337.50000),Vector3(-478.40000,5.20000,337.50000)'
    assert t.count(a)==1
    t=t.replace(a,b)
    c='Vector3(-490.50000,2.55000,324.50000)'
    assert t.count(c)==1
    (dst/p).write_text(t.replace(c,'Vector3(-492.20000,2.39000,324.80000)'))
    for filename in ['lasthouse','oreach','piercove','cove','ringcove']:
        p=Path('tests')/f'hillside_{filename}.json'
        content=(base/p).read_text()
        old=[-498.5,-499.8,-501.2,-502.8]
        # Preserve every off-ship byte by replacing only dictionary rows whose
        # logical checkpoint is the captain's door (x,y,z).
        touched=0
        for x in old:
            pattern=rf'(\[\s*){x}(\s*,\s*3\.86\s*,\s*33[78]\.[45]\s*\])'
            content,ct=re.subn(pattern,rf'\g<1>{round(-986.4-x,4)}\g<2>',content)
            assert ct==2,(filename,x,ct)
            # Captain's door, not the gangway or any road trace.
            if x in (-501.2,-502.8):
                oldpoint=rf'(\[\s*{round(-986.4-x,4)}\s*,\s*)3\.86(\s*,\s*337\.5\s*\])'
                content,n=re.subn(oldpoint,r'\g<1>3.55\g<2>',content)
                assert n==2, (filename,n)
            touched+=ct
        print(filename,'only local ship points',touched)
        f=dst/p;f.parent.mkdir(parents=True,exist_ok=True);f.write_text(content)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('base',type=Path);p.add_argument('stage',type=Path);p.add_argument('--reverse',action='store_true')
    a=p.parse_args()
    assert a.base.resolve()!=a.stage.resolve() and a.stage.resolve()!=P
    prep(a.base,a.stage,a.reverse)
    work_args(a.base,a.stage,a.reverse)
