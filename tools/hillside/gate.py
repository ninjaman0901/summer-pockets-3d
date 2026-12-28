"""J. Space for a bend and neighbouring eaves, not a route cutting the ridge.
A02 is the *same* furnished house, transported rigidly with all its thresholds.
EP 1,18,24,25,26 establish a street across the gate, not where the rear ground goes.
"""
from common import *
from ridge_grade import solve,rect
q=solve(B,north=6.)
r=read('harbor_ridge_study')
a,b=gl('HarborRidgeStudy'),gl('PortHillsideAlleys')
key='RidgeMantle-col'
p=a.read(key);n=a.read(key,'NORMAL');c=a.read(key,'COLOR_0');n[:]=q['normal'];p[:,1]=q['y'];c[:]=q['rgba'];x,y,z=p.T
# Erase old branches of mineral along the former southern front; carry
# aggregate up to the new slotted gutter, and take it round the corner.
apron=rect(x,z,-100.48,-95.28,-27.52,-14.18)
reuse=rect(x,z,-100.55,-96.41,-13.92,-8.56)
sel=(x<-95.7)&(x>-102.8)&(z>-14.)&(z<-7.4)
c[sel,0]=0
c[sel,2]=np.maximum(np.rint(102*sm(.95,.0,reuse[sel])),c[sel,2])
parking=rect(x,z,-97.61,-95.95,-13.88,-9.0)
f=min
c[:,2]=np.minimum(c[:,2],np.rint(16+191*sm(.12,1.0,apron)))
c[:,2]=np.minimum(c[:,2],np.rint(21+188*sm(0.,.39,parking)))
g=np.maximum(abs(z+26.55)-.7,0.)
path=rect(x,z,-94.98,-91.72,-27.33,-25.86)
c[:,2]=np.minimum(c[:,2],np.rint(20+214*sm(.0,.61,path)))
# Scuffed house-side mouth into planted shoulder. At the transition, avoid a straight rectangular stop.
d,s,_,lat=foot(p,np.array(r['saddle'])[:63],4.)
wear=sm(1.46,.37,d)*sm(8.98,11.95,s)*sm(17.72,13.31,s)*.58
c[:,0]=np.maximum(c[:,0],np.rint(240*wear))
# Soft edge of aggregate changes with soil height along the bend only.
fore=(x>-98.27)&(x<-92.25)&(z<-25)&(z>-32)
t=sm(-25.93,-28.72,z+.41*np.sin(3.82*x+.49*z)+.087*np.sin(9.24*z))
c[fore,2]=np.maximum(c[fore,2],np.rint(99*t[fore]))
save(a)
for k,ct in [('MetalTrim',2112),('TimberWood',2784),('WindowGlass',240),('KawaraRoof',712)]:
 v=b.read(k);x,y,z=v.T;sel=(x>-116)&(x<-97.45)&(z>-31)&(z<-5);ix=sel[b.read(k,'indices')];assert np.all(ix.any(1)==ix.all(1)) and sel.sum()==ct
 v[sel,2]-=6.
save(b)
spr=read('port_alleys_sprays')
for i in range(178,192):
 assert -101.8<spr[i][0]<-99.1
 spr[i][2]-=6.
wr('port_alleys_sprays',spr)
# JSON map and drop-ins use the genuine entrance.
gate=[-99.85,18.75,-19.48];r.update(site=[-105.,18.75,-22.],gate=gate,plate_xz=[-114.5,-88.98,-32.43,-7.12],study="J")
r['occupied_frontages']+=[[-102.1,-97.18,-13.17,-8.9,18.75],[-91.66,-87.32,-28.46,-22.34,18.75]]
j=np.argmin(lens(np.array(r['turn'])-r['junction']))
s=np.array(q['cut_head']);tr=np.array(r['turn'])
leadin=soften(np.vstack([tr[j-2],s[:9],[-95.56,18.75,-19.15],[-96.27,18.75,-19.46],[-97.38,18.75,-19.48],gate]),1)
r['turn']=put(np.vstack((tr[:j-2],resamp(leadin,.325))))
r['street']=put(np.vstack((np.array(r['street'])[:-50],s)))
r['saddle']=put(s)
r['wood_probe']=put(q['probe'])
r['note']='J. Gate fronts a continuous residential street. Six metre adjustment is a design decision, not a screen measurement. The earlier 95m dirt ribbon is retired. The short lane serves two facing house fronts; wood_probe records walkable grass only, not a canonical route.'
r['occupied_frontages'][-1][-1]=18.80
indexed=p[a.read(key,'indices')].reshape(-1,3)
r['peak_new']=put(indexed[indexed[:,1].argmax()])
r['lot_envelope_m2']=round((-88.98+114.5)*(-7.12+32.43),5)
r['old_stage_bench_m2']=r.pop('new_bench_area_m2',520.0976)
r['old_stage_high_ground']=r.pop('new_high_ground',{})
r['peak_definition']='Peak of indexed RidgeMantle geometry only; not the island high point. Lot envelope is bounding area, not level or walkable surface.'
for name in ['trees','bracken']:
 v=np.array(r[name]);x,y,z=v[:,0],v[:,1],v[:,2]
 delta=q['delta'](x,z);y+=np.nan_to_num(delta)
 near=foot(v[:,:3],r['wood_probe'],4.)[0]
 bad=(rect(x,z,-112.65,-97.475,-31.82,-14.) < (2.04 if name=='trees' else 1.1))|(rect(x,z,-91.55,-87.35,-28.52,-22.25)<(2.61 if name=='trees' else 1.15))|(rect(x,z,-102.1,-97.1,-13.25,-8.92)<(1.86 if name=='trees' else 1.1))|(near<(1.71 if name=='trees' else .72))
 # Respect original root offset while following the underlying footing,
 # and re-site whole crowns in the gaps where there are no foundations.
 r[name]=put(v[~bad])
 print(name,'reseated',sum(abs(delta)>.001),'relocated or retired',sum(bad))
r['trees'] += [[x,round(float(q['height'](x,z))-.055,4),z,h] for x,z,h in [(-92.69,-31.345,5.08),(-91.81,-34.43,8.32),(-88.16,-32.25,6.84),(-101.32,-38.74,8.54),(-106.28,-37.43,7.86),(-111.12,-37.51,8.8),(-111.81,-10.49,5.81),(-108.23,-8.77,5.54),(-113.07,-7.87,6.05),(-104.71,-7.91,6.77),(-107.42,-5.9,5.96),(-115.94,-23.45,5.43),(-111.96,-5.26,6.79)]]
r['bracken'] +=[[x,round(float(q['height'](x,z))-.09,4),z,h] for x,z,h in [(-110.28,-13.81,.82),(-107.63,-13.45,.84),(-106.05,-13.48,1.1),(-104.5,-13.36,1.25),(-103.35,-13.1,1.45),(-98.48,-30.99,.846),(-97.86,-30.51,.945),(-97.68,-28.36,.86),(-92.59,-28.83,1.18),(-92.76,-27.91,.83),(-93.06,-30.34,1.09),(-93.12,-29.29,1.11),(-93.57,-25.96,.485),(-96.61,-9.73,.77)]]
wr('harbor_ridge_study',r)
t=read('terrain_contract',A);t['build_pads']['A02']=dict(center=r['site'],xmin=-112.42,xmax=-97.475,zmin=-31.676,zmax=-14.111)
t['harbor_terrace'].update(revision='J',outlook='A02 gate at the bend, with no public path drawn behind the dwelling')
wr('terrain_contract',t)
# Rebuild dressing from I jointly with the six inland removals (no double crop).
g=gl('AnimeTerrainDressing');ed={}
v=g.read('TimberWood');sprays=read('anime_terrain_sprays')
for i,(x,z) in enumerate([(-162.0253,-16.7371),(-182.1826,-12.4),(-175.6968,-10.3),(-178.3647,-5.4257),(-167.8111,-8.0629),(-168.1111,-18.5743)]):
 t=v[3132+36*i:3168+36*i]
 a=t[:6].mean(0)
 delta=np.array([x,q['height'](x,z)-1.30,z])-a
 assert lens(delta)<15.,(i,a,delta)
 t+=delta
 for j in range(190+2*i,192+2*i):sprays[j][:3]=put(sprays[j][:3]+delta)
for key,spans in [('GrassTerrain',[(0,630),(1251,1443)]),('TimberWood',[(1260,2304)])]:
 v=g.read(key);ix=g.read(key,'indices');kill=np.zeros(len(ix),bool)
 for lo,hi in spans:
  mask=(ix>=lo)&(ix<hi)
  assert np.all(mask.any(1)==mask.all(1));kill|=mask.all(1)
 trim(g,key,~kill,ed)
save(g,ed)
wr('anime_terrain_sprays',sprays[:86]+sprays[144:])
wr('back_garden',dict(retired_vertices=q['erased_vertices'],new_front=put(s),old_ground=put(q['old_trace']),probe=r['wood_probe']),W)
# Map and tests: keep front street short. Never draw an inaccessible route crossing a yard.
for k in ['main_island','island_atlas','roadside_dressing','harbor_ridge']:
 pp=P/'scripts'/(k+'.gd');text=pp.read_text()
 if k=='main_island':
  import re
  text=text.replace('Vector3(-105.0, 18.75, -16.0)','Vector3(-105.0, 18.75, -22.0)')
  for drop in ['kato','ridgegate','katoliving','katokura','oldhouse','gateinside']:
   origin=next(x for x in (B/'scripts/main_island.gd').read_text().splitlines() if x.strip().startswith('"'+drop+'"'))
   changed=re.sub(r'Vector3\(([^,]+),([^,]+),([^)]+)\)',lambda m:'Vector3('+m[1]+','+m[2]+','+str(round(float(m[3])-6.,4))+')',origin)
   text=text.replace(origin,changed)
 if k=='island_atlas':
  text=text.replace('["加藤家",-105,-16,','["加藤家",-105,-22,')
  if 'hillside_paths.json' not in text:
   text=text.replace('village/lower_lane.json").data.route:', 'village/lower_lane.json").data.side:')
   text=text.replace('route(downhill,3.7,Color("f6aa7c"))','''route(downhill,3.7,Color("f6aa7c"))
	var new_lanes:Dictionary=preload("res://assets/village/hillside_paths.json").data
	route(new_lanes.middle,2.31,Color("ffe9bc"))
	route(new_lanes.east,1.81,Color("f5dfb9"))''')
 if k=='roadside_dressing':text=text.replace('Vector2(-105,-16)','Vector2(-105,-22)')
 if k=='harbor_ridge':
  text=text.replace('## E carries','## J carries')
  if 'record.wood_probe' not in text:text=text.replace('walks.call("add",record.saddle,1.58)','walks.call("add",record.saddle,1.58)\n    walks.call("add",record.wood_probe,1.17)')
 pp.write_text(text)
pr=P/'tests/verify_terrace_walk.gd'
st=(B/'tests/verify_terrace_walk.gd').read_text().replace('Vector3(-99.85,18.75,-13.48)','Vector3(-99.85,18.75,-19.48)').replace('var fork:=_positions(rec.saddle)','var fork:=_positions(rec.saddle)\n        fork.append_array(_positions(rec.wood_probe))')
pr.write_text(st)
from axis_numeric import values
(P/'lighting/saddle_axis.dat').write_bytes(values(B,q).tobytes())
