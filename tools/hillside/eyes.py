"""First-person proving angles. These records change camera, not level geometry."""
from common import *
t=read('views',Q)
for folder,names in [('continuity','poolgate poolup poolwoods poolbelow pooltoe poolcorner pool_east_down forestheart forestturn foresttip forestentry forestbeyond coasttorii forestarch'),('episode-lane','rise porches reveal turn junction through gatewalk gateframe entrygate inside engawa wing garden west backlook westarc downhill roofline'),('woodland','passentry mirror yard fork lever diverge beforeportal camp campfront campboth cave')]:
 t.extend([[folder[0]+'_'+p[0]]+p[1:] for p in read('poses',P/f'proof/{folder}') if p[0] in names.split()])
q=read('spine',W);k=np.array(read('kamome_route_waypoints')['walk_waypoints']);p=np.array(q['middle']);n=read('harbor_ridge_study',A)
def place(name,o,v,fov):
 t.append([name,*put(o),*put(v),fov])
def path(view,p,i,j,pitch,fov):
 a=np.array(p[i]);b=np.array(p[j]);a[1]+=1.16;v=b-a;v[1]=pitch*lens(v[[0,2]])
 place(view,a,v,fov)
for i,j,y in[(2,16,-.16),(23,35,-.21),(39,56,-.22),(59,77,-.20),(87,103,-.14),(113,128,-.19),(132,117,.12)]:
 path('house%d'%i,p,i,j,y,59)
for i,j,y in[(0,2,.06),(4,7,.02),(6,9,.12),(9,11,.17),(11,13,.14),(13,16,-.027),(14,16,.01),(15,19,-.074),(19,22,-.15),(23,26,.19),(24,26,.22),(25,27,.21),(32,35,-.18),(36,39,-.14),(38,41,.055)]:
 path('step%d'%i,k,i,j,y,59)
for h in [1,2,3,4,5,6]:
 j=[45,55,76,89,99,105][h-1]
 path('mount%d'%h,np.array(read('mountain_route')['centerline']),j,j+26,.07,61)
for name,pt,look,fov in [
 ('uppergap',[-277.613,23.24,-177.19],[.6,-1.9,-12.],45),
 ('lookout',[-284.617,24.91,-176.304],[9,-2.37,-10.],55),
 ('overlook',[-272.8,22.5,-178.4],[7,-1.94,-11],46),
 ('primary',[-286.279,25.34,-175.118],[9,-2.2,-4],48),
 ('shortgate',[-241.9,5.02,-217.9],[9,.41,.63],62),
 ('uplook',[-293.7,5.1,-214.0],[6.4,4.8,6.9],60),
 ('loose',[-232,21,101],[1,.42,-10],65),
 ('soil2',[-197,20,89],[-11,.85,1.2],65),
 ('natural',[-224.733,18.05,120.106],[-1.5,-3.7,-9],63),
 ('shoreward',[-200.3,23,127.04],[-10,.98,-3.2],65),
 ('pole',[-248.8,16.12,122.5],[8,2.1,4.5],61),
 ('eentro',[-148.875,5.9,54.91],[-1.05,.48,10.47],65),
 ('upfield',[-146.75,6.25,67.2],[-7.1,1.42,8.9],62),
 ('gardenpath',[-94.51,19.6,-16.19],[.25,.3,-11.2],62),
 ('gable',[-95.98,20.13,-29.05],[-8.6,.12,-1.8],59),
 ('belt',[-109.2,20.4,-29.69],[-8.8,.14,2],61),
 ('retired',[-133.23,20.7,-24.1],[-11,.32,3],61),
 ('gotohome',[-94.74,19.6,-21.6],[.36,-.9,8.53],61),
 ('kuraout',[-109.,19.83,-22.4],[-2.4,-.6,7.2],52),
 ('kurainside',[-109.,19.77,-20.35],[1.,.64,-7.1],53)]:
 place(name,pt,look,fov)
wr('all_views',t,Q)
print(len(t))
