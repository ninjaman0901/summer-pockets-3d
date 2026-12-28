extends RefCounted
## G: remove the two raised display strips only on the amended section. The
## actor, foliage, architecture and neighbouring junctions keep native support.
const LINE:=preload("res://assets/village/woodlane.json")
const CN:=preload("res://scripts/summer_sward.gd")
static var _mask:ImageTexture
static func texture()->ImageTexture:
    if _mask==null:
        var data:=FileAccess.get_file_as_bytes("res://lighting/woodlane.dat")
        assert(data.size()==1501*501*4)
        var bitmap:=Image.create_from_data(1501,501,false,Image.FORMAT_RGBA8,data)
        bitmap.generate_mipmaps()
        _mask=ImageTexture.create_from_image(bitmap)
    return _mask

static var _rail:ImageTexture
static func rail()->ImageTexture:
    if _rail==null:
        var data:=FileAccess.get_file_as_bytes("res://lighting/rail_glade.dat")
        assert(data.size()==601*301*4)
        var bitmap:=Image.create_from_data(601,301,false,Image.FORMAT_RGBA8,data)
        bitmap.generate_mipmaps()
        _rail=ImageTexture.create_from_image(bitmap)
    return _rail

static var _head_mask:ImageTexture
static func headland()->ImageTexture:
    if _head_mask==null:
        var data:=FileAccess.get_file_as_bytes("res://lighting/headland_wear.dat")
        assert(data.size()==821*861*2)
        var bitmap:=Image.create_from_data(821,861,false,Image.FORMAT_RG8,data)
        bitmap.generate_mipmaps()
        _head_mask=ImageTexture.create_from_image(bitmap)
    return _head_mask

static func profile(old:Array)->Array:
    var revised:=old.duplicate()
    var route:Dictionary=LINE.data
    for i in range(int(route.s),int(route.d)+1):
        revised[i]=route.lane[int(route.d)-i]
    return revised

static func seating(terrain:Node3D)->void:
    var forest:=terrain.find_child("ForestPass",true,false) as MeshInstance3D
    var ring:=terrain.find_child("IslandRingRoad",true,false) as MeshInstance3D
    if not forest or not ring or not ring.mesh or ring.mesh.get_surface_count()!=1:
        push_error("G: missing old street")
        return
    var arr:=ring.mesh.surface_get_arrays(0)
    var p:PackedVector3Array=arr[Mesh.ARRAY_VERTEX]
    var idx:PackedInt32Array=arr[Mesh.ARRAY_INDEX]
    var cut:=PackedInt32Array()
    var n:=0
    cut.resize(idx.size())
    for j in range(0,idx.size(),3):
        var loc:Vector3=(p[idx[j]]+p[idx[j+1]]+p[idx[j+2]])/3.
        if loc.x>=-306.37 and loc.x<=-33.31 and loc.z>65.6 and loc.z<76.2:
            continue
        cut[n]=idx[j]
        cut[n+1]=idx[j+1]
        cut[n+2]=idx[j+2]
        n+=3
    if n==0 or n>=idx.size():
        push_error("G: ring display mesh mismatch")
        return
    cut.resize(n)
    arr[Mesh.ARRAY_INDEX]=cut
    var recut:=ArrayMesh.new()
    recut.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arr)
    ring.mesh=recut
    # The footprint is now part of the actual hillside material. Keep the node
    # for survey tools; the retired display has no physics children.
    forest.visible=false
    CN.paint(2).set_shader_parameter("woodlane",texture())
    CN.paint(2).set_shader_parameter("old_rail_field",rail())
    CN.paint(3).set_shader_parameter("headland_wear",headland())
    print("G_DIRT_ROOMS old ring faces retired=",(idx.size()-n)/3," houses=27 forest strip off; native grade")

# Material variation follows whole houses. The shared H_* kit, public lots,
# plinth, shutters, glazing and entrance clearance remain unchanged elsewhere.
const LIME:=["b3aea1","91b4b1","e0ceae","b7b493","b6bdb1","ddd9cd","988578","ccd1c0","a2a399"]
const ROOF:=["38464c","384650","495155","536069","3f4445","435b61","424145"]
const CANOPY:=["48544e","577473","5e5650","716451","535866","3b5d62","5a4842","5c5d50"]
static func frontage(building:Node3D,i:int)->void:
    if not ((i>=28 and i<=47) or (i>=67 and i<=73)):return
    var house:=i*29+i*i*61+7
    var tints:={"Timber":LIME[house%LIME.size()],"Eave":CANOPY[(i*7+3)%CANOPY.size()],"Kawara":ROOF[(i*5+3)%ROOF.size()]}
    for part in tints:
        var m:=building.find_child(part,true,false) as MeshInstance3D
        if m==null or m.mesh==null:continue
        var old:=m.get_active_material(0) as StandardMaterial3D
        if old==null:continue
        var mat:=old.duplicate() as StandardMaterial3D
        mat.albedo_color=Color(tints[part])
        mat.roughness=.91
        m.material_override=mat

