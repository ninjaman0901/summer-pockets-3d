extends RefCounted

static func dress(root:Node3D)->void:
	for candidate in root.find_children("*","MeshInstance3D",true,false):
		var part:=candidate as MeshInstance3D
		var key:=String(part.name)
		var mat:=ShaderMaterial.new()
		if key=="ForestBark":preload("res://scripts/school_trees.gd").branches(part,root)
		if key=="LowerBank":
			mat.shader=preload("res://lighting/school_banks_natural.gdshader")
			mat.set_shader_parameter("brush",preload("res://scripts/summer_sward.gd").paint(0).get_shader_parameter("brush"))
		elif key.contains("Road"):
			mat.shader=preload("res://lighting/campus_entry.gdshader")
			mat.set_shader_parameter("brush",preload("res://scripts/summer_sward.gd").paint(0).get_shader_parameter("brush"))
			part.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		else:
			mat.shader=preload("res://lighting/lane_paint.gdshader")
			mat.set_shader_parameter("finish",1 if key=="HamRoof" else (4 if key=="HamGlass" else (3 if key=="LaneSteel" else (2 if key.contains("Stone") else 0))))
			part.add_to_group("NorthPaint")
		part.material_override=mat
		part.lod_bias=128. if key=="ForestBark" else 12.
