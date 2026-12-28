from layout import *
lines={k:np.array(p) for k,p in read('streets',root).items()}
rs=read('doors',root)
track=[]; look={}
def arrive(name,v,angles=None):
 if track:assert lens(v[0]-np.array(track[-1][1][-1]))<.36,(name,track[-1][1][-1],v[0])
 track.append([name,put(v)])
 if angles:look[name]=angles
def trip(a,b,st):
 p=lines[st];aa=0 if a is None else int(lens(xz(p)-xz(a)).argmin());bb=len(p)-1 if b is None else int(lens(xz(p)-xz(b)).argmin())
 q=p[min(aa,bb):max(aa,bb)+1]
 return q[::-1] if aa>bb else q
def visit(d,start,end,path,shot):
 door=rs[d];body=trip(start,door[0],path)
 arrive('porch_'+d,np.vstack([body,door]),shot)
 tail=trip(door[0],end,path)
 return np.vstack([door[::-1],tail])
gate=np.array(read('hillside_kyards',P/'tests')[0][1]);out=gate[-1];top=lines['trunk'][0]
arrive('pool',gate,[12.,-2.28,-4.23])
arrive('high',trip(out,top,'brow'),[-4.75,-2.22,-10.95])
beforegrade=[-259.22,-197.45];f0=[-261.67,-209.05]
arrive('stile',trip(top,beforegrade,'trunk'),[-.38,-2.38,-9.2])
arrive('fork',trip(beforegrade,f0,'trunk'),[-4.98,-2.56,-12.2])
arrive('between',trip(f0,None,'trunk'),[1.,-1.55,-10.8])
ea=[-260.68,-217.05];et=[-247.28,-226.42];we=[-268.7,-217.6];wt=[-281.25,-232.35]
arrive('east',trip(None,ea,'east'),[8.76,-2.37,-6.87])
arrive('return_18',visit('Sc18',ea,et,'east',[6.,-1.34,6.77]),[-10.25,1.17,4.07])
arrive('lower',trip(et,None,'east'),[.25,.02,10.2])
arrive('eastgate',visit('Sc25',lines['east'][-1],et,'east',[-5.12,-1.44,-7.]),[-9.5,1.35,5.9])
arrive('crossing',trip(et,fork and lines['east'][0],'east'),[-8.2,-1.67,-5.2])
arrive('west',trip(None,we,'west'),[-7.75,-1.93,-6.91])
arrive('westgate',visit('Sc08',we,wt,'west',[6.4,-1.22,5.83]),[-8.6,-1.31,-7.77])
arrive('wood',trip(wt,None,'west'),[3.,.68,10.55])
arrive('uphill',trip(lines['west'][-1],wt,'west'),[4.92,.42,9.52])
arrive('centrepiece',trip(wt,lines['west'][0],'west'),[5.,.77,9.56])
arrive('up',lines['trunk'][::-1],[1.,.05,-8.64])
arrive('campus',trip(top,out,'brow'),[-1.99,.91,8.76])
arrive('home',gate[::-1])
wr('hillside_kvisit',track,P/'tests');wr('eyepoints',look,W)
print(sum(arc(np.array(path))[-1] for label,path in track))
