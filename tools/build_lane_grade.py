"""Bake the north hamlet: custom indexed ground, walk, drainage shoulder and seawall.
Run with system Python + NumPy after the Cape grade, before Blender dressing.
Unchanged legacy ribbons, UVs, topology and port; only pre-existing ground
vertices covered by a replacement north hillside can be lowered.
"""
import struct, json
import numpy as np
from lane_ground import build,sample,GLB,ROOT,OUT,smooth,project,mix
from lane_profile import WEST,EAST,lane,down,quay,alley,run,points

class Meshes:
    def __init__(self):
        self.binary=bytearray()
        self.doc={'asset':{'version':'2.0','generator':'North lane survey / Godot metres'},
            'scene':0,'scenes':[{'nodes':[]}],'nodes':[],'meshes':[],'accessors':[],
            'bufferViews':[],'materials':[]}
    def pack(self,array,idx=False):
        a=np.asarray(array,dtype='<u4' if idx else '<f4',order='C')
        assert np.isfinite(a).all()
        if idx:a=a.reshape(-1,1)
        views=self.doc['bufferViews'];access=self.doc['accessors']
        views.append({'buffer':0,'byteOffset':len(self.binary),'byteLength':a.nbytes,'target':34963 if idx else 34962})
        self.binary.extend(a.tobytes())
        access.append({'bufferView':len(views)-1,'componentType':5125 if idx else 5126,'count':len(a),
            'type':[None,'SCALAR','VEC2','VEC3','VEC4'][a.shape[1]],'min':a.min(0).tolist(),'max':a.max(0).tolist()})
        return len(access)-1
    def add(self,name,v,faces,col,uv=None):
        v=np.asarray(v).reshape(-1,3);tri=np.asarray(faces).reshape(-1,3)
        c=np.asarray(col).reshape(-1,3)
        assert len(c)==len(v)
        a,b,d=v[tri].transpose(1,0,2);n=np.cross(b-a,d-a)
        assert (np.linalg.norm(n,axis=1)>1.e-8).all(),name
        nn=np.zeros_like(v,dtype=float)
        for k in tri.T:np.add.at(nn,k,n)
        nn/=np.maximum(np.linalg.norm(nn,axis=1),1.e-8)[:,None]
        valid=np.unique(tri)
        tr=np.searchsorted(valid,tri)
        attrs={'POSITION':self.pack(v[valid]),'NORMAL':self.pack(nn[valid]),'COLOR_0':self.pack(c[valid])}
        if uv is not None:attrs['TEXCOORD_0']=self.pack(np.asarray(uv).reshape(-1,2)[valid])
        i=len(self.doc['meshes'])
        self.doc['materials'].append({'name':name.replace('-col','')+'Tint','doubleSided':True,
            'pbrMetallicRoughness':{'metallicFactor':0.,'roughnessFactor':.96}})
        self.doc['meshes'].append({'name':name,'primitives':[{'attributes':attrs,'indices':self.pack(tr,True),'material':i}]})
        self.doc['nodes'].append({'name':name,'mesh':i});self.doc['scenes'][0]['nodes'].append(i)
        print(name,len(valid),'vertices',len(tri),'triangles')
    def save(self,path):
        self.doc['buffers']=[{'byteLength':len(self.binary)}]
        j=json.dumps(self.doc,separators=(',',':')).encode()
        j+=b' '*((-len(j))%4)
        head=struct.pack('<4sIII4s',b'glTF',2,len(j)+len(self.binary)+28,len(j),b'JSON')
        path.write_bytes(head+j+struct.pack('<I4s',len(self.binary),b'BIN\0')+self.binary)

def grid_faces(shape):
    m,n=shape
    i,j=np.indices((m-1,n-1)).reshape(2,-1)
    a=i*n+j;b=a+n;c=b+1;d=a+1
    odd=((i+j)&1).astype(bool)
    return np.vstack([np.c_[a,d,np.where(odd,b,c)],np.c_[np.where(odd,b,a),np.where(odd,d,c),np.where(odd,c,b)]])
def cape_z(x):
    road=np.array(json.loads((OUT/'terrain_contract.json').read_text())['trails']['CapeRoad'])[::-1]
    return np.interp(x,road[:,0],road[:,2])
def undercut():
    file=OUT/'ground.glb'
    earlier=GLB(ROOT/'source_blender/cape/ground.glb').read('IslandGround-col')
    ground=GLB(file);v=ground.read('IslandGround-col')
    x,y,z=earlier.T;rim=cape_z(x)-z
    edge=np.minimum(x+704,-404-x)
    mask=(rim>3.15)&(edge>0)
    v[mask,1]=y[mask]
    mask&=rim>4.95
    # Displace occluded ground only: no change to the pre-existing road and
    # the complete baseline still ships in source_blender/cape/ground.glb.
    t=smooth(4.95,8.05,rim[mask])*smooth(.0,11.,edge[mask])
    floor=np.minimum(y[mask],sample(x[mask],z[mask])-3.5)
    floor=np.maximum(np.minimum(y[mask],-4.29),floor)
    v[mask,1]=mix(y[mask],floor,t)
    assert np.isfinite(v).all()
    assert np.array_equal(v[:,::2],earlier[:,::2])
    print('north cut',int((v[mask,1]<y[mask]).sum()))
    ground.save(file)
def add_soil(builder):
    xs,zs,y,w,_=build()
    x,z=np.meshgrid(xs,zs,indexing='ij')
    f=grid_faces(x.shape)
    f=f[(w.ravel()[f].max(1)>.0001)&(y.ravel()[f].max(1)>-3.8)]
    a,b=np.gradient(y,xs,zs)
    grade=np.hypot(a,b)
    rock=np.maximum(smooth(.57,1.85,grade),smooth(1.16,.20,y))
    n=.072*np.sin(x*.083+z*.216)+.074*np.sin(.52*x-.311*z)+.055*np.sin(.42*x+.689*z)
    c=np.array([.175,.319,.093])[None,None,:]*(1.+n[:,:,None])
    c=mix(c,(1.+n[:,:,None]) * [.248,.245,.197],rock[:,:,None])
    # Dry gardens on the three inhabited benches; the low shoulders are grass.
    back=smooth(-610,-598,x)*smooth(-496,-500,x)*smooth(-271,-269,z)*smooth(-260,-264,z)
    c=mix(c,np.array([.415,.365,.287])*(1.+n[:,:,None]),back[:,:,None])
    builder.add('LaneSoil-col',np.stack([x,y,z],2),f,c)
    undercut()

def profile(route,spacing=.34):
    r=np.array(route);xz=r[:,::2]
    cum=np.r_[0,np.cumsum(np.linalg.norm(np.diff(xz,axis=0),axis=1))]
    st=np.concatenate([np.linspace(a,b,max(2,round((b-a)/spacing)+1))[:-1] for a,b in zip(cum,cum[1:])])
    st=np.r_[st,cum[-1]]
    def lookup(t):return np.column_stack([np.interp(t,cum,r[:,i]) for i in range(3)])
    p=lookup(st)
    vec=(lookup(st+.46)-lookup(st-.46))[:,::2]
    right=np.c_[-vec[:,1],vec[:,0]];right/=np.linalg.norm(right,axis=1)[:,None]
    return st,p,right

def add_paving(builder):
    parts=[];indices=[];cols=[];uvs=[]
    def road(key,path,half,color,eyebrow):
        s,p,right=profile(path)
        bands=np.linspace(-half,half,15)
        bands=np.unique(np.r_[bands,-half+.125,half-.125])
        if key=='ridge':bands=np.linspace(-half,half,15)
        xz=p[:,None,::2]+right[:,None,:]*bands[None,:,None]
        x,z=xz.transpose(2,0,1);y=sample(x,z)+eyebrow
        if key in ('west','east'):
            rim=cape_z(x)-z
            # At the mouth of the two branches the unchanged original CapeRoad
            # is the walking surface; slope the first slabs into its grass lip.
            v=p[:,1,None]+.009
            y=mix(v,y,smooth(2.28,4.8,rim))
        v=np.stack([x,y,z],2)
        f=grid_faces(y.shape)
        a,b,c=v.reshape(-1,3)[f].transpose(1,0,2)
        assert (np.cross(b-a,c-a)[:,1]>0.).all(),key
        tex=np.stack(np.broadcast_arrays(s[:,None],bands[None,:]/half),2)
        tint=np.ones_like(v)*np.array(color)
        # Keep the old road and junctions free of painted crossing lines.
        if key=='ridge':
            tex[:,:,1]*=np.minimum(1,smooth(1.7,2.2,abs(x+562))+(z< -274))
            tex[:,:,1]*=np.minimum(1,smooth(2.15,2.6,abs(x+532))+(z> -274))
        if key=='quay':
            tex[:,:,1]*=np.minimum(1,smooth(8.,9.,abs(x+518))+(z< -338.8))
        indices.append(f+sum(len(k) for k in parts));parts.append(v.reshape(-1,3))
        uvs.append(tex.reshape(-1,2));cols.append(tint.reshape(-1,3))
    stone=[.367,.376,.358];chalk=[.439,.444,.433]
    road('west',WEST,1.51,stone,.039)
    road('ridge',[lane(0),lane(108)],1.9,stone,.039)
    road('east',EAST,1.51,stone,.039)
    road('alley',[alley(t) for t in (1.9,5,9,14,16.5)],1.3,[.353,.364,.346],.039)
    road('down',[down(t) for t in run(1.9,64.8,.32)],2.02,[.368,.38,.385],.039)
    road('quay',[quay(-588),quay(-494)],1.975,chalk,.061)
    builder.add('LaneConcrete',np.vstack(parts),np.vstack(indices),np.vstack(cols),np.vstack(uvs))
def wall(builder):
    pts=[];f=[];c=[]
    def quad(a,b,q,r,color):
        k=len(pts);pts.extend([a,b,q,r]);c.extend([color]*4)
        f.extend([[k,k+1,k+2],[k,k+2,k+3]])
    # Individual poured sections with chamfered water-side nose and tide line.
    for i,x in enumerate(np.linspace(-588,-494,48)[:-1]):
        col=np.array([.40,.411,.385])*(.95+.049*np.sin(i*2.37))
        for a,b,scale in [(0,.02,.68),(.02,1.99,1.),(1.99,2.,.81)]:
            sections=[(-340.61,1.482),(-340.836,1.482),(-340.873,1.446),(-340.873,1.348),(-340.825,1.328),(-340.825,.71),(-340.825,.36),(-340.825,.072),(-340.825,-2.6)]
            for j,((z,y),(t,h)) in enumerate(zip(sections,sections[1:])):
                shade=[1.18,1.05,.94,.67,.91,.73,.43,.34][j]
                quad((x+a,y,z),(x+b,y,z),(x+b,h,t),(x+a,h,t),col*scale*shade)
    builder.add('SeaParapet',pts,f,c)
def fill_groves():
    """Plants are sampled from the actual triangular support, not a copy of the road.
    Natural assemblies/return banks are independent of either artist's frontage.
    """
    rng=np.random.default_rng(715)
    x,z=[rng.uniform(a,b,23600) for a,b in [(-693,-415),(-340,-237)]]
    y=sample(x,z);rim=cape_z(x)-z
    slope=np.hypot((sample(x+.14,z)-sample(x-.14,z))/.28,(sample(x,z+.15)-sample(x,z-.15))/.30)
    l,_=project(x,z,WEST);r,_=project(x,z,EAST)
    h=rng.uniform(2.3,6.45,len(x));dist=np.minimum(l,r)
    # East headland rising beyond the right-hand tile view; flanking groves
    # and low shore scrub with free sightlines to the houses at the water.
    side=(x<-613)|(x>-488)|((z>-259.)&(abs(x+562.)>7.0))
    shore=(x<-545.)&(x>-612.)&(z<-324.)&(z>-334.)
    westbank=(x<-593.)&(x>-619.)&(z<-296.)&(z>-323.)
    eastbank=((x>-509.)&(x<-481.)&(z<-293.)&(z>-334.))|((x>-516.)&(x<-497.)&(z<-304.)&(z>-324.))
    h=np.where(shore,h*.69,h)
    h=np.where(eastbank,h*.81,h)
    h=np.where(westbank,h*.78,h)
    clear=(rim>2.90)&(y>.46)&(slope<1.45)&(dist>2.04+.43*h)
    good=clear&(side|shore|westbank|eastbank)
    good&=~((abs(x+562)<7.)&(z<-253.5)&(z>-263.))
    good&=~((x>-591.)&(x<-491.)&(z<-334.7))
    good&=~((x>-612.)&(x<-486.)&(z>-282.)&(z<-259.))
    good&=~((x>-615.)&(x<-546.)&(z<-280.)&(z>-324.))
    good&=~((abs(x+674.)<5.)&(z>-251.)|(abs(x+425.)<5.)&(z>-250.))
    def choose(eligible,size,spacing,sink):
        keep=[];seen=set()
        for p,q,t,u in zip(x[eligible],y[eligible],z[eligible],size[eligible]):
            cell=(int(p/spacing),int(t/spacing))
            if cell in seen:continue
            seen.add(cell)
            keep.append([round(k,3) for k in (p,q-sink*min(1.,u),t,u)])
        return keep
    trees=choose(good,h,3.9,.39)
    edge=(side|shore|eastbank|westbank)&(rim>2.94)&(y>.56)&(dist>2.13)&(~((x>-590.)&(x<-492.)&(z<-335.85)))
    edge&=~((x>-614.)&(x<-546.)&(z<-280.)&(z>-324.))
    edge&=~((x>-612.)&(x<-486.)&(z>-282.)&(z<-259.))
    # Skirt the upper part of the uphill link with banks and trailing ivy.
    wall=(x>-636.)&(x<-549.)&(z>-270.9)&(rim>=3.1)&(rim<=10.3)&(slope>1.1)&(dist>2.38)
    edge|=wall
    small=rng.uniform(.37,1.61,len(x))
    small=np.where((dist<3.1)|(z<-334.),small*.65,small)
    small=np.where(wall,small*1.21,small)
    shrubs=choose(edge&((rng.random(len(x))<.20)|wall|shore|eastbank),small,1.85,.09)
    # Make the foot of the wall legible when approaching past the old trail.
    for xx in rng.uniform(-632.,-551.,151):
        zz=cape_z(xx)-rng.uniform(2.7,3.56)
        yy=sample(xx,zz)
        if yy<7.0 and yy>3.3:
            shrubs.append(np.round([xx,yy-.09,zz,rng.uniform(.54,1.53)],3).tolist())
    # Tufts and fieldstones break the line beside the concrete and quay.
    near=((x<-608.)|(x>-492.))&(dist>1.71)&(dist<3.13)&(rim>3.01)&(y>.51)
    border=(x>-588.)&(x<-494.)&(z>-336.59)&(z<-334.94)&((x<-530.)|(x>-511.))
    grass=choose(((edge&(slope<1.25))|near|border)&(rng.random(len(x))<.51),rng.uniform(.125,.44,len(x)),.82,.071)
    rock=choose((wall|(edge&(slope>.52))|shore|eastbank)&(rng.random(len(x))<.22),rng.uniform(.52,1.87,len(x)),2.05,.13)
    result={'trees':trees,'shrubs':shrubs,'grass':grass,'rocks':rock}
    (OUT/'lane_plants.json').write_text(json.dumps(result,separators=(',',':'))+'\n')
    print({k:len(v) for k,v in result.items()})
if __name__=='__main__':
    m=Meshes()
    add_soil(m);add_paving(m);wall(m)
    m.save(OUT/'LaneGrade.glb')
    fill_groves()
