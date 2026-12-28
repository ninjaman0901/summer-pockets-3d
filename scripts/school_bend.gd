extends RefCounted
## A local mineral break on the downhill face only. Like BankRail, world origin.
static func mount(node:Node3D) -> void:
	if node.name != "BankRail" or node.has_node("SchoolBend"):
		return
	var cheek := preload("res://assets/village/SchoolBend.glb").instantiate() as Node3D
	cheek.name = "SchoolBend"
	var bytes := FileAccess.get_file_as_bytes("res://lighting/cove_limestone.dat")
	assert(bytes.size()==512*512*4)
	var ink := Image.create_from_data(512,512,false,Image.FORMAT_RGBA8,bytes)
	ink.generate_mipmaps()
	var wash := ImageTexture.create_from_image(ink)
	for item in cheek.find_children("*","MeshInstance3D",true,false):
		var part := item as MeshInstance3D
		var mat := ShaderMaterial.new()
		mat.shader = preload("res://lighting/school_bend.gdshader")
		mat.set_shader_parameter("bend_wash",wash)
		mat.set_shader_parameter("vine",part.name=="BendVines")
		part.material_override = mat
		part.lod_bias = 36.
		part.add_to_group("NorthPaint")
	node.add_child(cheek)
