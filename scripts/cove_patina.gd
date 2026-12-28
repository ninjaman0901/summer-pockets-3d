extends RefCounted
## J / display only, uses the original KamomeCove origin, sky and time of day.
static func apply(node: Node3D) -> void:
	if node.name != "KamomeCove" or node.has_node("CoveLedge"):
		return
	var tones := FileAccess.get_file_as_bytes("res://lighting/cove_limestone.dat")
	assert(tones.size()==512*512*4)
	var ink := Image.create_from_data(512,512,false,Image.FORMAT_RGBA8,tones)
	ink.generate_mipmaps()
	var texture := ImageTexture.create_from_image(ink)
	preload("res://scripts/summer_sward.gd").paint(2).set_shader_parameter("fork_ink", texture)
	var extra := preload("res://assets/village/CoveLedge.glb").instantiate() as Node3D
	extra.name = "CoveLedge"
	node.add_child(extra)
	var layer := 0
	for label in ["EarthRock","MetalTrim","TimberWood","CoveShelves","CoveVines"]:
		layer += 1
		var part := node.find_child(label,true,false) as MeshInstance3D
		assert(part != null)
		var mat := part.material_override as ShaderMaterial
		if layer>3:
			mat = ShaderMaterial.new()
			mat.shader = preload("res://lighting/anime_building.gdshader")
			mat.set_shader_parameter("finish",8)
			part.material_override = mat
			part.lod_bias = 20.0
			part.add_to_group("NorthPaint")
		else:
			assert(mat != null)
			mat.set_shader_parameter("old_rail_field",preload("res://scripts/woodland_street.gd").rail())
		mat.set_shader_parameter("cove_ink",texture)
		mat.set_shader_parameter("cove_layer",layer)
