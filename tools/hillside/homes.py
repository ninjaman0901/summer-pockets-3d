from common import *
houses=read("hamlets")
report={}
for key in ('hamlet_delta_v2','hamlet_more_delta'):
 for it in read(key,D):
  i=it['index'];assert houses[i]==it['before']
  assert houses[i]['id']==it['after']['id']
  houses[i]=it['after']
  report[i]=dict(old=it['before']['p'],new=it['after']['p'],approach=len(it['after']['approach']))
assert sorted(report.keys())==list(range(67,74))
wr('hamlets',houses);wr('moved',report,W)
lanes=read('household_lanes');assert abs(lanes[2][0][0]+262.94)<.01
wr('household_lanes',lanes[:2]+lanes[3:])
t=B/'lighting/home_paths.gdshader';s=t.read_text().splitlines()
assert '262.940' in s[23] and '244.400' in s[25]
(P/'lighting/home_paths.gdshader').write_text('\n'.join(s[:23]+s[26:])+'\n')
print(report)
