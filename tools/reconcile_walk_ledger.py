"""Keep first-pass station discrepancies and reconciled lines side by side."""
from audit_natural_sites import *
a=read(C/'live-segments.json')
b=read(C/'actual-segments.json')
r=read(C/'adjusted-replay.json')
s=read(C/'route-replay.json')
assert len(a)==len(b)==len(r)==len(s)==79
data=list(csv.reader((RT/'路网79段.csv').open(encoding='utf-8-sig')))
rows=[]
for idx,(old,p,raw,new,v) in enumerate(zip(data[1:],a,s,r,b),1):
    assert int(old[0])==p['id']==v['id']==new['id']==raw['id']==idx
    old=old[:17]
    q=np.asarray(new['points'])
    length=float(np.linalg.norm(np.diff(q[:,[0,2]],axis=0),axis=1).sum())
    note=new.get('adjust','按原站位')
    if idx==76:
        old[14]='四个设计站位会擦到 40 号瓦屋，实走按田间原巷再向南多走至 z=66 后转，不另铺路'
    if idx in (72,73):note+='；这里是洞湾中转点，不是全段的新起点'
    rows.append(old+[p['count'],p['lateral'],p['flags'],note,'%.3f'%length,v['count'],v['lateral'],v['flags']])
head=data[0][:17]
head[6]='方案对应水平米（未校正观测点）'
sheet('路网79段.csv',head+['首轮样点','首轮需横移','首轮未站定','复核线说明','实测线路投影米','复测样点','复测需横移','复测未站定'],rows)
def count(ss):return [sum(w[k] for w in ss) for k in ['count','lateral','flags']]
print('QA',len(rows),'first',count(a),'corrected',count(b),'changed',[v['id'] for v in r if 'adjust' in v])
assert count(b)[1:]==[0,0]
