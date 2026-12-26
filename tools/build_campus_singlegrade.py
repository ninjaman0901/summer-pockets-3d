"""Replace the school frontage, not an overlay.
Usage: python tools/build_campus_singlegrade.py /path/to/SchoolRightDown-Preview /path/to/new-copy
The reference release is read-only. Run after the old campus/lower builders; this
final step replaces their independent slabs, ribbons, tree line and guide paths.
No camera-dependent patch, hidden floor or changes to player controls. NumPy only.
"""
import json,os,sys,struct,math,random
from pathlib import Path
import numpy as np
from math import sin,cos,pi
B=Path(sys.argv[1]).resolve(); D=Path(sys.argv[2]).resolve()
assert B!=D and (D/'project.godot').exists() and (B/'assets/village/lower_lane.json').exists()
A=B/'assets/village';O=D/'assets/village'
sys.path.insert(0,str(D/'tools'));os.chdir(D)
from ground_sampler import GLB,XS,ZS,grid,sample_field
from lane_ground import smooth,mix,project
from build_lane_grade import Meshes,grid_faces,profile
import build_lane_upper as art
import build_lane_hamlet as ham
from build_lane_upper import face,box,beam,tube,shade,lerp

C=np.array([-297.,26.4,-146.]); vec=np.array([-1.,1.,-1.])
def world(v):return np.asarray(v)*vec+C
def local(v):return (np.asarray(v)-C)*vec
def read(name):return json.loads((A/(name+'.json')).read_text())
def dump(name,data):
    (O/(name+'.json')).write_text(json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n')
def rows(v):return np.array(v).round(5).tolist()
def positive(x,span):
    # The integral of a ramp. Zero derivative at the crest, continuous slope at both ends.
    return (np.maximum(x,0.)**2-np.maximum(x-span,0.)**2)/(2.*span)
def transition(u,lo=.18,hi=.19):
    return (positive(u,lo)-positive(u-(1.-hi),hi))/(1.-(lo+hi)*.5)
def cum(v):return np.r_[0,np.linalg.norm(np.diff(np.array(v)[:,::2],axis=0),axis=1).cumsum()]

# Decode/repack actual primitives, dropping obsolete nodes, indices, unused
# vertices and binary payload. No old road can be brought back by a reimport.
def repair(file,edit):
    src=GLB(A/(file+'.glb'));doc=src.doc
    nodes=doc['nodes']; meshes=doc['meshes']; materials=doc['materials']
    mapped={}; newnodes=[];newmats=[];newmesh=[];acc=[];views=[];buf=bytearray()
    def take(index):
        a=doc['accessors'][index]; b=doc['bufferViews'][a['bufferView']]
        assert not b.get('byteStride')
        n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
        ty={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
        return np.frombuffer(src.raw,ty,a['count']*n,src.bin+b.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,n).copy()
    def pack(idx,ar):
        acc0=dict(doc['accessors'][idx]);view0=dict(doc['bufferViews'][acc0['bufferView']])
        while len(buf)%4:buf.append(0)
        ar=np.ascontiguousarray(ar)
        view0.update(byteOffset=len(buf),byteLength=ar.nbytes)
        buf.extend(ar.tobytes());acc0.update(count=len(ar),bufferView=len(views),byteOffset=0)
        if 'min' in acc0:acc0.update(min=ar.min(0).tolist(),max=ar.max(0).tolist())
        acc.append(acc0);views.append(view0);return len(acc)-1
    for old_id,node in enumerate(nodes):
        if 'mesh' in node:
            old_m=meshes[node['mesh']]
            assert len(old_m['primitives'])==1
            old_q=old_m['primitives'][0];attrs=old_q['attributes'];key=node['name']
            data={k:take(j) for k,j in attrs.items()}
            ix=take(old_q['indices']).reshape(-1,3)
            filt=edit(key,data['POSITION'],ix,data)
            if filt is False:print(file,'removed',key,len(ix));continue
            if filt is not None:
                oldlen=len(ix);ix=ix[filt];print(file,'cut',key,oldlen-len(ix))
            if not len(ix):continue
            ids=np.unique(ix)
            indexed=np.searchsorted(ids,ix).astype(ix.dtype).reshape(-1,1)
            attrs1={k:pack(attrs[k],a[ids]) for k,a in data.items()}
            nq=dict(old_q,material=len(newmats),indices=pack(old_q['indices'],indexed),attributes=attrs1)
            node=dict(node,mesh=len(newmesh))
            newmats.append(materials[old_q['material']]);newmesh.append(dict(old_m,primitives=[nq]))
        mapped[old_id]=len(newnodes);newnodes.append(node)
    for s in doc['scenes']:s['nodes']=[mapped[idx] for idx in s['nodes'] if idx in mapped]
    for n in newnodes:
        if 'children' in n:n['children']=[mapped[idx] for idx in n['children'] if idx in mapped]
    while len(buf)%4:buf.append(0)
    doc.update(nodes=newnodes,materials=newmats,meshes=newmesh,accessors=acc,bufferViews=views,buffers=[{'byteLength':len(buf)}])
    doc['asset']['generator']='Island campus / continuous pool-side fall'
    h=json.dumps(doc,separators=(',',':')).encode();h+=b' '*(-len(h)%4)
    (O/(file+'.glb')).write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(h)+len(buf),len(h),b'JSON')+h+struct.pack('<I4s',len(buf),b'BIN\0')+buf)

oldgrade=read('school_grade'); oldlane=read('lower_lane')
ring=local(read('terrain_contract')['ring_centerline_xyz'])
# The only uphill trail reaches the low houses from the ring. No through-road
# behind the gate. Survey fragment nearest the pre-existing coastal carriageway.
rc=ring[(ring[:,0]>-80)&(ring[:,0]<56)&(ring[:,2]>20)]
rc=rc[rc[:,0].argsort()]
join=rc[np.argmin(abs(rc[:,0]-45.35))]
full=local(oldgrade['route'])
# Entry 13 already starts at the shop shoulder. Do not ask a visitor to
# double back to the waterfront. The corner post is real and remains fixed:
# the guide bends around its outside rather than sending a player into it.
spawn_i=np.argmin(np.linalg.norm(full-local([-471.60,3.244,-303.50]),axis=1))
full=full[spawn_i:].copy()
u=full[:,0]
full[:,2]-=.768*smooth(165.21,167.65,u)*smooth(170.65,169.35,u)*smooth(145.,143.45,full[:,2])
root_i=np.argmin(np.linalg.norm(full-join,axis=1))
print('lower road joins ring',join,'nearest old station',root_i,full[root_i])
floor_grid=grid(GLB(A/'ground.glb').read('IslandGround-col'))
def original(x,z):return np.nan_to_num(sample_field(floor_grid,XS,ZS,C[0]-x,C[2]-z)-C[1],nan=-23.)
def rim(x,z):
    rz=np.interp(x,rc[:,0],rc[:,2]);k=np.interp(x,rc[:,0],np.gradient(rc[:,2],rc[:,0]))
    return (rz-z)/np.hypot(1.,k)

# Gate points +Z. Actual right is local -X. Corner is an ellipse driven
# by one surface, with gravity continuously rotating from +Z to -X. The
# deck stays level; the road begins to fall immediately outside the gate.
def upper(x,z):
    # The two ends of the visible chamfer stand roughly 1.3 and 2 fence
    # heights above the road. Rotate the gravity field as the lane turns:
    # no level apron, no step after the bend, no long artificial switchback.
    fall=.249*(positive(z-20.075,1.31)-positive(z-25.20,5.95))
    fall+=(.242*positive(-x-8.24,3.71)-.173*positive(-x-17.90,5.3))*smooth(20.13,26.55,z)
    return .008-fall
def fore(x,z):
    return upper(x,z)-.012*smooth(30.85,33.66,z)
def middle(x):return -6.29+.087*np.minimum(0.,x+24.1)+.043*np.maximum(0.,x+21.4)
def mid_z(x):return 43.05+.041*(np.minimum(x,-18.0)+21.5)
def rear(x):return -8.10+.093*np.minimum(0.,x+21.57)
def rear_z(x):return 50.91-.036*np.minimum(0.,x+21.57)
def shoulder(x):
    # Monotone x. A single narrow feeder from the ring to the lowest row
    # of houses, not the old two switchbacks under/through the campus.
    return np.interp(x,[-21.57,-9.,2.,11.,17.,24.,32.,37.,42.,join[0]],[50.91,51.5,51.22,50.1,48.7,45.87,43.4,42.47,42.08,join[2]])
def feeder(x):
    return -8.10+(join[1]+8.10)*transition((x+21.57)/62.59,.063,.062)
def district(x,z):
    a=fore(x,z); b=middle(x); c=rear(x)
    t=transition((z-33.38)/(mid_z(x)-33.38),.09,.089)
    v=transition((z-mid_z(x))/(rear_z(x)-mid_z(x)),.089,.084)
    return mix(mix(a,b,t),c,v)+.38*smooth(-56.28,-60.79,x)*smooth(38.75,41.20,z)
def depth(x,z):
    # Signed perpendicular distance from the *physical*, battered toe.
    # Side, chamfer and front meet at the actual offset-plane miter.
    y=upper(x,z)
    cham=(2.83*(x+17.2)+3.02*(z-28.55))/math.hypot(2.83,3.02)
    return np.maximum.reduce([x+14.18,z-28.55,cham,-x-44.15])-.115*(.157-y)
def main_margin(x,z):
    # Negative means the soil side. The curved shoulder is a single edge,
    # with no hard diagonal from a former rectangular plate.
    a=(x+14.72)/9.78;b=(z-24.41)/9.49
    outer=(1.-np.hypot(np.maximum(0,a),np.maximum(0,b)))*9.56
    outer-=.5*smooth(-12.3,-19.6,x)
    outer=mix(outer,33.45-z+.075*np.sin(x*.37),smooth(-19,-22,x))
    inner=np.minimum(depth(x,z)+.115,z-28.54+12.*smooth(-44.15,-43.54,x))
    main=np.minimum.reduce([outer,inner,x+45.88,z-19.60])
    return main
def linesdist(x,z,path):
    t=np.asarray(path);a=np.column_stack([t[:,0],np.zeros(len(t)),t[:,1]])
    return project(x,z,a)[0]
curve=[[-43.35,31.35],[-44.31,31.56],[-45.33,32.0],[-46.22,32.78],[-46.95,33.91],[-47.3,35.14],[-47.4,36.41],[-47.3,37.95],[-47.00,39.63],[-46.59,41.96]]
alleyside=[[-24.10,32.4],[-24.12,34.2],[-24.236,37.5],[-24.10,39.8],[-23.94,42.96]]
rback=[[-21.5,43.0],[-21.44,44.3],[-21.36,46.13],[-21.47,48.84],[-21.57,50.91]]
lots=[
 (-20.47,36.83,4.54,3.52,179.,1,.17,0),(-27.90,37.98,5.61,3.64,182.,1,.08,6),(-35.77,37.91,5.72,3.82,173.,1,.24,3),
 (-51.32,36.22,5.6,4.32,176.,1,.15,4),(-58.68,35.55,4.74,3.89,176.,2,.27,1),
 (-17.06,47.30,4.91,4.19,179.,1,.50,3),(-26.28,47.18,5.52,4.08,179.,2,.0,2),
 (-34.11,46.42,5.81,3.50,188.,2,.21,5),(-43.35,46.67,6.05,3.92,176.,1,.0,6),(-51.44,46.48,5.80,4.22,182.,2,.31,4),
 (-59.36,44.89,5.20,3.75,169.,1,.26,1),
 (-24.73,55.53,5.36,3.62,174.,1,.29,0),(-33.03,55.68,5.72,4.2,172.,2,.03,2),(-40.87,55.65,5.44,4.15,185.,1,.28,3)]
doors=np.array(oldlane['homes'])[:,::2]
def approach_lines(x,z):
    # Edge field in metres. No second road along the gate-side woods.
    front=main_margin(x,z)
    med=1.073-np.hypot(z-mid_z(x),np.maximum.reduce([x+16.,-60.49-x,np.zeros_like(x)]))
    back=1.15-np.hypot(z-np.where(x<=-21.57,rear_z(x),shoulder(x)),np.maximum(0.,-x-43.0))
    north=1.104-np.hypot(z-31.58-.09*np.cos(x*.4),np.maximum.reduce([x+44.15,-61.8-x,np.zeros_like(x)]))
    road=np.maximum.reduce((front,med,back,north,
        1.286-linesdist(x,z,curve),.535-linesdist(x,z,alleyside),.856-linesdist(x,z,rback)))
    for j,(a,b) in enumerate(doors):
        y0=31.6 if j<5 else (mid_z(a) if j<11 else rear_z(a))
        road=np.maximum(road,.51-np.hypot(x-a,np.maximum(y0-z,np.maximum(z-b-.5,0))))
    return road


# Keep the original school-side boundary (including the adjoining native soil)
# as a shared row, except at the gate itself where the floor is trimmed flush.
bank0=GLB(A/'SchoolBanks.glb');old=local(bank0.read('SchoolBank-col'))
border=old[np.isclose(old[:,2],20.)];border=border[border[:,0].argsort()]
assert np.max(np.diff(border[:,0]))<.52 and len(border)>142
def edge_at(x):
    y=np.interp(x,border[:,0],border[:,1])
    y=np.where((x<border[0,0])|(x>border[-1,0]),original(x,np.full_like(x,20.)),y)
    y=mix(y,.008,smooth(-14.38,-14.12,x)*smooth(36.22,35.5,x))
    return y

def field(x,z):
    dr=rim(x,z); eb=original(x,z)
    fac=fore(x,z);contact=depth(x,z)
    rd=approach_lines(x,z)
    band=1.-smooth(.40,3.22,rd*-1)
    # Replace old hairpin terracing with a rolling wooded bank. The same height
    # function is evaluated under asphalt, soil and the bevels at the wall foot.
    humm=.41*np.cos(x*.76+z*.44)+.23*np.cos(1.02*z-x*.42)+.29*np.cos(.61*x-.71*z)
    rho=.51*np.cos(x*.48+z*.18)+.42*np.sin(.185*x-.23*z)+.35*np.cos(.227*z+.18*x)
    center=shoulder(x); h1=feeder(x)
    high=.008+(1.22+rho)*transition((z-20.)/9.)
    low=high+(h1-high)*transition((z-23.)/(center-23.),.40,.18)
    deep=transition((z-center)/np.maximum(10.,np.interp(x,rc[:,0],rc[:,2])-center-1.35),.15,.2)
    deep_y=mix(h1,eb,deep)
    forest=mix(low,deep_y,smooth(center-1.1,center+.17,z))
    forest+=humm*smooth(21.,24.,z)*(1.-band)
    # Blend to a broad rooted shoulder immediately beside the rising lane.
    near=1.-smooth(1.54,5.7,abs(z-center))
    forest=mix(forest,h1,near)
    built=district(x,z)
    # For x < -44.15 the swimming platform's west wall continues to the gym.
    # Its foot stays buried throughout (including just beyond the lower turn).
    f=smooth(-41.6,-44.8,x)*smooth(31.48,24.2,z)
    built=mix(built,np.maximum(-6.425,fore(x,np.full_like(z,31.6))),f)
    town=smooth(-10.1,-17.2,x)
    town=np.maximum(town,(1.-smooth(.07,3.9,-rd))*smooth(-2.55,-8.55,x)*smooth(36.,32.5,z))
    town=np.maximum(town,smooth(-.65,-8.8,x)*smooth(40.5,32.8,z))
    town=np.maximum(town,smooth(-10.5,-14.8,x)*smooth(50.9,45.2,z))
    raw=mix(forest,built,town)
    # Make the hidden feeder and the cross streets continuous where they join.
    raw=mix(raw,h1,smooth(-21.49,-20.91,x)*(1.-smooth(1.19,4.17,abs(z-center))))
    raw=mix(raw,district(x,z),(1.-smooth(1.25,3.3,abs(z-mid_z(x))))*smooth(-12.7,-15.5,x))
    # Gentle contouring off the paths, never under the gate or beside the wall.
    raw+=.173*humm*smooth(33.6,36.21,z)*(1.-band)*town
    # Recover intact turf between the gate and the woods, instead of the cut
    # edges of an excessively wide landing. Roll the soil into the pavement.
    isolate=(1.-smooth(0.,1.26,-main_margin(x,z)))*smooth(35.47,33.48,z)
    raw=mix(raw,fac,isolate)
    raw=mix(raw,fac,smooth(-13.6,-14.3,x)*smooth(33.,30.,z)*smooth(-45.72,-44.37,x))
    # Keep every driveway just below the plinth lip. Blend under the footprint,
    # not across any through lane. Rear corners meet real, non-floating stone.
    for i,(a,b,w,d,yaw,_,_,_) in enumerate(lots):
        theta=np.deg2rad(yaw)
        u=(x-a)*np.cos(theta)+(z-b)*np.sin(theta)
        v=-(x-a)*np.sin(theta)+(z-b)*np.cos(theta)
        edge=np.maximum(abs(u)-.5*w,abs(v)-.5*d)
        influence=(1.-smooth(.26,.63,edge))*(1.-smooth(-.50,-.04,rd))
        # Street-side lip is graded to the actual approach of that doorway.
        xx,zz=doors[i];level=district(xx,zz)
        raw=mix(raw,level+.008,influence)
    # Soft ledge down to the pre-existing island. Clear the ring even at the
    # narrow spur. North of the water-facing homes it is a dressed rock bank.
    far=smooth(3.16,8.3,dr)
    far=mix(far,smooth(2.94,5.45,dr),smooth(-24.,-36.,x)*smooth(52.,56.,z))
    far*=smooth(-67.75,-63.35,x)*smooth(49.7,44.,x)
    # Hinge between the old ring and the new lane: existing ring has priority.
    blend=1.-smooth(1.63,4.67,abs(z-center))
    far=mix(far,smooth(3.04,5.10,dr),blend*smooth(-3.,29.,x)*smooth(48.,45.,x))
    y=mix(eb,raw,far)
    # Bank closure over the old aperture is independent of planting or camera.
    y-=.086*(1.-smooth(.0,.34,far))
    y+=.038*blend*(1.-smooth(1.92,4.24,dr))*smooth(.23,1.92,dr)*smooth(28.,35.,x)
    # Extend the edge of the authentic ring just far enough to join the path.
    at_join=blend*(1.-smooth(1.45,4.78,dr))*smooth(36.,40.,x)
    y=mix(y,eb+.036*smooth(.42,1.96,dr)-.065*(1.-smooth(0.,.62,dr)),at_join)
    # No gradient discontinuity at the top of the gate. The court and its
    # former proxy are trimmed to this exact z=20 rail, not buried under it.
    edge=edge_at(x)
    t=transition((z-20.)/5.9)
    s0=smooth(-13.8,-14.4,x)*smooth(-38.0,-43.95,x)+smooth(33.8,36.25,x)
    t=mix(smooth(20.,20.43,z),t,np.clip(s0,0.,1.))
    y=mix(edge,y,t)
    # Continue the planted strip along the far (gym) return of the pool.
    # It is not a continuation of the lane. The old bank interpolated back
    # up to a hump here, then down again; carry its sill steadily down too.
    ret_start=edge_at(np.clip(x,-46.,-44.5))
    ret_end=fore(np.clip(x,-48.,-43.85),np.full_like(z,31.60))
    ret=mix(ret_start,ret_end,transition((z-20.)/9.6,.19,.15))
    side_join=mix(smooth(20.,25.61,z),smooth(20.,20.86,z),smooth(-46.55,-46.,x))
    ret=mix(edge,ret,side_join)
    y=mix(y,ret,smooth(-43.85,-44.49,x)*smooth(-48.6,-46.,x)*smooth(29.68,28.72,z))
    # A narrow dish gives the wet-weather toe its real grade without adding a
    # second floor or an independent collision ribbon. Finish remains continuous.
    valid=smooth(20.5,22.0,z)*smooth(-45.5,-44.45,x)
    y-=.014*np.exp(-((contact-.185)/.123)**2)*valid
    # Keep the native off-road soil in control at the buried outer boundary.
    rd=np.minimum(rd,dr-.33)
    rd=np.minimum(rd,47.-x)
    rd=np.minimum(rd,x+62.94)
    return y,rd,contact,far,at_join

# Every point on and beside the lane belongs to the same indexed triangle
# network. UV0 encodes edge and wall distances (metres), not a decal image.
gx=np.unique(np.round(np.r_[np.arange(-68.,-45.,.25),np.arange(-45.,-20.,.25),np.arange(-20.,-4.,.125),np.arange(-4.,50.01,.5),-14.18,-17.2,-44.15,border[:,0]],6))
gz=np.unique(np.round(np.r_[np.arange(20.,34.,.125),np.arange(34.,54.,.25),np.arange(54.,69.01,.5),25.72,28.55],6))
X,Z=np.meshgrid(gx,gz,indexing='ij')
Y,RD,DC,mask,onrim=field(X,Z)
fac=grid_faces(X.shape)
usable=(mask>.00001)|((onrim>.001)&(rim(X,Z)>-.18))|((Z<21.)&(X>=border[0,0])&(X<=border[-1,0]))
fac=fac[usable.ravel()[fac].any(axis=1)]
col=np.array([.156,.287,.075])*(1.+.128*np.sin(X*.65+Z*.68)+.102*np.sin(Z*1.36-X*.23))[:,:,None]
terrain=Meshes()
terrain.add('GateRoad-col',np.stack((X,Y,Z),axis=2),fac,col,np.stack([RD.clip(-5.,5.),DC.clip(-4.,5.)],axis=2))
terrain.doc['asset']['generator']='Single surface: school to lower village / one gate / ground + collision'
terrain.save(O/'CampusEntryGround.glb')
def at(x,z):return sample_field(Y,gx,gz,x,z)
def y0(x,z):return float(at(x,z))
def onpath(p):
    r=np.array(p);return np.c_[r[:,0],at(r[:,0],r[:,1]),r[:,1]]

def cutbank(k,v,f,data):
    if k=='SchoolClimb-col':return False
    if k!='SchoolBank-col':return
    p=local(v)
    stripe=np.isclose(p[:,2],20.)
    v[stripe,1]=edge_at(p[stripe,0])+C[1]
    return (p[f][:,:,2].max(1)<=20.0001)
repair('SchoolBanks',cutbank)
def remove_old_ground():
    # IslandGround itself used to intersect the top street, up to metres above
    # the requested grade. Remove just its superseded triangles, render AND
    # collision. Keep the complete surveyed vertex lattice for shoreline tools;
    # ALL road, coast, lake, harbour and stair arrays are binary-identical.
    g=GLB(A/'ground.glb'); key='IslandGround-col'
    x,y,z=local(g.read(key)).T;ix=g.read(key,'indices')
    safe=(x>=-63.01)&(x<=42.01)&(z>=19.999)&(z<64.01)&(rim(x,z)>5.9)
    # Keep a broad swath of the old base wherever it is already below the
    # replacement. Cut just the exposed local crossing with a one-cell margin.
    n=(safe[ix]).all(axis=1)
    delta=sample_field(Y,gx,gz,x,z)-y
    risk=safe&(delta<.28)
    include=risk.copy()
    include[ix[risk[ix].any(axis=1)].ravel()]=True
    dropped=n&include[ix].any(axis=1)
    assert not ((rim(x[ix[dropped]],z[ix[dropped]])<5.88).any())
    at=g.meshes[key]['indices'];a=g.doc['accessors'][at]
    b=g.doc['bufferViews'][a['bufferView']]
    assert a['componentType']==5125 and b['byteLength']==ix.nbytes
    buf=ix[~dropped].copy().tobytes()
    cut=b['byteLength']-len(buf);start=b['byteOffset']
    assert cut>0 and cut%12==0
    binchunk=g.raw[g.bin:g.bin+start]+buf+g.raw[g.bin+start+ix.nbytes:]
    a['count']=len(buf)//4;b['byteLength']=len(buf)
    for view in g.doc['bufferViews']:
        if view.get('byteOffset',0)>start:view['byteOffset']-=cut
    g.doc['buffers'][0]['byteLength']-=cut
    s=json.dumps(g.doc,separators=(',',':')).encode();s+=b' '*(-len(s)%4)
    (O/'ground.glb').write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(s)+len(binchunk),len(s),b'JSON')+s+struct.pack('<I4s',len(binchunk),b'BIN\0')+binchunk)
    output=GLB(O/'ground.glb')
    g=GLB(A/'ground.glb');ix=g.read(key,'indices')
    assert np.array_equal(output.read(key),g.read(key))
    assert np.array_equal(output.read(key,'indices'),ix[~dropped])
    for m in g.meshes:
        if m!=key:
            for what in ('POSITION','indices'):assert np.array_equal(output.read(m,what),g.read(m,what))
    print('Seam cut: removed',int(dropped.sum()),'embedded IslandGround faces, remaining island and ring unchanged')
remove_old_ground()

def cutgate(k,v,f,data):
    if k in ('RetainingStone','PoolOuterSupport-colonly','ForestBark'):return False
repair('CampusVerge',cutgate)

def cutapproach(k,v,f,data):
    # The coast-side shortcut in the shop district is independent and stays.
    p=local(v[f]).mean(1);x,y,z=p.T
    if k in ('SchoolSteel','SchoolBlock'):return x>90.
    if k=='HillsideLimits-colonly':
        return ~(((x<80.) & (z<66.)) | ((np.hypot(x+6.59,z-73.72)<.22) | (np.hypot(x+7.39,z-82.46)<.22)))
    if k=='SchoolBark':
        return ~((x>-68.33)&(x<51.6)&(z>20.28)&(z<65.3))
repair('SchoolApproach',cutapproach)
def cutshell(k,v,f,data):
    # Exact old boxes. Edits are limited to the school exterior, matching
    # both decorative geometry and the imported HillsideLimits-colonly proxy.
    x,y,z=v.T
    if k in ('B03Paving','HillsideLimits-colonly'):
        end=np.isclose(z,25.81)&(np.isclose(x,-14.19)|np.isclose(x,35.49))&(np.isclose(y,.008)|np.isclose(y,-.152))
        assert end.sum()==12,(k,end.sum())
        v[end,2]=20.
    if k in ('B03Stone','HillsideLimits-colonly'):
        oldpad=(np.isclose(x,-14.175)|np.isclose(x,-7.01))&(np.isclose(z,24.86)|np.isclose(z,29.81))&(np.isclose(y,-.003)|np.isclose(y,-.324))
        assert oldpad.sum()==24 and oldpad[f].all(1).sum()==12
        return ~oldpad[f].all(1)
    if k in ('B03Wood','B03Green'):
        # The little tree formerly planted on the exposed rectangular slab
        # is now on soil outside the curve, matching its original height.
        t=(z>26.)&(x>-9.8)&(x<-3.43)
        v[t]+=np.array((3.46,y0(-3.34,27.28)-.09,-1.40))
    if k in ('B03Plaster','B03Steel'):
        t=(abs(x+13.84)<.135)&(abs(z-24.81)<.136)
        v[t]+=np.array((.37,y0(-13.47,22.19)-.024,-2.62))
repair('B03_School',cutshell)


# Rebuild the same 14 original houses on the new datum. Their footprint, yaw,
# storeys, windows and doors stay intact. Terrain under the plinth now matches
# the approach, instead of giant vertical piles over the retired switchbacks.
art.ORIGIN=np.zeros(3);art.ROT=np.eye(3);art.groups.clear()
ham.sample=y0;ham.lots.clear();ham.detail.clear()
def seated(g,c,o,size,yaw=0,hit=False):
    # A nine-point survey can miss sloping grade just beyond the face of
    # the plinth. Give each step and footing its actual undercut, not a
    # suspended tread or a thin strip hovering above a grass shoulder.
    if g=='HamStones' and c in ('847e75','adaca6','a19f96'):
        x,y,z=o;w,h,d=size
        s=np.linspace(-.5,.5,max(15,int(max(w,d)/.054)+2))
        a=np.ones_like(s)*.5
        u=np.concatenate((s,s,a,-a))*w
        t=np.concatenate((a,-a,s,s))*d
        low=np.min(at(x+u*cos(yaw)-t*sin(yaw),z+u*sin(yaw)+t*cos(yaw)))
        old=y-h*.5
        bottom=min(old,low-.18)
        if bottom<old-.011:
            print('TOE',c,'XZ',round(x,2),round(z,2),'prior embed',round(low-old,3),'new',round(low-bottom,3))
        height=y+.5*h-bottom
        o=(x,bottom+.5*height,z)
        size=(w,height,d)
    box(g,c,o,size,yaw,hit)
ham.box=seated
for lot in lots:ham.cottage(*lot)
ham.box=box
for x,z,yaw in [(-18.25,34.89,.1),(-30.82,35.48,.14),(-37.82,35.0,.14),
                (-49.35,38.97,.21),(-55.63,38.76,.03),(-54.5,49.26,.08),(-27.1,49.9,.02)]:
    y=y0(x,z)
    box('LaneGardenStone','aca99d',(x,y+.136,z),(1.15,.70,.57),yaw,True)
    box('LaneGardenStone','c7bbac',(x,y+.5,z),(1.23,.081,.65),yaw)
for x,z,t in [(-20.6,34.45,.22),(-21.36,40.61,.13),(-28.65,40.1,.28),(-39.5,39.9,.37),(-52.57,34.3,.21),(-55.59,37.79,.37),(-55.05,48.8,.42),(-58.3,48.8,.45),(-47.99,51.6,.51)]:
    y=y0(x,z)
    box('LaneStones','857963',(x,y+.131,z),(.204,.611,.229),t)
    box('LaneWood','8d694f',(x,y+.46,z),(.309,.092,.326),t)
# The coast-side poles are not old road furniture. Keep their function and
# direction, placing their feet on the actual regraded embankment.
def pole(x,z,y,h,r=.096,bands=False):
    group='LaneSteel';base=y-.40;cy=y+h
    tube(group,'b2ada5',(x,base,z),(x,cy,z),r,10,r*.69)
    tube('HillsideLimits-colonly','000000',(x,base,z),(x,y+2.62,z),r,8,r*.88)
    if bands:
        tube(group,'444139',(x,y+.18,z),(x,y+1.17,z),r+.009,16,r+.007)
        for j in range(8):
            a=j*pi/4
            u=x+(r+.009)*cos(a);v=z+(r+.009)*sin(a)
            beam(group,'e8b648',(u,y+.265,v),(u,y+1.09,v),.044,.024)
    for dy in [.3,1.27]:
        l=.717 if dy==.3 else .368
        beam(group,'8a8880',(x-l,cy-dy,z),(x+l,cy-dy,z),.079,.066)
        for dx in (-l*.88,l*.88):tube(group,'dfdfdc',(x+dx,cy-dy,z),(x+dx,cy-dy+.159,z),.031,7,.035)
    return np.array([x,cy-.13,z])
def wires(items):
    for a,b in zip(items[:-1],items[1:]):
        for side in (-1.,1.):
            seg=np.linspace(a,b,11);seg[:,0]+=.633*side
            seg[:,1]-=min(.49,np.linalg.norm(b-a)*.025)*np.sin(np.linspace(0.,pi,len(seg)))
            for u,v in zip(seg,seg[1:]):beam('LaneSteel','676762',tuple(u),tuple(v),.015)
coast=[]
for x,z,h,r,bands in [(-9.41,34.51,7.61,.121,True),(-14.86,40.81,8.15,.091,False),
                       (-13.94,54.54,9.11,.089,False),(-6.59,73.72,7.38,.096,False),(-7.39,82.46,6.88,.094,False)]:
    y=y0(x,z) if z<66. else float(original(x,z))
    coast.append(pole(x,z,y,h,r,bands))
wires(coast)
row=[]
for x,z,h in [(-28.65,34.86,5.55),(-39.08,34.35,5.66),(-49.32,33.5,5.52)]:
    row.append(pole(x,z,y0(x,z),h))
wires(row)
# Dense woodland replaces the retired cut. Trees stand on actual ground;
# leaf radii, trunks and rocks are excluded from the entire road width.
R=random.Random(2026122450);crowns=[]
def puff(x,y,z,r,sy=.84):
    crowns.append([*world([x,y,z]),r,r*sy,r*.932])
def plant(x,z,h):
    y=y0(x,z)
    k=R.uniform(-pi,pi);a=np.array([x,y-.44,z]);b=np.array([x+.031*h*cos(k),y+.62*h,z+.041*h*sin(k)])
    r=.022*h
    tube('ForestBark','655443',a,b,r,8,.395*r)
    for j in range(7):
        t=j*2.39997+k;arm=h*R.uniform(.118,.272)*(1.-.54*j/7.)
        v=b+np.array([arm*cos(t),(.04+.042*j+R.uniform(-.049,.047))*h,arm*sin(t)])
        tube('ForestBark','766149',lerp(a,b,.586+j*.06),v,r*.48,6,r*.174)
        rr=R.uniform(.151,.246)*h
        puff(*v,rr,R.uniform(.55,.85))
        if j%2==0:
            v+=np.array([rr*.61*cos(t+.44),rr*.31,.63*rr*sin(t+.44)])
            puff(*v,rr*.696,.701)
    puff(*list(b+[0,.36*h,0]),.20*h,.78)
def bushes(x,z,h):
    y=y0(x,z)
    for j in range(4):
        a=R.uniform(0.,2*pi);s=h*R.uniform(.1,.53);d=h*R.uniform(.54,.944)
        puff(x+s*cos(a),y+d*R.uniform(.33,.77),z+s*sin(a),d,R.uniform(.55,.826))
def edge_dist(x,z):return float(sample_field(RD,gx,gz,x,z))
def valid(x,z):
    if not (-66.4<x<46.7 and 20.58<z<64.8):return False
    if float(rim(x,z))<4.2:return False
    if not (x<-44.95 or x>-14.12 or z>29.28):return False
    if any(abs(x-u)<hx+.51 and abs(z-v)<hz+.55 for u,v,hx,hz,_ in ham.lots):return False
    if -16.8<x<-7.75 and z<39.4:return False
    if x< -15.0 and z<33.6 and x>-46.85:return False
    return True
def safeplant(x,z,h):
    if not valid(x,z):return
    d=-edge_dist(x,z)
    if d<.39:return
    # Beyond the chamfered wall the gate lookout is kept open down to the
    # roofs and sea. Foliage may overhang high above the path, not at eye.
    if z>32 and -22.6-.16*(z-32)<x<-7.5+.07*(z-32):
        h=min(h,max(.4,-.235*(z-32.)-y0(x,z)))
    # A low coastal canopy along the exposed school boundary, taller trees
    # down the embankment: keep the clock and long building above the crown.
    if x> -6.20 and z<43.:
        ceiling=4.29+.337*(z-20.)+.048*(x+1.8)+.29*sin(x*.773-z*1.092)
        h=min(h,max(2.39,(ceiling-y0(x,z))/1.156))
    if d>1.21 and h>2.31:
        plant(x,z,h)
    elif d>.64:
        bushes(x,z,min(.69*d,R.uniform(.57,1.29),h))
# Stagger the opening beside the gate, with an unbroken summer-green bank.
for a,b,h in [(-2.65,24.8,5.53),(-3.42,29.91,5.06),(-4.43,31.8,4.1),(-5.77,34.0,4.37),
              (-4.7,35.32,6.72),(-2.1,34.2,7.18),(-1.8,28.71,8.05),(1.1,27.36,10.84),
              (2.8,32.8,8.45),(-.39,38.1,9.44),(-5.54,38.14,6.02),(-7.0,36.87,4.19)]:
    safeplant(a,b,h)
for i,z in enumerate(np.arange(23.14,63.1,2.76)):
    for j,x in enumerate(np.arange(-7.55,46.24,2.71)):
        a=x+R.uniform(-.85,.85)+.87*(i%2);b=z+R.uniform(-.76,.72)
        if a<-3 and b<30:continue
        h=R.uniform(4.51,8.33)+(2.56 if a>1 and b<37.3 else 0.)
        safeplant(a,b,h if R.random()>.19 else R.uniform(.45,1.46))
for x in np.arange(-7.77,38.32,1.49):
    for z in np.arange(23.1,40.,1.6):
        a=x+R.uniform(-.57,.57); b=z+R.uniform(-.54,.58)
        if a< -5.6 and b<32:continue
        d=-edge_dist(a,b)
        if valid(a,b) and d>.56 and R.random()>.19:
            bushes(a,b,min(d*.565,R.uniform(.67,1.93)))
for x in np.arange(-65.,-45.,2.83):
    for z in np.arange(23.5,30.2,2.4):safeplant(x+R.uniform(-.5,.5),z+R.uniform(-.5,.5),R.uniform(3.5,7.76))
for x in np.arange(-61.,-6.8,2.6):
    for z in np.arange(34.8,64.,2.9):
        a=x+R.uniform(-.6,.56);b=z+R.uniform(-.6,.57)
        h=R.uniform(2.66,5.31) if (b>53 or a> -16) and R.random()>.49 else R.uniform(.34,1.23)
        safeplant(a,b,h)
# Rooted planting in the gap between the gate approach and the first
# setback; no crowns clipping the roadway or breaking through the wall.
for a,b,h in [(-16.03,35.84,3.77),(-13.35,36.15,3.42),(-11.44,35.80,2.82),(-9.69,36.20,2.54)]:
    plant(a,b,h)
for a,b,h in [(-16.88,34.78,.95),(-15.43,34.85,.94),(-14.02,34.94,1.24),(-12.63,34.77,.86),(-11.94,34.78,1.0),(-10.88,34.95,.94),(-9.42,34.67,.41)]:
    bushes(a,b,h)
# Remove old sprays in the replaced region *by extent*, not centroid alone.
other=[]
for q in read('school_green'):
    x,y,z=local(q[:3]);r=max(q[3:])*1.37
    if -68.3<x<51.7 and 20.28<z<65.3:continue
    if -46.88-r<x<-4.59+r and 21.-r<z<34.3+r:continue
    other.append(q)
dump('school_green',other)
dump('campus_crowns',np.asarray(crowns).round(4).tolist())
out=Meshes()
for key,(v,n,c,i) in art.groups.items():
    if not i:continue
    group={'HamRidges':'HamRoof','HamHomes':'HamWood'}.get(key,key)
    if key=='HamRidges':c=np.array(c)*np.array([.65,.72,.82])
    out.add(group,np.asarray(v),np.asarray(i).reshape(-1,3),np.asarray(c))
out.save(O/'LowerPoolLane.glb')


# One route is shared by physical walking tests, the G arrow, map and starts.
# Stop at the outside handle. Do not append a legacy spur beyond that point.
p0=np.array([[-8.35,20.],[-8.35,21.68],[-8.35,23.6]])
arc=np.array([[-15.82+7.47*math.cos(t),23.6+7.55*math.sin(t)] for t in np.linspace(.0,pi/2.,24)[1:]])
prefix=np.vstack((p0,arc,[-19.3874,31.19]))
upperway=np.vstack((prefix,[-24.1,31.20],[-29.26,31.18],[-37.04,31.22],[-41.21,31.24],curve,[-43.15,float(mid_z(-43.15))]))
def sample_route(xz,step=.63):
    a=np.asarray(xz,float);a=a[np.r_[True,np.linalg.norm(np.diff(a,axis=0),axis=1)>.0001]]
    p=profile(np.c_[a[:,0],np.zeros(len(a)),a[:,1]],step)[1]
    return onpath(p[:,::2])
cross=np.vstack([alleyside,[-21.5,43.05],rback[1:]])
feed=np.array([[x,shoulder(x)] for x in np.linspace(-21.57,join[0],148)])
path_to_coast=np.vstack((prefix[1:],[-24.10,31.20],cross,feed[1:]))
hill=sample_route(path_to_coast[::-1],.72)
hill[0]=join
ring_i=np.argmin(np.linalg.norm(ring-join,axis=1))
inter=np.argmin(np.linalg.norm(full-np.array([38.,-22.2,50.]),axis=1))
inter_i=np.argmin(np.linalg.norm(ring-full[inter],axis=1))
assert np.linalg.norm(ring[inter_i]-full[inter])<1.6 and inter_i>ring_i
to_ring=np.concatenate((full[:inter],ring[inter_i:ring_i:-1]))
allway=np.concatenate((to_ring,hill));assert np.max(np.diff(cum(allway)))<3.1
home=onpath(doors);toward=sample_route(np.vstack((prefix,doors[0])))
side=sample_route(upperway)
ramp=sample_route(prefix,.09)
nearby=[side, onpath([[u,mid_z(u)] for u in np.linspace(-60.7,-16.26,42)]),
        onpath([[u,rear_z(u)] for u in np.linspace(-43.,-21.57,20)]),onpath([[-44.05,31.6],[-61.60,31.6]])]
def vecstr(a):return 'Vector3('+', '.join(f'{v:.5f}' for v in a)+')'
starts={
    'schoolgate':(-13.20,22.57,[-17.4,15.99-26.4,94.],35.),
    'pooldescent':(-11.264968,29.468056,[-30.40,-4.21,31.67],65.),
    'lowerlane':(-43.15,41.6,[-24.1,-4.73,43.12],64.)}
main=(B/'scripts/main_island.gd').read_text().splitlines()
for i,t in enumerate(main):
    for k,(x,z,q,f) in starts.items():
        if t.startswith('\t"'+k+'": ['):
            a=world([x,y0(x,z)+.026,z]); b=world(q)
            main[i]='\t"'+k+'": ['+vecstr(a)+','+vecstr(b)+f',{f:.3f}],'
            if k=='schoolgate':oldgrade['gate_look']=[rows(a),rows(b),f]
            print(k,'feet',a,'target',b)
(D/'scripts/main_island.gd').write_text('\n'.join(main)+'\n')
gateside=rows(onpath([[-11.265,29.468]]))[0]
homelegs=[]
for j,(x,z) in enumerate(doors):homelegs.append(rows(onpath([[x,(31.58 if j<5 else mid_z(x) if j<11 else rear_z(x))],[x,z]])))
village=[-43.15,y0(-43.15,41.6),41.6]
dump('lower_lane',dict(route=rows(toward),side=rows(side),fork=gateside,foot=rows(onpath([[-44.31,31.56]]))[0],
    homes=rows(home),paths=[rows(p) for p in nearby]+homelegs,village=village,
    plot_details=ham.detail,design='Single grade out of the gate. Right follows the pool. Exact lengths, village plots and lower approach are designed connections, not surveyed locations.'))
oldgrade.update(climb=rows(world(hill)),route=rows(world(allway)),summit=rows(world(hill[-1])),
    interpretation='Only the gate-right descent adjoins the gate. Short pool route, house footprints and lower lane to the existing ring are authored interpolation.')
dump('school_grade',oldgrade)
for key,path in [('school right descent',ramp),('first doorstep',toward),('village foot',side),('ring connector',hill),('shop to gate',allway)]:
    s=cum(path); dy=np.diff(path[:,1])
    rate=dy/np.diff(s)
    k=np.argmax(abs(rate))
    print('GRADE',key,'length',round(s[-1],3),'fall',round(path[0,1]-path[-1,1],3),
        'grade',round(min(rate),4),round(max(rate),4),'critical',np.round(path[k:k+2],3).tolist())
print('homes',len(ham.detail),'wall sample',rows(onpath([[-14.1,24.88],[-16.88,28.8],[-19.,29.2],[-29.,29.4],[-39.,29.57],[-44.,29.68]])))
assert np.max(np.diff(ramp[:,1]))<.0005
print('0 remaining old SchoolClimb primitives / continuous forecourt and residential grade')


