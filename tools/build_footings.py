"""No substitute building shells: integrate only missing supports, field
landings and a pair of design-only cul-de-sacs on actual ground triangles.
"""
from island_floors import *
from anime_mesh_lib import MeshBuilder
def fishing():
    m=model('FishingTrack')
    g=GLB(DST/'ground.glb')
    v=g.read('IslandGround-col')
    f=grid(v);under=lambda p:sample_field(f,XS,ZS,p[...,0],p[...,2])
    org=np.array([-251.,0.,-248.])
    w=m.read('ShellTrack').reshape(-1,33,3)
    q=w+org
    edge=q[0,::-1].copy()
    r=g.read('IslandRingRoad').reshape(-1,33,3)[:,32]
    r=r[(r[:,0]>-245)&(r[:,0]<-235)&(r[:,2]>-214)&(r[:,2]<-195)]
    r=r[r[:,0].argsort()]
    def dz(x):return np.interp(x,r[:,0],r[:,2])-.025-np.interp(x,edge[:,0],edge[:,2])
    j=np.arange(len(w))[:,None]
    old=under(q)
    q[:,:,2]+=dz(q[0,:,0])[None,:]*sm(26.,0.,j)
    q[:,:,1]+=under(q)-old+.012*sm(8.,0.,j)
    w[:]=q-org
    print('jetty approach gap before',np.round([dz(edge[:,0]).min(),dz(edge[:,0]).max()],3))
    t=m.read('RainGrille')
    p=t+org
    old=under(p)
    sel=p[:,2]>-211
    p[sel,2]+=dz(p[sel,0]);p[sel,1]+=(under(p)-old)[sel]+.018
    t[:]=p-org
    finish(m,['ShellTrack','RainGrille'])
    m=model('C034_ShoreEdge')
    k='EdgesAndSills'
    ix=m.read(k,'indices')
    assert ix[214:612].min()==462 and ix[214:612].max()==1655
    keep=np.concatenate((ix[:214],ix[612:]),axis=0)
    paint=m.read('CastConcrete','COLOR_0')
    points=m.read('CastConcrete')[2403:3108]+[-130.,0.,-225.]
    assert np.allclose(paint[2403:3108],[.217,.232,.236],atol=.001)
    t=sm(3.1,1.35,abs(points[:,0]+115.))[:,None]
    q=np.column_stack((points[:,0],points[:,2]))
    colours=[]
    for x,z in q:
        idx=(abs(v[:,0]-x)<3)&(abs(v[:,2]-z)<3)
        w=1/(.075+(v[idx,0]-x)**2+(v[idx,2]-z)**2)
        colours.append(np.average(g.read('IslandGround-col','COLOR_0')[idx,:3],0,weights=w))
    paint[2403:3108]=(1-t)*np.array(colours)+t*[.372,.303,.197]
    save(m,{m.meshes[k]['indices']:keep.reshape(-1,1),m.meshes['CastConcrete']['attributes']['COLOR_0']:paint},DST/'C034_ShoreEdge.glb')
def make(final=False):
    m=MeshBuilder(seed=5222,col_name='SupportSolids-colonly')
    f=Field(A,TERRAIN) if final else field_for_stage()
    for entry in read(DST/'column_feet.json'):
        m.box('StoneSkirts','817667',entry['p'],entry['size'],yaw=-radians(entry['yaw']),hit=True)
    # Extend physical bark through the lower trunks in the new woodland.
    # Recover both authored cap centroids; no schematic cylinders or walls.
    wood=GLB(A/'KamomeCove.glb').read('TimberWood')
    stems=[]
    for x,z in get(A,'kamome_route_waypoints')['woodland_trunks']:
        selected=np.flatnonzero(abs(np.hypot(wood[:,0]-x,wood[:,2]-z)-.28)<.003)
        caps=[j for j in selected if np.linalg.norm(wood[j:j+7,::2].mean(0)-[x,z])<.0009]
        assert len(caps)==1
        j=caps[0];bottom=wood[j:j+7].mean(0);top=wood[j+7:j+14].mean(0)
        assert abs(np.linalg.norm((top-bottom)[::2])-.65)<.01
        m.tube(None,'808080',bottom,top,.28,7,r2=.095,hit=True)
        stems.append([bottom.tolist(),top.tolist()])
    dump(C/'bark.json',stems)
    # Interior stair faces stitch to the original structure. Exterior only:
    # there is no route or script that teleports through a closed dwelling.
    # The two north-quay side turns have new sloped collision. Remove
    # only their legacy step boxes, which block a walk across a riser edge.
    lane=model('LaneHamlet')
    for k in ('HamStones','HamBounds-colonly'):
        v=lane.read(k)[792:864];v[:,0]=-565.877+.815*(v[:,0]+565.877)
    hkey='HamBounds-colonly'
    ix=lane.read(hkey,'indices')
    mask=(((ix>=192)&(ix<264))|((ix>=792)&(ix<864)))
    assert np.all(mask.all(1)==mask.any(1))
    patch={lane.meshes[hkey]['indices']:ix[~mask.all(1)].reshape(-1,1)}
    for k in ('HamStones',hkey):patch[lane.meshes[k]['attributes']['POSITION']]=lane.read(k)
    save(lane,patch,DST/'LaneHamlet.glb')
    ss={a['id']:a for a in get(A,'settled')}
    stairs=[]
    for h in rows(f,stage=True):
        q=ss[h.id]
        if q['replaced']:continue
        n=q['old_treads']
        u=np.array([-1.,0.,1.])*(.425 if h.id=='La15' else .57)
        d=.48 if h.id=='La15' else .39
        scale=.815 if h.id=='La05' else 1.
        b=.622+.248*n*scale
        lines=[(.101,np.full(3,.2015)),(.604,np.full(3,.2015))]+[(.622+.248*j*scale,np.full(3,.141-.165*j)) for j in range(1,n+1)]+[(b+d,h.profile(u,b+d)+.002)]
        if h.id=='La15':
            lines[2]=(lines[2][0],np.maximum(lines[2][1],lines[-1][1]+.012))
        if h.id in ('La01','La05'):
            # Change direction on the bottom stone in front of the sill,
            # rather than putting a new step through the neighbouring wall.
            lines=[(.101,np.full(3,.2015)),(.512,np.full(3,.2015)),(.841,np.full(3,-.009)),(1.068,np.full(3,-.09)),(b,np.full(3,-.159))]
        pts=np.stack([h.absolute(h.door(u,z,a)) for z,a in lines])
        for a,c in zip(pts,pts[1:]):
            for j in (0,1):
                poly=[a[j],c[j],c[j+1],a[j+1]]
                m.face(m.col_name,'808080',poly)
        axis=pts[:,1].copy()
        axis[0]=h.absolute(h.door(0.,.388,.2015))
        if h.id in ('La01','La05'):
            inner=pts[1:,0].copy()
            outer=np.stack([h.absolute(h.door(-1.62,t,h.profile(-1.62,t)-.038)) for t,_ in lines[1:]])
            for j in range(len(inner)-1):
                q=[inner[j],inner[j+1],outer[j+1],outer[j]]
                if np.cross(q[1]-q[0],q[2]-q[0])[1]<0:q=q[::-1]
                m.face(m.col_name,'808080',q)
            for j in range(3):
                for k in range(3):
                    a=-.57-(j+.5)*.35
                    t1,t2=lines[1+k][0],lines[2+k][0]
                    t=(t1+t2)*.5
                    y=(.5*(lines[1+k][1][0]+lines[2+k][1][0]))*(2.5-j)/3.+(h.profile(a,t)-.038)*(j+.5)/3.
                    m.box('StoneSkirts',m.tint('827d70'),h.absolute(h.door(a,t,y-.195)),(.35,.375,t2-t1),yaw=h.yaw)
            axis=np.stack([axis[0],axis[1],axis[2],inner[1],outer[1]])
        stairs.append({'id':h.id,'up':axis[0].tolist(),'foot':axis[-1].tolist(),'axis':axis.tolist()})
    assert len(stairs)==42
    dump(DST/'threshold_spines.json',stairs)
    # True collision across each rice platform, with a sloped crossing on an
    # already open side. Existing crops and sheds remain exactly where they are.
    holdings=[]
    for x,z,w,d,y,side,run in [(-250,24.5,16,11,4.34,-1,1.63),(-304,-68.5,16,11,7.1099,-1,1.55),(-84,38.5,15,11,11.264,1,1.747),(-68,42.5,13,10,10.452,1,3.74)]:
        top=y+.032
        xf=x+side*w/2
        rear=np.array([xf+side*run,z])
        ylow=min(f(rear+[0,off]) for off in [-.8,0.,.8])-.097
        rate=(top-ylow)/run
        print('rice step',x,'grade',round(rate,3))
        assert rate<.878
        # The path joins an actual gap in the side riser. Leave end
        # walls only outside the tread, never just under the player foot.
        ring=[(x-w*.5,z-d*.5),(x-w*.5,z+d*.5),(x+w*.5,z+d*.5),(x+w*.5,z-d*.5)]
        def add_side(x0,z0,x1,z1):
            m.face(m.col_name,'808080',[(x0,top,z0),(x0,top-3.08,z0),(x1,top-3.08,z1),(x1,top,z1)])
        m.face(m.col_name,'808080',[(a,top,b) for a,b in ring])
        for (u,v),(p,q) in zip(ring,ring[1:]+ring[:1]):
            if abs(u-xf)<.01 and abs(p-xf)<.01:
                add_side(u,v,p,z+np.sign(v-z)*.802)
                add_side(u,z+np.sign(q-z)*.802,p,q)
            else:add_side(u,v,p,q)

        # Solid yaw-aligned elongated prism, keyed a hand's width under the pad.
        start=np.array([xf,top,z])
        end=np.array([rear[0],ylow,z])
        p=[end,start] if side<0 else [start,end]
        v=[(float(q[0]),float(yy),z+off) for off in [-.806,.806] for q,yy in [(p[0],ylow-.24),(p[1],ylow-.24),(p[1],p[1][1]),(p[0],p[0][1])]]
        m.solid('StoneSkirts','877c59',v)
        m.face(m.col_name,'808080',[v[i] for i in (3,7,6,2)])
        holdings.append({'center':[x,top,z],'width':w,'depth':d,'approach':[[rear[0]+.23*side,f(rear+[.23*side,0]),z],[xf,top,z],[x,top,z]]})
    dump(DST/'paddy_entry.json',holdings)
    # Path waypoints are decisions grounded in household locations; they do
    # not claim a particular anime road layout. Use a shared patch of the
    # *native* ground display, with identical diagonals, not a second surface
    # for character collision. Its shader masks a small feathered trail.
    lines=[[(-308,70),(-318,69.4),(-326,68.5),(-331,69.2),(-335,71),(-338.3,73),(-341.8,75.45),(-345,76.25),(-356,76.21),(-367.61,76.2)],
           [(-341.8,75.45),(-339,76.2),(-335.61,76.25)],
           [(-262.94,-14.92),(-257,-15.1),(-252,-15.2),(-244.4,-15.3)]]
    lines.append([(-33.2,31.58),(-33.27,30.24),(-33.54,29.),(-33.19,28.),(-32.72,27.),(-32.16,25.18),(-32.44,23.2),(-32.5,22.72)])
    g=GLB((A if final else DST)/'ground.glb');v=g.read('IslandGround-col');ix=g.read('IslandGround-col','indices')
    x,z=v[:,0],v[:,2]
    q=((x>=-372)&(x<=-303)&(z>=63)&(z<=81))|((x>=-268)&(x<=-240)&(z>=-20)&(z<=-10))
    q|=(x>=-36)&(x<=-29)&(z>=21)&(z<=33)
    ix=ix[q[ix].any(1)]
    for tri in v[ix]:
        m.face('YardTreads','8e7952',tri+[0,.020,0])
    dump(DST/'household_lanes.json',[[[x,f([x,z]),z] for x,z in path] for path in lines])
    shader='''shader_type spatial;
render_mode specular_disabled, diffuse_burley;
varying vec3 w;
float line_dist(vec2 p,vec2 a,vec2 b) {
 vec2 r=b-a;
 return length((p-a)-r*clamp(dot(r,p-a)/dot(r,r),0.0,1.0));}
float hash(vec2 p){
 return fract(11473.3*sin(dot(p,vec2(1.633,16.87))));}
void vertex(){w=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz;}
void fragment(){
 vec2 p=w.xz;
 float d=50.0;
'''
    for path in lines:
        for a,b in zip(path,path[1:]):
            shader+=' d=min(d,line_dist(p,vec2(%.3f,%.3f),vec2(%.3f,%.3f)));\n'%(*a,*b)
    shader+=''' float grain=hash(floor(p*35.))*0.091;
 d+=.076*sin(.79*p.x-.7*p.y)+.052*cos(2.67*p.x+3.7*p.y)+grain;
 if(d>1.05){discard;}
 float band=smoothstep(.4,1.048,d);
 ALBEDO=mix(vec3(.407,.337,.231)-grain*.72,vec3(.211,.342,.102),band);
 ROUGHNESS=.94;
}'''
    (DST/'home_paths.gdshader').write_text(shader)
    m.export(DST/'SettlementSupport.glb')
if __name__=='__main__':make();fishing()
