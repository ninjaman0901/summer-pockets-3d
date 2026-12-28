"""Author the quiet rain pool's original props. Requires Python + NumPy only.
Never opens the game project. Run in place; writes alongside this script.
The terrain itself is provided by the caller via pond.stamp().
"""
from pathlib import Path
from math import sin,cos,pi,tau,atan2,hypot
import json, struct, math, random, hashlib
import numpy as np
import pond as basin

OUT=Path(__file__).resolve().parent
R=random.Random(2931741)
U=R.uniform
v3=lambda x,y,z:np.asarray([x,y,z],float)
Y=v3(0,1,0)
def normalized(x):
    return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1.e-12)
def pigment(rgb):
    c=np.array(list(bytes.fromhex(rgb)))/255.
    return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def mix(a,b,t):return a+(b-a)*t
def level(x,z):return float(basin.height(x,z))
def pin(x,z,dy=0.):return v3(x,level(x,z)+dy,z)
groups={}
class Batch:
    def __init__(self,key):
        groups[key]=self
        self.name=key; self.n=0; self.coords=[]; self.faces=[]; self.pigments=[];self.tex=[]
    def add(self,p,i,c,uv=None):
        p=np.asarray(p,float).reshape(-1,3)
        self.coords.append(p)
        self.faces.append(np.asarray(i,np.int32).reshape(-1,3)+self.n)
        self.pigments.append(np.broadcast_to(np.asarray(c,float),p.shape))
        self.n+=len(p)
        if uv is not None:self.tex.append(np.asarray(uv,float))
    def data(self):
        v=np.vstack(self.coords)
        i=np.vstack(self.faces).astype(np.int32)
        c=np.vstack(self.pigments)
        n=np.zeros_like(v)
        a,b,d=v[i].transpose((1,0,2))
        face=np.cross(b-a,d-a)
        lengths=np.linalg.norm(face,axis=-1)
        assert lengths.min()>1.e-9,(self.name,lengths.min())
        for j in i.T:np.add.at(n,j,normalized(face)*np.sqrt(lengths[:,None]))
        assert np.linalg.norm(n,axis=-1).min()>1.e-10
        n=normalized(n)
        assert np.isfinite(v).all() and i.min()>=0 and i.max()<len(v)
        return v,n,np.clip(c,0,1),i,np.vstack(self.tex) if self.tex else None
mirror=Batch('RainMirror')
rock=Batch('BankGranite')
gravel=Batch('SubmergedFlakes')
shrub=Batch('MayBrush')
tuft=Batch('LowSedge')
collider=Batch('BankStones-colonly')
def save(path):
    info={'asset':{'version':'2.0','generator':'Torishiro / N / forest rain accumulation'},'scene':0,'scenes':[{'nodes':[]}],'nodes':[],'meshes':[],'materials':[],'accessors':[],'bufferViews':[],'buffers':[{}]}
    buffer=bytearray()
    def attr(arr,comp,tag,pos=False):
        nonlocal buffer
        while len(buffer)%4:buffer+=b'\0'
        view={'buffer':0,'byteOffset':len(buffer),'byteLength':arr.nbytes,'target':34963 if tag=='SCALAR' else 34962}
        item={'bufferView':len(info['bufferViews']),'count':len(arr),'componentType':comp,'type':tag}
        if comp==5121:item['normalized']=True
        if pos:item.update(min=arr.min(axis=0).tolist(),max=arr.max(axis=0).tolist())
        buffer+=arr.tobytes()
        info['bufferViews'].append(view); info['accessors'].append(item)
        return len(info['accessors'])-1
    counts={}
    for name,group in groups.items():
        v,n,c,i,uv=group.data()
        col=np.rint(np.c_[c,np.ones(len(v))]*255).astype('u1')
        attributes={'POSITION':attr(v.astype('<f4'),5126,'VEC3',True),'NORMAL':attr(n.astype('<f4'),5126,'VEC3'),'COLOR_0':attr(col,5121,'VEC4')}
        if uv is not None:attributes['TEXCOORD_0']=attr(uv.astype('<f4'),5126,'VEC2')
        indices=attr(i.ravel().astype('<u2' if len(v)<65535 else '<u4'),5123 if len(v)<65535 else 5125,'SCALAR')
        mat={'name':name+'Colour','doubleSided':group in (mirror,shrub,tuft) or name=='PoolCrown','pbrMetallicRoughness':{'roughnessFactor':.98,'metallicFactor':0}}
        if group is mirror:
            mat['alphaMode']='BLEND'
            mat['pbrMetallicRoughness'].update(roughnessFactor=.6,baseColorFactor=[1,1,1,.4])
        node={'name':name,'mesh':len(info['meshes'])}
        primitive={'attributes':attributes,'mode':4,'material':len(info['materials']),'indices':indices}
        info['scenes'][0]['nodes'].append(len(info['nodes']))
        info['nodes'].append(node);info['meshes'].append({'name':name,'primitives':[primitive]});info['materials'].append(mat)
        counts[name]={'triangles':len(i),'vertices':len(v),'min':v.min(0).round(4).tolist(),'max':v.max(0).round(4).tolist()}
        print(name,len(i),'triangles',len(v),'vertices')
    while len(buffer)%4:buffer+=b'\0'
    info['buffers'][0]['byteLength']=len(buffer)
    code=json.dumps(info,separators=(',',':')).encode()
    code+=b' '*(-len(code)%4)
    data=struct.pack('<4sIII4s',b'glTF',2,28+len(code)+len(buffer),len(code),b'JSON')+code+struct.pack('<I4s',len(buffer),b'BIN\0')+buffer
    path.write_bytes(data)
    return {'file':path.name,'sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data),'groups':counts}

def water():
    x,z=np.meshgrid(np.arange(-10,10.001,.25),np.arange(-7.5,7.501,.25))
    y=basin.height(x,z)
    k=np.arange(x.size).reshape(x.shape)
    a,b,c,d=[m.ravel() for m in (k[:-1,:-1],k[:-1,1:],k[1:,1:],k[1:,:-1])]
    i=np.vstack([np.stack([a,c,b],-1),np.stack([a,d,c],-1)])
    i=i[y.ravel()[i].min(-1)<.028]
    used,ii=np.unique(i.ravel(),return_inverse=True)
    p=np.stack([x.ravel()[used],np.zeros(len(used)),z.ravel()[used]],-1)
    depth=np.clip(-y.ravel()[used]/.525,0.,1.)
    uv=np.stack([depth,np.clip(.5+z.ravel()[used]/17.,0.,1.)],-1)
    palette=mix(pigment('6caa8d'),pigment('206c63'),depth[:,None])
    mirror.add(p,ii,palette,uv)
def bands(n,m,capped=True):
    idx=[]
    for k in range(m-1):
        for j in range(n):
            a=k*n+j;b=k*n+(j+1)%n
            idx.extend([(a,a+n,b),(b,a+n,b+n)])
    if capped:
        for j in range(n):
            a=(m-1)*n+j;b=(m-1)*n+(j+1)%n
            idx.extend([(m*n,j,(j+1)%n),(m*n+1,b,a)])
    return idx
# Exposed faces are loose, angular, moss-stained granite shelves. The stones
# at the west landing interlock rather than tracing an ellipse round the pool.
# x z rx rz rise yaw(rad) hue. Yaw is the XZ azimuth measured towards +Z.
LEDGES=[
 (-3.92,-6.28,1.16,.76,.79, .14,'bcb5a7'),
 (-2.71,-6.43, .81,.58,.43, .19,'b4ae9e'),
 (-2.04,-6.57, .57,.45,.26,-.13,'c8c2ad'),
 (-3.85,-5.73, .66,.40,.29, .57,'98978a'),
 ( 2.76,-6.28, .89,.57,.46,-.38,'c5bcaa'),
 ( 3.74,-5.93, .91,.77,.70, .45,'b1ad9f'),
 ( 4.59,-5.23, .54,.38,.28, .53,'c2bcaa'),
 (-1.84, 6.14, .81,.49,.31,-.10,'ccc4ae'),
 (-1.18, 6.00, .42,.36,.19, .64,'b5b39d'),
 (-2.62, 6.47, .71,.47,.37, .1,'b4b39f'),
 ( 2.82, 6.31, .59,.51,.34,-.21,'bab5a4'),
 ( 3.58, 6.10, .45,.30,.22,-.45,'cec8b8'),
 ( 4.71, 5.83, .91,.51,.54,-.5,'abae9d'),
 ( 5.31, 5.41, .68,.47,.32,-.67,'a5a997'),
 (-7.58, 3.15, .89,.52,.49, .74,'a3a795'),
 (-8.11, 2.70, .63,.52,.23,1.32,'a3a096'),
 ( 8.41,-1.5, .91,.55,.47,1.57,'9b9e91'),
 # Only a handful of low exposed rocks out on the water, no stepping line.
 (-5.95,-2.39, .75,.55,.59, .16,'9fa49a'),
 (-5.48,-2.05, .45,.33,.34, .33,'b4b4a1'),
 ( 4.79, 3.16, .65,.46,.58,-.81,'959f92'),
 ( 1.85,-3.52, .45,.36,.36,-.36,'8b9a8e'),
]
def boulder(x,z,rx,rz,rise,yaw,hue):
    origin=pin(x,z);n=R.choice([11,12,13,14]);m=5
    angles=np.arange(n)*tau/n+np.array([U(-.095,.095) for _ in range(n)])
    rough=np.array([U(.87,1.08) for _ in range(n)])
    exponent=U(.62,.91)
    u=np.sign(np.cos(angles))*np.abs(np.cos(angles))**exponent*rough
    w=np.sign(np.sin(angles))*np.abs(np.sin(angles))**exponent*rough
    heading=v3(cos(yaw),0,sin(yaw));across=v3(-sin(yaw),0,cos(yaw))
    # Keep a natural undercut below the sloping bed and two differently
    # sloped top planes, rather than one ellipsoid per outcrop.
    low=-max(.14,rise*.57,.29*rx)
    ux,uz=U(-.134,.134),U(-.128,.128)
    lean=U(-.15,.13); roll=U(-.13,.12)
    p=[];cols=[]
    color=pigment(hue)
    for h,k in [(low,.76),(rise*.15,1.),(rise*.63,.90),(rise*.88,.70),(rise*.98,.42)]:
        t=h/rise
        for j in range(n):
            width=k*U(.948,1.043)
            a=width*u[j]+lean*t
            b=width*w[j]+roll*t
            y=h+rise*(ux*a+uz*b+U(-.047,.047)-.18*max(0.,a+b-.54))
            p.append(origin+rx*a*heading+rz*b*across+Y*y)
            cols.append(color*U(.89,1.07)*(.82+.15*t))
    p.extend([origin+Y*low,origin+rx*lean*heading+rz*roll*across+Y*rise])
    cols.extend([color*.54,color*1.02])
    rock.add(p,bands(n,m),cols)
    if rise>.176:
        # A sealed decimated shell on the rock only. Neither the bed nor the
        # water plane is duplicated. Trim a few millimetres below the surface.
        ids=[k*n+i for k in [0,1,2,3] for i in range(n)]+[n*m,n*m+1]
        reduced=(np.asarray(p)[ids]-origin)*[.997,.988,.997]+origin-[0,.004,0]
        collider.add(reduced,bands(n,4),pigment('979483'))
    return {'xz':[x,z],'root_y':round(origin[1],5),'apex_y':round(float(np.max(np.asarray(p)[:,1])),5),'rx_rz':[rx,rz],'yaw_xz':yaw}
def chips():
    # Patches of smaller worn slate chosen in local XZ, not a tiled field.
    # Keep the central two access strips clear of large decorative geometry.
    slabs=np.asarray([a[:4] for a in LEDGES]);allp=[]
    for _ in range(2200):
        x,z=U(-9.42,9.28),U(-7.37,7.35)
        if (x/9.63)**2+(z/7.57)**2>1.:continue
        d=float(basin.distance(x,z))
        if d>.75 or (d>-.19 and float(basin.beach(x,z))>.55 and R.random()<.7):continue
        if np.min(np.sum(((slabs[:,:2]-[x,z])/slabs[:,2:])**2,axis=1))<.67:continue
        flake=.51+.21*sin(1.7*x-.26*z)+.19*sin(2.93*z+1.49*x)+.1*cos(2.33*x-.55*z)
        if R.random()>flake+.14*(d>-1.42):continue
        radius=U(.037,.106)+R.random()**6*.103
        if d>0:radius*=.78
        allp.append((x,z,radius))
        if len(allp)>=630:break
    p0=np.asarray(allp)
    depths=basin.height(p0[:,0],p0[:,1])
    colors=[pigment(c) for c in ('968f7e','afa896','b2b098','959d8e','918f86','c0baa1','818b87')]
    for (x,z,r),bed_y in zip(allp,depths):
        n=R.choice((5,6,7))
        yaw=U(0,tau);su,sv=cos(yaw),sin(yaw)
        u=v3(su,0,sv);w=v3(-sv,0,su);b=r*U(.59,.91)
        h=r*U(.30,.71)
        origin=v3(x,bed_y-.003,z)
        col=R.choice(colors)*U(.80,1.04)
        col=mix(col,col*v3(.67,.84,.82),float(basin.smooth(.02,-.24,bed_y)))
        p=[];cs=[]
        for a,t,l in [(1.,-.52,.60),(.78,.42,.86)]:
            for j in range(n):
                k=tau*j/n+U(-.13,.13)
                p.append(origin+r*u*(a*cos(k)*U(.85,1.11))+b*w*(a*sin(k)*U(.85,1.11))+Y*(t*h*U(.83,1.09)))
                cs.append(col*l)
        p.extend([origin-Y*h*.4,origin+Y*h*.79+.07*r*u]);cs.extend([col*.4,col])
        gravel.add(p,bands(n,2),cs)
    return len(allp)
def twig(a,b,r0,r1,group):
    # Wood under the foliage prevents floating isolated leaf clusters.
    axis=normalized(b-a)
    left=normalized(np.cross(axis,v3(.06,.03,1.)))
    right=normalized(np.cross(left,axis))
    n=4
    rings=[pt+r*(left*cos(tau*i/n)+right*sin(tau*i/n)) for pt,r in ((a,r0),(b,r1)) for i in range(n)]
    group.add(rings,bands(n,2,False),np.array([pigment('503c28')]*n+[pigment('62562c')]*n))
def leaf(a,angle,width,length,rise,droop,c,group):
    # Folded leaf with asymmetrical side lobes, raised centre vein, fine tip.
    along=v3(cos(angle),0.,sin(angle))*length
    across=v3(-sin(angle),0.,cos(angle))*width
    tilt=U(-.21,.21)*width
    def at(t):return a+along*t+Y*(t*rise-droop*t*t)
    s=at(.36);q=at(.73);b=at(1.)
    p=[a,
       s-across+Y*tilt,s+Y*(width*.27),s+across-Y*tilt,
       q-across*.74+Y*tilt,q+Y*(width*.225),q+across*.64-Y*tilt,b]
    i=[(0,1,2),(0,2,3),(1,4,2),(4,5,2),(2,5,3),(5,6,3),(4,7,5),(5,7,6)]
    # Reverse face order on horizontal upper surfaces.
    group.add(p,[(a,c0,b0) for a,b0,c0 in i],c*np.array([.54,.81,1.13,.89,.88,1.26,.97,1.12])[:,None])
BUSHES=[
 # The far bank frames a broad strip of exposed soil under the tree.
 (-3.67,-7.11,1.17,1.58,.90),(-2.74,-7.05,1.0,1.21,1.03),(-1.97,-7.56,.72,.83,1.07),
 (3.03,-7.08,.94,1.24,1.02),(4.46,-6.40,1.09,1.44,.92),
 (-7.82,4.37,.84,.87,.88),(-6.82,4.55,.62,.71,1.12),
 (9.06,-2.29,.80,1.14,.95),(8.81,2.67,.75,.99,1.13),
 (-3.63,7.13,.80,.78,.96),(4.94,6.64,.87,1.02,1.07),(5.96,6.03,.68,.81,1.11)]
def spear(start,a,length,width,rise,tilt,c,group):
    # Small folded pinnules. Their tips project beyond the opaque under-leaves;
    # four triangles are enough to hold a sun-side face and a rolled edge.
    forward=v3(cos(a),0,sin(a))*length
    edge=v3(-sin(a),0,cos(a))*width
    mid=start+forward*.49+Y*(.49*rise+length*.174)
    pts=[start,mid-edge+Y*tilt,mid+Y*.35*width,mid+edge-Y*tilt,start+forward+Y*rise]
    faces=[(0,2,1),(0,3,2),(1,2,4),(2,3,4)]
    group.add(pts,faces,c*np.array([.52,.88,1.24,.76,1.10])[:,None])
def flourish(group,node,r,h,lo,hi,count):
    # Irregular fans above, to each side, and under the leaf mass. Asymmetric
    # midribs cross out of the foliage; these are never camera-facing planes.
    phase=U(0,tau)
    for j in range(count):
        a=j*2.39996+phase+U(-.35,.35)
        delta=U(-.77,.83)
        radial=v3(cos(a),0,sin(a))
        scale=math.sqrt(1.-delta*delta)
        end=node+r*U(.87,1.12)*scale*radial+Y*(delta*h+.05*r)
        start=node+r*.38*scale*radial+Y*(delta*h*.36)
        c=mix(lo,hi,min(.99,.61+.31*delta+U(-.11,.17)))*U(.84,1.22)
        # A narrow umber-green rachis reaches every pair of outward blades.
        side=v3(-sin(a),0,cos(a))*.012
        group.add([start-side,start+side,end],[(0,1,2)],lo*.72)
        for t,ang in ((.30,-.91),(.48,.87),(.72,-.69),(.84,.72),(1.,.03)):
            d=U(.137,.244) if group is shrub else U(.205,.337)
            rise=U(-.92,.13)*d+delta*.51*d
            spear(mix(start,end,t),a+ang+U(-.29,.29),d,d*U(.145,.26),rise,U(-.16,.16)*d,c*U(.82,1.31),group)
def thicket(x,z,r,h,bright):
    base=pin(x,z,-.057)
    # Inner mass is made of separate shaded sub-branches, not a single blob.
    tones=[pigment(k) for k in ('558539','689c3d','74a742','597e36','448236','85b549')]
    count=int(8+6*r)
    for k in range(count):
        az=k*2.39996+U(-.27,.27)
        tier=(k+.37)/count
        reach=(.21+.58*tier)*r
        side=v3(cos(az),0,sin(az))
        stem=base+.15*reach*side
        node=base+Y*(h*(.94-.51*tier)+U(-.073,.088))+side*reach
        rest=mix(stem,node,.50)+Y*.08
        twig(stem,rest,.021,.014,shrub)
        twig(rest,node,.014,.005,shrub)
        root_c=pigment('22522b')*bright
        outer_c=R.choice(tones)*bright*(1.22-.52*tier)
        n=7;d=(.25+.145*R.random())*r
        pts=[];hue=[]
        for level0,size in [(-.35,.41),(-.14,.98),(.048,.74)]:
            for j in range(n):
                angle=tau*j/n+.17
                pts.append(node+v3(cos(angle)*size*d*U(.48,.86),level0*h*.61+U(-.06,.06),sin(angle)*size*d*U(.48,.86)))
                hue.append(mix(root_c,outer_c,(level0+.37)*1.19)*U(.72,1.06))
        pts.extend((node-Y*.246*h,node+Y*d*.29));hue.extend((root_c,outer_c*.77))
        shrub.add(pts,bands(n,3),hue)
        flourish(shrub,node-Y*.072,d,.144*h,root_c,outer_c,6)
        for j in range(4):
            side_a=tau*j/4+az+U(-.37,.37)
            g=v3(cos(side_a),0,sin(side_a))
            root=node+g*d*U(.24,.65)-Y*U(.0,.12)
            tip=node+g*d*U(.77,1.02)+Y*U(-.12,.13)
            twig(root,tip,.0065,.0023,shrub)
            for t,azoff in [(0.,1.1),(.30,-1.15),(.64,.69),(.93,-.72),(1.,.04)]:
                a=mix(root,tip,t)
                length=U(.144,.245)*(.88+.18*r)
                c=mix(outer_c,R.choice(tones)*bright,.17)*(1.11+.17*t)*U(.81,1.22)
                if tip[1] < base[1]+.52*h:c*=.83
                leaf(a,side_a+azoff+U(-.31,.31),length*U(.148,.25),length,U(.082,.184),U(.112,.245),c,shrub)
def blade(x,y,z,a,h,reach,width,tone):
    o=v3(x,y,z)
    delta=v3(cos(a),0,sin(a))*reach
    w=v3(-sin(a),0,cos(a))*width
    mid=o+delta*.22+Y*h*.65
    crown=o+delta*.60+Y*h*.94
    pt=o+delta+Y*(h*U(.75,1.13))
    p=[o-w*.58,o+w*.58,mid-w,mid+w,crown-w*.55,crown+w*.55,pt]
    i=[(0,1,2),(1,3,2),(2,3,4),(3,5,4),(4,5,6)]
    tuft.add(p,i,tone*np.array([.37,.35,.91,.76,1.12,1.05,1.36])[:,None])
def sedges():
    colors=[pigment(k) for k in ('77ac49','89b739','9cbc46','4d8139','82a93f','659c46')]
    count=0
    for x,z,r,scale in [
        (.94,-8.31,.37,.59),(-.17,-8.51,.33,.72),(-1.23,-7.94,.36,.74),
        (-1.52,-7.13,.38,.54),(-4.8,-6.6,.86,1.0),(-6.0,-5.37,.74,.92),(1.99,-7.2,.49,.92),
        (4.36,-4.99,.60,.91),(6.8,-4.08,.72,1.02),(8.69,.85,.69,1.13),
        (-8.94,-1.91,.76,.88),(-7.22,4.09,.54,.91),(-5.92,5.27,1.02,1.24),
        (-3.46,6.40,.74,.87),(-.85,6.91,.59,.64),(3.88,6.56,.43,.93),(6.71,5.1,.79,.98)]:
        for _ in range(R.randint(5,11)):
            phi=U(0,tau);d=r*math.sqrt(R.random())
            px=x+cos(phi)*d; pz=z+sin(phi)*d
            py=level(px,pz)
            if py<-.049 or hypot(px,pz)>10.28 or basin.beach(px,pz)>.54:continue
            if any(((px-a)/rx)**2+((pz-b)/rz)**2<.73 for a,b,rx,rz,*_ in LEDGES):continue
            count+=1
            h=U(.12,.34)*scale
            tone=R.choice(colors)
            for i in range(R.randint(7,13)):
                ang=U(0,tau)
                blade(px+.034*cos(ang),py-.048,pz+.034*sin(ang),ang,h*U(.75,1.22),h*U(.22,.98),U(.008,.022),tone*U(.80,1.16))
    return count
def create():
    water()
    stones=[boulder(*a) for a in LEDGES]
    flake_count=chips()
    for a in BUSHES:thicket(*a)
    tufts=sedges()
    import still_tree
    plant=still_tree.plant(globals())
    report=save(OUT/'RainPool.glb')
    report.update(tree=plant,geometry='metres, X long axis, +Z near bank; local water height=0',
                  rock_masses=stones,shrubs=BUSHES,flakes=flake_count,tufts=tufts,
                  slots={'far_tree':basin.MAIN_ROOT,'near':basin.NEAR_ENTRY,'far':basin.FAR_ENTRY})
    (OUT/'pond_manifest.json').write_text(json.dumps(report,indent=2)+'\n')
    return report
if __name__=='__main__':create()
