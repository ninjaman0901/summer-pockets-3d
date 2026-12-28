extends RefCounted
## A solid local skin, not camera bob or a detached path above the island.
const MODEL := preload("res://assets/village/MountainTrail.glb")
const FINISH := preload("res://lighting/forest_floor.gdshader")

static func apply_to(parent: Node3D) -> void:
	if parent.has_node("MountainTrail"):
		return
	var trail := MODEL.instantiate() as Node3D
	trail.name = "MountainTrail"
	trail.position = Vector3(-150.,0.,130.)
	for child in trail.find_children("*","MeshInstance3D",true,false):
		var piece := child as MeshInstance3D
		if String(piece.name).begins_with("MountainEarth"):
			var soil:=preload("res://scripts/summer_sward.gd").paint(3)
			piece.material_override = soil
			# Keep summit rim, hairpin cuts and buried edges on the collision mesh.
			piece.lod_bias = 256.
		else:
			piece.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			# Visibility culling is evaluated at the AABB centre. This batch
			# spans both ends of the hike; a short radius hides the trailhead.
			piece.visibility_range_end = 135.
			piece.visibility_range_end_margin = 6.
			piece.lod_bias = 4.
			if String(piece.name) == "WoodlandFringe":
				var grass := ShaderMaterial.new()
				grass.shader = FINISH
				grass.set_shader_parameter("fringe",true)
				piece.material_override = grass
	parent.add_child(trail)
