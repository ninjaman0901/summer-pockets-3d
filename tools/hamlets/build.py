from layout import *
import rig,palettes,redrape,green
def upland():
 F=Field(A,'ground SchoolBanks CampusEntryGround')
 report=rig.fit(J,A,poses,F); wr('landings',report,root)
 wr('palette',palettes.apply(J,A,poses,report),root)
 for k,r in report.items():
  if r['max_grade']>.71 or r['intrude']>.001 or r['exposed']>.45 or r['crosses']>.003: print(k,{t:r[t] for t in ['max_grade','intrude','exposed','rise','crosses']})
 dr={}
 for k,h in homes.items():
  a=report[k]; l=np.array([h['hit'],a['foot']])
  if dist(xz(l[0]),xz(l[1]))>.07: approach=drape(resamp(l,.36),F)[:-1]
  else: approach=np.empty((0,3))
  dr[k]=np.vstack([approach,a['axis'][::-1]])
 wr('doors',{k:put(p) for k,p in dr.items()},root)
 print('rigged',flush=True)
 r=redrape.redrape(J,A,F,audit_file=root/'redrape.json');print('redrape',len(r['roads']),flush=True)
 audit=green.seat(J,A,F,poses,{**streets,**dr})
 wr('leafage',audit,root)
 print('green',audit['trees_transplanted'],flush=True)
 return F,report,dr
if __name__=='__main__':upland()
