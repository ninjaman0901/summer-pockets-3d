"""Build original painted-sky latlong and coast distance for the Godot P0 island.

No stock, official or AI-generated assets are read. Rebuild from this directory:
    python3 build_maps.py
Dependencies: numpy, Pillow. Runtime only needs the emitted PNGs.
"""
from pathlib import Path
import argparse
import json
import math
import numpy as np
from PIL import Image

OUT = Path(__file__).resolve().parent

def blend(a, b, t):
    return np.asarray(a) * (1 - t[..., None]) + np.asarray(b) * t[..., None]

def smooth(a, b, x):
    x = np.clip((x - a) / (b - a), 0, 1)
    return x * x * (3 - 2*x)

def n3(x, y, z, freq, key):
    x, y, z = x*freq, y*freq, z*freq
    ix, iy, iz = np.floor(x), np.floor(y), np.floor(z)
    fx, fy, fz = smooth(0, 1, x-ix), smooth(0, 1, y-iy), smooth(0, 1, z-iz)
    def h(a, b, c):
        # Integer hash avoids visible sin-hash contours; coordinates wrapped in 32 bits.
        n = (a.astype(np.uint32) * np.uint32(7103017)) ^ (b.astype(np.uint32) * np.uint32(2692891)) ^ (c.astype(np.uint32) * np.uint32(1614893)) ^ np.uint32(key*374761393 & 0xffffffff)
        n ^= n >> 15
        n *= np.uint32(2246822519)
        n ^= n >> 13
        return (n >> 8) / 16777215.0
    return sum(h(ix+i, iy+j, iz+k)*(fx if i else 1-fx)*(fy if j else 1-fy)*(fz if k else 1-fz)
               for i in range(2) for j in range(2) for k in range(2))

def smax(a, b, smoothing):
    h = np.maximum(smoothing - abs(a-b), 0)/smoothing
    return np.maximum(a,b) + h*h*smoothing*0.25

def build_sky():
    w, h = 2048, 1024
    a = ((np.arange(w, dtype=np.float32)+.5)/w-.5)*math.tau
    b = (.5-(np.arange(h, dtype=np.float32)+.5)/h)*math.pi
    az, alt = np.meshgrid(a, b)
    xx = np.cos(alt)*np.sin(az); yy = np.sin(alt); zz = np.cos(alt)*np.cos(az)
    sky = blend([.714,.852,.922],[.246,.596,.839], smooth(-.035,.72,alt)**.60)
    sky = blend(sky,[.145,.443,.701],smooth(.22,1.37,alt)*.79)
    sun_az, sun_alt = math.radians(43), math.radians(49)
    sun_dot = xx*math.sin(sun_az)*math.cos(sun_alt) + yy*math.sin(sun_alt) + zz*math.cos(sun_az)*math.cos(sun_alt)
    glow = np.clip(sun_dot,0,1)
    sky = blend(sky, [.993,.907,.754], glow**10 * .19)
    sky = blend(sky, [1.,.978,.882], glow**142 * .44)
    sky = blend(sky, [1.,.992,.938], smooth(math.cos(.016),math.cos(.010),sun_dot)*.90)
    low = blend([.392,.600,.719], [.718,.852,.920], smooth(-.51,0,alt))
    sky = blend(low, sky, smooth(-.14,.017,alt))
    # Sculpt the skyline by hand first; noise only adds internal texture and breaks edges.
    # Each bank: center az, widths, lobe tuples with offsets and ellipse sizes in radians.
    banks = [
        (1.74,.0,[
            (-.39,.092,.22,.103),(-.19,.118,.22,.137),(-.05,.184,.20,.218),
            (.05,.254,.13,.225),(.161,.244,.142,.231),(.277,.173,.14,.173),
            (.425,.114,.18,.108),(.58,.086,.22,.087),
            (.218,.391,.084,.073),(.087,.434,.081,.061),(-.047,.346,.125,.111)]),
        (2.61,0,[
            (-.28,.060,.22,.055),(-.061,.073,.13,.082),(.049,.121,.124,.132),
            (.156,.126,.115,.128),(.285,.084,.17,.080),(.405,.065,.16,.050)]),
        (.18,0,[
            (-.34,.068,.14,.073),(-.21,.100,.154,.108),(-.08,.164,.16,.184),
            (.054,.235,.132,.227),(.165,.154,.15,.142),(.31,.086,.17,.064)]),
        (-1.36,0,[
            (-.38,.056,.24,.045),(-.20,.068,.16,.061),(-.06,.116,.17,.125),
            (.09,.163,.176,.168),(.224,.103,.13,.107),(.40,.079,.17,.065)]),
        (-2.81,0,[
            (-.30,.049,.20,.075),(-.14,.086,.15,.121),(-.04,.179,.145,.153),
            (.128,.132,.16,.132),(.28,.089,.16,.074)]),
        # Upper companion wisps, separate from cloud bases.
        (1.36,0,[
            (-.19,.655,.151,.034),(-.035,.657,.091,.029),(.047,.666,.092,.022),
            (.165,.654,.10,.018)]),
        (-.49,0,[
            (-.134,.479,.185,.027),(.01,.49,.13,.047),(.158,.482,.11,.019)])
    ]
    fbm = (n3(xx,yy,zz,13,11)-.5)*.091+(n3(xx,yy,zz,31,3)-.5)*.041+(n3(xx,yy,zz,65,7)-.5)*.018+(n3(xx,yy,zz,138,5)-.5)*.007
    fluff = n3(xx,yy,zz,39,4)
    puffy = n3(xx,yy,zz,16,15)
    for bank,_,ellipses in banks:
        x = ((az-bank+math.pi) % math.tau)-math.pi
        dom = np.full_like(alt,-10)
        sun_dom = np.full_like(alt,-10)
        base_dom = np.full_like(alt,-10)
        for k, (cx, cy, rx, ry) in enumerate(ellipses):
            def ell(sx,sy):
                return (1-np.sqrt(((x-cx+sx)/rx)**2+((alt-cy+sy)/ry)**2))*min(rx,ry)
            dom = smax(dom,ell(0,0),.034)
            sun_dom = smax(sun_dom,ell(.012,-.025),.029)
            base_dom = smax(base_dom,ell(-.038,.045),.048)
        cloud = smooth(-.004,.008,dom+fbm+.005)*(smooth(-.002,.050,alt))
        edge = np.clip((sun_dom-dom)*17+.46,0,1)
        structure = (puffy-.5)*.37+(fluff-.5)*.11
        bright = np.clip(.27+edge*.51+smooth(.035,.36,alt)*.30+structure,0,1)
        bright = np.clip(bright + smooth(.005,.055,-base_dom)*.16,0,1)
        tone = blend([.588,.729,.839],[.994,.988,.958],smooth(.11,.83,bright))
        bottom = .29 * (1-smooth(.052,.14,alt))
        tone = blend(tone,[.705,.812,.881],bottom)
        sky=blend(sky,tone,cloud)
    # Very small RGB dithering removes broad banding without overlay noise.
    iy,ix = np.mgrid[:h,:w]
    sky += ((((ix*123 + iy*155)^(ix*15+iy*193)) % 251)[:, :, None]/250.-.5)/255.
    Image.fromarray(np.uint8(np.clip(sky,0,1)*255+.5)).save(OUT/'painted_day_sky.png', optimize=True)

# Main-island coast anchors supplied by terrain; coordinates are in Godot X/Z meters.
# The centerline corresponds to transition to -0.8 m; compensate to actual sea edge.
ANCHORS = [(12,98),(28,87),(40,77),(44,67),(42,57),(32,50),(25,44),(21,38),(20,27),(22,16),(25,5),(28,-9),(34,-20),(43,-31),(50,-45),(47,-55),(43,-66),(35,-78),(15,-95),(-4,-108),(-37,-115),(-72,-102),(-104,-81),(-123,-47),(-129,-10),(-118,30),(-104,69),(-66,94),(-25,103)]
ORIGIN=(-830,-390)
EXTENT=(1040,820)
DIST_MAX=48.0
def baseline_coast_loop():
    pts=np.array(ANCHORS,dtype=np.float32)
    loop=[]
    t=np.arange(8,dtype=np.float32)[:,None]/8
    for k in range(len(pts)):
        a,b,c,d=pts[np.array([k-1,k,k+1,k+2])%len(pts)]
        loop.extend(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t))
    return np.asarray(loop)

def coast_depth(x,z,loop,shore_bias=1.8):
    distance=np.full_like(x,(DIST_MAX+2)**2)
    inside=np.zeros_like(x,dtype=bool)
    for k,p in enumerate(loop):
        q=loop[(k+1)%len(loop)]
        vx,vz=q-p
        if vx*vx + vz*vz < 1e-10:
            continue
        # Work only in the strip that survives the 48 m texture clamp.
        margin=DIST_MAX+3
        u,v=np.searchsorted(x[0], [min(p[0],q[0])-margin,max(p[0],q[0])+margin])
        a,b=np.searchsorted(z[:,0],[min(p[1],q[1])-margin,max(p[1],q[1])+margin])
        box=np.s_[a:b,u:v]
        lx,lz=x[box]-p[0],z[box]-p[1]
        along=np.clip((lx*vx+lz*vz)/(vx*vx+vz*vz),0,1)
        distance[box]=np.minimum(distance[box],(lx-along*vx)**2+(lz-along*vz)**2)
        if abs(vz)>1e-5:
            rows=(p[1]>z[:,0])!=(q[1]>z[:,0])
            inside[rows] ^= x[rows]<p[0]+vx*(z[rows]-p[1])/vz
    d=np.sqrt(distance)
    return np.where(inside,-d,d) + shore_bias

def build_coast(terrain_contract=None):
    w,h=1024,832
    i,j=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32))
    x = ORIGIN[0]+(i+.5)*EXTENT[0]/w
    z = ORIGIN[1]+(j+.5)*EXTENT[1]/h
    baseline=coast_depth(x,z,baseline_coast_loop())
    revised=baseline
    if terrain_contract is not None:
        source=json.loads(Path(terrain_contract).read_text())
        exact=np.asarray(source["shore_curve_xz_y_near_minus_0p82"],dtype=np.float32)
        # Blend the restored southern inlet and the new east bay separately.
        # Elsewhere retain the P0 sampling exactly. These fades are wider than
        # the surf itself so no painted rectangular foam boundary can appear.
        south=smooth(-45,-5,x)*smooth(18,34,z)
        bay=smooth(-18,7,x) * (1.0-smooth(36,57,np.abs(z-5.0)))
        mask=1.0 if source.get("full_coast") else np.maximum(south,bay)
        # Normally the emitted signed-land contour is the wet toe near Y=-.82.
        # A contract that explicitly marks the true Y=0 coast needs no offset.
        sea_level_contour=source.get("shoreline_reference_y")==0.0
        revised=baseline+(coast_depth(x,z,exact,0.0 if sea_level_contour else 1.8)-baseline)*mask
    png=np.uint8(np.clip(revised/DIST_MAX,0,1)*255+.5)
    Image.fromarray(png).save(OUT/'coastal_distance.png',optimize=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--coast-only",action="store_true")
    parser.add_argument("--terrain-contract",type=Path)
    args=parser.parse_args()
    if not args.coast_only:
        build_sky()
    contract=args.terrain_contract
    if contract is None and (OUT.parent/'assets/village/terrain_contract.json').is_file():
        contract=OUT.parent/'assets/village/terrain_contract.json'
    build_coast(contract)
