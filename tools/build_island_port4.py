"""Original Summer Pockets-inspired P0 moving the bay and building a complete 3D ring.

Run from the project directory with Blender:
blender --background --factory-startup --python tools/build_island_port4.py
Requires adjacent self-contained earlier build_island_p0.py and build_island_port2.py,
which supply reference height functions and exact previously accepted stair geometry.
"""
import bpy
import sys
import math
import json
import os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import build_island_p0 as initial
import build_island_port2 as harbor
from build_island_p0 import (curve,segments,smooth,lerp,mix,band,rect_dist,mesh,create_material)
J=(-8,5,6.5)
B=(13,-41,12)
# Internal records [x,z,y]; the JSON emits normal Godot [x,y,z].
RING=[J,(-8.5,20,7.6),(-25,40,8.8),(-51,52,10),(-74,42,10.8),
      (-93,18,13),(-97,-12,15),(-90,-40,14.3),(-74,-65,14.7),
      (-44,-76,16),(-17,-73,14.8),(5,-59,13),B,(12,-24,10),(5,-9,8.5)]
SPUR=[B,(17.3,-43.2,13.45),(22.4,-44.9,15.72),(24.2,-46.05,16.5),(26,-49,16.5)]
CONNECTION=[(-2.06,5.0,6.15),(-4.8,5.0,6.26),J]
COAST=[(12,98),(28,87),(40,77),(44,67),(42,57),(39,46),(42,31),
       (44,24),(40,18),(34,14.8),(31.5,12.2),(34.3,9.2),(35.0,4.2),
       (35.2,-.8),(34.3,-5.4),(35,-10),(39.3,-16),(45.8,-22),(49,-30),
       (51,-38),(50,-45),(47,-55),(43,-66),(35,-78),(15,-95),(-4,-108),
       (-37,-115),(-72,-102),(-104,-81),(-123,-47),(-129,-10),
       (-118,30),(-104,69),(-66,94),(-25,103)]
LIMITS=(-138,66,-123,111)
ground_mat = None
RING_CURVE=curve(RING,7,True)
SPUR_CURVE=curve(SPUR,7,False)
CONNECT_CURVE=curve(CONNECTION,7,False)
BAY_COAST_LOOP=curve(COAST,6,True)
SHORE_SEGS=segments(BAY_COAST_LOOP)
RING_SEGS=segments(RING_CURVE)
SPUR_SEGS=segments(SPUR_CURVE)
CONNECT_SEGS=segments(CONNECT_CURVE)
ROAD_AND_SPUR=RING_SEGS+SPUR_SEGS
LANES=ROAD_AND_SPUR+CONNECT_SEGS
initial.PADS={k:v for k,v in initial.PADS.items() if k!="A01"}
assert set(initial.PADS)=={"A02","A04"}


def ax(z):
    return z-38.0


def az(x):
    return 23.0-x


def ix(z):
    return 23.0-z


def iz(x):
    return x+38.0


def nearest(x,z,segs):
    d2=1e10
    elev=0
    for a,b,dx,dz,inv in segs:
        qx,qz=x-a[0],z-a[1]
        t=max(0.0,min(1.0,(qx*dx+qz*dz)*inv))
        v=(qx-t*dx)**2+(qz-t*dz)**2
        if v<d2:
            d2=v
            elev=lerp(a[2],b[2],t)
    return math.sqrt(d2),elev


def all_lanes(x,z):
    return nearest(x,z,LANES)


initial.road_query=all_lanes


def port_amount(x,z):
    # Hard preservation across accepted local apron and stair corridor, then
    # blend into real stone shoulders either side, not a rectangle in water.
    stair_slot=smooth(-.1,2.20,z)*(1-smooth(7.85,12.5,z))
    landward_start=lerp(6.0,-14.0,stair_slot)
    landward_end=lerp(13.0,-4.45,stair_slot)
    return smooth(landward_start,landward_end,x)*(1-smooth(46,56,x))*smooth(-19,-7.9,z)*(1-smooth(14.9,23.5,z))


def signed_d(x,z,w=None):
    if w is None: w=port_amount(x,z)
    d=harbor.dist_to_shore_segments(x,z,SHORE_SEGS)
    if w<=0: return d
    return lerp(d,harbor.shore_distance(ix(z),iz(x)),w)


def surf(x,z,d=None,w=None):
    if w is None: w=port_amount(x,z)
    if d is None: d=signed_d(x,z,w)
    h,rd,_=initial.surface(x,z,d)
    # Keep surrounding scenic geography; lower only a slim lookout approach,
    # so the view opens over the coast after each wooded curve.
    for cx,cz,y,rx,rz in [(-96.5,-14.5,14.4,11,17),(-60,-77,13.7,20,9),(-57,58,10,18,11)]:
        u=max(0.0,1.0-((x-cx)/rx)**2-((z-cz)/rz)**2)
        h=lerp(h,min(h,y),u*.32*smooth(2.8,7.0,rd))
    if w>0:
        oldx,oldz=ix(z),iz(x)
        g,oldrd,oldd=harbor.surface(oldx,oldz)
        h=lerp(h,g,w)
    else:
        oldx=oldz=oldrd=oldd=0.0
    # Preserve the old graded 13mm landing tie untouched from x=-2.1
    # eastward. The new connector then matches the altitude independently.
    if -10.0<x<-2.1 and abs(z-5.0)<5.2:
        dconn, yconn=nearest(x,z,CONNECT_SEGS)
        keep=(1-smooth(2.20,5.0,dconn))*smooth(-2.1, -4.60, x)
        h=lerp(h,yconn,keep)
    # The lighthouse is a raised headland. Do not create a second gentle
    # climb from the main road: only the short dedicated ascent is graded.
    if 16.0<x<40.0 and -66.0<z<-41.0:
        dpad=rect_dist(x,z,29,-54,8,8)
        if .03<dpad<4.3:
            dsp,_=nearest(x,z,SPUR_SEGS)
            wbank=(1-smooth(3.2,4.3,dpad))*smooth(2.28,4.3,dsp)
            cap=16.5-min(5.8,dpad*1.65)
            h=lerp(h,min(h,cap),wbank)
    # The main carriageway is a physically graded land corridor, not a
    # visual strip that would dip into the coshaped inlet. Preserve the old
    # exact courtyard/landing pads and step slot; only strengthen the roadbed.
    if rd<5.6 and d>0.5:
        dwalk,ywalk=nearest(x,z,ROAD_AND_SPUR)
        if dwalk<5.3:
            corner=(1-smooth(2.16,5.3,dwalk))*smooth(.5,3.1,d)
            dk=rect_dist(x,z,-16,20,7,7)
            dl=rect_dist(x,z,29,-54,8,8)
            corner*=smooth(0,.95,dk)*smooth(0,1.60,dl)
            corner*=1-(smooth(-4.45,-2.8,x)*(1-smooth(2.65,3.16,abs(z-5.0))))
            h=lerp(h,ywalk,corner)
    # A traversable broad grade across the last bends of the only lighthouse
    # spur; inside the actual building pad the preserved flat height wins.
    dsp,sy=nearest(x,z,SPUR_SEGS)
    if dsp<4.6 and z < -42.0 and x>=16.1:
        dl=rect_dist(x,z,29,-54,8,8)
        up=(1-smooth(2.75,4.6,dsp))*smooth(16.1,18.25,x)*smooth(0,.67,dl)
        h=lerp(h,sy,up)
    if z>43.0 and x>15.0 and d>3.4:
        # Remove the original southern harbor's excavated lee depression
        # now that no structures occupy that stretch of land. No wet-toe fill.
        old_basin=smooth(43,50,z)*(1-smooth(76,85,z))*smooth(15,22,x)*smooth(3.4,8.0,d)
        h=lerp(h,max(h,.42+.37*smooth(8,17,d)),old_basin)
    # No coastal geometry within the ferry's keel/swing. Keep a generous
    # ocean gap even on the other side of the pier.
    if d<0.0 and x>=40.0 and -7.7<z<11.4:
        wx=smooth(40,43,x); wz=smooth(-7.7,-5.4,z)*(1-smooth(8.4,11.4,z))
        h=lerp(h,min(h,-2.38),wx*wz)
    return h,rd,d,w,oldx,oldz,oldrd,oldd


def terrain_calc(x,z):
    w=port_amount(x,z)
    d=signed_d(x,z,w)
    return surf(x,z,d,w)


def palette(x,z,h,rd,d,w,oldx,oldz,oldrd,oldd):
    u=initial.land_color(x,z,h,rd,d)
    if w>0:
        u=mix(u,harbor.land_color(oldx,oldz,h,oldrd,oldd),w)
    # Paint the graded surface at the two merge sites rather than layering
    # independent overlapping road triangles on a contour change.
    j=max(1-smooth(3.45,6.2,math.hypot(x-J[0],z-J[1])),
          1-smooth(3.45,6.2,math.hypot(x-B[0],z-B[1])))
    if j>0:
        p=j*(1-smooth(1.55,2.35,rd))
        q=.52+.38*band(x*1.61,z*1.52)
        road=mix((.32,.335,.306),(.47,.461,.397),q)
        u=mix(u,(*road,1),p)
    return u


def grid(mat):
    x0,x1,z0,z1=LIMITS
    points=[]; colors=[]; faces=[]; inds={}; lut={}
    for z in range(z0,z1+1):
        for x in range(x0,x1+1):
            w=port_amount(x,z)
            d=signed_d(x,z,w)
            if d < -9.0: continue
            h,rd,d,w,ox,oz,r0,d0=surf(x,z,d,w)
            i=len(points); inds[x,z]=i; lut[x,z]=d
            points.append((x,-z,h))
            colors.append(palette(x,z,h,rd,d,w,ox,oz,r0,d0))
    for z in range(z0,z1):
        for x in range(x0,x1):
            ids=[inds.get((x,z)),inds.get((x,z+1)),inds.get((x+1,z+1)),inds.get((x+1,z))]
            if None in ids: continue
            a,b,c,d=ids
            if (x+z)&1: faces.extend(((a,b,d),(b,c,d)))
            else: faces.extend(((a,b,c),(a,c,d)))
    return mesh("IslandGround-col",points,faces,colors,mat),lut


def dense(points,nmax=.94):
    r=[points[0]]
    for a,b in zip(points,points[1:]):
        count=max(1,math.ceil(math.dist(a[:2],b[:2])/nmax))
        for j in range(1,count+1):
            r.append(tuple(lerp(v,u,j/count) for v,u in zip(a,b)))
    return r


def strip(name, points, mat, width, closed=False, vertical=.076):
    src=dense(points)
    if closed: src=src[:-1]
    verts=[]; faces=[]; colors=[]
    cross=(-1,-.82,-.61,-.33,0,.33,.61,.82,1)
    for i,(x,z,_) in enumerate(src):
        a=src[(i-1)%len(src)] if closed else src[max(0,i-1)]
        b=src[(i+1)%len(src)] if closed else src[min(i+1,len(src)-1)]
        nx=b[1]-a[1]; nz=a[0]-b[0]
        u=math.hypot(nx,nz)
        nx/=u; nz/=u
        half=width*(1+.055*math.sin(z*.104+x*.13)+.034*math.cos(z*.345))
        fade=1.0 if closed else smooth(0,4,i)*smooth(0,5,len(src)-1-i)
        for j,k in enumerate(cross):
            xx=x+nx*k*half; zz=z+nz*k*half
            h,rd,d,w,x0,z0,r0,d0=terrain_calc(xx,zz)
            u=.52+.38*band(xx*1.61,zz*1.52)
            c=mix((.32,.335,.306),(.47,.461,.397),u)
            if name=="HeadlandFootpath": c=mix(c,(.484,.439,.331),.34)
            if closed and x < -45: c=mix(c,(.409,.399,.342),.25)
            edge=(1.0-fade)+fade*lerp(.08,.83,smooth(.61,1.0,abs(k)))
            c=mix(c,palette(xx,zz,h,rd,d,w,x0,z0,r0,d0),edge)
            verts.append((xx,-zz,h+vertical))
            colors.append((*c[:3],1))
    for i in range(len(src) if closed else len(src)-1):
        row0=src[i]
        row1=src[(i+1)%len(src)]
        mid=(.5*(row0[0]+row1[0]),.5*(row0[1]+row1[1]))
        if name=="HeadlandFootpath" and math.hypot(mid[0]-B[0],mid[1]-B[1])<3.70:
            continue
        if name=="PortRingConnector" and math.hypot(mid[0]-J[0],mid[1]-J[1])<3.70:
            continue
        a=i*len(cross); b=((i+1)%len(src))*len(cross)
        for j in range(len(cross)-1):
            faces.extend(((a+j,b+j,a+j+1),(a+j+1,b+j,b+j+1)))
    obj=mesh(name,verts,faces,colors,mat)
    if obj.data.polygons[0].normal.z < 0: obj.data.flip_normals()
    return obj


def moved_stair(mat, open_lanes=False):
    objects=harbor.staircase(mat,open_lanes)
    for obj in objects:
        for v in obj.data.vertices:
            oldx,oldby,oldy=v.co[:]
            v.co=(-oldby-38.0,oldx-23.0,oldy)
        obj.data.update()
    return objects


def actual_zero_segments(lut):
    # March the signed shore field; contours exported in XZ for matching sea
    # foam and shore diffusion. Missing samples are always deep water.
    edges=[]
    x0,x1,z0,z1=LIMITS
    for z in range(z0,z1):
        for x in range(x0,x1):
            xy=[(x,z),(x+1,z),(x+1,z+1),(x,z+1)]
            v=[lut.get(p,-9.1) for p in xy]
            cuts=[]
            for i in range(4):
                j=(i+1)%4
                if (v[i]>=0)==(v[j]>=0): continue
                t=v[i]/(v[i]-v[j])
                cuts.append((round(lerp(xy[i][0],xy[j][0],t),6),round(lerp(xy[i][1],xy[j][1],t),6)))
            for i in range(0,len(cuts)-1,2): edges.append((cuts[i],cuts[i+1]))
    neighbors={}
    for a,b in edges:
        neighbors.setdefault(a,[]).append(b)
        neighbors.setdefault(b,[]).append(a)
    visited=set(); chains=[]
    for start in neighbors:
        if start in visited: continue
        current=start; prev=None; chain=[start]
        for _ in range(len(edges)+1):
            visited.add(current)
            matches=[x for x in neighbors[current] if x!=prev and (x not in visited or x==start)]
            if not matches: break
            next_=matches[0]
            chain.append(next_)
            if next_==start: break
            prev,current=current,next_
        if len(chain)>5: chains.append(chain)
    result=max(chains,key=len)
    if result[0]!=result[-1]:result.append(result[0])
    return result


def xyz_rows(points,actual=True):
    return [[round(x,3),round(terrain_calc(x,z)[0] if actual else y,3),round(z,3)] for x,z,y in points]


def length(points):
    return round(sum(math.dist(a[:2],b[:2]) for a,b in zip(points,points[1:])),3)


def write_contract(end,g,lut,parts):
    samples={}
    for z in range(-114,104,2):
        for x in range(-128,54,2):
            d=lut.get((x,z),-9.1)
            if d<-.1: continue
            samples[f"{x},{z}"]=round(surf(x,z,d)[0],3)
    loops=xyz_rows(dense(RING_CURVE))
    spur=xyz_rows(dense(SPUR_CURVE))
    connect=xyz_rows(dense(CONNECT_CURVE))
    shore=actual_zero_segments(lut)
    js={
       "status":"Fictional composite; island circulation and middle cove authored for the requested walk, not a surveyed source map.",
       "godot_coordinates":"[x east,y up,z south] in meters; sea y=0.",
       "port4_transform":{"previous_world_origin":[18,2,67],"world_origin":[29,2,5],"yaw_deg":90,
                          "world_old_to_new":"[oldZ-38, oldY, 23-oldX]"},
       "arrival_spawn":[40.0,2.02,5],"dock_tip":[57,2,5],"stair_foot":[20,2,5],"stair_top":[-2.1,6.15,5],
       "port_to_ring_junction":[-8,6.5,5],"lighthouse_junction":[13,12,-41],"lighthouse_approach":[26,16.5,-49],
       "ring_waypoints_xyz":xyz_rows(RING+[J],False),
       "ring_centerline_xyz":loops,"lighthouse_spur_xyz":spur,"port_connector_xyz":connect,
       "route_centerline_xyz":loops,"route_spots":xyz_rows(RING+[J],False),
       "ring_length_xz_m":length(RING_CURVE),"lighthouse_spur_length_xz_m":length(SPUR_CURVE),
       "port_connector_length_xz_m":length(CONNECT_CURVE),
       "ring_full_operation":"closed physical ground loop; gentle connector from port, sole dedicated lighthouse spur.",
       "shore_curve_xz_y_near_minus_0p82":shore,
       "shore_and_prop_lookup_grid_y":{"step":2,"key_format":"x,z","height_by_key":samples},
       "mesh":{"ground_node":g.name,"ground_triangles":len(g.data.polygons),"road_node":parts[0].name,
               "road_triangles":sum(len(x.data.polygons) for x in parts),"nearshore_toe_y":-.82},
       "build_pads":{"A01":{"center":[27.5,2,5],"xmin":20,"xmax":35,"zmin":-4,"zmax":14},
                     "A02":{"center":[-16,7.6,20],"xmin":-23,"xmax":-9,"zmin":13,"zmax":27},
                     "A04":{"center":[29,16.5,-54],"xmin":21,"xmax":37,"zmin":-62,"zmax":-46}},
       "waiting_plaza":{"roof_xmin":21.5,"roof_xmax":31.18,"roof_zmin":8.48,"roof_zmax":12.89,"dry_y":2},
       "ferry_exclusion":{"xmin":43.7,"xmax":57.15,"zmin":-4.9,"zmax":-.1,"lowest_hull_y":-.70,"terrain_ceiling_y":-2.18},
       "stair_axis_x_y":[[round(ax(z),3),round(y,3)] for z,y in harbor.PROFILE],
       "port2_stairs":{"origin":[29,2,5],"axis_z":5,"width_m":4.7,"treads":24,"rise_m":4.15,
                       "collision":"Port3 stairs and colliders rigidly transformed, no riser change.",
                       "landings_x_y":[[round(ax(z),3),round(y,3)] for z,y in harbor.PROFILE]},
       "reference_view_points":{"kato_court":[-11,7.6,22.5],"west_headland":[-97,15,-12],
           "north_coast":[-44,16,-76],"south_green_switchback":[-51,10,52]},
       "signs":{"port_yard":[24.4,2,-0.8],"ring_entry":[-4.6,round(terrain_calc(-4.6,9.15)[0],3),9.15],
                "lighthouse_fork":[9.9,round(terrain_calc(9.9,-40.3)[0],3),-40.3]},
    }
    (end/"terrain_contract.json").write_text(json.dumps(js,ensure_ascii=False,separators=(",",":"))+"\n")
    print("RING",js["ring_length_xz_m"],"stream points",len(loops),"SPUR",js["lighthouse_spur_length_xz_m"],"coast points",len(shore), "SIGNED",js["signs"])
    return js


def main():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    mat=create_material("Torishirojima palette: stone turf lane")
    g,lut=grid(mat)
    stem="IslandRingRoad"
    ring=strip(stem,RING_CURVE,mat,2.04,closed=True,vertical=.082)
    spur=strip("HeadlandFootpath",SPUR_CURVE,mat,1.72,vertical=.105)
    conn=strip("PortRingConnector",CONNECT_CURVE,mat,2.03,vertical=.118)
    stair,stairproxy=moved_stair(mat)
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active=g
    end=Path(os.environ.get("SP_TERRAIN_OUT",str(Path.cwd()/"assets"/"terrain")))
    end.mkdir(parents=True,exist_ok=True)
    # Emit final route and coastline first so runtime dressing/ocean can prepare in parallel.
    write_contract(end,g,lut,[ring,spur,conn])
    bpy.ops.wm.save_as_mainfile(filepath=str(end/"island_blockout.blend"))
    bpy.ops.export_scene.gltf(filepath=str(end/"island_blockout.glb"),export_format="GLB",
                              export_yup=True,export_materials="EXPORT",export_vertex_color="MATERIAL",
                              export_cameras=False,export_lights=False,export_animations=False)

if __name__=="__main__":
    main()
