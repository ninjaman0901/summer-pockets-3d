"""Vector definitions for the alpha-cut shoots. Generated, no source art or image inputs.
Each twig, including root of the smallest grass fan, starts at the same UV at its anchor.
"""
from math import sin,cos,pi
import numpy as np,cv2,random
S=256
def tint(c,k):return tuple(round(min(255,max(0,j*k))) for j in c)+(255,)
def ink(seed):
 rng=random.Random(seed*1731+5193);rr=rng.uniform
 buf=np.zeros((2*S,2*S,4),dtype='uint8')
 def pix(v):return np.round(np.asarray(v)*2.).astype('i4')
 def poly(arr,c):cv2.fillPoly(buf,[pix(arr)],c)
 def pen(arr,c,width):cv2.polylines(buf,[pix(arr)],False,c,max(1,round(width*2)),cv2.LINE_8)
 def curve(a,b,c,n=7):
  q=np.linspace(0,1,n)[:,None];return a*(1.-q)**2+2.*b*q*(1.-q)+c*q*q
 def axis(a):return np.array((cos(a),sin(a)))
 def tip(arr,length=None):
  v=arr[-1]-arr[0];return v/np.linalg.norm(v)
 def leaf(base,f,side,length,width,k,mid=True,needle=False):
  # Slightly folded, different dorsal and ventral facets, glint on the waxy ridge.
  e=base+f*length;spine=curve(base,base+f*length*.54+side*width*rr(-.41,.41),e)
  w=np.array([0,.54,.85,1.,.93,.59,0.])[:,None]*width
  if needle:w=np.array([0,.88,1.,.81,.49,.27,0.])[:,None]*width
  c=(211,233,167) if not needle else (196,229,205)
  poly([*spine,*(spine-w*side)[::-1]],tint(c,k*.868))
  poly([*spine,*(spine+w*side*rr(.71,1.03))[::-1]],tint(c,k*1.08))
  if mid:
   pen(spine[:6],tint((237,237,184),k),max(.64,width*.106))
   if width>7.5:
    for j in [1,2,3]:
     pen([spine[j],spine[j+1]+side*w[j,0]*.74],tint((238,241,194),k*.997),.51)
 def stem(a,b,tone,w):
  pen([a,b],tint((159,168,99),tone),w)
  pen([a,b],tint((219,215,150),tone),w*.39)
 base=np.array([128.,245.])
 if seed<8:
  big=seed<4;num=9 if big else 5;tilt=rr(-25,25)
  crown=np.array([128+tilt,57 if big else 73])
  spine=curve(base,base+[rr(-27,27),-102],crown,19)
  pen(spine,tint((155,160,97),1),5.8)
  pen(spine,tint((226,194,123),1),2.2)
  for j in range(num):
   side=(-1 if j%2 else 1)*(-1 if seed%2 else 1)
   u=j/(num-1);start=spine[round(2+u*15)]
   f=axis(-pi*.5+side*(rr(.58,.96)+(1-u)*.58));lat=np.array([-f[1],f[0]])
   a=start+f*(rr(42,69) if big else rr(28,48))*(1.-.24*u)
   a[0]=np.clip(a[0],53,202);a[1]=np.clip(a[1],62,202)
   stem(start,a,.85,2.8)
   for k in range(7 if big else 5):
    r=k/(6 if big else 4);p=start+(a-start)*(.13+.85*r)
    th=rr(.55,1.42)*(-1 if k%2 else 1) if r<.98 else rr(-.32,.32)
    arm=f*cos(th)+lat*sin(th);q=np.array([-arm[1],arm[0]])
    length=rr(29.,47.) if big else rr(44.,63.)
    length=min(length,max(13.,min([(p[n]-12)/-arm[n] if arm[n]<0 else (244-p[n])/arm[n] for n in range(2)])))
    leaf(p,arm,q,length,length*rr(.153,.252),rr(.72,1.12)*(.83+.15*u+.12*r))
  leaf(crown,axis(-pi*.5+rr(-.2,.2)),np.array([1.,.1]),crown[1]-12,12 if big else 17,1.13)
 elif seed<12:
  # Pinus: fan of crooked lateral shoots, ending in groups of needles/buds.
  n=9+seed%2;skew=rr(-18,19)
  for i in range(n):
   q=i/(n-1)*2-1.;p=np.array([128+q*88+skew*(1-q*q),47.+(98.*q*q)+rr(0,26.)])
   mid=np.array([128.+q*74+rr(-14,14),208.+rr(-8,14)])
   stem(base,mid,.75,5.3);stem(mid,p,.78,3.1)
   shoot=curve(mid,mid+[q*25,-17],p,10)
   pen(shoot,tint((170,163,126),.81),4.4)
   for j in range(1,10):
    f=tip(shoot[j-1:j+1]);v=np.array([-f[1],f[0]])
    th=rr(.21,1.12)*(-1 if j%2 else 1)
    pole=f*cos(th)+v*sin(th);o=shoot[j];t=o+pole*rr(8.,15.)
    stem(o,t,.92,1.35)
    for _ in range(13):
     a=rr(-1.17,1.17);fw=pole*cos(a)+np.array([-pole[1],pole[0]])*sin(a)
     right=np.array([-fw[1],fw[0]]);l=rr(14.,34.)
     l=min(l,max(7.,min([(t[m]-8)/-fw[m] if fw[m]<0 else (248-t[m])/fw[m] for m in range(2)])))
     b=t+fw*l
     c=t+fw*l*.52+right*rr(-3,3)
     poly([t-right*1.4,c-right*1.1,b,c+right*1.1,t+right*1.6],tint((183,218,193),rr(.67,1.10)*(.81+.23*j/9)))
    pen([t,t+pole*7.1],tint((236,238,173),.89),1.5)
 elif seed<14:
  # A single pinnate frond bending upward from its stem.
  spine=curve(base,base+[rr(-26,26),-133],[128+rr(-13,17),19.],39)
  pen(spine,tint((191,196,127),1.06),3.25)
  for i in range(5,38):
   f=tip(spine[i-1:i+1]);v=np.array([-f[1],f[0]])
   u=(i-4.)/34;side=1 if i%2 else -1
   a=(1.59-u*.84+rr(-.115,.07))*side
   arm=f*cos(a)+v*sin(a);r=np.array([-arm[1],arm[0]])
   length=(29+46*(1-(2*u-1)**2))*(1.-.76*u**1.9)*rr(.84,1.14)
   pts=curve(spine[i],spine[i]+arm*length*.61,spine[i]+arm*length+f*6.5)
   pen(pts,tint((226,234,172),.94),1.8)
   for j in range(1,7):
    for s in [-1,1]:
     leaf(pts[j-1],arm*.758+r*.65*s,r,length*.171*(1.-.066*j)+3.9,rr(1.9,3.1),rr(.79,1.18)*(.83+.186*u),False,True)
 else:
  drift=rr(-25,26)
  for j in range(23):
   skew=rr(-1.,1.);x=skew*96+drift*(1.-skew**2)
   height=rr(139,235)-skew**2*74
   span=curve(base,base+[x*.12+rr(-16,16),-height*.85],base+[x,-height])
   w=np.array([2.,3.,4.,4.,3.,1.4,0.])[:,None]*rr(.57,1.3)
   k=rr(.63,1.18);poly([*(span+[1,0]*w),*(span-[1,0]*w)[::-1]],tint((231,228,164),k))
   pen(span[0:6],tint((236,223,157),k),1.)
   if j%6==1:
    for m in range(6):
     p=span[-1]+(span[-2]-span[-1])*m*.207
     pen([p,p+[(-1)**m*3.2,-7.8]],tint((254,238,185),rr(.86,1.12)),2.3)
 # Avoid dark texture fringes. A 3px colour bleed does not change the silhouette mask.
 out=cv2.resize(buf,(S,S),interpolation=cv2.INTER_AREA)
 a=out[:,:,3:4]
 rgb=np.clip(out[:,:,:3].astype('f4')*255/np.maximum(a.astype('f4'),1.),0.,255.).astype('u1')
 for _ in range(4):
  rgb=np.where(rgb.max(2,keepdims=True)>0,rgb,cv2.dilate(rgb,np.ones((3,3),np.uint8)))
 out[:,:,:3]=rgb
 # Keep only the connected ink of this shoot at every practical clip threshold.
 for clip in (65,77,91,102,111,124):
  _,lab=cv2.connectedComponents((out[:,:,3]>=clip).astype('u1'))
  out[:,:,3][(lab>0)&(lab!=lab[245,128])]=0
 assert out[:3,:,3].max()==0 and out[-3:,:,3].max()==0 and out[:,:3,3].max()==0 and out[:,-3:,3].max()==0,seed
 return out
def sheet():
 return np.vstack([np.hstack([ink(i*4+j) for j in range(4)]) for i in range(4)])
def png():
 a=sheet()
 return cv2.imencode('.png',a[:,:,[2,1,0,3]],[cv2.IMWRITE_PNG_COMPRESSION,6])[1].tobytes()
if __name__=='__main__':
 cv2.setNumThreads(1)
 a=sheet()
 for n in range(16):
  m=a[(n//4)*S:(n//4+1)*S,(n%4)*S:(n%4+1)*S,3]
  labels,lab,stats,_=cv2.connectedComponentsWithStats((m>100).astype('u1'))
  print(n,'fill',round((m>100).mean(),3),'base',m[245,128],'islands',len(stats)-2,'largest',sorted(stats[1:,4],reverse=True)[:4])
 cv2.imwrite('shoot_atlas.png',a[:,:,[2,1,0,3]])
