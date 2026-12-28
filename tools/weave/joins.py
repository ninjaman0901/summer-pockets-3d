"""O trial: true start, measured paths. No teleports. Execute in this project."""
import json, numpy as np
from pathlib import Path
R=Path(__file__).resolve().parents[2]
def js(n,folder='assets/village'):return json.loads((R/folder/(n+'.json')).read_text())
def dump(k,route):
 t=[(n,p) for n,p in route if len(p)>=2]
 for (n,p),(a,b) in zip(t,t[1:]):assert np.linalg.norm(p[-1]-b[0])<.30,(n,p[-1],a,b[0])
 (R/'tests'/('hillside_'+k+'.json')).write_text(json.dumps([(a,p.round(5).tolist())for a,p in t],separators=(',',':'))+'\n')
def rev(t):return [('back / '+label,p[::-1])for label,p in t[::-1]]
def split(p,i):
 return [p[:i+1],p[i:]]
def neigh(P,p):return np.argmin(np.linalg.norm(P[:,[0,2]]-np.array(p)[[0,2]],axis=1))
d=js('o_lanes');w=js('woven')
porch=np.array(d['porch']);lane=np.array(d['shortcut'][:63]);street=np.array(w['street'])[::-1];hill=np.array(w['hill'])
hut=np.array([hill[-1],[-118.4,35.56,136.5],[-114.5,35.75,136.2],[-110.6,36.05,135.9],[-108.5,36.05,135.8],[-106.2,36.05,135.3]])
home=[('shop threshold to residential bend',porch),('three homes to stone fork',lane),('terraces descend to upland mouth',street)]
up=[('lower woodland',hill[:98]),('on to hillside trail',hill[97:]),('enter the hillside club',hut)]
dump('oweave',home+up+rev(home+up))
dump('ohill',up+rev(up))
visits=[home[0]]
for title,way,ids in [('near shore',lane,[0,1,2]),('garden lane',street,[4,5,3,6])]:
 i=0
 for j in ids:
  lot=w['lots'][j];h=np.array(lot['apron']);k=neigh(way,h[0])
  assert k>=i
  visits.extend([(title+' to house '+str(j),np.vstack([way[i:k],h[0]])),('stoop '+str(j),h),('leave '+str(j),h[::-1])])
  way=way.copy();way[k]=h[0];i=k
 visits.append([title+' last turn',way[i:]])
dump('ovisits',visits+rev(home))
# Route around the toe from the actual unmodified ferry spawn; no UI respawn.
loop=js('coast_walk')['loop'];allcoast={i['key']:np.array(i['points'])for i in loop}
print('tide',np.array(d['toe_to_shop'])[[0,-1]])
for key in ('port','pierout','headland','harbor_link','cliff'):
 a=allcoast[key];print(key,a[[0,-1]].round(2))
print('trail',hill[[0,-1]],'shop',porch[[0,-1]])
# Stable re-run if ground samples change.
orig=R/'scripts/main_island.gd';s=orig.read_text()
b='\t# O village walk starts.\n';e='\t# O village walk end.\n'
if b in s:s=s[:s.index(b)]+s[s.index(e)+len(e):]
def v(x):return 'Vector3('+','.join('%.5f'%i for i in x)+')'
payload=b
for key,pt,look in [('oshop',porch[0],porch[3]),('owall',lane[42],lane[51]),('ogarden',street[45],street[63]),('ohigh',hill[0],hill[17]),('oweave',street[0],street[15]),('ohomes',lane[20],lane[29])]:
 payload+='\t"'+key+'": ['+v(pt+[0,.055,0])+','+v(look+[0,1.49,0])+',65.],\n'
payload+=e
s=s.replace('const QUAY_STARTS := {\n','const QUAY_STARTS := {\n'+payload)
orig.write_text(s)
T=js('lane_walk')['routes']
shorelegs=[('ferry to port walkway', np.vstack([[40.,2.,5.],allcoast['port'][15:]])),('headland maritime',allcoast['pierout']),('entry',allcoast['headland'][:28]),('upper ascent',np.array(T['west'])),('village to fork',np.array(T['ridge'][:7])),('through white court',np.array(T['alley'])),('back to village',np.array(T['alley'][::-1])),('on to slide',np.array(T['ridge'][6:10])),('down curved slide',np.array(T['down'])),('shore to shop',np.array(d['toe_to_shop']))]
dump('oferry',shorelegs+home+up+rev(shorelegs+home+up))
reach=js('hillside_piercove','tests')
c=np.array(js('mountain_route')['centerline'])
r=c[452:105:-1]
b=[('link at outdoor club to old mountain pass',r[:173]),('to existing forest fork',r[172:])]
z=[(n,np.asarray(p))for n,p in reach[7:15]]
go=home+up[:2]+b+z;dump('oreach',go+rev(go))
