"""Bird White, coast walk connection design (world metres). The dry outer
contour is from the current playable island. The connections between reference
shots are authored, not a purported survey. Port/ship, fishing shelf, gate,
hill walk and lighthouse access are preserved, not crossed by a new through-road.
"""
from seawall_surface import *
from math import pi,ceil,sin,cos,atan2
BASE=Path('assets/village')
rim=np.array(json.loads(Path('source_blender/seawall/inner_dripline.json').read_text()))
assert len(rim)==3672
# Always sample the uncut island rather than the secondary mud cut.
# Subsequent bakes therefore do not disturb the coast or the support mesh.
field=Field(Path(os.environ['SEAWALL_BASE'])/'assets/village' if os.environ.get('SEAWALL_BASE') else BASE)
d=get(BASE,'terrain_contract')
lane=get(BASE,'lane_walk')['routes']
shop=get(BASE,'shop_route')['routes']
def clamp(t):return np.clip(t,0.,1.)
def ease(t):
    t=clamp(t);return t*t*(3.-2.*t)
def smooth(p,sigma,pad='linear'):
    n=int(ceil(3*sigma))
    g=np.exp(-.5*(np.arange(-n,n+1)/sigma)**2)
    g/=g.sum()
    p=np.asarray(p,float)
    def one(v):
        if pad=='linear':
            a=np.r_[v[0]+(v[1]-v[0])*np.arange(-n,0),v,v[-1]+(v[-1]-v[-2])*np.arange(1,n+1)]
        else:a=np.pad(v,(n,n),mode=pad)
        return np.convolve(a,g,'valid')
    if p.ndim==1:return one(p)
    return np.stack([one(t) for t in p.T],axis=1)
def unit(v):return v/np.maximum(1.e-7,np.linalg.norm(v,axis=-1))[...,None]
def norm(points):
    forward=unit(np.gradient(points,axis=0))
    return forward[:,::-1]*[-1.,1.]
def arc(points):
    return np.r_[0.,np.cumsum(np.linalg.norm(np.diff(points,axis=0),axis=1))]
def sample(s,p,t):
    return np.stack([np.interp(t,s,v) for v in p.T],-1)
def even(q,step=.81):
    s=arc(q)
    return sample(s,np.array(q),np.linspace(0,s[-1],ceil(s[-1]/step)+1))
def nearest(q,p):return int(np.argmin(np.sum((q-p)**2,axis=1)))
def along(key,p,q):
    line=horizontal(d.get(key,d['trails'].get(key)))
    return line[nearest(line,p):nearest(line,q)+1].tolist()
def outline():
    q=smooth(rim,4.76,'wrap')
    # Distance to the wet side: a low, irregular skirt on concave curves,
    # never floating a new deck across the self-contained offshore silhouettes.
    for _ in range(3):
        inward=norm(q)
        t=np.linspace(-7.,7.,57)
        h=field(q[:,None,:]+t[None,:,None]*inward[:,None,:])
        # Move out from steep cliffs; leave short inward returns where the
        # old beach slopes below 1:5 for a long distance.
        toe=t[np.argmax(h>.129,axis=1)]
        toe[~(h>.129).any(1)]=0.
        upper=t[np.argmax(h>2.15,axis=1)]
        upper[~(h>2.15).any(1)]=7.
        move=np.clip(np.minimum(toe+.25,upper-1.84),-2.51,2.)
        q+=smooth(move,3.38,'wrap')[:,None]*inward
        q=smooth(q,1.95,'wrap')
    return q
Q=outline()
def coast(i,j,k=2):return Q[i:j:k].tolist()
def graded_limit(s,h,slope):
    v=h.copy()
    for i in range(1,len(s)):v[i]=max(v[i],v[i-1]-slope*(s[i]-s[i-1]))
    for i in range(len(s)-2,-1,-1):v[i]=max(v[i],v[i+1]-slope*(s[i+1]-s[i]))
    return v
class Reach:
    def __init__(self,key,name,knots,width=3.0,trim=(3.,3.),grade=(0.,0.),holes=(),native=False,branch=False,sigma=1.91,bridge=()):
        self.key=key;self.name=name;self.w=width;self.half=width*.5
        self.native=native;self.branch=branch;self.trim=trim;self.holes=holes;self.bridge=bridge
        q=np.asarray(knots,float)
        if native:
            self.q=even(q,1.23)
            self.s=arc(self.q);self.y=field(self.q)
            if self.key=="port":self.y[:]=2.0
            self.n=norm(self.q)
            return
        p=even(q,1.)
        a=smooth(p,sigma)
        a[0],a[-1]=q[0],q[-1]
        for i in range(2):
            first=a[0].copy();last=a[-1].copy()
            a=smooth(even(a,1.),.98)
            a[0],a[-1]=first,last
        a=even(a,.86)
        # Ease reverse camber on three pointed capes. This is a coast
        # promenade, not a stair-step trace of the underlying grid.
        for _ in range(4):
            tangent=unit(np.gradient(a,axis=0))
            k=np.linalg.norm(np.gradient(tangent,axis=0),axis=1)/.86
            if max(k)<.219:break
            broad=smooth(a,4.25)
            weight=np.zeros(len(a))
            for i in np.where(k>.202)[0]:
                if i<14 or i>len(a)-14:continue
                weight=np.maximum(weight,ease((20-abs(np.arange(len(a))-i))/12.))
            weight*=ease(np.minimum(np.arange(len(a)),np.arange(len(a))[::-1])/10.)
            a+=weight[:,None]*(broad-a)
            a=even(a,.86)
        self.q=a;self.n=norm(a)
        # Keep the joint normal across the full width of the fishing-track
        # apron; a diagonal edge otherwise covers the original stone taper.
        if key in ('shopcut','northbay'):
            dt=arc(a)
            if key=='shopcut':dt=dt[-1]-dt
            w=1.-ease((dt-.33)/4.1)
            self.n=unit(self.n+(np.array([-.3705,.9288])-self.n)*w[:,None])
        s=arc(a);self.s=s
        self.k=((np.gradient(unit(np.gradient(a,axis=0)),axis=0)*self.n).sum(1))/np.gradient(s)
        # Probe full width instead of just the centerline; endpoint grading
        # blends into existing terrain without a hidden vertical step.
        us=np.linspace(-width*.5-.055,width*.5+.055,15)
        soils=field(a[:,None,:]+self.n[:,None,:]*us[None,:,None]);self.soils=soils
        top=np.max(soils,axis=1);y0=field(a)
        if key=='pierout':y0[0]=2.
        self.top=top;self.ground=y0
        r0,r1=grade
        offset=sum(map(ord,key))*.42
        self.apron=np.ones(len(s))
        if r0:self.apron=np.minimum(self.apron,ease(s/r0))
        if r1:self.apron=np.minimum(self.apron,ease((s[-1]-s)/r1))
        # Mean exposed wall ~2.3 m, with naturally varying relief on the
        # forest fragments. Damped envelope keeps the upper hillside off deck.
        level=2.35+.264*np.sin(s*.056+offset)+.18*np.cos(s*.023-offset)+.14*np.sin(s*.104+offset)
        if key=='culvert':level-=.56
        if key=='outlook':level+=.42
        if key=='lampbay':level-=.34
        material=np.maximum(level,top+.235)
        if key=='wharfwest':
            material=np.where((s[-1]-s)<43,np.maximum(1.50,top+.083),material)
        if key=='culvert':
            # At the seventeen existing stepped boat slips the back road must run
            # *behind* the wall, never impaling the existing lip or utility lights.
            x=a[:,0]
            influence=ease((x-42.)/11.)*ease((102.-x)/22.)*ease((a[:,1]+51.)/10.)
            material=np.maximum(material,1.5+influence*2.956)
        self.wet=material
        v=graded_limit(s,material,.126)
        v=np.maximum(v-.09,smooth(v,2.85,'edge'))
        anchor=y0.copy()
        for end,start in [(False,r0),(True,r1)]:
            if not start:continue
            x=s[-1]-s if end else s
            p0=(y0[-1] if end else y0[0])+.027
            # Clamp with a fixed endpoint ramp, not the noisy local land Y.
            m=x<(start+1.)
            ceiling=p0+.222*x
            cap=(p0*(1-ease(x/start)) + v*ease(x/start))
            z=np.clip(cap,p0-.218*x,ceiling)
            j=int(np.argmin(abs(x-start)))
            delta=cap[j]-p0
            if abs(delta)>.01:
                z=np.minimum(z,p0+max(.11,abs(delta)*1.34/start)*x)
            v=np.minimum(v,ceiling)
            v[m]=np.minimum(z[m],ceiling[m])
            if end:v[-1]=p0
            else:v[0]=p0
        if key=='culvert':
            # Behind the ferry court, never across the berth or the dinghy float.
            y=np.interp(s[-1]-s,[0,3,8,15,21,28],[2.028,2.14,2.49,2.95,3.52,3.33])
            v=v+(y-v)*(1-ease((s[-1]-s-16.)/20.))
        if key=='shopcut':
            # One dry notch rounds the seaward toe of the utility slope.
            v=v+(np.interp(s,[0,3,7,11,18,26],[2.107,2.14,2.32,2.56,2.76,2.68])-v)*(1-ease((s-16.)/12.))
        if key=='pierout':
            v+=(np.interp(s,[0,2,6,11,16],[2.027,2.065,2.29,2.51,2.86])-v)*(1-ease((s-9.)/7.))
        if key=='wharfwest':
            v+=(np.interp(s[-1]-s,[0.,13.,20.,25.,40.],[1.472,1.57,1.704,1.97,2.43])-v)*(1-ease((s[-1]-s-20.)/22.))
        # The inner side of an on-land interface can have a slight natural
        # crossfall. The centre follows a bounded continuous grade.
        slope=.235 if not branch else .297
        for i in range(3):
            for j in range(1,len(s)):
                v[j]=np.clip(v[j],v[j-1]-slope*(s[j]-s[j-1]),v[j-1]+slope*(s[j]-s[j-1]))
            for j in range(len(s)-2,-1,-1):
                v[j]=np.clip(v[j],v[j+1]-slope*(s[j+1]-s[j]),v[j+1]+slope*(s[j+1]-s[j]))
        if r0:v[0]=y0[0]+.027
        if r1:v[-1]=y0[-1]+.027
        # Last endpoint may be down a tight neighbourhood corner. Reserve its grade.
        for i in range(1,len(s)):
            v[i]=max(v[i],v[0]-s[i]*.224,v[-1]-(s[-1]-s[i])*.224)
            v[i]=min(v[i],v[0]+s[i]*.224,v[-1]+(s[-1]-s[i])*.224)
        if key=='wharfwest':
            # At the saddle, follow (rather than slice into) the full native
            # crossfall while the poured face is still buried below the bank.
            v=np.maximum(v,smooth(graded_limit(s,top+.031,.204),1.48,'edge')-.09)
            v[0]=y0[0]+.027
        self.y=v
    @property
    def points(self):return np.stack([self.q[:,0],self.y,self.q[:,1]],-1)
    def section(self,stations):
        a=sample(self.s,self.q,stations)
        n=unit(sample(self.s,self.n,stations))
        y=np.interp(stations,self.s,self.y)
        return a,n,y
    def point(self,t,u=0,h=0):
        a,n,y=self.section(t)
        xz=a+n*u
        return (float(xz[0]),float(y+h),float(xz[1]))
    def nearest(self,target):
        return self.s[nearest(self.q,target)]
    def trace(self):
        info='old' if self.native else 'new'
        i=np.argmax(abs(np.diff(self.y)/np.diff(self.s)))
        print('%11s %-3s %6.1fm elev %4.2f..%4.2f grade %5.1f%%'%(self.key,info,self.s[-1],self.y.min(),self.y.max(),100*abs(self.y[i+1]-self.y[i])/(self.s[i+1]-self.s[i])),end='')
        if not self.native:
            dif=self.top-self.y
            high=(dif>0.)&(self.s>2.)&(self.s<self.s[-1]-2.)
            center=(self.ground>self.y)&(self.s>2.)&(self.s<self.s[-1]-2.)
            print(' K%.2f intrude %d/%d'%(max(abs(self.k)),high.sum(),center.sum()),end='')
            if high.any():
                print(' peak %.2f at'%dif.max(),np.round(self.q[dif.argmax()],2),end='')
        print(' near',self.q[i].round(1))
def plan():
    r=[]
    def new(*a,**kw):r.append(Reach(*a,**kw))
    def reuse(*a,**kw):r.append(Reach(*a,native=True,**kw))
    # Going east with sea on the left. Full north quay through the old closed
    # west end; the stair at the south of the village still meets the same edge.
    shopfront=horizontal(shop['entry'][:7]).tolist()
    reuse('wharf','北岸 · 旧码头及店前海墙',[[-587.29,-338.80],[-520.,-338.80]]+shopfront)
    # Centre of the already-painted shell track, 1.18 metres inland of
    # its original landing. Meet BOTH shoulders; the original 3.4m shell
    # surface and its 55cm stone taper remain the only floor across it.
    normal=np.array([.9288,.3705])
    jet=np.array([-252.,-292.])-1.18*np.array([.3705,-.9288])
    left=(jet-1.835*normal);right=(jet+1.835*normal)
    new('shopcut','北岸 · 松坡外墙至钓场岬',
        [shopfront[-1],[-470.60,-338.12],[-469.23,-338.72],[-467.98,-340.6],[-465.24,-343.46],
        [-460,-343.37],[-453.41,-341.1],[-451.46,-337.53],[-451.50,-332.56]]+coast(141,379)+[[-268.,-295.93],[-261.,-297.60],[-258.19,-293.37],(left-2.22*normal).tolist(),left.tolist()],
        width=2.95,trim=(3.34,4.43),grade=(5.,10.),sigma=1.25)
    reuse('jetty','钓场岬 · 保留原石台入口',[left.tolist(),right.tolist()])
    new('northbay','东北岸 · 望潮坡至沙滩西口',
        [right.tolist(),(right+2.65*normal).tolist(),[-245.23,-291.45],[-244.1,-294.33],[-243.22,-297.24],[-241.6,-298.67],[-237.13,-302.44],[-234.81,-303.20]]+coast(430,534)+
        [[-178.,-229.65],[-169.31,-229.81],[-163.,-228.38],[-158.1,-226.47],[-153.55,-226.08]],trim=(6.,9.25),grade=(14,14))
    reuse('shore','海之家 · 沙滩步道和防波堤入口',
          [[-153.55,-226.08],[-145.,-225.99],[-139.36,-225.85],[-134.3,-226.85],[-131.13,-226.2],[-125.94,-225.39],[-120.35,-223.41],[-117.6,-221.12],[-114.77,-221.04],[-112.65,-222.5],[-111,-228.75],[-108.62,-228.81],[-105.73,-228.4]])
    new('culvert','东岸 · 海岬石崖到候船室背面',
        [[-105.73,-228.4],[-101.,-228.22],[-94.,-228.36],[-85.,-230.47]]+coast(644,1237)+
        [[100.37,-33.91],[95,-34.64],[84.47,-35.62],[76.1,-35.79],[70.13,-35.59],
         [63.7,-34.19],[57.04,-32.11],[53.37,-30.71],[50.43,-28.14],[48.55,-25.22],[41.,-20.26],[34.8,-17.34],[30.28,-14.81],[28.61,-11.37],[28.55,-7.2],[28.48,-2.84]],
        width=2.83,trim=(13.,4.2),grade=(16.,18.),bridge=((5.1,15.1),))
    reuse('port','码头 · 候船室、登船口后方原铺地',[[28.48,-2.84],[29.,1.6],[34.55,4.42],[38.58,5.14],[40.,5.0],[40.,11.02],[40.08,14.82]])
    harbor=along('HarborRoad',[78.6,46.51],[98.,64.11])
    new('pierout','港湾 · 候船室至盐仓内侧',
        [[40.08,14.82],[41.47,17.92],[46.8,19.56],[53.11,22.25],[66.,29.46],[70.,32.26],[74.24,38.37],[77.22,42.3],harbor[0]],width=2.76,trim=(3.91,14.82),grade=(7.5,9.))
    reuse('headland','盐仓 · 原岬角港道',harbor)
    spur=along('lighthouse_spur_xyz',[0.43,164.82],[-53.12,241.78])
    new('outlook','东南岸 · 听松端眺望台',
        [harbor[-1],[101.,68.74],[103.54,72.69],[102.12,77.77]]+coast(1565,1778)+[[13.78,162.4],[8.97,164.28],[4.92,165.1],spur[0]],trim=(11.,7.),grade=(13.,13.))
    reuse('cliff','神社 · 原挡墙及岬角护栏段',spur)
    # The sea face and keeper's ramp are NOT pieces of the promenade.
    # Re-use the old winding trail and an ungraded saddle through the trees.
    # Only these waypoints connect them on the map; no visible or colliding
    # mesh is built for either of these two native legs.
    trail=along('lighthouse_spur_xyz',spur[-1],[-96.56,282.52])
    reuse('grove','神社下口 · 原灯塔路至林间岔口',trail,width=2.76)
    saddle=[trail[-1],[-96.03,283.62],[-95.78,284.64],[-95.78,285.94],[-96.15,287.16],
            [-97.43,289.23],[-99.85,291.79],[-102.6,294.14],[-105.43,295.99],
            [-108.23,297.51],[-110.95,298.31],[-112.8,298.56]]
    reuse('cape_wood','灯塔后山 · 林下草坡',saddle,width=2.63)
    new('wharfwest','南岸 · 西湾 · 西外岬 · 北岸旧堤西口',
        [saddle[-1],[-114.65,298.38],[-116.23,297.61],[-117.53,296.11]]+coast(2130,3620)+[[-618.76,-329.4],[-618.3,-334.45],[-616.62,-337.89],[-612.66,-338.91],[-605.,-338.91],[-595.,-338.84],[-587.29,-338.8]],
        width=3.045,trim=(6.96,.275),grade=(11.,8.))
    for a,b in zip(r,r[1:]+r[:1]):assert np.linalg.norm(a.q[-1]-b.q[0])<.01
    return r
if __name__=='__main__':
    a=plan()
    for leg in a:leg.trace()
    print('total',sum(t.s[-1] for t in a))

def connection_plan(main):
    # The village lane, old market road and headland walk all retain their
    # endpoints. A short connecting walk opens from the LAND side of the wall.
    trunk=main[-1]
    r=horizontal(d['trails']['WestRoad'])
    tangents=[
        ('orchards','西村 · 旧环线入口',[-383.,125.],[r[nearest(r,[-383.,125.])].tolist(),[-378.47,117.76],[-384.,123.02]]),
        ('fishing','西湾 · 渔村入口',[-451.,-63.],[[-449,-52],[-449.03,-56.26]]),
        ('outercape','西外岬 · 山路尽头',[-729.,-228.],[[-714.,-228.],[-723.,-228.33],[-730.,-227.73],[-738.61,-222.74]])]
    links=[]
    for k,name,p,knots in tangents:
        t=trunk.nearest(p)
        if k=='outercape':
            trunk.y+=1.04*ease((33.-np.abs(trunk.s-t))/28.)
        incoming=trunk.point(t,4.8)
        end=trunk.point(t,trunk.half-.186)
        route=knots+[[incoming[0],incoming[2]],[end[0],end[2]]]
        l=Reach(k,name,route,width=2.32,trim=(0.,0.),grade=(4.,3.),branch=True,sigma=1.1)
        l.saddle=float(t)
        l.ref=trunk
        l.end=np.array(trunk.point(t))
        s=l.s
        y=l.top+.094
        y=np.maximum(y,smooth(y,1.45,'edge'))
        y=graded_limit(s,y,.291)
        y=smooth(y,1.18,'edge')+.05
        y=np.maximum(y,end[1]-.043-.032*(s[-1]-s))
        y[0]=l.ground[0]+.031;y[-1]=end[1]-.018
        for i in range(1,len(y)):
            y[i]=np.clip(y[i],y[i-1]-.291*(s[i]-s[i-1]),y[i-1]+.291*(s[i]-s[i-1]))
        y[-1]=end[1]-.018
        for i in range(len(y)-2,-1,-1):
            y[i]=np.clip(y[i],y[i+1]-.291*(s[i+1]-s[i]),y[i+1]+.291*(s[i+1]-s[i]))
        l.y=y
        links.append(l)
    return links
