"""Native Godot screenshots and survey sections for the local harbor study.

Run after the two camera captures and the two grounded traces. Python + numpy,
rsvg-convert, and a Chinese sans font; no screenshots from outside the game.
"""
from pathlib import Path
from html import escape
import csv, math, json, re, struct, subprocess, sys
import numpy as np
from ground_sampler import GLB, grid, sample_field,XS,ZS

R=Path(__file__).resolve().parents[1]
A=R/'assets/village';P=R/'proof/harbor-ridge';C=P/'checks'
md=json.loads((A/'harbor_ridge_study.json').read_text())
ep=json.loads((A/'kato_walk.json').read_text())
houses=json.loads((A/'dock_homes.json').read_text())[:30]
contract=json.loads((A/'terrain_contract.json').read_text())
D=np.load(C/'grade.npz')
layerA=np.load(P.parent/'harbor-ridge-a/checks/grade.npz')
area_a=np.sum((layerA['bed']>=25.)*.0625)
peak_a=layerA['bed'].max()
X,Z,base,earth=[D[q] for q in ('xs','zs','base','earth')]
G=grid(GLB(A/'ground.glb').read('IslandGround-col'))
def prior(x,z):return sample_field(G,XS,ZS,x,z)
def new(x,z):return np.fmax(prior(x,z),sample_field(earth,X,Z,x,z))
def vecs(a):return np.array(a)[:,[0,2]]
def trace(path):
    with open(path) as f:
        rows=list(csv.DictReader(f))
    assert all(r['grounded']=='true' for r in rows)
    assert all(int(q['tick'])-int(p['tick'])==1 for p,q in zip(rows,rows[1:]))
    return np.array([[float(p[c]) for c in ('x','y','z')] for p in rows])
def travel(path,target):
    data=trace(path)
    # Only compare the FIRST crossing of the gate on the way up. The
    # existing route continues to the threshold and then back through it.
    outer_end=int(np.argmin(data[:,0]))+1
    dist=np.linalg.norm(data[:outer_end]-np.array(target),axis=1)
    ix=int(np.argmin(dist))
    assert np.linalg.norm(data[ix]-target)<.40
    assert np.linalg.norm(data[0]-[40.,1.995,5.])<.04 and np.linalg.norm(data[-1]-data[0])<.5
    assert np.max(np.linalg.norm(np.diff(data,axis=0),axis=1))<.24
    start=data[:ix+1]
    dist=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(vecs(start),axis=0),axis=1))]
    return start,dist
real,ds1=travel(C/'old.csv',md['old_gate'])
proposed,ds2=travel(C/'ridge.csv',md['gate'])
print("Grounded sample to old gate %.2fm; study gate %.2fm."%(ds1[-1],ds2[-1]))
oldX,oldY,oldZ=md['peak_old']
pkX,pkY,pkZ=md['peak_new']
hx,hy,hz=md['site']
bench=md['plate_xz']
ferry,plot,amber,teal,ink,paper,smoke,gray=['#f8f6ef','#e8ebe5','#c56827','#186e60','#173c39','#fffefa','#5d7674','#768e98']
font='Noto Sans CJK SC,Noto Sans CJK TC,sans-serif'
class Sheet:
    def __init__(self,w,h):
        self.w=w;self.h=h
        self.x=[f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}">']
        self.rect(0,0,w,h,ferry)
    def add(self,v):
        self.x.append(v)
    def rect(self,x,y,w,h,c,r=0,extra=""):
        self.add(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{r}" fill="{c}" {extra}/>')
    def line(self,a,b,c,stroke=2,extra=""):
        self.add(f'<path d="M{a[0]:.2f},{a[1]:.2f}L{b[0]:.2f},{b[1]:.2f}" fill="none" stroke="{c}" stroke-width="{stroke}" stroke-linecap="round" {extra}/>')
    def poly(self,ps,c,width=1.,extra="",fill="none",close=False):
        d="M"+"L".join("%.2f,%.2f"%(x,y) for x,y in ps)+("Z" if close else "")
        self.add(f'<path d="{d}" stroke="{c}" fill="{fill}" stroke-width="{width}" stroke-linejoin="round" stroke-linecap="round" {extra}/>')
    def circle(self,p,r,c,border="none",width=0):
        self.add(f'<circle cx="{p[0]:.2f}" cy="{p[1]:.2f}" r="{r}" fill="{c}" stroke="{border}" stroke-width="{width}"/>')
    def text(self,x,y,t,sz=23,c=ink,weight=400,anchor='start',extra=""):
        self.add(f'<text x="{x:.2f}" y="{y:.2f}" fill="{c}" font-family="{font}" font-size="{sz}" font-weight="{weight}" text-anchor="{anchor}" {extra}>{escape(t)}</text>')
    def picture(self,path,x,y,w):
        assert (P/path).is_file()
        self.add(f'<image xlink:href="{path}" x="{x}" y="{y}" width="{w}" height="{w*9/16}"/>')
    def number(self,p,v,color=ink):
        self.circle(p,15.8,color,paper,2.5)
        self.text(p[0],p[1]+6,str(v),17,paper,700,'middle')
    def mark(self,x,y,c,label):
        self.rect(x,y-13,26,12,c,3)
        self.text(x+36,y,label,20,ink,500)
    def title(self,n,text,small):
        self.rect(0,0,self.w,133,ink)
        self.text(54,37,n,18,"#d9c790",600)
        self.text(54,99,text,38,paper,700)
        self.text(self.w-52,95,small,20,"#c7ded7",500,'end')
    def emit(self,filename):
        doc=P/(filename+".svg")
        doc.write_text('\n'.join(self.x+['</svg>'])+'\n')
        subprocess.run(['rsvg-convert','--output',str(P/(filename+'.png')),str(doc)],check=True)
        print(filename,self.w,self.h)
def camera():
    poses=json.loads((P/'poses.json').read_text())
    raw={}
    for mark in ('before','after'):
        data=(C/(mark+'.log')).read_text()
        raw[mark]={k:tuple(float(i) for i in (a+', '+b+', '+f).split(',')) for k,a,b,f in re.findall(r'^VIEW (\w+) \((.*?)\)->\((.*?)\) vertical_fov=(.*)$',data,re.M)}
        for k,*_ in poses:
            frame=P/mark/(k+'.png')
            with frame.open('rb') as fh:
                assert fh.read(8)==b'\x89PNG\r\n\x1a\n'
                fh.seek(16)
                assert struct.unpack('>II',fh.read(8))==(1280,720)
    for k,*_ in poses:
        a,b=np.array(raw['before'][k]),np.array(raw['after'][k])
        if np.max(np.abs(a-b))>=.0002:
            assert k not in ['spawn','headup','axis','steps','foot','outside','pass','gate','sea','slot']
            print('Height varies',k,a[1],b[1]);continue
        assert a[-1]==b[-1]==65,(k,a,b)
        print("Camera",k,"match",a.round(5))
    assert len(re.findall('^CAPTURE ',(C/'after.log').read_text(),re.M))==len(raw['after'])
    return raw
def make_view(name):
    raw=camera()
    p=np.array(raw['after'][name])
    pitch=math.degrees(math.atan2(p[4]-p[1],math.hypot(p[3]-p[0],p[5]-p[2])))
    dx=40-p[0]
    assert np.min(np.linalg.norm(proposed[:,[0,2]]-p[[0,2]],axis=1))<.14
    s=Sheet(1360,1810)
    s.title('01   /   港口山体研究     ·     视线','主峰降低，山肩向右铺开','A → B  /  棚外同一位置')
    for i,(k,title) in enumerate([('before','A 版   ·   局部山峰'),('after','B 版   ·   展宽山脊与后坡')]):
        base_y=193+i*786
        s.text(40,base_y-17,title,25,teal if not i else amber,700)
        s.text(1320,base_y-17,'峰顶 %.1f 米'%peak_a if not i else '峰顶 %.1f 米   /   原民居与步道不动'%pkY,20,smoke,500,'end')
        s.picture(k+'/'+name+'.png',40,base_y,1280)
    s.text(40,1740,'从出生点直走 %.1f 米，沿石阶轴线抬头 %.1f°，眼高 1.65 米，垂直视野 65°。固定原渡轮、码头、石阶及民居。'%(dx,pitch),21,ink,500)
    s.text(40,1777,'等高线只留在图纸上。两张画面均为普通眼高定点实机截图，未改焦距。后坡与旧路的关系见第 2 张图。',20,smoke)
    s.emit('opening')
def make_board():
    s=Sheet(1360,1805)
    s.title('03   /   港口山体研究     ·     试玩','从港口到山腰，再单看后坡','地面实机定点  /  非连续视频')
    shots=[('before/spawn','01   A 版 · 原出生点在候船棚下'),('after/spawn','02   B 版 · 不改棚顶和石阶'),('before/steps','03   A 版 · 石阶中段抬头'),('after/steps','04   B 版 · 同机位看右侧长肩'),('after/shoulder','05   B 版 · 暂用窄坡，保留旧民居'),('after/sea','06   B 版 · 宅地处回望港湾'),('after/rear','07   B 版 · 西侧缓台，另设直达起点'),('after/valley','08   B 版 · 谷路在两侧坡地之间')]
    for i,(f,t) in enumerate(shots):
        x=40+650*(i%2);y=164+405*(i//2)
        s.picture(f+'.png',x,y,630)
        s.text(x,y+385,t,22,ink,600)
    s.emit('corners')
def terrain_image(x,z,elevation):
    import zlib,base64
    a=np.asarray(elevation)
    stops=np.array([0,8,18,27,37,49,58,69,81])
    rgb=np.array([[232,239,231],[222,232,218],[202,220,202],[173,203,185],
        [143,184,164],[110,157,142],[86,136,123],[55,114,103],[37,87,78]])
    px=np.stack([np.interp(a,stops,axis) for axis in rgb.T],axis=-1)
    az,ax=np.gradient(a,z[1]-z[0],x[1]-x[0])
    w=(.98+.085*(az+ax)/(np.sqrt(1.+ax*ax+az*az)))
    px=np.clip(px*w[:,:,None],0,255).astype(np.uint8)
    def chunk(k,data):return struct.pack('>I',len(data))+k+data+struct.pack('>I',zlib.crc32(k+data))
    header=struct.pack('>IIBBBBB',len(x),len(z),8,2,0,0,0)
    bits=b''.join(b'\0'+r.tobytes() for r in px)
    data=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',header)+chunk(b'IDAT',zlib.compress(bits))+chunk(b'IEND',b'')
    return 'data:image/png;base64,'+base64.b64encode(data).decode()
def contours(x,z,a,level):
    # Triangulate every cell consistently, then draw actual elevation crossings.
    xi,zi=np.meshgrid(x,z)
    ids=np.arange(a.size).reshape(a.shape)
    v,q,r,b=ids[:-1,:-1],ids[:-1,1:],ids[1:,1:],ids[1:,:-1]
    tri=np.stack([v,q,r,v,r,b],axis=-1).reshape(-1,3)
    fs=a.ravel()
    mask=fs[tri]>=level
    tri=tri[mask.any(axis=1)&~mask.all(axis=1)]
    if not len(tri):return []
    crossed=fs[tri]>=level
    which=crossed!=np.roll(crossed,-1,axis=1)
    p=tri[which];q=np.roll(tri,-1,axis=1)[which]
    f=(level-fs[p])/(fs[q]-fs[p])
    xyz=np.column_stack([t.ravel()[p]+f*(t.ravel()[q]-t.ravel()[p]) for t in (xi,zi)])
    return xyz.reshape(-1,2,2)
def plot_plan(s):
    west,east,north,south=-223.,-16.,-63.,67.
    scale=1260./(east-west)
    def pt(x,z):return (50.+(x-west)*scale,197.+(z-north)*scale)
    def poly(data,c,w=1,extra=""):s.poly([pt(x,z) for x,z in data],c,w,extra)
    s.mark(50,173,teal,'旧路及后坡实走')
    s.mark(302,173,amber,'候选步道与台地')
    s.mark(554,173,'#535f61','原有民居')
    s.mark(750,173,'#eed791','田地保留，不填高')
    s.text(1310,173,'北 ↑    /    等高距 10 米',19,smoke,500,'end')
    s.add(f'<defs><clipPath id="mapFrame"><rect x="50" y="197" width="1260" height="{scale*(south-north):.3f}" rx="16"/></clipPath></defs><g clip-path="url(#mapFrame)">')
    x=np.arange(west,east+.01,.25)
    z=np.arange(north,south+.01,.25)
    xg,zg=np.meshgrid(x,z)
    topo=new(xg,zg)
    resource=terrain_image(x,z,topo)
    s.add(f'<image xlink:href="{resource}" x="50" y="197" width="1260" height="{scale*(south-north):.3f}" preserveAspectRatio="none"/>')
    for level in np.arange(10,math.ceil(pkY/10)*10,10):
        lines=contours(x[::2],z[::2],topo[::2,::2],level)
        if not len(lines):continue
        parts=['M%.1f,%.1fL%.1f,%.1f'%(*pt(*a),*pt(*b)) for a,b in lines]
        s.add('<path d="' + ''.join(parts)+'" fill="none" stroke="#f5f7ea" stroke-width="%.2f" opacity=".69" stroke-linecap="round"/>'%(1.7 if level%10==0 else .85))
    for group in [ep['rise']]+ep['alleys']+list(contract['trails'].values())+[contract['ring_centerline_xyz']]:
        p=vecs(group)
        if np.min(p[:,0])>east or np.max(p[:,0])<west or np.min(p[:,1])>south or np.max(p[:,1])<north:continue
        poly(p,'#93a398',5.2)
        poly(p,'#fcfff6',3.8)
    def rectangle(bounds,tone,edge,extra=""):
        ax,bx,az,bz=bounds
        px,py=pt(ax,az)
        s.rect(px,py,(bx-ax)*scale,(bz-az)*scale,tone,3,'stroke="'+edge+'" stroke-width="1.3" '+extra)
    def label(u,v,string,width,colour=ink):
        cx,cy=pt(u,v)
        s.rect(cx-width/2.,cy-17,width,35,colour,6)
        s.text(cx,cy+7,string,19,paper,600,'middle')
    for patch in [md['locked_sunflower'],[-92,-76,32.5,44.5],[-75,-61,37,48],[-168,-130,31,55]]:
        rectangle(patch,'#eed791','#c7a751')
    for u,h,v,w,depth,hh in houses:
        rectangle([u-.5*depth,u+.5*depth,v-.5*w,v+.5*w],'#647471','#faf9f0')
    for h in json.loads((A/'hamlets.json').read_text()):
        u,_,v=h['p']
        rectangle([u-2.85,u+2.85,v-2.35,v+2.35],'#647471','#faf9f0')
    rectangle(bench,'#f8e6c4',amber)
    rectangle(md['rear_shelf'],'#bfe1d7',teal)
    for dx,dz,w,d in [(-2.4,1.4,5.6,9.8),(-4.20,-6.95,5.,4.4)]:
        rectangle([hx+dx-w/2.,hx+dx+w/2.,hz+dz-d/2.,hz+dz+d/2.],amber,amber)
    for x0,x1,z0,z1,h in md['empty_reserves']:rectangle([x0,x1,z0,z1],'#f4ead2','#8d6d45')
    poly(vecs(real[::8]),'#ffffff',7.1)
    poly(vecs(real[::8]),teal,3.9)
    common=np.argmin(np.linalg.norm(vecs(proposed)-np.array([-45.59,3.05]),axis=1))
    q=vecs(proposed[common::3]);poly(q,paper,9.2);poly(q,amber,5.6)
    shelf=trace(C/'bench.csv')
    poly(vecs(shelf[::5]),paper,5.8)
    poly(vecs(shelf[::5]),teal,3.2)
    for pos in [md['gate'],md['peak_new']]:
        s.circle(pt(pos[0],pos[2]),6.3,amber,paper,2.4)
    # A physical cut across BOTH slopes. Do not span the old valley in plan.
    s.line(pt(-216.,-12.),pt(-24.,-12.),'#304c4b',1.5,'stroke-dasharray="12,6" opacity=".60"')
    for place,title in [(-219.,'西'),(-20.,'东')]:
        cx,cy=pt(place,-12.)
        s.circle((cx,cy),14.,paper,ink,1.)
        s.text(cx,cy+6,title,17,ink,700,'middle')
    s.line(pt(-175.,-26.5),pt(-174.,-15.3),paper,2.4)
    label(-176.,-28.,'后坡缓台 · 不移屋',173,teal)
    s.line(pt(-110.,-37.),pt(pkX,pkZ),ink,2.2);label(-112.,-38.,'主脊 %.1f 米'%pkY,149)
    s.line(pt(-78.,-33.),pt(hx,hz-4.),amber,2.3);label(-78.,-34.3,'拟宅地 %.1f 米'%hy,162,amber)
    label(-131.5,-1.5,'向日葵田',101,'#8f733a')
    label(-149.,43.,'农田十字路',117,'#8f733a')
    label(-77.,40.,'保留梯田',111,'#8f733a')
    label(-172.,-53.,'往学校',84)
    label(-159.,25.,'原路去旧宅',131,teal)
    label(-46.,30.,'港口方向',104,teal)
    label(-108.,30.,'谷底旧路',104)
    s.rect(68,213,181,64,paper,8)
    s.line((86,234),(86+20*scale,234),ink,3.)
    for ix in [0,10,20]:s.line((86+ix*scale,227),(86+ix*scale,241),ink,2.)
    s.text(86,260,'0',15,ink,500,'middle')
    s.text(86+10*scale,260,'10',15,ink,500,'middle')
    s.text(86+20*scale,260,'20 米',15,ink,500,'middle')
    s.add('</g>')

def fig_profile(s):
    s.text(50,1055,'西 → 东　后坡与前山之间，旧路仍在谷底',28,ink,700)
    s.text(1308,1054,'Z = −12 米  /  剖面不是步行路线',19,smoke,500,'end')
    s.rect(50,1080,1260,461,paper,13)
    xx=np.linspace(-216.,-24.,1401);zz=np.full_like(xx,-12.)
    project=lambda a:float(105.+(a+216.)/192.*1155.)
    level=lambda h:float(1440.-h*3.57)
    y1=prior(xx,zz);y2=new(xx,zz)
    ya=np.fmax(y1,sample_field(layerA['earth'],layerA['xs'],layerA['zs'],xx,zz))
    for yy in [0,20,40,60,80]:
        s.line((105,level(yy)),(1260,level(yy)),'#d4e1d8',1)
        s.text(91,level(yy)+6,str(yy),17,smoke,400,'end')
    s.text(91,1126,'米',16,smoke,500,'end')
    for values,c,fill in [(y2,teal,'#b6d1bd'),(y1,gray,'#e6ece5')]:
        pts=[(project(u),level(v)) for u,v in zip(xx,values)]
        s.poly(pts+[(1260.,level(0)),(105.,level(0))],'none',0,fill=fill,close=True)
        s.poly(pts,c,2.8)
    s.poly([(project(u),level(v)) for u,v in zip(xx,ya)],'#876883',2.6,'stroke-dasharray="9 6"')
    s.mark(120,1122,gray,'现状地面');s.mark(280,1122,'#876883','A 版剖面');s.mark(436,1122,teal,'B 版剖面')
    s.line((project(-189.),level(49.)),(project(-158.),level(49.2)),teal,5.2)
    s.text(project(-174.),level(62.),'后坡试走区',20,ink,600,'middle')
    s.line((project(-117.),level(25.)),(project(-117.),level(6.)),ink,1.9)
    s.text(project(-117.),level(28.),'谷路',18,ink,600,'middle')
    s.line((project(-88.2),level(43.6)),(project(-70.6),level(43.6)),amber,5)
    s.text(project(-76.),level(52.),'拟院落',20,amber,700,'middle')
    s.text(105,1481,'保留谷底通行，不用架空路桥或山体把旧路盖住；因此两侧高地之间仍有高差，不能沿山脊平走过去。',20,ink,500)
    s.text(105,1514,'同范围内 25 米及以上水平面积：A 约 %.0f 平方米，B 约 %.0f 平方米。剖面纵横轴比例不同。'%(area_a,md['new_high_ground']['25']),19,smoke)
    s.text(50,1606,'港口实走：同一起点，两个门位',28,ink,700)
    s.text(1308,1605,'横轴是累计水平路程，不是两宅直线距离',19,smoke,500,'end')
    s.rect(50,1630,1260,379,paper,13)
    ax=lambda d:float(105.+d*2.55)
    ay=lambda h:float(1944.-h*5.25)
    for yy in [0,10,20,30,40,50]:
        s.line((105,ay(yy)),(1253,ay(yy)),'#d4e1d8',1)
        s.text(91,ay(yy)+6,str(yy),17,smoke,400,'end')
    for d in [0,50,100,150,200,250,300,350,400,450]:
        s.text(ax(d),1975,str(d),17,smoke,400,'middle')
    s.text(1271,1995,'米',16,smoke,500,'end')
    for data,dist,c in [(real,ds1,teal),(proposed,ds2,amber)]:
        tail=0 if c==teal else np.argmin(np.linalg.norm(vecs(data)-np.array([-45.59,3.05]),axis=1))
        s.poly([(ax(d),ay(h)) for d,h in zip(dist[tail::6],data[tail::6,1])],c,4.7)
        s.circle((ax(dist[-1]),ay(data[-1,1])),7.,c,paper,1.6)
    curr=md['old_gate']
    s.text(1258,ay(curr[1])-23,'现状家门 · %.1f 米路程 / 海拔 %.1f 米'%(ds1[-1],curr[1]),21,teal,700,'end')
    s.text(ax(ds2[-1])+17,ay(hy)+6,'候选家门 · %.1f 米路程 / 海拔 %.1f 米'%(ds2[-1],hy),22,amber,700)
    s.text(118,1901,'码头',17,ink,600)
    s.text(295,1765,'白栏杆上方分路',19,ink,600)
    s.line((375,1777),(ax(119),ay(25.6)),ink,1.4)
    s.text(50,2057,'加藤家与仓库仍在原址。灰模只核对山体、宅地和步道，门位仍朝向港口（+X）。',21,ink,500)
    s.text(50,2090,'拟台地 %.1f × %.1f 米  /  海拔差 +%.1f 米  /  高度、距离均为本地项目数据，并非原作测量。'%(bench[1]-bench[0],bench[3]-bench[2],hy-curr[1]),20,smoke)
if __name__=='__main__':
    make_view(sys.argv[1] if len(sys.argv)>1 else 'headup')
    s=Sheet(1360,2136)
    s.title('02   /   港口山体研究     ·     落位','谷路两侧都加宽，旧宅留在原处','拟宅地与后坡缓台分别验收')
    plot_plan(s)
    fig_profile(s)
    s.emit('site-and-walk')
    make_board()

