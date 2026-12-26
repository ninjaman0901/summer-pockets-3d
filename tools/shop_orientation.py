"""Independent physical axes for the storefront, neighborhood, and short rail.
Shop is transverse datum. Angles are in-plan rigid rotations, not wall lean or
measurements from the episode. Local +Z runs roughly toward the seawall.
"""
from math import cos, sin, radians

STORE_YAW=0.
STORE_PIVOT=(6.25,0.)
IVY_YAW=-28.
IVY_PIVOT=(7.60,6.836)
IVY_TARGET=(7.65,7.48)
PALE_YAW=9.
PALE_PIVOT=(10.998,-.785)
BALC_ORIGIN=(-7.85,4.20)
BALC_YAW=-53.
RAIL=(2.81,1.28,3.82)
RAIL_SWIVEL=-78.
RAIL_START=(3.635,3.99)
ORIGIN=(-471.,3.20,-303.)

def transform(p, yaw, src=(0.,0.), dst=(0.,0.)):
    x,z=p[0]-src[0],p[1]-src[1]
    a=radians(yaw)
    return dst[0]+x*cos(a)-z*sin(a), dst[1]+x*sin(a)+z*cos(a)
def store(p):return p
def ivy(p):return transform(p, IVY_YAW, IVY_PIVOT, IVY_TARGET)
def pale(p):return transform(p, PALE_YAW, PALE_PIVOT, PALE_PIVOT)
def rail(p):return transform(p, RAIL_SWIVEL, RAIL[:2], RAIL_START)
def world(p):return tuple(p0+delta*u for p0,delta,u in zip(ORIGIN,(-1,1,-1),p))
