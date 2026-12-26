"""Original metric P0 terrain for an unofficial fictional-island fan walk.

Run Blender --background --factory-startup --python tools/build_island_p0.py
from the terrain package. No external asset or add-on.
"""
import bpy
import json
import math
import os
from pathlib import Path

COAST = [(12,98),(28,87),(40,77),(44,67),(42,57),(32,50),(25,44),(21,38),(20,27),(22,16),(25,5),(28,-9),(34,-20),(43,-31),(50,-45),(47,-55),(43,-66),(35,-78),(15,-95),(-4,-108),(-37,-115),(-72,-102),(-104,-81),(-123,-47),(-129,-10),(-118,30),(-104,69),(-66,94),(-25,103)]
ROUTE = [(26,64,2.0),(22,54,2.0),(18,44,3.4),(5,33,6.0),(-7,22,7.6),(-5,8,9.5),(3,-7,11.6),(15,-22,14.0),(22,-35,15.5),(26,-49,16.5)]
PADS = {
    "A01": (26.0, 65.0, 9.0, 7.0, 2.0, 3.2),
    "A02": (-16.0, 20.0, 7.0, 7.0, 7.6, 5.0),
    "A04": (29.0, -54.0, 8.0, 8.0, 16.5, 5.0),
}
LIMITS=(-138,59,-123,111)


def lerp(a,b,p):
    return (1.0-p)*a+p*b


def smooth(a,b,p):
    t = min(1.0,max(0.0,(p-a)/(b-a)))
    return t*t*(3.0-2.0*t)


def catmull(a,b,c,d,t):
    return tuple(0.5*((2*b[k])+(-a[k]+c[k])*t+(2*a[k]-5*b[k]+4*c[k]-d[k])*t*t+(-a[k]+3*b[k]-3*c[k]+d[k])*t**3) for k in range(len(b)))


def curve(points,n,loop):
    out = []
    for i in range(len(points)-(0 if loop else 1)):
        if loop:
            a,b,c,d = (points[j%len(points)] for j in (i-1,i,i+1,i+2))
        else:
            a,b,c,d = (points[min(len(points)-1,max(j,0))] for j in (i-1,i,i+1,i+2))
        for j in range(n):
            out.append(catmull(a,b,c,d,j/n))
    out.append(points[0] if loop else points[-1])
    return out


def segments(points):
    return [(a,b,b[0]-a[0],b[1]-a[1],math.dist(a[:2],b[:2])**-2) for a,b in zip(points,points[1:])]


COAST_LOOP = curve(COAST,4,True)
ROAD_CURVE = curve(ROUTE,7,False)
COAST_SEGS = segments(COAST_LOOP)
ROAD_SEGS = segments(ROAD_CURVE)


def shore_distance(x,z):
    inside = False
    dist2 = float("inf")
    for (ax,az),(bx,bz),dx,dz,inv in COAST_SEGS:
        vx,vz=x-ax,z-az
        t=max(0,min(1,(vx*dx+vz*dz)*inv))
        v=(vx-t*dx)**2+(vz-t*dz)**2
        if v<dist2: dist2=v
        if (az>z)!=(bz>z) and x<(bx-ax)*(z-az)/(bz-az)+ax:
            inside=not inside
    return math.sqrt(dist2)*(1 if inside else -1)


def road_query(x,z):
    dist2=float("inf")
    elev=0
    for a,b,dx,dz,inv in ROAD_SEGS:
        vx,vz=x-a[0],z-a[1]
        t=max(0,min(1,(vx*dx+vz*dz)*inv))
        v=(vx-t*dx)**2+(vz-t*dz)**2
        if v<dist2:
            dist2=v
            elev=lerp(a[2],b[2],t)
    return math.sqrt(dist2),elev


def exp_peak(x,z,cx,cz,rx,rz,h):
    return h*math.exp(-((x-cx)/rx)**2-((z-cz)/rz)**2)


def band(x,z):
    return (math.sin(x*.077+z*.039)+.50*math.sin(x*.143-z*.117)+.15*math.sin(x*.457+z*.323))/1.65


def rect_dist(x,z,cx,cz,rx,rz):
    return math.hypot(max(abs(x-cx)-rx,0), max(abs(z-cz)-rz,0))


def surface(x,z,d=None):
    if d is None: d=shore_distance(x,z)
    if d <= 0:
        return -.82+max(-8,d)*.42+band(x,z)*.09,999.0,d
    crest=(5.9+exp_peak(x,z,-49,-35,49,68,28.0)+exp_peak(x,z,-79,42,49,59,17.0)+exp_peak(x,z,-27,-69,55,65,11.0)+exp_peak(x,z,33,-52,30,38,10.3)+exp_peak(x,z,1,25,58,53,5.0))
    wave=band(x,z)
    shelf = 1.9 + exp_peak(x,z,35,-43,40,60,2.9) + exp_peak(x,z,-104,-55,75,69,2.5)
    # A small natural wet toe under the stone; shoulder profiles widen further inland.
    h=-.82+min(d,2.9)*.40 + shelf*smooth(0.9,8.0,d) + crest*smooth(5,53,d)
    # Lower shoulder on harbor's lee side gives the dock a credible ascent.
    h-=exp_peak(x,z,26,62,41,29,3.5)*smooth(2,15,d)
    h+=(1.20*wave+0.23*math.sin(x*.67-z*.49))*smooth(3,17,d)*.85
    rd,rh=road_query(x,z)
    corridor=1-smooth(2.35,10.5,rd)
    corridor*=smooth(.6,3.3,d)
    h=lerp(h,rh,corridor)
    # Kato stands at the base of terraces, not a high grass wall. The gradual
    # western shoulder gives the eaves breathing room while protecting the road.
    kato_dist=rect_dist(x,z,-16.0,20.0,7.0,7.0)
    kato_radius=math.hypot(x+16.0,(z-20.0)*1.01)
    kato_falloff=(1-smooth(38,60,kato_radius))*(1-smooth(-20,-10,x))*(1-corridor)
    shoulder=7.6+.12*kato_dist+.0030*kato_dist*kato_dist
    shoulder+=.66*band(x*.7,z*.69)*smooth(2,11,kato_dist)
    h=lerp(h,min(h,shoulder),kato_falloff)
    for cx,cz,rx,rz,py,margin in PADS.values():
        dist=rect_dist(x,z,cx,cz,rx,rz)
        strength=1-smooth(0,margin,dist)
        h=lerp(h,py,strength)
    return h,rd,d


def mix(c,d,p):
    return tuple(lerp(a,b,p) for a,b in zip(c,d))


def land_color(x,z,h,rd,d):
    v=.5+.5*band(x,z)
    wet = mix((.18,.22,.21),(.36,.40,.34),v)
    sand = mix((.43,.39,.285),(.60,.53,.40),v)
    stone=mix((.31,.33,.27),(.55,.52,.40),v)
    grass=mix((.205,.30,.113),(.335,.408,.205),v)
    earth=mix((.36,.33,.20),(.48,.42,.25),v)
    timber_tone=(.203,.285,.133)
    # subtle continuity and layered intertidal strata, not a single solid-color island
    out=mix(wet,sand,smooth(-.55,.55,h))
    out=mix(out,stone,smooth(.42,3.7,d))
    out=mix(out,grass,smooth(2.8,10.7,d))
    steepbelt=smooth(.60,.97,v)*smooth(11,18,d)*(1-smooth(35,64,d))
    out=mix(out,earth,.27*steepbelt)
    out=mix(out,timber_tone,.25*smooth(15,36,h)*(.8-.43*v))
    # Lane color preview between road-strip edge and surrounding ground.
    if rd < 4.7:
        out=mix(out,earth,(1-smooth(2.30,4.7,rd))*.88)
    for key,(cx,cz,rx,rz,_hy,_margin) in PADS.items():
        pad=1-smooth(0,2.3,rect_dist(x,z,cx,cz,rx,rz))
        if key=="A01": target=mix((.32,.34,.32),(.46,.46,.40),v)
        elif key=="A02": target=mix((.33,.35,.19),(.47,.44,.28),v)
        else: target=mix((.224,.334,.153),(.360,.423,.225),v)
        out=mix(out,target,pad*.88)
    return (*out,1.0)


def create_material(name, roughness=0.95):
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    nodes=mat.node_tree.nodes
    color=nodes.new("ShaderNodeVertexColor")
    color.layer_name="Palette"
    principled=nodes.get("Principled BSDF")
    mat.node_tree.links.new(color.outputs["Color"],principled.inputs["Base Color"])
    principled.inputs["Roughness"].default_value=roughness
    mat.diffuse_color=(.32,.43,.21,1)
    return mat


def mesh(name,points,faces,colors,mat,smooth_normals=True):
    data=bpy.data.meshes.new(name)
    data.from_pydata(points,[],faces)
    data.update()
    colors_attr=data.color_attributes.new(name="Palette",type="FLOAT_COLOR",domain="POINT")
    data.color_attributes.active_color=colors_attr
    data.color_attributes.active=colors_attr
    colors_attr.data.foreach_set("color",[s for c in colors for s in c])
    if smooth_normals:
        for p in data.polygons: p.use_smooth=True
    obj=bpy.data.objects.new(name,data)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


def physical_grid(mat,step=1.0):
    x0,x1,z0,z1=LIMITS
    rows=int((z1-z0)/step)+1
    cols=int((x1-x0)/step)+1
    points=[]; colors=[]; faces=[]; pos={}
    for iz in range(rows):
        z=z0+iz*step
        for ix in range(cols):
            x=x0+ix*step
            d=shore_distance(x,z)
            if d < -8.8: continue
            h,r,d=surface(x,z,d)
            pos[ix,iz]=len(points)
            points.append((x,-z,h))
            colors.append(land_color(x,z,h,r,d))
    for iz in range(rows-1):
        for ix in range(cols-1):
            ids=[pos.get((ix,iz)),pos.get((ix,iz+1)),pos.get((ix+1,iz+1)),pos.get((ix+1,iz))]
            if None in ids: continue
            a,b,c,d=ids
            if (ix+iz)&1:
                faces.extend(((a,b,d),(b,c,d)))
            else:
                faces.extend(((a,b,c),(a,c,d)))
    return mesh("IslandGround-col",points,faces,colors,mat)


def dense_route(max_step=0.90):
    points=[ROAD_CURVE[0]]
    for a,b in zip(ROAD_CURVE,ROAD_CURVE[1:]):
        n=max(1,math.ceil(math.dist(a[:2],b[:2])/max_step))
        for j in range(1,n+1):
            points.append(tuple(lerp(s,t,j/n) for s,t in zip(a,b)))
    return points


def road_strip(mat):
    route=dense_route()
    vertices=[]; faces=[]; colors=[]
    bands=(-1,-.83,-.62,-.35,0,.35,.62,.83,1)
    for i,(x,z,_) in enumerate(route):
        left=route[max(0,i-1)]
        right=route[min(len(route)-1,i+1)]
        nx=right[1]-left[1]; nz=left[0]-right[0]
        length=math.hypot(nx,nz)
        nx/=length; nz/=length
        # no continuous barriers: route alternates exposed sea and sheltered stone.
        half=2.08+(0.15*math.sin(z*.099)+.13*math.sin(x*.31+z*.045))
        ending=(smooth(0,3,i)*smooth(0,4,len(route)-1-i))
        for j,w in enumerate(bands):
            xx=x+nx*w*half; zz=z+nz*w*half
            level,rd,d=surface(xx,zz)
            if abs(w)>.82:
                # feathered palette matched with earth painted into the island, no transparency.
                p=.18+.20*(abs(w)-.83)/.17
            else:
                p=.08+.1*(abs(w)**2)
            c=.5+.5*band(xx*1.55,zz*1.66)
            base=mix((.34,.345,.32),(.49,.49,.43),c)
            if z<6: base=mix(base,(.48,.435,.34),.22)
            col=mix(base,land_color(xx,zz,level,rd,d),min(1,p+1-ending))
            vertices.append((xx,-zz,level+.072))
            colors.append((*col,1.0))
        if i==0: continue
        curr=i*len(bands)
        prev=curr-len(bands)
        for j in range(len(bands)-1):
            faces.extend(((prev+j,curr+j,prev+j+1),(prev+j+1,curr+j,curr+j+1)))
    # ensure the ribbon shows its top; orientation depends on strip's path direction.
    data=mesh("RoadSurface",vertices,faces,colors,mat)
    if data.data.polygons[0].normal.z < 0:
        data.data.flip_normals()
    return data


def summarize(ground,route):
    end = Path(os.environ.get("SP_TERRAIN_OUT",Path.cwd()/"assets"/"terrain"))
    end.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(end/"island_blockout.blend"))
    bpy.ops.export_scene.gltf(filepath=str(end/"island_blockout.glb"),export_format="GLB",export_yup=True,
                              export_materials="EXPORT",export_vertex_color="MATERIAL",
                              export_cameras=False,export_lights=False,export_animations=False)
    samples={}
    for zz in range(-104,101,2):
        for xx in range(-120,51,2):
            d=shore_distance(xx,zz)
            if d<-.1: continue
            samples[f"{xx},{zz}"]=round(surface(xx,zz,d)[0],3)
    route_rows=[]
    for x,z,_ in dense_route():
        y,_,_=surface(x,z)
        route_rows.append([round(x,3),round(y,3),round(z,3)])
    distance=sum(math.dist(a[:2],b[:2]) for a,b in zip(ROAD_CURVE,ROAD_CURVE[1:]))
    output={
        "status":"Original fictional route and terrain; exact locations are production conventions, not claimed canon.",
        "godot_coordinates":"[X east,Y up,Z south], meters, sea surface Y=0",
        "blender_to_godot":"Godot [X,Y,Z]=[Blender X,Blender Z,-Blender Y]",
        "mesh":{"ground_node":ground.name,"ground_triangles":len(ground.data.polygons),"road_node":route.name,
                "road_triangles":len(route.data.polygons),"nearshore_toe_y":-.82},
        "shore_curve_xz_y_near_minus_0p82":[[round(x,3),round(z,3)] for x,z in COAST_LOOP],
        "route_distance_xz":round(distance,2),
        "route_centerline_xyz":route_rows,
        "route_spots":[[x,y,z] for x,z,y in ROUTE],
        "shore_and_prop_lookup_grid_y":{"step":2,"key_format":"x,z", "height_by_key":samples},
        "build_pads":{
            "A01":{"center":[26,2,65],"xmin":17,"xmax":35,"zmin":58,"zmax":72},
            "A02":{"center":[-16,7.6,20],"xmin":-23,"xmax":-9,"zmin":13,"zmax":27},
            "A04":{"center":[29,16.5,-54],"xmin":21,"xmax":37,"zmin":-62,"zmax":-46},
        },
    }
    (end/"terrain_contract.json").write_text(json.dumps(output,ensure_ascii=False,separators=(",",":"))+"\n")
    print("terrain_contract",ground.name,len(ground.data.vertices),len(ground.data.polygons),route.name,
          len(route.data.vertices),len(route.data.polygons),distance)


if __name__=="__main__":
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    mat=create_material("Coast, rock, turf clamped palette")
    g=physical_grid(mat)
    r=road_strip(mat)
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active=g
    summarize(g,r)
