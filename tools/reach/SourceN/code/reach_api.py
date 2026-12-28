"""South Reach. Coordinates in the original L cave-local X,Y,Z (before +[-212,0,146]).
H(x,z) is relative to campsite datum and takes campsite-centred x/z.
camp_ground(x,z) is absolute Y and takes unshifted L coordinates.
"""
import numpy as np
OFFSET = np.array([-212.,0.,146.])
POND = np.array([-334.,16.4,107.])
CAMP = np.array([-323.5,18.425,127.6])
def sf(a,b,v):
    w=np.clip((v-a)/(b-a),0.,1.)
    return w*w*(3.-2.*w)
def H(x,z):
    x,z=np.broadcast_arrays(np.asarray(x,float),np.asarray(z,float))
    val=.0135*x-.006*z+.014*np.cos(.67*x+.3*z)+.012*np.sin(.55*z-.43*x)
    return float(val) if val.ndim==0 else val
def camp_ground(x,z):
    return CAMP[1]+H(np.asarray(x)-CAMP[0],np.asarray(z)-CAMP[2])
def prep_ground(x,z,old):
    x,z,old=np.broadcast_arrays(np.asarray(x,float),np.asarray(z,float),np.asarray(old,float))
    d=np.hypot(x-POND[0],z-POND[2])
    shoulder=POND[1]+.52+.30*np.cos(.24*x+.19*z)+.26*np.sin(.47*z-.1*x)+.66*sf(8.,21.,d)
    shoulder=shoulder+sf(11.,18.,d)*.52*(np.cos(.247*x-.21*z)+np.sin(.41*x+.15*z))
    exclusion=sf(-308.,-318.,x)*sf(144.,133.,z)
    skirt=sf(34.,12.,d)*exclusion
    y=old+(shoulder-old)*skirt
    dx=abs(x-CAMP[0]);dz=abs(z-CAMP[2])
    reach=np.hypot(np.maximum(dx-5.05,0.),np.maximum(dz-3.05,0.))
    # Northeast edge goes underneath the original tent shelf, not through it.
    footprint=sf(11.,.0,reach)*sf(-312.0,-318.25,x)*sf(142.,133.25,z)
    return y+(camp_ground(x,z)-y)*footprint

