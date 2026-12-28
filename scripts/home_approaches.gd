extends RefCounted
## One R8 pressure field for the two settled hills. Underlying meshes and
## collision are unchanged. Every road, entry and room has its own material.
static var _pressure:ImageTexture

static func bind(mat:ShaderMaterial)->void:
	if _pressure==null:
		var bytes:=FileAccess.get_file_as_bytes("res://lighting/home_approaches.dat")
		if bytes.size()!=928*528:
			push_error("Expected a 928 x 528 home approach mask")
			return
		var soil:=FileAccess.get_file_as_bytes("res://lighting/swale.dat")
		assert(soil.size()==928*528)
		bytes.append_array(soil)
		var im:=Image.create_from_data(928,1056,false,Image.FORMAT_R8,bytes)
		im.generate_mipmaps()
		_pressure=ImageTexture.create_from_image(im)
	mat.set_shader_parameter("home_pressure",_pressure)
