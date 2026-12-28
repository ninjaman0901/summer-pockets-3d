from layout import *
import subprocess
streets=read('streets',root); doors=read('doors',root); out=root/'interior';out.mkdir(exist_ok=True)
# No route via the bypass between the highest and lowest doors.
streets['brow']=streets['brow'][21:]
streets['side']=streets['side'][107:154]
streets['ring']=[p for p in streets['ring'] if -321.<p[0]<-218.]
streets['beach']=[p for p in streets['beach'] if p[0]<-214.]
streets['jetty']=[p for p in streets['jetty'] if p[2]>-255.]
wr('streets',streets,out);wr('doors',doors,out)
qa=P/'tools/hamlets/audit'
subprocess.run([sys.executable,str(qa/'build.py'),str(P),'--data',str(out),'--cross','--entry','pool','--require46'],check=True)
for job in ['kround','kyards','kpool','kpier','kfronts']:
 f='hillside_'+job+'.json';(P/'tests'/f).write_bytes((qa/'jobs/tests'/f).read_bytes())
(root/'network_report.json').write_bytes((qa/'jobs/network_report.json').read_bytes())

# Separate explicit 19 cm arrival check, in addition to the gate-start witness.
fronts=read('hillside_kfronts',P/'tests')
tour={}; prior=None
for label,line in fronts:
 key=label[6:] if label.startswith('front ') else 'Home'
 if prior:
  i=int(lens(np.array(line)[:len(doors[prior])+3]-doors[prior][0]).argmin())
  assert dist(line[i],doors[prior][0])<.20
  line=line[i:]
 tour[key]=line
 prior=key
wr('home_wear',doors,P/'tests');wr('home_tour',tour,P/'tests')
