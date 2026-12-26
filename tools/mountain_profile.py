"""Authoring profile in Godot X,Y,Z metres, original island foothill connection."""
from pathlib import Path
import json, struct
import numpy as np
from scipy.interpolate import PchipInterpolator, CubicSpline
from scipy.spatial import cKDTree

ctrl=np.array([
[-205.656,14.30,103.284],[-202.2,16.22,110.4],[-196.0,16.41,121.7],
[-194.6,16.65,126.0],[-190.4,17.4,133.7],[-182.0,19.8,142.1],
[-167.5,23.8,145.1],[-151.6,27.9,143.3],[-137.4,30.02,145.2],
[-125.3,33.45,144.3],[-120.3,35.05,139.5],[-121.5,35.95,134.7],
[-129.7,37.48,132.2],[-141.34,39.8,132.9],[-150.37,41.05,128.87],
[-153.68,41.84,123.3],[-150.4,42.65,117.6],[-140.6,43.5,115.5],
[-125.0,45.05,116.7],[-114.0,46.,115.93],[-105.,46.,115.]
])
def reference(file='assets/village/ground.glb'):
    b=Path(file).read_bytes()
    n,=struct.unpack_from("<I",b,12)
    j=json.loads(b[20:n+20])
    mesh=next(m for m in j["meshes"] if m["name"]=="IslandGround-col")
    p=mesh["primitives"][0]
    a=j['accessors'][p['attributes']['POSITION']]
    v=j['bufferViews'][a['bufferView']]
    verts=np.frombuffer(b,dtype='<f4',count=a['count']*3,offset=n+28+v.get('byteOffset',0)+a.get('byteOffset',0)).reshape((-1,3))
    gr=np.full((84,48),np.nan)
    valid=verts[(verts[:,0]>=-238)&(verts[:,0]<=-72)&(verts[:,2]>=82)&(verts[:,2]<=176)]
    gr[(valid[:,0].astype(int)+238)//2,(valid[:,2].astype(int)-82)//2]=valid[:,1]
    assert np.isfinite(gr).all()
    return gr
def sample(gr,x,z):
    a=(np.asarray(x)+238)*.5
    b=(np.asarray(z)-82)*.5
    i,j=np.floor(a).astype(int),np.floor(b).astype(int)
    u,v=a-i,b-j
    # Original grid has 276 X and 239 Z cells before (-238,82).
    choose=(i+j+515)&1
    right=np.where(choose,u+v>1,u>v)
    down=np.where(choose,u+v>1,u<=v)
    i,j=i+right,j+down
    u,v=np.abs(u-right),np.abs(v-down)
    return (1-u-v)*gr[i,j]+u*gr[i+1-2*right,j]+v*gr[i,j+1-2*down]
def profile(step=.25):
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(ctrl[:,[0,2]],axis=0),axis=1))]
    xz=CubicSpline(s,ctrl[:,[0,2]],bc_type='natural')
    ht=PchipInterpolator(s,ctrl[:,1])
    t=np.linspace(0,s[-1],int(np.ceil(s[-1]/step))+1)
    x,z=xz(t).T
    y=ht(t)
    dx,dz=xz(t,1).T/np.linalg.norm(xz(t,1),axis=1)
    lengths=np.r_[0,np.cumsum(np.hypot(np.diff(x),np.diff(z)))]
    return x,y,z,dx,dz,lengths
if __name__=='__main__':
    g=reference()
    x,y,z,dx,dz,s=profile()
    off=np.arange(-2,2.01,.1)[:,None]
    h=sample(g,x-off*dz,z+off*dx)
    diff=y-h.max(axis=0)
    print('Length',s[-1], 'grades',np.max(np.gradient(y,s)))
    for i in range(len(s)):
        if (i%12==0 or (diff[i]<.25 and i%4==0)):
            print('%6.2f %7.2f %5.2f %6.2f   base h=%6.2f  clearance:(%6.2f center, %6.2f shoulders)'%(s[i],x[i],y[i],z[i],h[20,i],y[i]-h[20,i],diff[i]))

def route(step=.25):
    x,y,z,dx,dz,s=profile(step)
    return dict(centerline=np.c_[x,y,z].round(5).tolist(),stations_m=s.round(5).tolist(),
                bounds_xz=[-218.,90.,-80.,170.],origin=[-150.,0.,130.],
                lane_half_width=1.45,clearing_center=[-105.,46.,115.],clearing_radius=8.95,
                join="ForestPass[96]",horiz_m=round(float(s[-1]),3))

def ss(start,end,p):
    t=np.clip((p-start)/(end-start),0,1)
    return t*t*(3-2*t)

def rel(x,z):
    # Smooth closest segment projection. Restrict any discontinuities between
    # switchbacks to the unwalked belt, then solve for a shared embankment.
    px,h,pz,tx,tz,s=profile(.1)
    kd=cKDTree(np.c_[px,pz])
    _,idx=kd.query(np.stack([x,z],axis=-1))
    travel=(x-px[idx])*tx[idx]+(z-pz[idx])*tz[idx]
    side=(z-pz[idx])*tx[idx]-(x-px[idx])*tz[idx]
    st=s[idx]+travel
    d=np.hypot(side,np.maximum(-st,np.maximum(0,st-s[-1])))
    return d,st,np.interp(st,s,h),side

def hill(file='assets/village/ground.glb'):
    from scipy.ndimage import gaussian_filter
    old=reference(file)
    x0,z0,x1,z1=route()['bounds_xz']
    step=1/3
    x,z=np.meshgrid(np.linspace(x0,x1,1+round((x1-x0)/step)),
                    np.linspace(z0,z1,1+round((z1-z0)/step)),indexing='ij')
    base=sample(old,x,z)
    d,s,h,side=rel(x,z)
    cp=np.hypot(x+105,z-115)
    growth=ss(0.,12.,s)
    outer=ss(32.,70.,s)
    relief=np.sin(.43*x+.22*z)*.8+np.cos(.16*x-.5*z)*.58+np.sin(.22*x-.29*z)*.62
    margin=4.5+3*growth+outer*(12+relief)
    belt=1-ss(2.15+growth*.24,margin,d)
    shelf=1-ss(9.5,20+.78*relief,cp)
    weight=np.maximum(belt,shelf)
    # Avoid a new edge anywhere on the ring, ForestPass or reservoir.
    mask=ss(x0+.5,x0+5,x)*ss(z0+.5,z0+6,z)*ss(x1-.5,x1-5,x)*ss(z1-.5,z1-6,z)
    at_entrance=ss(-1.7,2.,s)
    # Extend from beneath the existing road, not up through its surface.
    h=h-.60*(1-ss(1.34,8.05,s))
    weight*=mask*at_entrance
    shoulder=ss(1.8,4.5,d)*ss(9.2,11.,cp)
    target=np.where(cp<9.15,46.,h+(46.-h)*shelf)
    toe=base-.31
    raw=toe+(target-toe)*weight
    # Hold contour across the shoulders and clearing. Diffuse differences
    # between neighbouring ribbons so switchbacks meet along a single skin.
    hold=np.maximum(1-ss(2.28,4.72,d),1-ss(9.1,10.78,cp))
    blend=ss(.012,.21,weight)*(1-hold)*ss(6.,15.,s)
    raised=raw
    for size,n in ((6.5,6),(3.2,9),(1.5,8)):
        for _ in range(n):
            diffuse=gaussian_filter(raised,size)
            raised=raw+(diffuse-raw)*blend
    raised+=shoulder*growth*(.24*relief+.077*np.sin(x*2.2+z)*np.cos(z*1.3))*ss(.04,.5,weight)
    # Hairline drainage and soil relief on walking lane. Keep the broad summit
    # level to support the old tree and stone bench. No floating road mesh.
    raised+=ss(2,7,s)*ss(9.15,11,cp)*(1-ss(1.9,4,d)) * (
        -.013*d*d +.009*np.sin(x*2.4-z*.7)*np.sin(z*1.8+x*.5)
        +.009*np.sin(s*1.12)*np.cos(x*.67) )
    raised=np.where(cp<9.12,46.,raised)
    assert np.all(raised[0,:]<base[0,:]) and np.all(raised[-1,:]<base[-1,:])
    assert np.all(raised[:,0]<base[:,0]) and np.all(raised[:,-1]<base[:,-1])
    return dict(x=x,z=z,raised=raised,old=old,extent=np.array([x0,z0,step]),base=base,dist=d,stations=s,side=side,clearing=cp)

def save_fields(output,data):
    np.savez_compressed(output,old=data['old'].astype('f4'),raised=data['raised'].astype('f4'),extent=data['extent'])
