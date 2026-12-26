"""A pedestrian circuit with gaps in the hardscape at the cape. Run from the
candidate with the original, untouched CampusRebuild project path as argv[1].
Source coordinates are authored in metres; nothing samples outside media.
"""
from seawall_route import *
from build_lane_grade import Meshes,grid_faces
from ground_sampler import GLB
import sys,struct,random
OLD=Path(sys.argv[1])/'assets/village' if len(sys.argv)>1 else None
OUT=Path('assets/village')
def open_cut():
    # Only the CLOSED west return across the old quay, visual and collision.
    # Both posts along the seaward railing and the ship berth stay in place.
    g=GLB(OLD/'LaneLower.glb')
    for name in ('TerminalRopes','SeasideGuards-colonly'):
        i=g.read(name,'indices'); v=g.read(name)[i]
        lo=v.min(1);hi=v.max(1)
        cross=(lo[:,0]>-587.96)&(hi[:,0]<-587.54)&(lo[:,2]>-340.51)&(hi[:,2]<-336.7)
        assert cross.sum()>0, name
        keep=i[~cross].copy()
        i[:len(keep)]=keep
        acc=g.doc['accessors'][g.meshes[name]['indices']]
        acc['count']=keep.size
        if 'min' in acc:acc['min']=[int(keep.min())];acc['max']=[int(keep.max())]
        print('west junction',name,int(cross.sum()),'faces retired')
    data=json.dumps(g.doc,separators=(',',':')).encode()
    data+=b' '*((-len(data))%4)
    blob=g.raw[g.bin-8:]
    head=struct.pack('<4sIII4s',b'glTF',2,len(data)+len(blob)+20,len(data),b'JSON')
    (OUT/'LaneLower.glb').write_bytes(head+data+blob)
def retie():
    # A guard continuing through the new bend is a real obstruction even
    # though older versions hid most of its height under the new surface.
    # Remove ONLY its terminal two spans and their collision, not the shop.
    for label,names in [('ShopRoute',['ShopGuard','HillsideLimits-colonly'])]:
        g=GLB(OLD/(label+'.glb'))
        for name in names:
            i=g.read(name,'indices')
            v=g.read(name)[i]
            mask=(v[:,:,0].max(1)>-474.42)&(v[:,:,2].max(1)<-339.53)&(v[:,:,1].max(1)<2.69)
            assert 0<mask.sum()<len(i),(label,name)
            keep=i[~mask].copy()
            i[:len(keep)]=keep
            acc=g.doc['accessors'][g.meshes[name]['indices']]
            acc['count']=keep.size
            if 'min' in acc:acc['min']=[int(keep.min())];acc['max']=[int(keep.max())]
            print('retie',label,name,int(mask.sum()))
        data=json.dumps(g.doc,separators=(',',':')).encode()
        data+=b' '*((-len(data))%4)
        blob=g.raw[g.bin-8:]
        head=struct.pack('<4sIII4s',b'glTF',2,len(data)+len(blob)+20,len(data),b'JSON')
        (OUT/(label+'.glb')).write_bytes(head+data+blob)
def xyz(v,y):
    return np.stack((v[...,0],y,v[...,1]),-1)
def matrix(m,g,v,pig,uv=None,up=False,reverse=False,mask=None):
    shape=v.shape[:2];cells=grid_faces(shape)
    if mask is not None:cells=cells[mask[(cells.min(1)//shape[1])]]
    if reverse:cells=cells[:,::-1]
    a,b,c=v.reshape(-1,3)[cells].transpose(1,0,2);normals=np.cross(b-a,c-a)
    if up:
        assert normals[:,1].min()>-1.e-6,(g,'fold',normals[:,1].min(),a[np.argmin(normals[:,1])])
    valid=(np.linalg.norm(normals,axis=1)>.00001)
    cols=np.zeros_like(v)+pig
    m.add(g,v,cells[valid],cols,uv)
def trim_mask(a):
    return (a.s>=a.trim[0])&(a.s<=a.s[-1]-a.trim[1])
def rail_markers(a):
    if a.branch or a.native:return np.array([])
    length=a.s[-1]-sum(a.trim)
    n=max(1,int(round(length/4.96)))
    return np.linspace(a.trim[0],a.s[-1]-a.trim[1],n+1)
def apron_width(a,sign=1):
    # A secondary slope to the existing cut. Limit turning offsets by local
    # radius so the grass never folds over itself on an acute headland.
    k=a.k*sign
    peaks=k.copy()
    for j in range(1,6):
        peaks[j:]=np.maximum(peaks[j:],k[:-j]*(1-j*.105))
        peaks[:-j]=np.maximum(peaks[:-j],k[j:]*(1-j*.105))
    limit=np.clip(.74/np.maximum(peaks,.008),a.half+.31,7.8)
    base=4.97+.48*np.cos(a.s*.133+.128*a.q[:,0])
    if a.branch:base=np.full_like(k,a.half+.87)
    if a.key=='pierout':base=np.minimum(base,3.13)
    width=np.minimum(limit,base)
    width=np.minimum(width,smooth(width,2,'edge'))
    return a.half+(width-a.half)*(.185+.815*ease(np.minimum(a.s,a.s[-1]-a.s)/3.4))
def support_axis(a):
    q=a.q.copy()
    # The fishing landing is a pre-existing, nonuniform 3.4 m body.
    # Two shoulder ends stopped 13.5 cm short, revealing a green strip
    # at either end. Seat the two stone corners without invading the
    # shell strip. The changing landward profile is handled separately.
    if a.key in ('shopcut','northbay'):
        tangent=np.array([.9288,.3705])
        if a.key=='shopcut':q[-1]+=.131*tangent
        else:q[0]-=.131*tangent
    return q

def fit_fishing_sill(a,q):
    # Surveyed left/right plan profile of the original ShellTrack mesh.
    # A straight overrun put the side strips beneath the curved taper.
    # Stop within a centimetre of that edge from the outside on each side.
    if a.key not in ('shopcut','northbay'):return
    left=a.key=='shopcut'
    tangent=np.array([.9288,.3705])
    row=q[-1 if left else 0]
    local=row+np.array([252.,292.])
    s=local@tangent
    v=local@np.array([-.3705,.9288])
    if left:
        limit=-np.interp(v,[0.,1.14,1.39,1.74,2.29,2.54,2.78,3.13,3.45],
                            [1.704,1.704,1.702,1.678,1.656,1.641,1.667,1.70,1.655])
    else:
        limit=np.interp(v,[0.,1.11,1.52,1.81,2.05,2.42,2.70,2.93,3.16,3.42],
                          [1.704,1.704,1.684,1.660,1.633,1.59,1.539,1.472,1.454,1.498])
    limit=np.where(v>1.,limit,s)
    row+=(limit-s)[:,None]*tangent[None,:]/np.dot(tangent,tangent)

def cope(a,q,u,h):
    # Between the station samples, two high points on the dense native
    # triangulation breached the inside lip by 13–15 cm. Grade the inner
    # half of the crossfall around those exact high points. Do not lift
    # the seaward side, the railing, or the camber across the central path.
    corrections={
        'shopcut':[(-471.49,-337.31,.049,1.22,1.85)],
        'northbay':[(-240.,-297.921,.183,1.13,3.91)],
        'outlook':[(26.,153.953,.156,1.07,3.31),(32.92,150.,.16,1.07,3.31)],
        'wharfwest':[(-114.,296.483,.022,.94,1.11)]}
    for x,z,dh,pad,soft in corrections.get(a.key,[]):
        d=np.linalg.norm(q-np.array([x,z]),axis=-1)
        across=ease((u+.924)/.921) if a.key=='shopcut' else ease((u+.08)/.99)
        h+=dh*(1.-ease((d-pad)/soft))*across[None,:]

def road(m,a):
    if a.native:return
    # One rendered surface IS the trimesh walk collision (not a floating
    # visual ribbon over the previous beach). Avoid any second z-fighting cap.
    s=a.s
    fwd=support_axis(a);v=a.n
    w=a.half
    u=np.array([-1.,-.921,-.84,-.68,-.43,-.21,0.,.21,.43,.68,.83,.90,.96,1.])
    q=fwd[:,None,:]+v[:,None,:]*(w*u)[None,:,None]
    fit_fishing_sill(a,q)
    survey=field(q)
    h=a.y[:,None]-.011*u[None,:]**2
    if a.key in ('wharfwest',):h+=.024*(1.-ease((s[-1]-s)[:,None]/1.75))
    if a.key=='shopcut':h+=.028*(1.-ease(s[:,None]/2.31))
    h=np.maximum(h,survey+.023)
    if a.key=='pierout':
        h[:2]=a.y[:2,None]+.022
    if a.branch:
        guard=ease((s[-1]-s)/2.5)
        h+=(a.y[-1]+.008-h)*(.139*(1.-guard[:,None]))
    if a.key=='wharfwest':
        # Keep the full crossfall at the woodland threshold, even at the
        # outside corner, then gradually take up the new deck's camber.
        take=(1.-ease(s/3.54))[:,None]
        # Project the first *section*, not the falling cliff to its west.
        # The first implementation let the downhill half dip below the walk.
        h=np.maximum(survey+.022,h*(1.-take)+(survey[:1]+.023)*take)
        a.y[:5]=h[:5,6]
    cope(a,q,u,h)
    h[:,0]+=0.007
    a.deck=h;a.us=u;a.cross=q
    p=xyz(q,h)
    uv=np.stack(np.broadcast_arrays(s[:,None],u[None,:]),-1)
    matrix(m,'Surf_'+a.key+'-col',p,[.47,.435,.36],uv,True)
    if a.branch:return
    # A formed, wet-toe wall under the seaward lip. Undercut the road slightly
    # horizontally below the drip; never overlay its actual wearing surface.
    cap=h[:,0]
    edges= np.array([0.,-.032,-.046,-.008,-.018,-.11,-.16])
    side=fwd[:,None,:]+v[:,None,:]*(edges-w)[None,:,None]
    yy=np.stack((cap,cap-.031,cap-.134,cap-.167,cap-.292,
                 np.minimum(cap-.33,np.full_like(cap,.158)),np.full_like(cap,-1.42)),1)
    if a.key=='culvert':
        # Set the drip tight against the custom terrace flashing in the basin.
        x,z=side[:,0,:].T
        inner=ease((x-42.)/2.)*ease((100.-x)/2.)*ease((z+42.)/3.)
        side+=inner[:,None,None]*(side[:,:1]-side)
    wall_uv=np.stack((np.broadcast_to(np.interp(s,rail_markers(a),np.arange(len(rail_markers(a))))[:,None],yy.shape),cap[:,None]-yy),-1)
    matrix(m,'Form_'+a.key,xyz(side,yy),[.65,.56,.45],wall_uv)
    # Continuous outer collision is intentionally a plane *behind* the actual
    # posts, not their AABBs. The old sand and pier accesses are left open.
    n=trim_mask(a);ac=n[:-1]&n[1:]
    ac|=((s[1:]>a.trim[0]-.088)&(s[:-1]<s[-1]-a.trim[1]+.088))
    mask=ac
    xz=np.repeat((fwd-v*(w-.18))[:,None,:],2,axis=1)
    block=xyz(xz,np.stack([cap-.206,cap+1.084],axis=1))
    matrix(m,'Rail_'+a.key+'-colonly',block,[.4,.4,.4],mask=mask)
    matrix(m,'RailRear_'+a.key+'-colonly',block[:,::-1],[.4,.4,.4],mask=mask)
def verge(m,a,links,sign=1):
    if a.native:return
    w=a.half;d=apron_width(a,sign)
    # Intentionally use the same station on both sides of the interface.
    b=np.array([0.,.073,.222,.386,.616,.789,.907,1.])
    q=support_axis(a)[:,None,:]+sign*a.n[:,None,:]*(w+(d[:,None]-w)*b[None,:])[:,:,None]
    fit_fishing_sill(a,q)
    surf=field(q)
    old=np.maximum(surf,-1.46)
    start=a.deck[:,(-1 if sign==1 else 0)]
    high=np.maximum(start[:,None]-.015,old)
    t=(1.-ease((b-.08)/.92))
    hump=np.sin(b*pi)*np.clip((d[:,None]-w)/2.85,0,1.)
    peak=.374+.276*np.sin(.15*a.s)+.148*np.cos(.239*a.s+.171*a.q[:,1])
    if a.branch:peak*=.03
    y=start[:,None]*t+old*(1.-t)+peak[:,None]*hump-.139*ease((b-.72)/.28)
    y[:,0]=start
    blend=ease(np.minimum(a.s,a.s[-1]-a.s)/6.)
    y=old+(y-old)*np.maximum(1.-ease(b/.43),blend[:,None])
    # Seats for the three branch openings, rounded gently into the shoulders.
    for leg in links:
        if a.branch or leg.ref is not a:continue
        ds=np.abs(a.s-leg.saddle)
        strength=1.-ease((ds-1.99)/1.62)
        mask=strength>.0
        for i in np.where(mask)[0]:
            for j in range(1,len(b)):
                p=q[i,j]
                k=int(np.argmin(np.linalg.norm(leg.q-p,axis=1)))
                dep=min(1.,np.linalg.norm(p-leg.q[k])*.41)
                y[i,j]+=(min(y[i,j],leg.y[k]-.12-dep*.09)-y[i,j])*strength[i]
    if a.branch:
        # Keep the exact body/fill seam through the three return legs.
        # The old final ground blend lowered the shoulder alongside the
        # deck by up to 2.2 cm and left a thin line of open sky underfoot.
        settle=.17*(1.-ease((a.s[-1]-a.s)/2.6))[:,None]*ease(b/.367)[None,:]
        y+=settle*(np.minimum(y,a.y[-1]-.13)-y)
    if a.key=='culvert':
        # A small tidal opening immediately behind the ferry court. No bank
        # fill or loose plants in the existing boat inlet.
        p=a.s[-1]-a.s
        g=ease((p-3.2)/2.)*(1.-ease((p-12.3)/4.6))
        oldbed=start[:,None]-b[None,:]*3.281
        y+=g[:,None]*(np.minimum(y,oldbed)-y)
    # The backfill must not ride across a side walk at the mouth of a
    # junction. Return to native grade before the shoulder meets the lane.
    if a.key in ('pierout','wharfwest'):
        distance=a.s if a.key=='wharfwest' else a.s[-1]-a.s
        limit={'pierout':12.,'wharfwest':4.5}[a.key]
        mix=(1.-ease((distance-limit)/3.4))[:,None]*ease(b/.295)
        y+=mix*(np.minimum(y,old-.082)-y)
    if a.key=='shopcut':
        # Seat a grassy toe into the vertical bluff. No ledge above the path.
        mix=(1.-ease((a.s-8.)/6.2))[:,None]*ease(b/.542)
        y+=mix*(np.minimum(y,old-.069)-y)
    y[:,0]=start
    uv=np.stack(np.broadcast_arrays(a.s[:,None],b[None,:]),-1)
    matrix(m,('Fill_' if sign==1 else 'Shoulder_')+a.key+'-col',xyz(q,y),[.194,.32,.128],uv,True,sign<0)
    if not a.branch:
        a.rest=d
        a.ys=y;a.bs=b
def shop_return(m,main):
    routes={a.key:a for a in main}
    # Connect the raised seawall to the remaining shop guard. One real
    # two-sided fence, with the identical endpoints used by its cable mesh.
    c=routes['shopcut']
    p=np.array([[-474.755,1.490,-340.633],list(c.point(c.trim[0],-c.half+.181))])
    fence=np.stack([p-[0,.16,0],p+[0,1.02,0]],axis=1)
    for i in [1,-1]:matrix(m,'Join_'+str(1+i)+'-colonly',fence[:,::i],[.4,.4,.4])
def bake():
    main=plan()
    links=connection_plan(main)
    m=Meshes()
    for a in main+links:
        a.trace()
        road(m,a)
        verge(m,a,links)
        if a.branch:verge(m,a,links,-1)
    shop_return(m,main)
    import marina_joins
    bay=next(a for a in main if a.key=='culvert')
    marina_joins.foundation(OLD,OUT,bay,m)
    marina_joins.inlet(m,bay)
    m.save(OUT/'Seawall.glb')
    open_cut()
    retie()
    # Compact waypoint file shared by the map, movement tests and vegetation.
    def info(a):
        b=dict(key=a.key,name=a.name,old=a.native,width=a.w,length=round(float(a.s[-1]),3),points=np.round(a.points,4).tolist())
        if a.branch:b.update(meet=np.round(a.end,4).tolist())
        return b
    routes=dict(loop=[info(a) for a in main],spurs=[info(b) for b in links])
    (OUT/'coast_walk.json').write_text(json.dumps(routes,ensure_ascii=False,separators=(',',':'))+'\n')
    print('total',sum(a.s[-1] for a in main),'added',sum(a.s[-1] for a in main if not a.native))
    return main,links
if __name__=='__main__':bake()
