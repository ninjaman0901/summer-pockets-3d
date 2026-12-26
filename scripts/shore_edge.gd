extends RefCounted
## An isolated, low sea-edge walk on the existing C03/C04 sand. No changes
## to the terrain, controller, road network, map labels, or pier collisions.
const SCENE = preload("res://assets/village/C034_ShoreEdge.glb")
const FINISH = preload("res://lighting/headland_finish.gdshader")

static func apply_to(parent: Node3D) -> void:
	if not parent.has_node("C03_Seahouse") or not parent.has_node("C04_Breakwater") or parent.has_node("C034_ShoreEdge"):
		return
	var shore := SCENE.instantiate() as Node3D
	shore.name = "C034_ShoreEdge"
	shore.position = Vector3(-130, 0, -225)
	for child in shore.find_children("*", "MeshInstance3D", true, false):
		var part := child as MeshInstance3D
		part.visibility_range_end = 198.0
		match String(part.name):
			"SaltMyrtle", "ShingleStone":
				var mat := ShaderMaterial.new()
				mat.shader = FINISH
				mat.set_shader_parameter("face_type", 0 if part.name == &"SaltMyrtle" else 1)
				part.material_override = mat
			"CastConcrete", "EdgesAndSills":
				# Never let automatic LOD turn the fitted surface into floating
				# triangles, or let a paper-thin expansion joint shadow the road.
				part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				part.lod_bias = 256.0
			"SeaBindweed":
				part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				part.visibility_range_end = 85.0
	# Only the brown BeachWalk veneer crossed the white line and asphalt.
	# The new fitted apron starts at the seaward shoulder; no collider is
	# hidden or changed and the rest of the BeachRoad mesh stays intact.
	var ground := parent.get_parent().get_node_or_null("IslandTerrain")
	if ground:
		var strip := ground.find_child("BeachWalk", true, false) as MeshInstance3D
		if strip:
			strip.visible = false
	parent.add_child(shore)
