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
    _byways(terrain)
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



# 08 · Reclaim the margins of the empty lowland links, not the school
# paving or the unmodified guide routes. No physics or navigation objects.
const BYWAYS := preload("res://assets/village/byway_wear.json")
static var _wear: ImageTexture

static func byway_field() -> ImageTexture:
    if _wear == null:
        var buf := FileAccess.get_file_as_bytes("res://lighting/byway_wear.dat")
        assert(buf.size() == 512 * 512 * 4)
        var data := Image.create_from_data(512, 512, false, Image.FORMAT_RGBA8, buf)
        _wear = ImageTexture.create_from_image(data)
    return _wear

static func _byways(terrain: Node3D) -> void:
    var affected: Array[MeshInstance3D] = []
    for key in ["IslandRingRoad", "HeadlandFootpath", "HarborRoad"]:
        var path := terrain.find_child(key, true, false) as MeshInstance3D
        if not path or not path.material_override is ShaderMaterial:
            push_error("08: missing local surface " + key)
            return
        affected.append(path)
    # These are the three concrete ribbons at startup. Duplicating the
    # material here leaves all the other, shared concrete instances alone.
    var material := affected[0].material_override.duplicate() as ShaderMaterial
    material.set_shader_parameter("byway_field", byway_field())
    material.set_shader_parameter("byway_local", true)
    for path in affected:
        path.material_override = material
    # Sparse, unaligned clusters; stems sit in the original sampled triangle.
    # One mesh for all six tapers. No global RNG, alpha textures or shadows.
    var vertices := PackedVector3Array()
    var shades := PackedColorArray()
    var normals := PackedVector3Array()
    var faces := PackedInt32Array()
    var prng := RandomNumberGenerator.new()
    for row in BYWAYS.data.plants:
        prng.seed = int(row[4])
        var seed := Vector3(row[0], row[1] - .014, row[2])
        var h := float(row[3])
        var depth := prng.randf_range(.28, .97)
        var low := Color(.085, .157, .032).lerp(Color(.144, .229, .051), depth)
        var high := Color(.157, .303, .066).lerp(Color(.364, .482, .092), depth)
        if prng.randf() < .081:
            high = Color(.522, .513, .181)
        for i in prng.randi_range(4, 8):
            var theta := prng.randf_range(0., TAU)
            var toward := Vector3(cos(theta), 0., sin(theta))
            var stalk := seed + toward * h * prng.randf_range(.01, .37)
            var len_m := h * prng.randf_range(.55, 1.12)
            var half := toward.cross(Vector3.UP) * maxf(.011, len_m * .112)
            var tip := stalk + Vector3.UP * len_m + toward * len_m * prng.randf_range(.11, .88)
            # Same upward normal on each side. Flipping a back-face
            # normal on a cross-blade otherwise makes half the grass black.
            var base := vertices.size()
            for j in [0,1,2,2,1,0]: faces.append(base+j)
            vertices.append(stalk - half)
            vertices.append(stalk + half)
            vertices.append(tip)
            shades.append(low)
            shades.append(low)
            shades.append(high)
            var norm := (Vector3.UP + toward*.32).normalized()
            for k in 3: normals.append(norm)
    var arr := []
    arr.resize(Mesh.ARRAY_MAX)
    arr[Mesh.ARRAY_VERTEX] = vertices
    arr[Mesh.ARRAY_COLOR] = shades
    arr[Mesh.ARRAY_NORMAL] = normals
    arr[Mesh.ARRAY_INDEX] = faces
    var blades := ArrayMesh.new()
    blades.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
    var herbs := MeshInstance3D.new()
    herbs.name = "MeadowToes08"
    herbs.mesh = blades
    herbs.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
    var paint := StandardMaterial3D.new()
    paint.cull_mode = BaseMaterial3D.CULL_BACK
    paint.vertex_color_use_as_albedo = true
    paint.roughness = .97
    herbs.material_override = paint
    terrain.add_child(herbs)
    print("BYWAY08 stretches=", BYWAYS.data.parts.size(), " roots=", BYWAYS.data.plants.size(),
        " blades=", vertices.size()/3, " visual only")
