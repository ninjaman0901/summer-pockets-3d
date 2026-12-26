"""Original trail. From project root run: python3 tools/build_mountain_trail.py
Requires Blender 4.3+, numpy and scipy (external Python only). The original
IslandGround collider, all road ribbons and all landmark files are inputs
only. Ground and material skin use the same triangle list. Small buried
stones, camp road fragments and low grass have no additional collision.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
from math import pi, sin, cos, tau, sqrt, hypot
from random import Random
import json
import subprocess
import sys
import numpy as np

BASE=Path("assets/village")
SRC=Path("source_blender/village")
NAME='MountainTrail'
origin=np.array([-150.,0.,130.])

def paint(grid,ss,gaussian_filter):
    # Linear colour washes on the sculpt. Fine grain is resolved in Godot.
    x,z,d,s,q,cp,h,base=[grid[k] for k in ['x','z','dist','stations','side','clearing','raised','base']]
    r=np.random.default_rng(6923061)
    def wash(radius):
        f=gaussian_filter(r.standard_normal(x.shape),radius)
        return np.clip((f-f.mean())/f.std(),-2.,2.)
    def mix(a,b,t):
        return np.array(a)+(np.array(b)-a)*t[...,None]
    cloud=wash(6.0)
    patch=wash(2.0)
    earth=wash(1.0)
    grade=np.hypot(*np.gradient(h,1/3))
    level=ss(.8,2.5,h-base)
    # Match the old olive grass where the new land disappears into it.
    lawn=mix([.085,.197,.071],[.149,.293,.09],ss(-1.4,1.62,cloud))
    lawn=mix(lawn,[.227,.396,.104],.65*ss(24.,9.,cp))
    lawn=mix(lawn,[.079,.148,.068],ss(.10,1.4,grade)*.80)
    # Visible cuts of ochre, bluish stone, moss on the steepest banks.
    rock=mix([.055,.101,.086],[.222,.201,.137],ss(-1.85,1.85,cloud+.3*patch))
    lawn=mix(lawn,rock,ss(.70,2.,grade+.34*patch+.11*earth))
    width=1.335+.10*np.sin(s*.30)+.08*np.sin(.58*s)+.09*patch
    width+=.57*np.exp(-((s-61)/3.3)**2)+.49*np.exp(-((s-112)/4.)**2)
    width*=.78+.22*ss(9.,17.,cp)
    ribbon=ss(width+.56,width-.37,d+.085*earth)*ss(6.,14.,cp)
    # Bare, softly broken centre rather than a continuous paved staircase.
    # The darker centre wash on mild gradients is the uphill runoff channel.
    soil=mix([.34,.307,.249],[.555,.508,.435],ss(-2.2,1.5,cloud+.55*earth))
    soil=mix(soil,[.404,.351,.282],.35*ss(.5,3.,d))
    soil=mix(soil,[.264,.235,.201],.22*ss(.44,.04,abs(q-.1*np.cos(.36*s))))
    soil=mix(soil,[.38,.331,.213],ss(7.,2.3,s)*.9)
    path=mix(lawn,soil,ribbon)
    tint=(.967+.072*patch+.038*earth)[...,None]
    path=path*tint
    path=mix([.068,.188,.068],path,ss(-.08,.22,h-base))
    path=np.clip(path,.01,.9)
    return path

def tensors(data,color):
    x,z,h,base=[data[k] for k in ('x','z','raised','base')]
    # NW=a, SW=f, SE=g, NE=k in world X/Z. Alternating diagonals are
    # reproduced by the props' height sampler. Retain a buried outer ring.
    ids=np.arange(x.size).reshape(x.shape)
    a,f,g,k=ids[:-1,:-1],ids[:-1,1:],ids[1:,1:],ids[1:,:-1]
    odd=(np.indices(a.shape).sum(axis=0)&1).astype(bool)
    fs=np.stack([np.stack([a,f,np.where(odd,k,g)],axis=-1),
                 np.stack([np.where(odd,f,a),g,k],axis=-1)],axis=2).reshape(-1,3)
    keep=(h-base).ravel()[fs].max(axis=1)>-.187
    fs=fs[keep]
    selected,order=np.unique(fs,return_inverse=True)
    vertices=np.c_[x.ravel(),h.ravel(),z.ravel()][selected]
    return vertices,order.reshape((-1,3)),color.reshape(-1,3)[selected]

def author():
    from mountain_profile import hill,save_fields,route,ss
    from scipy.ndimage import gaussian_filter
    SRC.mkdir(parents=True,exist_ok=True)
    grid=hill()
    save_fields(SRC/'mountain_heights.npz',grid)
    from mountain_sampler import ground
    spec=route()
    spec['centerline']=[[x,round(ground(x,z),5),z] for x,_,z in spec['centerline']]
    (BASE/'mountain_route.json').write_text(json.dumps(spec,separators=(',',':'))+'\n')
    vertices,triangles,colors=tensors(grid,paint(grid,ss,gaussian_filter))
    with TemporaryDirectory(prefix='sculpt-hills-') as dir_:
        raw=Path(dir_)/'ground.npz'
        np.savez(raw,vertices=vertices,triangles=triangles,colors=colors)
        subprocess.run(['blender','-b','--factory-startup','-t','2','--python-exit-code','1',
                        '-P',str(Path(__file__).resolve()),'--','--trail',str(raw)],check=True)

def material(label,double):
    import bpy
    mat=bpy.data.materials.new(label)
    mat.use_nodes=True
    mat.use_backface_culling=not double
    p=mat.node_tree.nodes.get('Principled BSDF')
    layer=mat.node_tree.nodes.new('ShaderNodeVertexColor')
    layer.layer_name='Pigment'
    mat.node_tree.links.new(layer.outputs['Color'],p.inputs['Base Color'])
    p.inputs['Roughness'].default_value=.98
    return mat

def finish(label,vertices,triangles,colors,double=False,smooth=False):
    import bpy
    data=bpy.data.meshes.new(label)
    local=np.asarray(vertices)-origin
    coords=np.c_[local[:,0],-local[:,2],local[:,1]]
    data.from_pydata(coords.tolist(),[],triangles.tolist() if isinstance(triangles,np.ndarray) else triangles)
    data.update()
    assert not data.validate(verbose=True),label
    attr=data.color_attributes.new(name='Pigment',type='FLOAT_COLOR',domain='POINT')
    data.color_attributes.active_color=attr
    attr.data.foreach_set('color',np.c_[colors,np.ones(len(colors))].astype('f4').ravel())
    if smooth:
        data.polygons.foreach_set('use_smooth',np.ones(len(triangles),dtype=bool))
    ob=bpy.data.objects.new(label,data)
    bpy.context.collection.objects.link(ob)
    ob.data.materials.append(material('Hillside / '+label,double))
    print('Batch',label,len(vertices),len(triangles))

def build():
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    with np.load(sys.argv[-1]) as batch:
        finish('MountainEarth-col',batch['vertices'],batch['triangles'],batch['colors'],smooth=True)
    detailing()
    bpy.context.scene.name=NAME
    bpy.context.scene['origin']='Godot X/Y/Z origin (-150, 0, 130); native plant and rock dressings separate'
    bpy.ops.wm.save_as_mainfile(filepath=str((SRC/(NAME+'.blend')).resolve()), compress=True)
    bpy.ops.export_scene.gltf(filepath=str((BASE/(NAME+'.glb')).resolve()),export_format='GLB',export_yup=True,
                              export_vertex_color='MATERIAL',export_animations=False,export_extras=False)
def detailing():
    from mountain_sampler import ground
    from bisect import bisect_right
    rng=Random(3571985)
    r,choose=rng.uniform,rng.choice
    route=json.loads((BASE/'mountain_route.json').read_text())
    P=route['centerline']; S=route['stations_m']
    def frame(s,d=0.):
        j=max(1,min(len(S)-1,bisect_right(S,s)))
        x,_,z=P[j-1]; a,_,b=P[j]
        dx,dz=a-x,b-z
        dist=hypot(dx,dz)
        dx,dz=dx/dist,dz/dist
        return x+dx*(s-S[j-1])-d*dz,z+dz*(s-S[j-1])+d*dx,dx,dz
    def tint(color,f):
        return tuple(min(1.,t*f) for t in color)
    class Elements:
        def __init__(self):
            self.pts=[];self.faces=[];self.col=[]
        def add(self,x,y,z,c):
            self.pts.append((x,y,z))
            self.col.append(c)
            return len(self.pts)-1
        def done(self,name):
            finish(name,self.pts,self.faces,self.col,True)
    pebbles=Elements()
    grasses=Elements()
    palette=[(.263,.257,.208),(.186,.179,.156),(.209,.214,.193),(.384,.352,.272),
             (.289,.278,.24),(.165,.158,.149),(.327,.35,.317)]
    def chunk(s,d,w,l,lift,angle,pigment,n=6,bench=False):
        x,z,dx,dz=frame(s,d)
        dx,dz=dx*cos(angle)-dz*sin(angle),dx*sin(angle)+dz*cos(angle)
        y=ground(x,z)
        # Embed both ends. Small flecks sit directly on locally tilted soil;
        # larger worn steps expose their downhill lip and disappear uphill.
        outer=[]; inner=[]
        for i in range(n):
            a=(i+r(-.12,.12))*tau/n
            length=l*r(.80,1.14)*cos(a)
            span=w*r(.82,1.16)*sin(a)
            vx,vz=dx*length-dz*span,dz*length+dx*span
            ex,ez=x+vx,z+vz
            ix,iz=x+.77*vx,z+.77*vz
            outer.append(pebbles.add(ex,ground(ex,ez)-.027,ez,tint(pigment,.67)))
            top=ground(ix,iz)
            if bench: top=.48*top+.52*y
            inner.append(pebbles.add(ix,top+lift*r(.42,.72),iz,tint(pigment,r(.9,1.09))))
        hub=pebbles.add(x,y+lift,z,tint(pigment,r(1.02,1.19)))
        for i in range(n):
            pebbles.faces.append((outer[i-1],inner[i-1],inner[i],outer[i]))
            pebbles.faces.append((hub,inner[i],inner[i-1]))

    # Broken stone field-steps set along two steeper pieces only. Hand-sized
    # variations keep a soft soil shoulder on both sides, no regular stair kit.
    for start,n,spacing in ((3.7,5,.57),(41.5,7,.65),(95.9,11,.67),(126.5,4,.76)):
        phase=r(-2,2)
        for i in range(n):
            s=start+spacing*i+r(-.086,.086)
            d=.38*sin(phase+i*.47)
            chunk(s,d,r(.49,.89),r(.176,.28),r(.026,.043),r(-.12,.12),choose(palette),8,True)
            if rng.random()<.76:
                chunk(s+r(-.2,.2),d+(.99 if d<0. else -.99),r(.22,.39),r(.119,.21),
                      r(.021,.036),r(-.21,.21),choose(palette),7,True)
    # Fragments shift in size and density, collecting near the edges.
    for _ in range(215):
        s=r(3.15,194.); side=choose((-1,1))
        d=side*(.86*rng.random()**.53+r(.45,1.25))
        for k in range(rng.randint(2,6)):
            w=r(.025,.098)
            chunk(s+r(-.53,.53),d+r(-.27,.27),w,w*r(.43,1.4),w*r(.18,.45),r(0,tau),
                  choose(palette),rng.randint(4,6))
    for _ in range(112):
        s=r(8,190)
        d=choose((-1,1))*r(1.7,2.62)
        chunk(s,d,r(.11,.34),r(.075,.26),r(.053,.135),r(-.7,.7),choose(palette))

    def bunch(x,z,size,pigment,blades):
        y=ground(x,z)
        rot=r(0,tau)
        for k in range(blades):
            a=rot+k*2.39996+r(-.3,.3)
            dx,dz=cos(a),sin(a)
            w=.082*size*r(.6,1.26)
            lean=r(.16,.76)*size
            cp=tint(pigment,r(.84,1.26))
            start=r(.05,.34)*size
            px,pz=x+dx*start,z+dz*start
            low=ground(px,pz)-.023
            hl=size*r(.61,1.22)
            a=grasses.add(px-w*dz,low,pz+w*dx,tint(cp,.52))
            b=grasses.add(px+w*dz,low,pz-w*dx,tint(cp,.52))
            tip=grasses.add(px+lean*dx,y+hl,pz+lean*dz,tint(cp,1.38))
            if size>.19:
                x2,z2=px+dx*lean*.31,pz+dz*lean*.31
                m1=grasses.add(x2-dz*w*.69,y+hl*.65,z2+dx*w*.69,cp)
                m2=grasses.add(x2+dz*w*.69,y+hl*.65,z2-dx*w*.69,cp)
                grasses.faces.append((a,b,m2,m1))
                grasses.faces.append((m1,m2,tip))
            else:
                grasses.faces.append((a,b,tip))

    foliage=[(.097,.227,.05),(.14,.271,.046),(.188,.318,.063),(.059,.182,.058),
             (.129,.232,.044),(.191,.277,.062),(.065,.206,.069)]
    for _ in range(403):
        s=r(3.6,195.);side=choose((-1,1))
        d=r(1.41,2.25)+.11*sin(s*.28); p=choose(foliage)
        for k in range(rng.randint(3,8)):
            j=d+r(-.29,.23)
            x,z,_,_=frame(s+r(-.61,.61),j*side)
            bunch(x,z,r(.094,.249)*min(1.14, max(.34,j-.62)),p,rng.randint(3,6))
    # Crown: leave the principal tree, sculpture and viewing axis spacious.
    for _ in range(96):
        a=r(0,tau)
        d=r(6.8,10.8)
        x,z=-105+d*cos(a),115+d*sin(a)
        if x<-108 and abs(z-116)<2: continue
        p=choose(foliage)
        for k in range(rng.randint(3,6)):
            bunch(x+r(-.4,.4),z+r(-.35,.35),r(.093,.19),p,rng.randint(3,6))
    # At the junction the old land grid is coarser than the new soil. Stitch
    # their different finishes with a wash of young ferns, stone and sedge.
    # A three-metre clearing from the ORIGINAL pass protects its side lanes.
    fp=json.loads((BASE/'terrain_contract.json').read_text())['trails']['ForestPass'][68:125]
    def free(s,d,buffer):
        x,z,_,_=frame(s,d)
        return min((x-a)**2+(z-b)**2 for a,_,b in fp) > (2.55+buffer)**2
    def fern(x,z,size,pigment):
        y=ground(x,z)
        offset=r(0,tau)
        for j in range(11):
            angle=offset+2.3999*j
            dx,dz=cos(angle),sin(angle)
            l=size*r(.49,1.16)
            h=size*r(.52,1.04)
            spine=grasses.add(x,y-.04,z,tint(pigment,.36))
            end=grasses.add(x+dx*l,y+h*.62,z+dz*l,tint(pigment,1.18))
            mid=grasses.add(x+dx*l*.54,y+h*.85,z+dz*l*.54,pigment)
            for side in [-1,1]:
                q=.027*side*size
                edge=grasses.add(x+dx*l*.54-dz*q,y+h*.83,z+dz*l*.54+dx*q,tint(pigment,.75))
                grasses.faces.extend(((spine,mid,edge),(mid,end,edge)))
                for k in range(5):
                    t=.19+k*.144
                    xx=x+l*dx*t
                    zz=z+l*dz*t
                    yy=y+(h*.85+.02)*t/.54-.02 if t<.54 else y+h*(.85-(t-.54)*.5)
                    w=size*.16*side*(1.2-.64*t)
                    cp=tint(pigment,r(.74,1.24))
                    a=grasses.add(xx,yy,zz,tint(cp,.79))
                    b=grasses.add(xx+dx*.116*l,yy+(.14 if t<.54 else -.05)*h,zz+dz*.116*l,cp)
                    c=grasses.add(xx+dx*.22*l-dz*w,yy+(.08 if t<.54 else -.065)*h,zz+dz*.22*l+dx*w,tint(cp,1.13))
                    grasses.faces.append((a,b,c))
    for side in (-1.,1.):
        for _ in range(114):
            s=r(2.4,9.85 if side<0 else 7.6)
            d=side*r(1.98,5.15)
            if not free(s,d,.19): continue
            x,z,_,_=frame(s,d)
            bunch(x,z,r(.21,.52),choose(foliage),rng.randint(5,9))
        for _ in range(22):
            s=r(3.15,9.8 if side<0 else 7.45)
            d=side*r(2.43,5.24)
            if not free(s,d,.55): continue
            chunk(s,d,r(.28,.56),r(.24,.57),r(.16,.37),r(-.9,.9),choose(palette),8)
        for s,d,length in [(3.4,2.28,.34),(4.3,2.89,.51),(5.,2.9,.55),
                           (5.55,2.64,.61),(5.98,3.45,.68),(6.2,3.04,.61),
                           (6.8,3.91,.71),(7.1,4.2,.77),(7.56,4.9,.65)]:
            if not free(s,d*side,length): continue
            x,z,_,_=frame(s,d*side)
            fern(x,z,length,choose(foliage))
    pebbles.done('WornStone')
    grasses.done('WoodlandFringe')


if __name__=='__main__':
    if '--trail' in sys.argv: build()
    else: author()
