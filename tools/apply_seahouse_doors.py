"""Compile the three small BeachRoad worn approaches into the existing bank material.
Run only on the new preview. No terrain, placement, renderer switch or gameplay edits.
"""
from pathlib import Path
import json
P=Path(__file__).resolve().parents[1]
if P.name in ('Summer-Pockets-3D','Summer-Pockets-3D-P1-Continuity-Preview'):raise RuntimeError('Use the new preview')
def read(key):return json.loads((P/key).read_text())
doors=read('tools/seahouse_doors_xz.json')
assert list(doors)==['Hm64','Hm65','Hm66']
rows=read('assets/village/hamlets.json')
args=[]
for k,d in doors.items():
    r=rows[int(k[-2:])]
    assert abs(d['door']-r['p'][0]-1.39)<.0001 and r['p'][1:]==[2.9,-197] and abs(r['yaw'])==180
    args.append('vec4(%.4f,%.4f,%.4f,%.4f)'%(d['door'],d['offset'],d['bend'],d['radius']))
source="""// Hm64-66 only: native ground, last metres from the actual BeachRoad edge.
// No additional sampler or mesh. No tint beyond the front wall or under houses.
vec3 seahouse_toes(vec3 pos, vec3 base_turf) {
    vec2 q=pos.xz;
    if (q.x < -108.1 || q.x > -86.95 || q.y < -205.99 || q.y > -199.02) return base_turf;
    vec4 lot=q.x < -101.6 ? @0@ : (q.x < -93.6 ? @1@ : @2@);
    float mouth=q.x < -101.6 ? @3@ : (q.x < -93.6 ? @4@ : @5@);
    float v=clamp((q.y-mouth)/(-199.215-mouth),0.,1.);
    float arch=sin(v*3.141592654);
    float path=lot.x+lot.y*(1.-v*v*(3.-2.*v))+lot.z*arch*arch;
    if (abs(q.x-path)>1.0) return base_turf;
    vec4 grain=texture(brush,q*.112+vec2(.47,.16));
    vec4 mineral=texture(brush,q*.474+vec2(.3,.61));
    float side=q.x-path+.089*(mineral.g-.5)+.064*(grain.b-.5)+.03*sin(3.6*q.y+q.x);
    float radius=lot.w*(1.+.095*sin(q.y*1.7+lot.x)+.18*(1.-arch));
    float grit=.105*(grain.b-.5)+.132*(mineral.b-.5)+.079*(mineral.a-.5);
    float weight=1.-smoothstep(.38*radius,1.54*radius,abs(side)+.13*(mineral.r-.5));
    weight*=smoothstep(mouth-.204,mouth+.039,q.y)*(1.-smoothstep(-199.275,-199.033,q.y));
    float fringe=smoothstep(.048,.34,weight)*(1.-smoothstep(.36,.85,weight));
    vec3 edge=mix(base_turf,vec3(.303,.300,.185)+grit*.5,.41*fringe);
    vec3 dust=mix(vec3(.329,.281,.185),vec3(.504,.439,.323),.62*weight+.29*grain.r)+grit;
    return mix(edge,dust,weight*(.73+.17*grain.a));
}
"""
for i,v in enumerate(args+['%.4f'%d['edge'] for d in doors.values()]):source=source.replace('@%d@'%i,v)
shader=P/'lighting/civic_bank.gdshader';part=P/'lighting/seahouse_doors.gdshaderinc'
main=shader.read_text()
include='#include "res://lighting/seahouse_doors.gdshaderinc"'
call='    ALBEDO=seahouse_toes(soil,ALBEDO);'
a='#include "res://lighting/summer_ground.gdshaderinc"'
b='    ALBEDO=soil_root(ALBEDO,same_ground,root,dist);'
assert main.count(a)==main.count(b)==1
if include not in main:main=main.replace(a,a+'\n'+include)
if call not in main:main=main.replace(b,call+'\n'+b)
assert main.count(include)==main.count(call)==1
if not part.exists() or part.read_text()!=source:part.write_text(source)
if shader.read_text()!=main:shader.write_text(main)
print('SEA_TREADS: 3 isolated approaches; active only X[-108.1,-86.95] Z[-205.99,-199.02].')
