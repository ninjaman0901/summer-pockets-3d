from common import *
s=read('spine',W)
up,down,west,east=map(lambda k:np.asarray(s[k]),['upper','middle','west','east'])
k=int(lens(up[-1]-down).argmin()); print(k,down[k],up[-1])
legs=[['high gap',put(down[:k+1])],['descending bank',put(down[k:])]]
for k,x in [('west dwellings',west),('east lane',east)]:
 legs += [[k,put(x)],[k+' back',put(x[::-1])]]
legs+= [[k+' home',q[::-1]] for k,q in legs[:2][::-1]]
wr('hillside_school',legs,P/'tests')
wr('hillside_hillback',legs[-2:]+legs[:2],P/'tests')
