from layout import *
d=[]
def add(k,p,vec,fov=65):
 d.append([k,*p,*vec,fov])
def walk(k,p,vec,fov=65):
 add(k,[p[0],57.,p[-1]],vec,fov)
for i,tag in [(0,'trailfoot'),(106,'hiddenKamome'),(320,'oldascent'),(450,'club'),(475,'beforeFork'),(502,'fork'),(545,'follow'),(591,'turn'),(639,'spring'),(685,'oldstraight'),(754,'oldtrunk')]:
 p=allwalk[i];v=allwalk[i+36]-p;v[1]-=.25
 walk(tag,p,v)
for i,tag in [(8,'root'),(29,'overroot'),(46,'enterwood'),(67,'under'),(82,'veil'),(97,'reveal')]:
 p=branch[i];v=branch[min(i+28,len(branch)-1)]-p;v[1]-=.13;walk(tag,p,v)
for k,w,v in [('incline',[-138,122],[-14,1.4,-6]),('grass',[-127.4,111.2],[31,1.9,-.35]),('crossing',[-112.,113],[16,1.5,-2.15]),('field',[-117,108.3],[18,1.6,2.7]),('three',[-101.55,110.6],[2.9,-.72,.22]),('crown',[-104,109.9],[7.5,2.45,.9]),('back',[-91.,109.5],[-18.2,1.0,2.9]),('rim',[-68.,112.],[ -29.,1.94,-1.0]),('cross',[-102.,99.6],[6.6,1.42,11.3]),('east',[-90.,119.3],[-6.5,1.5,-8.45]),('lookback',[-128.,110.5],[-7.,.22,.3]),('clubhouse',[-120.25,136.75],[11.2,1.26,-1.35]),('seam',[-97,76],[-5.,25.,36.]),('homehill',[-95.85,-22.5],[14.,11.,-86.])]:
 walk(k,w,v)
add('aerialWest',[-151.,77,113],[63.,-36.,-2],64)
add('aerialTop',[-100.,98.,115.],[-.01,-56.,-.1],65)
add('aerialRidge',[-108,87,71],[2,-44,40],64)
add('aerialFoot',[-83.,63.,50.],[-16.,-22.,60.],65)
write('poses',d,Q)
