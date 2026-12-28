p='tools/ao/earth.py'
s=open(p).read()
where=' h=mix(h,ramp,sm(-151.,-136.,x)*sm(-37.,-53.,x)*sm(101.,95.,z))'
if 'The occupied north rim' not in s:
 s=s.replace(where,where+'''
 # The occupied north rim cannot be lengthened through the lower houses.
 # Pull the spur back and lean two different gullies into the forested bank.
 xwave=.56*np.sin(.137*x+.41*z)+.22*np.sin(.71*x+.21*z)
 shelf=.61*np.cos(.111*x-.37*z)+.3*np.sin(.63*x-.13*z)
 ledge1=87.6+1.3*np.cos(.53+.14*x)+.35*xwave
 ledge2=92.45+.64*np.sin(.25*x+.27)+.45*xwave
 u0=sm(-149.,-134.,x)*sm(-39.,-54.,x)
 u1=sm(80.,86.,z)*sm(99.45,94.1,z)
 legacy=np.maximum(under,base-.3)
 recession=(.43+.26*xwave+.081*shelf)*sm(77.,96.,z)
 shelfcut=sm(2.8,.0,abs(z-ledge1))*.93+sm(2.1,.25,abs(z-ledge2))*1.15
 eastrise=1.31*np.cos(.16*x+.25*z)+.79*np.sin(.51*x-.2*z)
 angle=sm(80.+3.2*sm(-68.,-58.,x),99.+1.46*np.sin(.25*x)+1.03*sm(-70.,-58.,x),z)
 alt=mix(h,mix(7.68+4.9*sm(-57.,-75.,x),target,angle),.43)
 alt+=eastrise*.81+np.sin(.57*x+.65*z)*.44-shelfcut
 newbank=mix(legacy,alt,sm(81.,90.,z)*(.58+.17*xwave))
 blend0=sm(90.,97.86,z)
 h=mix(h,np.maximum(base-.30,mix(newbank,alt,blend0)),u0*u1)
''')
 open(p,'w').write(s)
