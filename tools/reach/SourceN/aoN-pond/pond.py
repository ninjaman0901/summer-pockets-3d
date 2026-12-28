"""Quiet woodland pool, local Godot X east, Y up, +Z near the entry.

The water plane, not the gravel bed, is at local Y=0. Units are metres.
For an existing mesh: y = stamp(old_y, local_x, local_z, plane_y).
Copy identical heights to the render and collision mesh, preserving the same
triangulation. Suggested spacing 0.25-0.50 m, maximum accepted 0.75 m. The
water and decorative meshes do not add a second terrain surface or collider.
All functions broadcast scalars and NumPy arrays. No engine dependencies.
"""
import numpy as np
MAIN_ROOT=(0.48,-8.36)
NEAR_ENTRY=(1.15,8.08)
FAR_ENTRY=(-0.66,-7.12)
# Paths through the pale soil beaches, not spawn or teleport coordinates.
def smooth(a,b,v):
    t=np.clip((v-a)/(b-a),0.,1.)
    return t*t*(3.-2.*t)
def gauss(x,z,x0,z0,sx,sz):
    return np.exp(-((x-x0)/sx)**2-((z-z0)/sz)**2)
def distance(x,z):
    """Approximate signed bank distance; < 0 is wet."""
    x,z=np.broadcast_arrays(np.asarray(x,float),np.asarray(z,float))
    a=x-.32*np.sin(.67*z+.51)-.12*np.sin(1.14*x+.44*z)
    b=z-.33*np.sin(.52*x-.74)-.13*np.sin(1.07*x+.59*z)
    r=np.hypot(a/9.08,b/6.48)
    d=(r-1.)*7.34
    # One broad shoulder, an offset bite on the north lip, two blind coves.
    d+= .80*gauss(x,z,-5.75,4.45,1.9,1.6)-.50*gauss(x,z,-4.6,-5.1,1.7,1.6)
    d+= .78*gauss(x,z, 4.8,-4.9,1.6,1.7)-.58*gauss(x,z, 6.7, 4.4,1.7,1.4)
    d+= .52*gauss(x,z, 8.73,.82,1.65,1.3)-.39*gauss(x,z,-8.4,.65,1.5,2.3)
    d+= .11*np.sin(1.67*x-.96*z+.37*np.cos(z))+.067*np.sin(.88*x+1.99*z)
    return d
def beach(x,z):
    """Open pale ground on the approach and the far bank; keep shrubs out."""
    x,z=np.broadcast_arrays(np.asarray(x,float),np.asarray(z,float))
    n=gauss(x+.32*np.sin(z*1.2),z,.15,-7.07,1.86,1.9)
    s=gauss(x-.22*np.cos(z*1.8),z,1.16,7.14,2.30,2.12)
    return np.maximum(n,s)
def weight(x,z):
    """Stamp is full through a dry lip. Absolutely no change outside 15 m."""
    r=np.hypot(x,z)
    return 1.-smooth(10.62,15.,r)
def height(x,z):
    """Desired height relative to the water surface (negative under water).
    Use weight() for blending to existing terrain; or call stamp directly.
    """
    x,z=np.broadcast_arrays(np.asarray(x,float),np.asarray(z,float))
    d=distance(x,z)
    enter=beach(x,z)
    # Keep the two accesses low; give the shaded ends unequal shoulders.
    rim=.54+.095*np.sin(.62*x+.23*z)+.072*np.sin(.83*z-.37*x)
    rim+=.163*gauss(x,z,-7.4,-5.85,3.5,3.14)+.22*gauss(x,z,8.73,2.6,3.1,2.22)
    rim*=1.-.44*enter
    dry=rim*np.tanh(np.maximum(d,0.)*(.346+.033*np.cos(x*.95)))
    dry+=(.029*np.cos(1.55*x+.86*z)+.023*np.sin(1.85*z-1.18*x))*smooth(.16,2.22,d)
    # Rounded beach to gravel bed, shallow enough to wade, no drop or bars.
    deep=.468+.035*np.cos(.65*x-.33*z)+.019*np.cos(1.35*x+1.54*z)
    bed=deep*np.tanh(np.minimum(d,0.)*(.437-.145*enter))
    return (bed+dry)*(1.-smooth(12.0,15.,np.hypot(x,z)))
def stamp(base_y,x,z,plane_y=0.):
    """Blend relative target bed/banks into a parent terrain."""
    old,x,z=np.broadcast_arrays(np.asarray(base_y,float),np.asarray(x,float),np.asarray(z,float))
    w=weight(x,z)
    target=plane_y+height(x,z)
    return np.where(w>=1.,target,np.where(w<=0.,old,old+w*(target-old)))
