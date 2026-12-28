"""Reconcile all decisions with runtime geometry; compare endpoints in XYZ."""
from audit_natural_sites import *
old=list(csv.reader((S/'decisions.csv').open(encoding='utf-8-sig')))
K=get(A,'coast_walk')
s=T['trails']
cases={'R':T['ring_centerline_xyz'],'C':s['CountryRoad'],'S':s['SchoolRoad'],'Light':T['lighthouse_spur_xyz'],'MountainTrail':get(A,'mountain_route')['centerline'],'School':school['route'],'Pool':local(np.array(get(A,'lower_lane')['route'])),'Arrive':U['rise'],'Last':U['final'],'K':F['walk_waypoints'],**s}
for i,p in enumerate(K['loop']):cases['L%02d'%i]=p['points']
for i,p in enumerate(K['spurs']):cases['spur%d'%i]=p['points']+[p['meet']]
western=s['CountryRoad'][104:251][::-1]+s['SchoolRoad'][80:223]
cases['Farm']=[s['CountryRoad'][202],[-149,4.8,43],[-146.5,4.68,57.],s['ForestPass'][0]]
cases['B']=H['slit'][:-1]+H['turn']
proof={
'R':'ring / land-farm / peak','V':'detour','C':'detour / kato','S':'detour','CapeRoad':'land-farm','HarborRoad':'coast-a / coast-b','Light':'shrine / tide-retest','ReservoirWalk':'sluice','ForestPass':'peak / glade-walk','MountainTrail':'peak','K':'glade-walk / glade-run','School':'school-gate','Pool':'gates','Farm':'detour / across','Arrive':'kato / klinks-new','Last':'kato','B':'ridge-walk / ridge-run','BeachWalk':'shrine','ShrineSteps':'shrine','ShrineDescent':'shrine','LanternBeach':'shrine','FishingLane':'across','JettyLane':'across','WestRoad':'ring','VillageStreet':'ring','MarketStreet':'ring','BeachRoad':'across','SchoolLane':'across'}
lookup={'R':'IslandRingRoad','C':'CountryRoad','S':'SchoolRoad','V':'ValleyRoad'}
def ledger():
    rows=[];rec=[]
    print('double-check 79 sections using 3D coordinates. Measured lengths are horizontal.')
    for i,row in enumerate(old[1:],1):
        k,name,a,b,st,end,L,maximum,dy,flag,w,reason=row
        a=int(a);b=int(b)
        pre=T['natural_walk']['tread_m_min_median_max'].get(lookup.get(k,k))
        unit='当前线，已保留'
        note='不改变原有连接和终点'
        if flag=='细' or flag=='顺坡':
            if k.startswith('L') and k!='Light':
                unit='调整可见踏面，保留承托'
                note='临海裸露地基不做无支撑截短；坡脚、护岸、排水与栏杆未削窄'
            elif k=='MountainTrail':
                unit='原生土色踏面'
                note='中心标称 1.334 m；移去 47 片规则石踏面，保留散石、实地宽度和高度'
            else:
                unit='收窄成土路' if flag!='顺坡' else '顺原有山脚收窄'
                note='保留真实路口净空；不切人工深槽、不设穿山车道'
        if flag=='借':unit='保留并共用';note='供海岸回路共用。灯塔保持独立尽端，未另筑临海围栏'
        if flag=='缓议':unit='先收窄，保留连接';note='不把候选绕路当等长替代'
        if k=='V':
            if i==10:
                block=western;unit='已撤，改走西侧'
                note='旧 71 条边未重连；C250→104，S80→222；多走约 187.39 m'
            elif a>=138:block=s['ValleyNorth'][a-138:b-137]
            else:block=s['ValleyRoad'][a:b+1]
        elif i==57:
            block=cases[k];unit='撤重复堤，借港后＋塔岔'
            note='原 225.62 m 退场，不动灯塔内部与短岔；共用现成的干地连接'
        elif k=='B':
            block=cases['B'];unit='山腰试位';note='保留旧宅；候选门以后另增高地土径，与旧宅不得混算'
        else:
            block=cases[k][a:b+1]
            assert len(block)==b-a+1,(i,k,len(block),a,b)
        if k=='Farm':unit='接口复核＋田埂引坡';note='四个设计站位示意；现有乡路、田心和林道口之间不添加石材长路。另修四块稻田的实际落脚'
        if k=='ReservoirWalk':note='原守堤线的两端保留，坝与塘体另向东调整，补齐两头过渡'
        if k=='K':
            unit={71:'旧轨双侧拓宽',72:'留洞线，接地',73:'留船线，开接驳口'}[i]
            note={71:'经营地与岔道；四个可实走的离线支口',72:'与上覆山体分层，不是平面路口',73:'通往码头、船舷、船长室，实走到舱内'}[i]
        q=np.asarray(block)
        xyerr=max(float(np.linalg.norm(xz(p)-xz(np.asarray(json.loads(oldpt))))) for p,oldpt in [(q[0],st),(q[-1],end)])
        yerr=max(abs(float(p[1])-json.loads(oldpt)[1]) for p,oldpt in [(q[0],st),(q[-1],end)])
        pathlen=float(cumsum(block)[-1])
        detail='沿地形和目的地推定'
        if k in ('Arrive','Last'):detail='EP01 03:28–04:05 可见关系，缺镜补接'
        if k in ('School','Pool'):detail='EP03 16:23–17:14 可见关系，村口路段推定'
        if k=='K':detail='EP05–06 场景顺序与部分构图，方位推定'
        if k in ('ShrineSteps','ShrineDescent','Light'):detail='EP04/07/11 拜殿、灯塔可见关系，路径推定'
        if k.startswith('L') and k!='Light':detail='EP03 14:41 典型海缘，仅形式参照'
        if k=='B':detail='按用户要求做的候选位置'
        rows.append([f'{i:02d}',k,name,flag,unit,L,'%.2f'%pathlen,'%.2f'%(pathlen-float(L)),str(xyz(q[0])),str(xyz(q[-1])),'%.3f'%xyerr,'%.3f'%yerr,'%.3f'%pre[1] if pre and i!=10 else '',reason,note,detail,proof.get(k,'coast-a / coast-b' if k.startswith('L') else 'coastlinks')])
        rec.append(dict(id=i,name=k,title=name,bounds=[a,b],reason=note,points=q.round(4).tolist()))
        if xyerr>.012 or yerr>.12:print('endpoint adjustment',i,k,round(xyerr,4),round(yerr,4),q[0],q[-1])
    assert len(rows)==79
    sheet('路网79段.csv',['编号','原键','路段','原议','实施','旧水平米','现水平米','增减米','现起点XYZ','现终点XYZ','端点最大平移米','端点最大高差米','该类收窄区中位踏宽米','评审理由','施工边界','动画与推定','相关日志（具体覆盖见说明）'],rows)
    dump(C/'route-replay.json',rec)
    print(Counter(row[4] for row in rows))
    print('14-zone exterior',sum(cumsum(x['points'])[-1] for x in K['loop']),'old inner',cumsum(T['ring_centerline_xyz'])[-1],'west',cumsum(western)[-1],'new center',cumsum(H['saddle'])[-1])
if __name__=='__main__':ledger()
