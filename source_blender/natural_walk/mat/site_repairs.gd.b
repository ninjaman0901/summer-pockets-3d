extends RefCounted
## Site-specific geometry only; no alternate floors under existing roads.
static func install(parent: Node3D)->void:
	var surface:=load("res://assets/village/SettlementSupport.glb") as PackedScene
	var node:=surface.instantiate() as Node3D
	node.name="SettlementSupport"
	for part:MeshInstance3D in node.find_children("*","MeshInstance3D",true,false):
		if String(part.name).begins_with("YardTreads"):
			var earth:=ShaderMaterial.new()
			earth.shader=preload("res://lighting/home_paths.gdshader")
			part.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			part.material_override=earth
	parent.add_child(node)
	print("SUPPORT settlement repairs live ",node.find_children("*","StaticBody3D",true,false).size())
