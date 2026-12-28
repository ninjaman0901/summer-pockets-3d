"""Join the actual Godot body survey to the authored-zone inventory."""
from audit_natural_sites import *
import re,os
def rounded(v):return '' if v is None else round(float(v),3)
def join(*v):return ' / '.join(str(a) for a in v if a not in [None,''])
def note(log):
    p=C/(log+'.log')
    return p.read_text() if p.exists() else ''
def tests(log):
    return {r[1]:r[0] for r in re.findall(r'^(PASS|FAIL) ([^ ]+) (?:up|live)=',note(log),re.M)}
def label(n):
    return {'PASS':'往返实走','FAIL':'实走受阻'}.get(n,'未连续实走')
def generate():
    live=read(C/'live-lots.json')
    beds=full(field_with_berm())
    scans={v['id']:v for v in live['locations']}
    assert len(scans)==len(beds)==350
    assert set(scans)==set(h.key for h in beds)
    steps=tests('full-steps')
    assert len(steps)==116 and set(steps)==set(read(C/'stoops.json')), (len(steps),list(steps)[:5])
    estate=next((name for name in ('estates-f','estates-e','estates-d','estates-c','estates-b','estates') if 'REGIONAL_LOOPS' in note(name)),'estates')
    estate_tests=tests(estate)
    print('Regional',estate,estate_tests)
    targets={'A02a':'kato.living','A02c':'kato.shed','A03a':'A03','A04b':'tower.annex','B03a':'B03.class,B03.music','C07':'C07','C05b':'C05','B02':'B02','Se00':'Se00','Se01':'Se01'}
    for i in range(4):targets['Spur.'+str(i)]='Household.'+str(i)
    proofs={
    'Sp00':'littleshop 门前至柜台往返','A04a':'beacon-final 旋梯登顶往返','B03b':'campus 屋顶攀爬路线','B03c':'campus 外部攀爬','B03d':'campus 外部攀爬','B03e':'campus + gate-attic 屋顶与天窗往返','B03f':'pool 泳池围边','B03g':'gates 门内 E 开门下坡往返','B03h':'campus 接廊屋面','K.cabin':'glade-walk + glade-run 从林道连续入舱返回','A02d':'kato 门外端点；'+estate+' 院内另测','A02e':'ridge-walk + ridge-run 试门','A02f':'ridge-walk 延伸上行支路','Pt08':'klinks-new 港后侧巷','C.1':'sluice 坝顶两端','C.3':'across 田间支路','C05a':'shrine 神社上行','C05b':estate+' 拜殿门外至室内','C02':'sluice 经过堤坝，未入亭','C.4':'dry-standing 坝岸观察位；水心禁止站立；rim-b 水际采样'}
    base=[]
    for v in live['installed']:
        base.append([v['file'].removeprefix('res://'),v['path'].removeprefix('/root/SummerIsland/'),*xyz(v['pos']),rounded(v['angle']),v['visuals'],v['bodies'],v['disabled'],'运行实例；位置为模型枢轴，由地块清单分解内部建筑'])
    other=sorted([f for f in P.joinpath('assets').rglob('*.glb') if 'res://'+str(f.relative_to(P)) not in live['used']])
    for v in other:
        t='部件库；按程序替换市场 9 个旧壳立面，不另增户' if v.name=='HillHamlets.glb' else '旧资产，当前场景未实例化'
        base.append([str(v.relative_to(P)),*(['']*8),t])
    sheet('运行模型清单.csv',['资源','场景位置','枢轴X','枢轴Y','枢轴Z','水平转角°','可见网格实例','启用碰撞形状','关闭碰撞形状','说明'],base)
    ground={v['id']:v for v in read(C/'actual-landings.json')}
    assert len(ground)==350 and all(v['success'] for v in ground.values())
    landed=[]
    groups={}
    values=[]
    issues=[]
    for h in beds:
        t=scans[h.key]
        near,dist,cos0,ahead,fdist=h.nearest
        fronts=t['fronts']
        clear=[f for f in fronts if f.get('free',False)]
        mid=[f for f in clear if abs(f['s'])<1.e-5]
        assert len(mid)>0,h.key
        q=min(mid,key=lambda e:e['u'])
        actual=ground[h.key]['tries'][-1]
        landed.append([h.key,h.group,h.title,*xyz(actual['body']),rounded(actual['ahead']),rounded(actual['horizontal']),rounded(actual['dy']),int(actual['standing']),int(actual['wet']),len(ground[h.key]['tries']),'坝岸观察位；水心禁止站立' if h.key=='C.4' else '正前轴落脚位，非完整路线'])
        dx=float(q['pt'][1])-float(h.door[1])
        nt=t['axis']['pt'][1] if 'pt' in t['axis'] else None
        surface=q['bottom'].removeprefix('/root/SummerIsland/')
        if surface.endswith('/StaticBody3D'):surface=surface.rsplit('/',1)[0]
        ob=' | '.join(sorted({v.removeprefix('/root/SummerIsland/') for f in fronts for v in f.get('obstacles','').split()}))
        slope=np.degrees(np.arccos(np.clip(q['ny'],-1.,1.)))
        unit=h.kind
        follow=[]
        verified=[]
        if h.key in steps:verified.append('full-steps '+label(steps[h.key])+'，仅到门阶或田埂')
        if h.key in targets:
            for k in targets[h.key].split(','):
                extra='，只到院内' if k=='A03' else ''
                verified.append(estate+':'+k+' '+label(estate_tests.get(k))+extra)
        elif h.key in proofs:verified.append(proofs[h.key])
        elif h.key.startswith('K.') and h.key[2:].isdigit():verified.append('glade-walk + glade-run 连续往返，非分段起步')
        elif h.key.startswith('Coast.'):verified.append('coast-a + coast-b 环线双向')
        if h.key in ['La01','La05']:follow.append('正面邻栋：已有转折踏步，按折线实走')
        elif h.flag.strip():follow.append(h.flag.strip()+'；邻栋近，直进不等于有效动线')
        if len(clear)<=12:follow.append('前沿局促，查看障碍列')
        if unit not in ['分层','非建筑'] and abs(dx)>.65 and not h.key in steps:follow.append('前沿有高差，不能据此判悬空')
        if h.key=='A02b':follow.append('右侧翼尚未打通；非可入玄关')
        if h.key in targets and any(estate_tests.get(k)!='PASS' for k in targets[h.key].split(',')):follow.append('区域实走待处理')
        if h.key=='A03b':follow.append('侧窗而非入口，不推定有门')
        if h.key=='Kt15':follow.append('红棚只到前沿，非可入房间')
        if h.key=='G.spring':follow.append('观察点在水岸，不应直接站在泉眼')
        g=groups.setdefault(h.group,Counter())
        g['count']+=1;g['box']+=int(unit!='非建筑');g['pins']+=int(unit=='非建筑');g['axis']+=int(bool(mid));g['n']+=h.n;g['vert']+=int(bool(h.vertical));g['proof']+=int(bool(verified));g['warn']+=int(bool(follow))
        source=h.source or '推定'
        if 'EP' in source:evidence='动画局部可见；坐标非原作实测'
        elif '用户' in source:evidence='用户指定的方案'
        else:evidence='缺少可定位的动画画面；据模型推定'
        foot='下沿及顶沿均取自模型' if h.vertical else ('分层；不可用裸地验底' if unit=='分层' else '仅点位' if unit=='非建筑' else '地形剖面＋前沿；无独立基脚区间')
        if h.key=='C07':h.note='独立核验：入口、屋内地面、后坡 828 处碰撞见 berm 日志，另见特殊基座。'
        if h.key=='A02c':h.note='旧单点脚本非连续；本版以区域实走列为准'
        region='非建筑无门向' if unit=='非建筑' else h.front
        values.append([h.key,h.group,h.title,unit,h.base,h.x,h.y,h.z,rounded(h.hw[0]*2),rounded(h.hw[1]*2),rounded(h.yaw) if unit!='非建筑' else '',region,*xyz(h.door),near,rounded(dist),rounded(cos0) if unit!='非建筑' else '',ahead if unit!='非建筑' else '',rounded(fdist) if unit!='非建筑' else '',h.terrain,h.n,rounded(h.low),rounded(h.hi),rounded(np.degrees(np.arctan(h.pitch))),foot,rounded(h.embed),rounded(h.sill),getattr(h,'adjName',''),rounded(getattr(h,'adj',None)),getattr(h,'exname',''),rounded(getattr(h,'ex',None)),h.relation,rounded(nt),len(clear),len(mid),rounded(q['u']),rounded(dx),rounded(slope),surface,ob,join(*verified) or '角色已站定；未单独实走',join(*follow),evidence,source,h.note])
        if follow:issues.append([h.key,h.group,h.title,join(*follow),len(clear),len(mid),rounded(dx),join(*verified) or '角色站定，未单测通路',h.note])
    sheet('建筑与地标350项.csv',['编号','区块','名称','用途','来源模型或组','中心X','参照Y','中心Z','近似面宽','近似进深','前向角°(+Z为0，+X为90)','门向依据','入口或测点X','Y','Z','平面最近路线','水平距离米','路向余弦','前方±60°最近路线','前向水平米','采样地形','边与心采样数','地面低米','地面高米','前沿裸地最大坡角°','承托核查范围','下沿最小埋入米','上沿最小露高米','最近邻栋','分离轴余量米','前方邻栋','前方2.27m余量','同组排除键','轴点实测脚高','25点中可站数','正前5点可站数','正前最近可站距离','其与门槛高度差','其坡度°','实际支持体','扇面可能障碍','实走或区域关联日志（非全部入户）','复核提示','证据级别','动画依据或推定','备注'],values)
    cols=['count','box','pins','axis','n','vert','proof','warn']
    ss=[[k,*[g[x] for x in cols]] for k,g in groups.items()]
    ss.append(['合计',*[sum(row[i] for row in ss) for i in range(1,len(cols)+1)]])
    sheet('位置分区.csv',['分区','记录','建筑及分层','点位','正前至少一处可站','地形采样','明确基脚区间','有实走或邻近记录','需留意'],ss)
    sheet('位置复核提示.csv',['编号','分区','名称','提示（近邻和高差不等于错误）','25点可站','正前5点可站','门口标高差','日志','注'],issues)
    sheet('角色实际站位.csv',['编号','分区','名称','落地X','落地Y','落地Z','测点前方距离米','稳定时水平位移米','脚底与射线高度差米','接地','涉水','测试次数','说明'],landed)
    print('register',ss[-1],'areas',len(groups),'source files',len(live['used']),len(other),'real',len(live['installed']))
    assert len(values)==350 and all(len(row)==len(values[0]) for row in values)
    assert not any(h.vertical and (h.embed<-.035 or h.sill<-.075) for h in beds)
    assert not any(getattr(h,'adj',99)<-.04 for h in beds)
if __name__=='__main__':generate()
