"""M and N matched views. No gameplay writes. Offscreen tile positions only."""
from pathlib import Path
import json,numpy as np
root=Path(__file__).resolve().parents[2]
q=root/'proof/reach'
m=json.loads((q/'measure/starts.json').read_text()); paths=[np.array(p) for n,p in json.loads((root/'tests/hillside_lasthouse.json').read_text())]
c={}
def add(k,p,v,fov=65):
 c[k]=[k,*[round(float(x),5) for x in p],*[round(float(x),5) for x in v],fov]
def look(k,p,t,fov=65):
 v=np.array(t)-p
 v[1]-=1.65
 add(k,[p[0],p[1]+1.5,p[-1]],v,fov)
def trace(k,idx,i,j):
 r=paths[idx]
 v=r[j]-r[i]
 v[1]-=.32
 add(k,r[i]+[0,1.3,0],v,65)
def emit(n,a): (q/(n+'.json')).write_text(json.dumps(a,indent=1))
for k,(x,y,z) in m.items():look(k,x,y,z)
for i in [0,10,19,26,42,59,77,97,120,145,161,182,202,218,238,261,277,290]:
 trace('ridge'+str(i),5,i,min(301,i+9))
for k,n,i,j in [('mid',4,0,17),('bridge',4,63,85),('step',6,2,6),('mirror',6,6,9),('yard',6,8,12),('line',7,0,5),('spur',7,7,11),('cross',8,0,3),('crest',8,4,9),('toCamp',8,10,14),('cave',8,14,16),('inside',9,2,5),('shaft',9,10,12),('end',9,20,22),('boat',10,0,2),('captain',11,1,4)]:trace(k,n,i,j)
look('under',[-541.65,18.28,270.01],[-544.4,17.,260.78])
look('animal',[-544.66,16.2,250.54],[-545.11,16.84,246.91],56)
look('campdoor',[-537.0,18.491,276.48],[-535.9,19.25,273.28],68)
look('basin',[-549.1,16.21,255.4],[-544.1,16.17,247.2],67)
add('aerialHead',[-392.,239,230],[.01,-222.,-.13],62)
add('aerialBay',[-515.,109,273],[-.1,-103.,-.05],64)
add('aerialCoast',[-559.,96,433],[61,-78,-144],62)
add('aerialCamp',[-535.,61,292],[-.1,-44,-24],63)
add('aerialNeck',[-283.,82.,282.],[1.2,-59,-85],62)
add('aerialMouth',[-487,24.8,368.],[-18,-19,-51],74)
add('aerialPool',[-546.,39,257.],[.5,-24.,-4],64)
old=['lasthouse','mid','bridge','ridge0','step','mirror','yard','line','spur','crest','toCamp','cave','inside','shaft','end','boat','captain','aerialHead','aerialBay','aerialCoast','aerialNeck']
shift=['step','mirror','yard','line','spur','crest','toCamp','cave','inside','shaft','end','boat','captain']
def transform(k):
 a=list(c[k])
 if k in shift:a[1]+=212;a[3]-=146
 return a
emit('old',[transform(k) for k in old])
emit('poses',list(c.values()))
emit('fast',[c[k] for k in ['lasthouse','mid','southreach','pinewood','ridge26','basalt','ridge120','cedarfan','ridge202','woodbowl','step','mirror','yard','line','crest','toCamp','tentturn','railcamp','tents','underbrush','forestpool','boar','animal','poolcross','poolreturn','cave','shaft','boat','aerialHead','aerialBay','aerialCoast','aerialNeck','aerialCamp','aerialPool']])
