extends RefCounted
## Keep the painted finish local to C01. No per-frame script or collision edits.
const SWAY := preload("res://lighting/headland_grass.gdshader")
const PAINT := preload("res://lighting/headland_finish.gdshader")

static func apply_to(building: Node3D) -> void:
	for node in building.find_children("*", "MeshInstance3D", true, false):
		var mesh := node as MeshInstance3D
		var kind := -1
		match String(mesh.name):
			"Windpine_Sprays", "LittoralScrub":
				kind = 0
			"SaltGranite":
				kind = 1
			"WornShellTrack":
				kind = 2
				mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			"ShoreDaisies", "BentSedges":
				mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				var mat := ShaderMaterial.new()
				mat.shader = SWAY
				mesh.material_override = mat
		if kind >= 0:
			var mat := ShaderMaterial.new()
			mat.shader = PAINT
			mat.set_shader_parameter("face_type", kind)
			mesh.material_override = mat

