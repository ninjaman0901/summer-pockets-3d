"""Natural Walk: enumerate physical lots, structural fronts, route anchors.
Box edge and raster data are checks of the playable model, not anime measurements.
Run with PYTHONPATH=tools and the shipped barycentric terrain sampler.
"""
from island_floors import *
from dock_report import frames,lots
from collections import Counter
import csv
RT=C.parent
def angle(vector):return float(np.degrees(np.arctan2(*vector)))
def vec(deg):return transform(deg)[1]
def xyz(p):return [float(round(x,4)) for x in p]
def xz(p):return np.asarray(p)[[0,-1]]
def sheet(f,names,rows):
    with (RT/f).open('w',encoding='utf-8-sig',newline='') as out:
        writer=csv.writer(out);writer.writerow(names)
        writer.writerows(rows)
T=get(A,'terrain_contract')
U=get(A,'kato_walk')
H=get(A,'harbor_ridge_study')
F=get(A,'kamome_route_waypoints')
L=get(A,'lane_settlement')
D=get(A,'dock_homes')
school=get(A,'school_grade')
lines={}
def routes():
    lines.update(T['trails'])
    for n in ['ring_centerline_xyz','lighthouse_spur_xyz','port_connector_xyz']:lines[n]=T[n]
    for n in ('lane_walk','shop_route'):
        for k,v in get(A,n)['routes'].items():lines[n+'.'+k]=v
    for i,r in enumerate(get(A,'harbor')['lanes']):lines['门市'+str(i)]=np.array(r)[:,[0,2,1]]
    for i,r in enumerate(L['walks']):lines['岸巷'+str(i)]=r
    for n in ('rise','scenic','village','final'):lines['屋前.'+n]=U[n]
    for i,r in enumerate(U['alleys']):lines['港后'+str(i)]=r
    for i,r in enumerate(get(A,'household_lanes')):lines['支户'+str(i)]=r
    for r in get(A,'school_alleys'):lines['校外岔'+str(r['i'])]=r['points']
    for i,r in enumerate(get(A,'lower_lane')['paths']):lines['校门坡'+str(i)]=local(np.array(r))
    for n in ('route','climb','branch'):lines['校外.'+n]=school[n]
    for k in ('loop','spurs'):
        for r in get(A,'coast_walk')[k]:lines['海缘.'+r['key']]=r['points']
    lines['分水岭']=get(A,'mountain_route')['centerline']
    for k in ('climb','higher','slit','turn','saddle'):lines['宽山.'+k]=H[k]
    lines['旧轨']=F['walk_waypoints'][:42]
    lines['洞内']=F['walk_waypoints'][41:64]
    lines['洞湾']=F['walk_waypoints'][63:]
    for i,r in enumerate(get(A,'paddy_entry')):lines['田埂'+str(i)]=r['approach']
    a=[];b=[];tags=[]
    for k,v in lines.items():
        raw=np.asarray(v)
        q=raw[:,[0,-1]];a.extend(q[:-1]);b.extend(q[1:]);tags+=[k]*(len(q)-1)
    global ORG,DIR,REC,TAG
    ORG=np.array(a);DIR=np.asarray(b)-ORG;REC=1./np.maximum((DIR*DIR).sum(1),1.e-12);TAG=np.asarray(tags)
def nearest(door,normal):
    u=np.clip(((door-ORG)*DIR).sum(1)*REC,0.,1.)
    w=ORG+DIR*u[:,None]-door
    e=np.linalg.norm(w,axis=1);j=np.argmin(e)
    g=w@normal/np.maximum(e,.02)
    j2=np.argmin(e+100000*(g<.5))
    return str(TAG[j]),float(e[j]),float(g[j]),str(TAG[j2]),float(e[j2])
all_lots=[]
class Item:
    def __init__(self,key,group,title,c,w,d,yaw,door=None,vertical=None,source='推定',kind='立面',base='',front='模型前向',dims=None,relation='',note=''):
        self.key=key;self.group=group;self.title=title
        self.x,self.y,self.z=xyz(c);self.cent=xz(c)
        self.yaw=(yaw+180.)%360.-180.
        self.ax=transform(yaw);self.hw=np.array([w*.5,d*.5])
        self.foot_hw=np.array(dims)*.5 if dims else self.hw.copy()
        self.dir=self.ax[1];self.source=source;self.kind=kind;self.base=base;self.front=front;self.relation=relation;self.note=note
        self.prelim=door is None
        if door is None:
            p=self.cent+self.dir*(d*.5)
            door=[p[0],self.y,p[1]]
        self.door=np.array(xyz(door));self.vertical=vertical
        self.nearest=nearest(xz(self.door),self.dir)
        all_lots.append(self)
    def sample(self,f):
        u=np.linspace(-1.,1.,max(11,ceil(self.foot_hw.max()/.06)))
        x=np.ones_like(u)
        edge=np.r_[np.c_[u,x],np.c_[x,u],np.c_[u,-x],np.c_[-x,u],np.zeros((1,2))]
        land=(edge*self.foot_hw)@self.ax+self.cent
        y,idx=f(land,True)
        self.terrain='|'.join(f.n[i] for i in np.unique(idx));self.low=min(y);self.hi=max(y);self.n=len(y)
        self.flag=''
        if self.vertical:
            self.embed=self.low-self.vertical[0]
            self.sill=self.vertical[1]-self.hi
            if self.embed<-.035:self.flag+='基脚下空'
            if self.sill<-.075:self.flag+=' 台面吃土'
        else:self.embed=self.sill=None
        fan=xz(self.door)+np.arange(.48,2.27,.12)[:,None]*self.dir
        y=f(fan)
        self.fy=float(y[0]);self.pitch=float(np.max(np.abs(np.diff(y)))/.12)
        if self.kind in ('非建筑','分层'):return
        others=[b for b in all_lots if b is not self and b.kind not in ('非建筑','分层') and not (self.relation and b.relation==self.relation)]
        self.adj,self.adjName=min((sat(self,b),b.key) for b in others)
        self.ex,self.exname=min((min(distance(fan,b)),b.key) for b in others)
        if self.adj<-.04:self.flag+=' 墙体盒交叠?'
        if self.ex<.29:self.flag+=' 前向邻栋'
def households(f):
    for h in rows(f):
        c=h.world(0,0)
        em=np.array(h.embeds)
        o=h.world(h.delta,h.B,.208)
        y=(float(em[:,3].max()+c[1]),float(em[:,2].min()+c[1]))
        t=Item(h.id,{'Sc':'学校沿线','Lo':'校门下村','La':'北岸民居'}[h.id[:2]],'民宅',c,h.w,h.d,angle(h.ax[1]),o,y,'组团参照 EP03 16:23；逐户推定' if h.id[:2]!='La' else '推定',base=h.name,dims=(h.hw*2).tolist())
        assert np.allclose(abs(t.ax),abs(h.ax),atol=.0002)
    for skey,model_name,k,indices in [('滨巷','LaneWharf','WharfBounds-colonly',range(17)),('坡顶','LaneUpper','HillsideLimits-colonly',range(39,61)),('下巷','LaneLower','LowerCottage-colonly',[61])]:
        m=GLB(A/(model_name+'.glb'));v=m.read(k)
        blocks=np.lib.stride_tricks.sliding_window_view(v,(8,3))[:,0]
        ct=blocks.mean(1);a=blocks[:,1]-blocks[:,0];b=blocks[:,6]-blocks[:,1]
        valid=((blocks[:,0,1]==blocks[:,1,1])&(blocks[:,0,1]>blocks[:,2,1])&(blocks[:,2,1]==blocks[:,5,1])&(blocks[:,0,1]==blocks[:,7,1])&(np.abs((a*b).sum(1))<.001))
        for j in indices:
            s=L['lots'][j]
            mask=valid&(np.linalg.norm(ct[:,::2]-[s['x'],s['z']],axis=1)<.058)
            q=blocks[mask]
            if j==61:q=v[None,:,:]
            assert len(q),(model_name,j)
            floor=float(q[0,:,1].max())
            if j>=60:floor=float(q[0,:,1].min())
            foot=np.asarray([5.23,7.8]) if j==61 else np.asarray([np.linalg.norm(q[0,1]-q[0,0]),np.linalg.norm(q[0,6]-q[0,1])])
            w,d=[5.23,7.8] if j==61 else (s['w'],s['d'])
            yaw=np.degrees(s['yaw'])+(180 if j>=39 and j!=49 else 0)
            note={49:'架空棚；两石柱单独支承',61:'以实际碰撞体代替旧记录 6.78×5.55'}.get(j,'')
            Item('Ln%02d'%j,skey,'沿岸房' if j<13 else '附房' if j<17 else '山坡房',[s['x'],floor,s['z']],w,d,yaw,vertical=None if j>=60 or j==49 else [float(q[0,:,1].min()),floor],dims=foot.tolist(),base=model_name,front='立面轴推算，未承诺门洞',note=note)
    for group,items in [('Hb',get(A,'harbor')['lots']),('Hm',get(A,'hamlets'))]:
        for j,row in enumerate(items):
            x,y,z=row['p'];yaw=row['yaw'];ax=transform(yaw);market=group=='Hm' and 14<=j<=22
            o=[x,z]+np.array([0,-.19])@ax
            door=[x,z]+np.array([-1.39,2.71])@ax if row['id'] in ('Blue','Tile') and not market else [x,z]+np.array([0.,2.23])@ax
            Item(group+'%02d'%j,'开场门市' if group=='Hb' else '市场街' if market else '村街散户',row['id'],[o[0],y,o[1]],5.50,4.4,yaw,[door[0],y+.14,door[1]],[y-1.,y+.14],'组团参照 EP01 03:24，逐户推定' if group=='Hb' else '推定',base='H_'+row['id']+('+HillHamlets' if market else ''),front='共用壳门轴' if not market else '市场改绘面，不重复计原壳')
    fronts={i:p for i,r,p in frames()}
    for j,(x,y,z,w,d,h) in enumerate(D):
        Item('Dk%02d'%j,'港后雁行','阶巷房' if j<30 else '后排房',[x,y,z],w,d,90,fronts.get(j),'','组团参照 EP01 03:28～03:50；门位推定' if j<30 else '推定',base='berth + PortHillsideAlleys',front='东向立面门' if j<30 else '无建模门；仅核外壳')
    for i,(x,z,y,nx,nz,w,d,levels,kind) in enumerate(lots(T)):
        u=w*.241*(1 if i%2 else -1) if i else 0.
        Item('Kt%02d'%i,'加藤巷','仓房' if not i else '沿巷屋',[x-nx*d*.5,y,z-nz*d*.5],w,d,angle([nx,nz]),[x+nz*u,y+.086,z-nx*u],base='PortHillsideAlleys',source='组团参照 EP01 03:50～04:05；门位推定')
    Item('Kt15','港后雁行','红篷棚',[-32.63,8.24,20.99],3.75,2.14,angle([.072,.9974]),[-32.55,8.24,22.06],base='PortHillsideAlleys')
    for fi,key,slots in [('LittleShop','ShopStructure-colonly',[0,312,480,552,648,696]),('ShopRoute','HillsideLimits-colonly',[706,754])]:
        v=GLB(A/(fi+'.glb')).read(key)
        for j,offset in enumerate(slots):
            j+=6 if fi=='ShopRoute' else 0
            name=['小卖铺','斜白屋','常春藤屋','木廊屋','低屋','后屋','红色棚','分岔宅'][j]
            p=v[offset:offset+8]
            if j<6:p=p*[-1.,1.,-1.]+[-471.,3.2,-303.]
            ct=p.mean(0);yaw=angle((p[6]-p[1])[::2])
            w,d=np.linalg.norm(p[1]-p[0]),np.linalg.norm(p[6]-p[1])
            low=float(min(p[:,1]));hi=float(max(p[:,1]))
            door={0:[-476.986,3.267,-303.188],2:[-478.65,3.275,-310.48]}.get(j)
            # Solid perimeter vertices are not necessarily emitted with their
            # +Z edge facing the door. Verify the decorated face in each kit.
            if j==2:yaw+=180. # ivy lattice faces local -Z, measured pivot
            if j==5:w,d,yaw=d,w,-90. # upper white volume: three west windows
            if j==6:
                hi=low
                w,d,yaw=d,w,90. # side shutters on east, not the uphill end
                door=[ct[0]+1.74,hi+.02,ct[2]+.48]
            if j==7:
                yaw=180. # timber porch facing -Z
                door=[ct[0]-.81,hi,ct[2]-1.46]
            Item('Sp%02d'%j,'小卖铺',name,[ct[0],hi,ct[2]],w,d,yaw,door,None if j==6 else [low,hi],'EP03 15:41/16:11～17 可见关系；精确角度推定' if j<4 else '推定','可入' if j==0 else '立面',fi,'门洞' if not j else '建筑轴（非所有房均有门）',note=['店面横向','设计斜角 +9°，巷隙有意保留','设计斜角 −28°','设计斜角 −53°','低屋正立面','后屋近贴前屋，取西侧三联窗而非背墙','东侧滑动钢门，仅核外沿','按一层木门廊中跨的外檐取点'][j])
def authored():
    def place(id,zone,title,c,w,d,yaw,door=None,src='推定',kind='外部',base='',note='',relation=''):
        return Item(id,zone,title,c,w,d,yaw,door,source=src,kind=kind,base=base,front='门或前沿实位' if door else '约取轴线，非精确开口',note=note,relation=relation)
    def pin(id,title,c,zone,base,src='推定',note=''):
        return place(id,zone,title,c,0.,0.,0.,c,src,'非建筑',base,note)
    p='港区';e='EP01 02:34、02:48、03:24 码头关系；落位推定'
    for id,name,key,y,f,note in [('Pt01','旧票房','RearTicketBody',2.,0,'开放前沿，封闭壳'),('Pt02','等候所','WaitingRoomBody',2.,180,'封闭壳'),('Pt03','海滨盐棚','SaltShedBody',3.4,180,'专门台基')]:
        q=model('berth').read(key+'-colonly')[:,[2,1,0]]*[1,1,-1]+[29.,2.,5.]
        origin=q.mean(0);origin[1]=y
        w,h,d=np.ptp(q,axis=0)
        place(id,p,name,origin,w,d,f,src=e,base='berth',note=note)
    place('Pt04',p,'候船棚',[28.895,2,11.76],8.72,3.80,180,src=e,kind='开放棚',base='berth')
    place('Pt05',p,'渡船甲板',[58.32,1.995,5],8.976,24.637,-90,[46.,1.995,5.],e,'分层','berth','浮体，桥链连接；不按土基判定')
    for k,name in [('arrival_spawn','实际下船起点'),('dock_tip','渡船落位'),('stair_foot','开场石阶脚'),('stair_top','开场石阶顶')]:pin('Pt.'+k,name,T[k],p,'berth',e)
    pin('Pt06','引桥',[45.1,1.99,5],p,'berth',e)
    pin('Pt07','系船栈桥',[61,.77,-20.3],p,'berth',e)
    pin('Pt08','侧向白鸟居巷口',U['torii'],'加藤巷','PortHillsideAlleys','EP01 03:38，侧巷非主路')
    w='沿岸';ep='EP03 14:41 仅临海步道与三横栏构成可见'
    for j,(x,z,ww,dd,door) in enumerate([(-245.42,-315.10,3.76,4.,[-245.445,1.45,-317.10]),(-251.45,-314.93,3.98,3.88,[-251.505,1.45,-316.87])]):
        place('Se0'+str(j),w,'临海棚'+str(j),[x,1.45,z],ww,dd,180,door,ep,'可入','OuterShelf','承于海台，非天然岸地；按临海棚分栋')
    k='加藤家原址';ep='EP01 04:05、04:30、04:38 玄关庭院及室内关系；尺度、方位推定'
    place('A02a',k,'主屋',[-331.4,4.66,45.4],9.8,5.6,90,[-328.6,4.66,47.15],ep,'可入','KatoResidence','可从院门到缘廊；旧址残留布局，本轮未搬迁','kato')
    place('A02b',k,'右侧翼',[-326.475,4.2,40.975],4.65,4.95,0.,[-326.9,4.2,43.45],ep,'立面','KatoResidence','旧壳实心，尚非可入玄关','kato')
    place('A02c',k,'土藏',[-333.2,4.64,37.05],5.,4.4,0.,[-333,4.64,39.25],'土藏用途有分集线索；开口与院内位置推定','可入','KatoResidence','原脚本独立起步，不代表玄关可直达','kato')
    pin('A02d','院门',H['old_gate'],k,'KatoResidence',ep)
    pin('A02e','山腰候选门位',H['gate'],'港后山','HarborRidgeStudy','用户要求的选址实验，不重复计住宅','标记非正式新宅')
    pin('A02f','背山步道高地',H['saddle'][-1],'港后山','HarborRidgeStudy','地形连接推定')
    place('A03a','西村','鸣濑家',[-379.586,4.52,-46.455],10.47,5.38,-90.,[-383.152,4.52,-43.08],kind='立面',base='NaruseCourt',note='住宅院内为封闭壳；门在西侧',relation='naruse')
    place('A03b','西村','鸣濑家侧栋',[-382.14,4.52,-39.574],10.27,3.335,180,[-385.31,4.52,-41.25],note='无独立门；只核对外院侧窗下',kind='立面',base='NaruseCourt',relation='naruse')
    pin('A03c','西侧院门',[-390.93,4.52,-43.0],'西村','NaruseCourt')
    place('A04a','灯塔','灯室及旋梯',[-69.32,4.58,323.53],3.62,3.62,180.,[-69.32,4.58,321.39],'EP07 16:15、21:05，室内弧梯；总高与阶数推定','可入','CapeLight + LighthouseInterior','实走院前到灯室后原路返回','beacon')
    place('A04b','灯塔','看守人附屋',[-63.95,4.58,322.49],6.90,5.22,180.,[-62.59,4.58,319.88],'EP08 04:55 室内板墙与桌；外部方位推定','可入','LighthouseInterior','真实通口到塔底','beacon')
    place('B01','南村','役场',[-40,4.05,82],10.8,6.,180.,[-40,4.05,79],kind='立面',base='B01_Office',note='柜台建筑为实壳')
    place('B02','南村','食堂',[-21.38,4.25,49],9.2,6.44,90,[-18.16,4.291,50.],'EP01 07:50 夜外观，精确位置推定','可入','MarinCanteen','旧 B02_Shop 模型未启用，与海堤店分开')
    for j,a in enumerate(GLB(A/'B04_Homes.glb').read('TimberHull-colonly').reshape(-1,24,3)):
        x,y,z=a.mean(0)*[-1.,1.,-1.]+[-351.,4.1,55.]
        w,_,d=np.ptp(a,0)
        place('B04'+str(j),'西村','西村三户'+str(j+1),[x,min(a[:,1])+4.1,z],w,d,180,kind='立面',base='B04_Homes')
    q='校园';ep='EP03 16:23～17:14 校门、泳池、器材屋、蓝顶、木校舍关系。比例推定'
    place('B03a',q,'双层木校舍',[-309.835,26.86,-137.90],44.47,8.40,180,[-305.66,26.86,-143.02],ep,'可入','B03_School + SchoolInterior','1F / 2F，正门可达')
    place('B03b',q,'蓝顶体育馆',[-266.54,26.497,-136.12],17.00,17.68,169.9,src=ep,kind='外部攀爬',base='B03_School',note='X 轴压缩约 5.5%，按外墙轴近似，不是第二栋教室')
    place('B03c',q,'白设备间',[-256.215,26.56,-153.87],4.97,4.62,180,[-259.523,26.56,-154.35],ep,'外部攀爬','B03_School')
    place('B03d',q,'木棚',[-265.41,26.56,-154.03],8.06,4.22,180,src=ep,kind='外部攀爬',base='B03_School')
    place('B03e',q,'秘密阁楼',[-305.66,34.43,-136.66],7.2,12.,90,[-302.427,34.43,-136.84],'EP03 17:22～19:55 屋内与窗景；登窗方向推定','分层','B03_School + AtticDesk','四面窗，不计成另一栋房')
    for id,title,point in [('B03f','泳池',[-267.75,26.422,-164.04]),('B03g','校门',[-288.65,26.4,-166.]),('B03h','背后连廊',[-282,33.284,-135.5]),('B03i','坡道实际起点',school['climb'][0])]:
        pin(id,title,point,q,'B03_School',ep)
    for j,(name,pt) in enumerate([('东岬',[118.,2.6,53.]),('坝顶',[-201.,6.65,-106.]),('海堤登岸',[-111,1.45,-232]),('田野',[-149,4.8,43]),('水库水面',[-190.4,5.5,-136.4])]):
        if j==4:
            Item('C.4','岛内外',name,pt,0.,0.,0.,[-201.,6.65,-110.2],source='水面位置为布置推定，非动画测量',kind='非建筑',base='C01 / C02 / C04 / C06',note='中心是水面禁止站立；测试采用实际坝岸观察位，区别于校内泳池')
        else:pin('C.'+str(j),name,pt,'岛内外','C01 / C02 / C04 / C06','游戏补接；无动画绝对位置')
    place('C02','坝区','坝亭',[-190.77,6.65,-105.86],3.5,3.2,0.,src='水库及其位置推定',kind='开放棚',base='C02_Dam',note='亭轮廓按外缘近似；承于坝体')
    place('C03','海滨','海之家',[-144,2.35,-217.585],9.4,4.61,180,[-143.54,2.35,-220.435],kind='外部柜台',base='C03_Seahouse')
    q='岬上神社';ep='EP04 07:32、EP07 05:35、EP11 04:35、EP15 21:05 拜殿鸟居灯笼关系；轴线推定'
    pin('C05a','山顶鸟居',get(A,'cape')['gate'],q,'CapeShrineHall',ep,'旧 C05(-194,126) 未启用')
    place('C05b',q,'拜殿',[-105.74,34.86,196.81],8.,5.3,16.06,[-104.12,34.86,199.74],ep,'可入','CapeShrineHall','主体外包盒近似')
    place('C05c',q,'手水舍',[-99.37,34.,201.60],2.69,2.1,16.06,src=ep,kind='开放棚',base='CapeShrineHall',note='柱列轮廓近似')
    place('C07','山林','伙伴基地',[-105.80,36.05,135.8],6.8,5.6,-90,[-108.60,36.05,135.92],'EP16 03:50、04:00、07:16 铁皮棚及室内；林线位置推定','可入','C07_Hideout','基脚按实地山侧补齐')
    for j,r in enumerate(get(A,'paddy_entry')):
        x,y,z=r['center'];angle0=90 if j>=2 else -90
        place('Fd%02d'%j,'田埂','稻田'+str(j+1),[x,y,z],r['depth'],r['width'],angle0,r['approach'][1],kind='非建筑',base='AnimeTerrainDressing + SettlementSupport')
    for j,(x,y,z) in enumerate([(-244.4,4.335,21.4),(-298.4,7.1049,-71.6)]):
        place('FdH'+str(j),'田埂','田棚'+str(j+1),[x,y,z],2.6,2.,0.,base='AnimeTerrainDressing',note='田棚按台面小棚外缘近似')
    for k,name in [('alcove','山谷小祠'),('cairn','石堆'),('nest','鸟巢'),('spring','泉眼'),('spring_bank','泉岸')]:
        pin('G.'+k,name,get(A,'mountain_grove')[k],'山林','MountainGrove','环境设计推定')
    ep='EP05 03:34、05:10、12:18、21:54；EP06 00:29 轨道、林地、洞湾与船的可见关系；里程推定'
    for j,k in enumerate((0,25,41,63,65,70)):
        pin('K.%d'%k,['铁道起点','铁路岔位','洞口','洞湾出口','登船口','船长室内'][j],F['walk_waypoints'][k],'旧铁道','KamomeCove',ep,'多层结构，禁止从顶面高差判断悬空')
    place('K.tent','旧铁道','营棚',[-290.9,24.39,118.6],4.1,3.,0.,src=ep,kind='开放棚',base='KamomeCove',note='帐篷可见轮廓近似，铁路上方坡面')
    place('K.cabin','旧铁道','船长室',[-292.4,3.86,191.5],5.0,5.6,90,F['walk_waypoints'][68],ep,'分层','KamomeCove','实际步行从营地经过洞湾进舱并原路返回')
    for k,branch in enumerate(get(A,'school_alleys')):pin('Branch.%d'%k,'校园外支路'+str(k+1),branch['points'][-1],'校园外路网','SchoolApproach')
    for k,branch in enumerate(get(A,'household_lanes')):pin('Spur.%d'%k,'宅前支路'+str(k+1),branch[-1],'住宅岔路','SettlementSupport')
    for k,r in enumerate(get(A,'coast_walk')['loop']):pin('Coast.%02d'%k,r['name'],r['points'][0],'外海环线','coast_walk','临海步道参考 EP03 14:41；分段拼接推定')
def field_with_berm():
    survey=Field(A,TERRAIN)
    fn=A/'c07_earth.dat'
    if fn.exists():
        data=fn.read_bytes()
        nv,nt=map(int,np.frombuffer(data,dtype='<u4',offset=0,count=2))
        pos=np.frombuffer(data,dtype='<f4',offset=8,count=3*nv).reshape(-1,3)
        idx=np.frombuffer(data,dtype='<i4',offset=8+24*nv,count=3*nt).reshape(-1,3)
        survey.add('C07JoinedBerm',pos[idx])
    return survey
def full(f):
    routes();households(f);authored()
    for h in all_lots:h.sample(f)
    assert len(set(a.key for a in all_lots))==len(all_lots)
    print('all',len(all_lots),'terrain samples',sum(h.n for h in all_lots),Counter(h.kind for h in all_lots))
    for h in all_lots:
        if h.flag:print(h.key,h.flag,round(h.adj,2),h.adjName,round(h.ex,2),h.exname,'vertical',round(h.sill,3) if h.vertical else '-')
    snapshot=[dict(id=h.key,xyz=xyz(h.door),normal=xyz(h.dir),target=h.kind,ay=h.y) for h in all_lots]
    dump(C/'doors-xz.json',snapshot)
    return all_lots
if __name__=='__main__':full(field_with_berm())
