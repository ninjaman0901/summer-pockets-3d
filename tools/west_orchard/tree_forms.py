"""Dwarf open-vase mikan and wind-pruned black pine, hand-sited on existing ground."""
from orchard_mesh import *
def softened(m,points,radii,n,color,rough,seal):
 # Retain every attachment site and add controlled cubic elbows between knots.
 out=[];s=[];c=[]
 for j in range(len(points)-1):
  a=points[max(0,j-1)];b=points[j];d=points[j+1];e=points[min(j+2,len(points)-1)]
  out.extend((b,(b+d)*.5+((b-a)+(d-e))*.052))
  s.extend((radii[j],(radii[j]+radii[j+1])*.5))
  c.extend((color[j],(color[j]+color[j+1])*.5))
 out.append(points[-1]);s.append(radii[-1]);c.append(color[-1])
 tube(m,out,s,n,c,rough,seal)
def foot(g,m,p,s,r,color,points):
 # Each outward root ends in its own substrate, not the trunk-centre elevation.
 for j in range(6):
  a=axis(j*tau/6+rr(-.31,.31))
  w=axis(j*tau/6+pi*.5)*rr(-.052,.052)*s
  tip=p+a*rr(2.08,3.87)*r+w
  elbow=blend(p,tip,.52)-w
  mid=g.p(elbow[0],elbow[2],r*.076)
  end=g.p(tip[0],tip[2],-r*.32-.018)
  tube(m,[points[2],mid,end],[r*.47,r*.25,r*.078],6,[color*.70,color*.84,color*.64],.65)
def old_cut(m,root,dir,r,c):
 t=unit(dir);p=root+t*r*2.9
 tube(m,[root,p-.16*r*t,p],[r*1.18,r,r*.90],8,[c,c*.81,col('9e8059')],.7)
 a=unit(cross(t,east if abs(t@east)<.90 else south));b=cross(t,a)
 rim=[p+(a*cos(j*tau/8)+b*sin(j*tau/8))*r*.90 for j in range(8)]
 for j in range(8):m.flat([p-t*.007,rim[j],rim[(j+1)%8]],[col('7e6448'),col('be996c'),col('b09765')])
def fruit(v,m,t,p,dir,r):
 # A narrow curved petiole intersects the central dimple of a green, slightly flattened hesperidium.
 stalk=p+dir*r*.7-up*rr(.044,.086)
 tube(m,[p,p+dir*r*.63-up*.021,stalk-up*r*.21],[.0065,.0041,.0031],4,col('6e8635'))
 o=stalk-up*(r*.71);roll=rr(0,tau)
 hue=col(rng.choice(['b7ce3c','c5d34a','a6bf37','b3ce36','abcd48','a5c741','b4cb40']))
 n=8; q=len(t.v)
 for k,(rad,y,scale) in enumerate([(.36,.728,1.21),(.84,.479,1.11),(1.,-.001,.94),(.82,-.493,.78),(.31,-.755,.68)]):
  for j in range(n):
   arm=axis(roll+j*tau/n)
   normal=unit(arm*rad+up*y*1.37)
   t.pt(o+arm*(rad*r)+up*y*r,normal,hue*scale*(1.+.066*arm[0]))
  if k:
   start=q+(k-1)*n
   for j in range(n):
    i=start+j;end=start+(j+1)%n;t.quad(i,end,end+n,i+n)
 top=t.pt(o+up*(r*.63),up,hue*.56);base=t.pt(o-up*(r*.69),-up,hue*.49)
 for j in range(n):
  i=q+j;end=q+(j+1)%n;t.tri(top,end,i);t.tri(base,i+4*n,end+4*n)
 # A small waxy blade continues from the fruiting spur. It grows from
 # the pedicel base and breaks up graphic rows of equally hanging stems.
 right=unit(cross(dir,up));yaw=sin(roll)*1.41
 shoot_axis=dir*cos(yaw)+right*sin(yaw);rl=unit(cross(shoot_axis,up))
 edge=p+shoot_axis*.073+up*.012
 leaf_tip=p+shoot_axis*.133-up*.008
 ridge=edge+up*.008;green=col('558130');sun=col('80aa41')
 for sign in [-1,1]:
  rim=edge+rl*sign*.027
  t.flat([p,rim,ridge],[green,green,sun]);t.flat([ridge,rim,leaf_tip],[sun,green,sun])
 # Flared calyx.
 for j in range(4):
  arm=axis(roll+j*tau/4);d=axis(roll+j*tau/4+1.57)
  t.flat([stalk+up*r*.12-d*r*.12,stalk+up*r*.12+d*r*.12,stalk+arm*r*.48-up*r*.012],col('4a752a'))
 v.counts['green_fruits']+=1
def brace(g,v,m,branch,dir):
 p=branch+dir*rr(.065,.122);base=g.p(p[0],p[2],-.078)
 top=branch-up*.066;h=unit(top-base);wood=col('a98558')
 tube(m,[base,blend(base,top,.19),top],[.032,.029,.025],8,[wood*.45,wood*.93,wood],.38,True)
 for side in [-1,1]:
  tip=branch+dir*(.052*side)+up*.057
  tube(m,[top-h*.06,branch+dir*side*.039-up*.017,tip],[.019,.014,.011],6,wood,.2,True)
 for a in [.02,.031,.042]:
  tube(m,[top-h*(a+.0095),top-h*a],[.031,.031],9,col('c9b183')*rr(.72,1.1),.13)
 v.counts['forked_crutches']+=1
def mikan(g,v,i,p,s):
 m=v.mesh('MikanWood');leaves=v.mesh('MikanShoots','shoots');t=v.mesh('MikanFruit','rind')
 rose=rr(0,tau);a=axis(rose);b=axis(rose+pi*.5)
 c=col(rng.choice(['74624c','76583e','826849','78604b','68513d']))
 tr=[p+up*(-.187),p+up*s*.028,p+(.154*up+.036*a)*s,p+(.33*up-.046*b+.061*a)*s,p+(.49*up+.112*b-.046*a)*s,p+(.78*up+.087*b-.08*a)*s]
 softened(m,tr,np.array([.16,.176,.128,.099,.084,.043])*s,11,[c*.39,c*.56,c*.76,c*.97,c,c*.92],1.,True)
 foot(g,m,p,s,.15*s,c,tr)
 old_cut(m,tr[3],-a+.59*up,.051*s,c)
 q=rng.choice([4,4,5]);count=0
 for j in range(q):
  angle=rose+j*tau/q+rr(-.24,.18)
  d=axis(angle);l=axis(angle+pi*.5);limb=tr[4+j%2];lp=rr(.79,1.06)*s
  start=limb+(d*.135+l*.066+up*rr(.108,.197))*s
  elbow=limb+d*.465*lp-l*.083*s+up*rr(.28,.53)*s
  outer=elbow+d*.315*lp+l*.136*s+up*rr(.078,.345)*s
  old=outer+d*.235*lp-l*.067*s+up*rr(.015,.174)*s
  softened(m,[limb,start,elbow,outer,old],np.array([.068,.055,.044,.031,.019])*s,8,[c*.73,c*.87,c,c*.94,c*.88],.84,True)
  if j==0 and i in (1,4,6,13):brace(g,v,m,outer,l)
  if j==2:old_cut(m,elbow,l*.96+d*.51+up*.69,.032*s,c)
  for h in range(4):
   sign=1 if h%2 else -1
   at=[outer,old,elbow,start][h]
   arm=unit(d*[.74,.87,.51,.28][h]+l*[.78,-.57,-.79,.69][h])
   shoulder=at+arm*s*rr(.084,.166)+up*s*[.076,.01,.22,.38][h]
   alt=[rr(1.28,1.67),rr(1.05,1.47),rr(1.57,1.86),rr(1.83,2.23)][h]
   end=shoulder+arm*s*rr(.134,.242)+l*rr(-.071,.078)*s
   end[1]=p[1]+alt*s
   mid=blend(shoulder,end,.53)-d*.013*s+l*rr(-.054,.053)*s
   tube(m,[at,shoulder,mid,end],np.array([.024,.017,.011,.0065])*s,5,[c*.91,c*.85,c*.79,col('586133')],.37)
   # Several radial arched sprays spring from real knots of one twig.
   phi=math.atan2(arm[2],arm[0])
   for k in range(11):
    spread=phi+2.399963*k+rr(-.38,.38)
    steep=[.62,.21,-.28,.39,.71,-.42,.91,.29,.48,-.26,.14][k]+rr(-.24,.18)
    if h==1:steep-=.084
    vert=clamp((alt-.73)*.6+.14*steep+rr(-.095,.12))
    color=blend(col('39713f'),col('9ccc4b'),vert**1.47)*rr(.91,1.17)
    anchor=(end if k<6 else mid if k<=8 else shoulder)
    length=rr(.383,.615)*s if k<9 else rr(.271,.418)*s
    head=unit(axis(spread)+up*steep)*length
    if k in (3,7,9):tile=rng.randint(4,7)
    else:tile=rng.randint(0,3)
    shoot(leaves,anchor,head,length*rr(.93,1.21),length,rr(.043,.126)*s,color,tile,rr(-1.08,1.08))
    # Lift only the growing shoot, never break the stem connection. Steep uphill side.
    if anchor[1]<p[1]+1.48:
     tipset=leaves.v[-9:]
     lift=max([.0]+[(.123+g.y(pt[0],pt[2])-pt[1])/(j//3*.5) for j,pt in enumerate(tipset) if j>2])
     if lift>0:
      for j,pt in enumerate(tipset):pt[1]+=lift*(j//3*.5)
    v.counts['citrus_shoots']+=1
   if h<3 and (h!=2 or rng.random()<.43):
    cluster=end if h in (0,1) else mid
    bunch=rng.choice([1,1,2,2,3])
    across=unit(cross(arm,up));reach=rr(.148,.251)*s;down=rr(.104,.176)*s
    for tnum in range(bunch):
     delta=arm*(reach+rr(-.026,.04))+across*(tnum-(bunch-1.)*.5)*.096
     drop=cluster+delta-up*(down+rr(-.04,.046))
     drop[1]=max(drop[1],g.y(drop[0],drop[2])+.286)
     tube(m,[cluster,drop],[.0064,.0048],4,col('6c7140'))
     fruit(v,m,t,drop,arm,.0405*rr(.89,1.11));count+=1
 # N.B. the physical stem proxy terminates within the fork, not in open air above it.
 return dict(capsule=[(p-up*.083).tolist(),(tr[5]+up*.235*s).tolist(),round(s*.156,4)],fruit=count)
def pine(g,v,i,p,s):
 side='West' if p[0]<-380 else 'East'
 m=v.mesh(side+'PineWood');spray=v.mesh(side+'PineNeedles','shoots')
 c=col(rng.choice(['604f42','614338','634f47','5e4a40']))
 # Bent by the wind from the west. Smaller irregular lean on sheltered east lip.
 yaw=rr(-.82,.32);wind=axis(yaw);crosswind=axis(yaw+pi*.5)
 sway=rr(-.41,.5);lean=rr(.79,1.42) if side=='West' else rr(.57,.97)
 tr=[p+s*(up*y+wind*x*lean+crosswind*q*sway)for x,y,q in [(-.04,-.36,0),(0,.017,0),(.027,.263,.067),(.138,.827,.136),(.063,1.42,.27),(.29,2.08,.44),(.516,2.79,.63),(.472,3.56,.39),(.871,4.01,.54),(.938,4.66,.85),(1.36,5.18,.94)]]
 softened(m,tr,np.array([.24,.277,.194,.168,.15,.126,.106,.087,.066,.047,.018])*s,12,[c*k for k in [.43,.62,.86,.93,.98,1.,1.,.96,.94,.86,.78]],1.,True)
 foot(g,m,p,s,s*.26,c,tr);old_cut(m,tr[4],-wind+up*.39,.093*s,c)
 # A tugged dry side spur below the first living whorl.
 kn=tr[5]+s*(-wind*.42-crosswind*.24+.25*up);end=kn+s*(-wind*.37+up*.33)
 tube(m,[tr[5],kn,end],[.057*s,.031*s,.009*s],6,[c,c*1.14,c*1.31],.86,True)
 tube(m,[kn,kn+crosswind*.244*s+up*.11*s],[.021*s,.008*s],5,c*1.13,.42,True)
 rose=rr(0,tau)
 for j in range(10):
  start=tr[[5,5,6,6,7,7,8,8,9,10][j]]
  t0=j/9.;a=rose+j*2.399963+rr(-.28,.25);d=axis(a);l=axis(a+pi*.5)
  rad=(1.81-.85*t0**1.5)*rr(.88,1.12)*s
  if j==9:rad*=.32
  k=start+d*rad*.34+l*rr(-.27,.22)*s+up*rr(.07,.25)*s
  elbow=start+d*rad*.71+wind*.115*s-up*rr(-.26,.09)*s
  tip=start+d*rad+wind*.16*s+up*rr(.28,.55)*s
  tube(m,[start,k,elbow,tip],np.array([.075,.052,.033,.014])*s*(1.-t0*.41),7,[c,c*.86,c*.93,c*.83],.97)
  for h in range(5):
   sidearm=l*[-1.,1.,-.72,.83,.18][h]
   base=[elbow,elbow,k,k,tip][h]
   arm=(sidearm*rr(.33,.64)+d*rr(.07,.32))*s
   end=base+arm+up*rr(.25,.545)*s
   mid=base+arm*.59+up*.017*s
   tube(m,[base,mid,end],np.array([.026,.019,.006])*s,5,[c,c*.93,c*.84],.49)
   for r in range(9):
    sp=a+r*2.39996+rr(-.21,.21);lng=rr(.439,.84)*s
    tilt=rr(.14,.65) if r%3 else rr(.79,1.13)
    point=end if r<6 else mid
    normal=axis(sp)
    hue=blend(col('326151'),col('88b960'),clamp(.31*t0+.37*tilt+rr(-.168,.27)))*rr(.82,1.20)
    shoot(spray,point,unit(normal+up*tilt)*lng,lng*rr(1.05,1.46),lng,.104*s,hue,rng.randint(8,11),rr(-.74,.78),2,.088)
    v.counts['pine_shoots']+=1
 # Shorten only the lee-side lateral of the pine beside the western elbow.
 # Apply the same affine cutback to wood, live shoot centres and tips.
 if abs(p[0]+408.42)<.01:
  for mesh in (m,spray):
   for index in range(v.before.get(mesh.name,0),len(mesh.v)):
    old=mesh.v[index];reach=old[0]-p[0]-.64
    if reach>0.:
     mesh.v[index]=old-.238*reach*east
     if mesh is m:
      normal=mesh.n[index].copy();normal[0]/=.762;mesh.n[index]=unit(normal)
 return dict(capsule=[(p-up*.12).tolist(),tr[5].tolist(),round(s*.195,4)])
