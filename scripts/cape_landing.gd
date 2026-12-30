extends RefCounted
## B14: only the keeper-side masonry, not the coastal guard, lower slip,
## or shrine components living in the same historical CapeWorks file.
const COAST := preload("res://lighting/cape_landing.gdshader")
static func _coat(part: MeshInstance3D, kind: int) -> void:
    var paint := ShaderMaterial.new()
    paint.shader = COAST
    paint.set_shader_parameter("kind",kind)
    part.material_override = paint
    part.lod_bias = 64.
    part.add_to_group("NorthPaint")

static func _old_landing(w: Node3D) -> StaticBody3D:
    for obj in w.find_children("*","StaticBody3D",true,false):
        var shape := obj.find_child("*",true,false) as CollisionShape3D
        if shape == null or not shape.shape is ConcavePolygonShape3D:continue
        var v := (shape.shape as ConcavePolygonShape3D).get_faces()
        if v.size()!=72:continue
        var bounds := AABB(v[0],Vector3.ZERO)
        for pt in v:bounds=bounds.expand(pt)
        if bounds.position.distance_to(Vector3(-73.006,1.825,316.994))<.04 and bounds.end.distance_to(Vector3(-57.82,5.175,329.18))<.04:
            return obj as StaticBody3D
    return null

static func install(root: Node3D, terrain: Node3D) -> void:
    var keeper := root.get_node_or_null("A04_Lighthouse")
    var works := root.get_node_or_null("C05_Shrine") as Node3D
    var packed := load("res://assets/village/CapeLanding.glb") as PackedScene
    if works==null or keeper==null or terrain==null or packed==null:return
    var foundation := _old_landing(works)
    if foundation==null:
        push_error("B14: expected exact 24-face keeper foundation; old wall left intact")
        return
    var corner := packed.instantiate() as Node3D
    corner.name="CapeLanding"
    var preset := {"LandingBatter":1,"LandingBaseline":2,"LandingCoping":2,
        "LandingSeawall":0,"LandingCourtyard":0,"LandingClosures":0,
        "KeeperGreen":3,"KeeperGreen-col":3,"SaltHoop":4,"BentSward":5,
        "WeatheredBank":6,"KeeperSign":8}
    for obj in corner.find_children("*","MeshInstance3D",true,false):
        var part := obj as MeshInstance3D
        var key := String(part.name)
        if not preset.has(key):continue
        _coat(part,int(preset[key]))
        if key in ["BentSward","WeatheredBank","KeeperGreen","KeeperGreen-col"]:
            part.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
    root.add_child(corner)
    for key in ["AjiCoping","AjiCorner","Foundation"]:
        var old := works.find_child(key,true,false) as Node3D
        if old:old.hide()
    foundation.get_parent().remove_child(foundation)
    foundation.free()
    var cap := keeper.find_child("CopperCap",true,false) as MeshInstance3D
    if cap:_coat(cap,7)
    var tread := terrain.find_child("HeadlandFootpath",true,false) as MeshInstance3D
    if tread and tread.material_override is ShaderMaterial:
        var asphalt := tread.material_override.duplicate() as ShaderMaterial
        asphalt.set_shader_parameter("keeper_corner",true)
        tread.material_override=asphalt
    print("B14_LIGHT landing applied; tower guard and separate sand route retained; physical=",corner.find_children("*","StaticBody3D",true,false).size())
