"""One layout in native Godot XYZ. Units metres; local s forward, u to right.
All curves and distances interpolate the user-provided shot sequence, not a survey.
Pure Python; importable by Blender, the grade generator and independent tests.
"""
from math import hypot

def linear(v,table):
    if v<=table[0][0]:return table[0][1]
    for (a,b),(c,d) in zip(table,table[1:]):
        if v<=c:return b+(d-b)*(v-a)/(c-a)
    return table[-1][1]
def lane(s,u=0,dy=0):
    return (-604+s,21.60+dy,-274+u)
def alley(u,off=0,dy=0):
    return (-562+off,linear(u,[(0,21.6),(5,21.6),(14,23.6),(16.5,23.6)])+dy,-274+u)
# d is distance measured on the -Z axis. With descent facing -Z, +X is right.
XD=[(0,-532),(3,-532),(9,-532.32),(16,-533.10),(22,-533.50),(29,-533.22),(37,-532.38),(45,-531.95),(49,-531.43),(52,-530.53),(55,-529.1),(58,-526.82),(60,-524.56),(62,-521.30),(63,-518.85),(64,-515.5),(64.8,-511.5)]
YD=[(0,21.6),(2.5,21.6),(4,21.37),(10,19.54),(19,16.61),(28,13.38),(37,10.0),(45,6.76),(51,4.51),(56,2.95),(60,1.93),(62,1.60),(63,1.45),(64.8,1.45)]
def down(d,off=0,dy=0):
    """d northing; off in metres along road-normal, positive on the RIGHT."""
    x=linear(d,XD);y=linear(d,YD);z=-274-d
    if off:
        eps=.4
        dx=linear(d+eps,XD)-linear(d-eps,XD);v=hypot(2*eps,dx)
        x+=off*2*eps/v
        z+=off*dx/v
    return (x,y+dy,z)
def quay(x,off=0,dy=0):return (x,1.45+dy,-338.8+off)
def run(a,b,step=.5):
    n=max(1,round(abs(b-a)/step));return [a+(b-a)*j/n for j in range(n+1)]
# Half-widths. Edges are at these offsets, rails just beyond. No painted lines.
LANE_HALF=1.9
ALLEY_HALF=1.3
DOWN_HALF=2.02
QUAY_HALF=2.0
# Front garden on the right of descent. Gap below the handrail for a tile roof.
ROOF_PAD=(-519,7.7,-296,6.3,5.7) # x,y,z, halfwidth, halfdepth
# Existing CapeRoad remains an uninterrupted alternative below the street.
WEST=[(-674.733,4.744,-242.862),(-676.1,4.81,-248.0),(-675.6,5.41,-252.),(-672.,6.31,-256.8),(-663.,8.62,-263.2),(-650.,11.51,-268.5),(-635.,15.02,-272.6),(-621.,18.76,-274.),(-612.,20.55,-274.),(-607.,21.41,-274.),lane(0)]
EAST=[lane(108),(-492.,21.3,-274.),(-481.,18.98,-275.),(-466.,15.27,-273.),(-451.,11.31,-269.),(-438.,8.14,-264.),(-430.,6.2,-259.),(-426.,4.64,-251.),(-425.2,4.26,-246.),(-424.76,4.158,-241.357)]
def points():
    return {'west':WEST,'ridge':[lane(s) for s in [0,8,14,20,25,32,42,53,66,72,83,98,108]],'east':EAST,
       'alley':[alley(u) for u in (0,5,9,14,15.7)],'down':[down(d) for d in run(0,64.8,1.25)],
       'waterfront':[quay(x) for x in (-587,-570,-550,-532,-520,-511.5,-501,-495)]}
if __name__=='__main__':
    import json
    from pathlib import Path
    d=Path(__file__).resolve().parents[1]/'assets/village/lane_walk.json'
    d.write_text(json.dumps({'routes':points(),'widths':{'west':3.02,'ridge':3.8,'east':3.02,'alley':2.6,'down':4.04,'waterfront':4}},ensure_ascii=False,indent=2)+'\n')
