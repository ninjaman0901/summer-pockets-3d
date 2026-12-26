"""North settlement: contour lane, narrow shore return and courtyard houses.

The housing pattern (not the cadastral positions) follows observations of a
layered local settlement on THIS side of the water. Streets, walls and yards
which stitch between views are a new design. No distant cut-out buildings.
Run from project root after build_lane_upper.py and build_lane_hamlet.py.
"""
from math import pi, cos, sin, atan2, hypot, ceil, radians, dist
import json, random, ast
from pathlib import Path
import numpy as np
import build_lane_upper as b
import build_lane_hamlet as h
from lane_ground import sample, SOURCE
from build_lane_upper import face,box,beam,tube,shade,assets
R=random.Random(14036)
STONE='WharfStone'; HOME='WharfHomes'; GLASS='WharfGlass'; ROOF='WharfTiles'
WALK='WharfPath'; TIMBER='WharfWood'
lots=[]; walks=[]; trees=[]; shrubs=[]
b.ORIGIN=np.zeros(3); b.ROT=np.eye(3)
# Houses share the building kit but not rigid bases or equal heights. Interleave
# small service wings, a long lattice-door shed and two sea-facing verandas.
houses=[
 (-607.1,-324.76,6.49,4.35,10,1,.4,3),
 (-599.41,-325.54,5.66,4.91,-6,2,0,6),
 (-592.53,-325.46,4.63,3.87,82,1,.19,1),
 (-584.32,-324.73,7.19,4.92,-3,2,.39,4),
 (-569.42,-324.77,5.60,4.79,-8,2,.22,3),
 (-559.93,-324.58,6.54,4.79,6,1,0,0),
 (-550.92,-325.38,5.1,4.35,84,2,0,6),
 (-603.56,-333.07,7.66,3.8,-7,1,0,1),
 (-592.86,-332.8,5.64,3.39,5,1,.35,2),
 (-580.7,-332.64,5.66,3.72,-4,1,0,6),
 (-566.64,-332.58,5.93,3.09,-2,2,0,0),
 (-556.8,-332.88,5.78,3.8,1,1,.35,4),
 (-549.55,-332.64,4.12,3.35,-3,1,.27,5),
]
def lot(row,sector):
    x,z,w,d,a,*_=row
    lots.append(dict(x=x,z=z,w=w,d=d,yaw=round(-radians(a),6),sector=sector))
def post(x,z,h,d=.24):
    y=sample(x,z)
    box(STONE,'a39d91',(x,y+h*.5-.09,z),(d,h+.22,d),hit=True)
    box(STONE,'c3bdb0',(x,y+h+.069,z),(d+.079,.088,d+.08))
def faced_bank(a,c,hh,hedge=False):
    dx,dz=c[0]-a[0],c[1]-a[1]; length=hypot(dx,dz);roll=atan2(dz,dx)
    steps=max(1,round(length/.538))
    for j in range(steps):
        x,z=a[0]+(j+.5)*dx/steps,a[1]+(j+.5)*dz/steps
        y=sample(x,z)
        box(STONE,'858378',(x,y+hh*.5-.12,z),(length/steps+.007,hh+.24,.187),roll,True)
        rows=max(1,round(hh/.255))
        for k in range(rows):
            box(STONE,R.choice(['b4afa2','b0ab9f','aaa595','b6b3ac','c1b8a5']),(x,y+(k+.5)*hh/rows,z),(length/steps-.014,hh/rows-.015,.204),roll)
        box(STONE,'c8c4b6',(x,y+hh+.034,z),(length/steps+.003,.073,.267),roll)
        if hedge and not j%2: shrubs.append([x,z,R.uniform(.68,1.24)])
    for u,v in [a,c]:post(u,v,hh+.16)
def curb(chain,width,first):
    # Raised fillet at both edges; real original collidable terrain below.
    for j,(a,c) in enumerate(zip(chain,chain[1:])):
        dx,dz=c[0]-a[0],c[1]-a[1]; length=hypot(dx,dz)
        n=max(1,ceil(length/.39)); half=width*.5
        def p(i,w):
            x=a[0]+dx*i/n-dz*w/length; z=a[1]+dz*i/n+dx*w/length
            return x,sample(x,z)+first,z
        for i in range(n):
            for l,r,tint in ((-half,-half+.14,'bbb3a8'),(-half+.14,-half+.22,'928c83'),
                              (-half+.22,half-.1,'d7cbb7'),(half-.10,half,'b7afa3')):
                face(WALK,shade(tint,R.uniform(.972,1.025)),[p(i,l),p(i,r),p(i+1,r),p(i+1,l)])
            if i%11==3:
                a1=p(i,-half+.2); c1=p(i,half)
                beam(WALK,'b4aca0',a1,c1,.009,.013)
    walks.append(chain)
def wing(x,z,w,d,angle,variant):
    A=radians(angle);C=cos(A);S=sin(A); U=w*.5;V=d*.5
    def pt(u,v):return x+C*u-S*v,z+S*u+C*v
    ys=[sample(*pt(u,v)) for u in (-U,U) for v in (-V,V)]
    y=max(ys)+.13
    def p(u,h,v):
        xx,zz=pt(u,v); return xx,y+h,zz
    def cube(group,c,u,h,v,du,dh,dv,hit=False):box(group,c,p(u,h,v),(du,dh,dv),A,hit)
    def bar(g,c,a,b,r,s=None):beam(g,c,p(*a),p(*b),r,s)
    h=2.31 if variant==0 else 2.61
    body=['74675e','98a29d','b7a794'][variant]
    col=['72838f','769397','aaa29d'][variant]
    gap=y-min(ys)+.37
    cube(STONE,'9a9588',0,-gap*.5,0,w+.24,gap,d+.24,True)
    cube(HOME,body,0,h*.5,0,w,h,d,True)
    if w>2.1:
        # Service window and shallow shadow lip on the uphill return.
        cube(TIMBER,'514841',0,1.338,-V-.047,w*.63,.84,.099)
        cube(GLASS,'829497',0,1.354,-V-.112,w*.58,.699,.044)
        cube(TIMBER,'b8ac95',0,1.005,-V-.185,w*.701,.09,.27)
        cube(TIMBER,'795f4f',0,1.354,-V-.154,.052,.699,.076)
        cube(ROOF,'80878d',0,1.828,-V-.184,w*.74,.099,.37)
        for s in (-1,1):
            cube(TIMBER,'726354',s*(U-.057),1.21,-V-.028,.085,2.457,.088)
    for k in range(1,round(w/.178)):
        u=-U+k*w/round(w/.178)
        cube(TIMBER,shade(body,.68),u,h*.5,-V-.026,.025,h-.03,.041)
    for s in (-1,1):
        cube(TIMBER,'564f4a',s*(U-.083),h*.5,V+.017,.133,h,.124)
    for j in range(3):
        u=(j-1)*.279*w
        cube(TIMBER,'544a45',u,1.024,V+.053,w*.27,2.13,.11)
        cube(GLASS,'7d939d',u,1.476,V+.126,w*.241,.89,.032)
        for t in range(8):
            cube(TIMBER,shade(body,.85),u+(t/7-.5)*w*.245,1.037,V+.153,.039,2.04,.039)
        cube(TIMBER,'796053',u,.91,V+.145,w*.243,.112,.069)
    for j in range(round(w/.252)+1):
        u=(j/round(w/.252)-.5)*(w+.56)
        bar(ROOF,shade(col,R.uniform(.94,1.23)),(u,h+.076,-V-.29),(u,h+.64,V+.32),.077,.295)
    for s in (-1,1):
        e=.08 if s<0 else .626
        bar(TIMBER,'534f4a',(-U-.288,h+e-.068,s*(V+.29)),(U+.288,h+e-.068,s*(V+.29)),.152,.135)
        bar(TIMBER,'67554e',(s*U,h-.03,-V),(s*U,h+.61,V),.097,.136)
        face(HOME,body,[p(s*U,h,-V-.031),p(s*U,h+.607,V),p(s*U,h,V)])
    lot([x,z,w,d,angle],'service')
def veranda(x,z,w,y):
    # Seaward windows and a shallow screened laundry porch above the seawall.
    for i in range(4):
        a=x+(i/3-.5)*w
        box(TIMBER,'635144',(a,y+1.268,z),(.094,2.536,.094))
    box(TIMBER,'96816b',(x,y+.054,z+.427),(w+.28,.111,1.13))
    for i in range(19):
        xx=x+(i/18-.5)*w
        box(TIMBER,'685850',(xx,y+.49,z),(.054,.89,.056))
    box(TIMBER,'796356',(x,y+.952,z),(w+.147,.085,.117))
    for j in range(3):
        zz=z+.092+j*.243
        box(ROOF,'8c9293',(x,y+2.565+j*.064,zz),(w+.49,.091,.341))
    tube(TIMBER,'aba9a1',(x-w*.56,y+2.39,z-.17),(x+w*.56,y+2.39,z-.17),.045,7)
    for i,tint in enumerate(['d7e2df','9cb6c2','c8b5a6']):
        xx=x-.84+i*.82
        face(HOME,tint,[(xx-.307,y+2.39,z-.185),(xx+.307,y+2.39,z-.185),(xx+.315,y+1.58,z-.283),(xx-.36,y+1.637,z-.26)])
def poles(points):
    old=None
    for x,z,h in points:
        y=sample(x,z); tip=(x,y+h,z)
        tube(TIMBER,'9f9e98',(x,y-.34,z),tip,.088,10,.059)
        box(TIMBER,'736d69',(x,y+h-.33,z),(.071,.074,1.22))
        for side in (-1,1):
            tube(TIMBER,'d0cfbf',(x,y+h-.35,z+side*.49),(x,y+h-.178,z+side*.49),.053,7)
            if old:
                p=q=(old[0],old[1]-.177,old[2]+side*.495)
                for j in range(1,11):
                    t=j/10
                    r=b.lerp(p,(x,tip[1]-.178,z+side*.495),t)
                    r=(r[0],r[1]-1.56*t*(1-t),r[2])
                    beam(TIMBER,'4e4f50',q,r,.014)
                    q=r
        old=tip
def populate():
    for a in houses:
        h.cottage(*a)
        lot(a,'shore')
    # Two subordinate sloping-zinc volumes and a walled service yard, not
    # another identical long roofline. Sew the curve to the shore return.
    wing(-610.40,-332.51,3.03,3.76,7,1)
    wing(-585.92,-332.61,2.64,3.66,-2,0)
    wing(-572.24,-332.88,2.942,3.15,3,2)
    wing(-554.794,-325.576,1.186,2.42,-5,1)
    veranda(-566.61,-334.89,4.41,h.lots[9][-1]+.23)
    veranda(-556.8,-335.57,4.82,h.lots[10][-1]+.23)
    for a,c,height,green in [
        ((-612.11,-330.59),(-612.11,-321.24),.63,1),
        ((-611.72,-320.74),(-601.75,-320.74),.63,1),
        ((-601.71,-321.30),(-597.4,-321.30),.55,0),
        ((-588.07,-321.29),(-583.34,-321.29),.67,0),
        ((-577.85,-321.7),(-577.78,-326.),.58,1),
        ((-572.86,-323.39),(-572.96,-327.22),.59,1),
        ((-563.81,-321.31),(-559.1,-321.28),.75,0),
        ((-547.31,-321.49),(-546.12,-326.96),.65,1),
        ((-595.65,-335.33),(-591.57,-335.32),.41,1),
        ((-576.57,-335.03),(-576.6,-331.25),.53,1),
        ((-568.91,-335.88),(-565.83,-335.88),.54,0),
        ((-561.88,-335.56),(-560.72,-331.05),.46,1),
        ((-553.22,-331.24),(-552.81,-335.46),.61,1),
        ((-545.205,-330.97),(-545.205,-335.84),.67,1)]:
        faced_bank(a,c,height,green)
    curb([[-575.,-320.],[-575.,-323.38],[-574.72,-326.84],[-575.03,-330.73],[-575.11,-334.31],[-575.11,-336.9]],1.91,.041)
    curb([[-611.63,-329.38],[-602.69,-329.89],[-592.23,-329.93],[-582.42,-329.16],[-575.,-329.45],[-561.65,-329.17],[-553.52,-329.69],[-545.71,-329.61]],1.396,.056)
    curb([[-546.17,-336.89],[-546.23,-329.6],[-546.32,-327.46]],1.235,.036)
    curb([[-589.13,-329.73],[-589.07,-320.36]],1.114,.033)
    curb([[-589.07,-320.36],[-575.,-320.36],[-563.91,-320.26]],1.102,.028)
    curb([[-590.36,-329.67],[-588.61,-329.72],[-588.62,-334.62],[-586.33,-336.871]],1.00,.048)
    # Original guard at the quay's west end stays intact. The short west
    # cul-de-sac is protected by the garden sea wall, not a new pier.
    chain=[(-587.96,-336.87),(-597.26,-336.96),(-608.22,-336.69),(-612.89,-335.3),(-613.22,-329.56),(-613.33,-320.1)]
    for a,c in zip(chain,chain[1:]): faced_bank(a,c,.84,0)
    poles([(-609.44,-328.36,5.2),(-590.82,-328.93,5.77),(-576.81,-327.98,5.5),(-554.56,-328.62,5.84),(-545.91,-328.41,5.91)])
    # Use the same pigments as the adjacent artists, separate named district.
    for a,c in [('HamRidges',ROOF),('HamHomes',HOME),('HamGlass',GLASS),('HamStones',STONE)]:
        v,n,col,i=b.groups.pop(a)
        vv,nn,cc,ii=b.groups[c]
        ii.extend([j+len(vv) for j in i]);vv.extend(v);nn.extend(n);cc.extend(col)
    b.groups['WharfBounds-colonly']=b.groups.pop('HillsideLimits-colonly')
    b.export(assets/'LaneWharf.glb')
def plan():
    # Keep the world and the local inset in sync with actual from-source lots.
    for a in h.layouts:lot(a,'hamlet')
    node=ast.parse((Path(__file__).parent/'build_lane_upper.py').read_text())
    for func in [n for n in node.body if isinstance(n,ast.FunctionDef)]:
        if func.name in ('frontage','alley_fronts'):
            for c in ast.walk(func):
                if isinstance(c,ast.Call) and isinstance(c.func,ast.Name) and c.func.id in ('house','shed'):
                    x,z,w,d=[ast.literal_eval(c.args[i]) for i in (0,2,3,4)]
                    lot([x-604,z-274,w,d,0],'upper')
        elif func.name=='below':
            for x,y,z,w,d,v,f in ast.literal_eval(func.body[0].iter):
                lot([x-604,z-274,w,d,0],'below')
    lot([-559.178,-268.093,2.06,2.75,0],'upper')
    lot([-519.0,-296.,6.78,5.55,0],'east_anchor')
    walks.extend([[[-605.02,-302.92],[-550.29,-302.92]],[[-605.1,-311.32],[-550.23,-311.32]],
                  [[-575.59,-302.71],[-575,-320]],[[-550.34,-302.72],[-550.34,-311.39]],
                  [[-517.81,-301.27],[-511.06,-300.32],[-487.9,-300.66]],
                  [[-562.18,-266.47],[-564.55,-265.42],[-564.65,-264.35],[-564.26,-258.33],[-562.,-258.33]]])
    (assets/'lane_settlement.json').write_text(json.dumps(dict(lots=lots,walks=walks),indent=1)+'\n')
    print('Mapped:',len(lots),'buildings and',len(walks),'branches.')
def landscape():
    plants=json.loads((SOURCE/'planting_seed.json').read_text())
    def held(x,z,r):
        if -613.8<x< -544.78 and -337.<z< -320:return True
        if -519.<x< -487. and -302.18<z< -299.26:return True
        if -565.8<x< -558.5 and -270.<z< -256.:return True
        for lot in lots:
            u=x-lot['x'];v=z-lot['z'];a=lot['yaw']
            if abs(u*cos(a)-v*sin(a))<lot['w']*.5+r and abs(v*cos(a)+u*sin(a))<lot['d']*.5+r:return True
        return False
    for k,v in plants.items():
        skip={'trees':1.64,'shrubs':.59,'rocks':.44,'grass':.19}[k]
        plants[k]=[q for q in v if not held(q[0],q[2],skip) and not (-613.7<q[0]<-542.5 and -337<q[2]<-320)]
    trees.extend([[-611.07,-323.15,4.92],[-608.31,-321.47,2.89],[-604.02,-327.85,2.84],
      [-596.61,-321.15,3.66],[-578.89,-327.32,3.05],[-572.98,-322.12,2.14],
      [-564.43,-323.04,2.68],[-563.49,-327.3,2.91],[-542.81,-321.38,4.58],
      [-598.4,-333.81,2.31],[-562.51,-332.33,3.62],[-552.54,-334.6,2.66],[-543.19,-332.39,3.31]])
    shrubs.extend([[-604.16,-321.61,1.03],[-592.45,-322.61,1.15],[-589.49,-327.36,.83],
        [-578.92,-325.99,.82],[-571.57,-321.61,.96],[-565.27,-324.85,1.37],[-563.11,-326.39,.71],
        [-590.59,-334.67,.76],[-578.18,-335.22,.82],[-572.88,-335.55,1.08],[-555.55,-336.09,.68],[-548.44,-335.82,.67]])
    for items,key,sink in [(trees,'trees',.29),(shrubs,'shrubs',.067)]:
        for x,z,v in items:plants[key].append([x,round(sample(x,z)-sink,3),z,round(v,3)])
    (assets/'lane_plants.json').write_text(json.dumps(plants,separators=(',',':'))+'\n')
    print('Planted:',{k:len(v) for k,v in plants.items()})
if __name__=='__main__':populate();plan();landscape()
