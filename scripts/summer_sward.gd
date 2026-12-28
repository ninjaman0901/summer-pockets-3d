extends RefCounted
## One four-channel brush atlas, generated numerically by bake_sward_controls.py.
## Maps only the visible skin. It never adds a mesh, node, collider or decal.
const SHADER := preload("res://lighting/summer_sward.gdshader")
const MASK := "res://lighting/sward_controls.dat"
static var _strokes:ImageTexture
static var _paints:Dictionary = {}

static func paint(domain:int) -> ShaderMaterial:
	if _paints.has(domain):
		return _paints[domain] as ShaderMaterial
	if _strokes == null:
		var bytes:=FileAccess.get_file_as_bytes(MASK)
		if bytes.size()!=768*768*4:
			push_error("Bad summer ground control field.")
			return null
		var data:=Image.create_from_data(768,768,false,Image.FORMAT_RGBA8,bytes)
		data.generate_mipmaps()
		_strokes=ImageTexture.create_from_image(data)
	var mat:=ShaderMaterial.new()
	mat.shader=SHADER
	mat.set_shader_parameter("brush",_strokes)
	mat.set_shader_parameter("domain",domain)
	if domain==3:
		var sky:=Image.create_from_data(1024,512,false,Image.FORMAT_RGBA8,FileAccess.get_file_as_bytes("res://lighting/ao_ceiling.dat"))
		sky.generate_mipmaps()
		mat.set_shader_parameter("grove_light",ImageTexture.create_from_image(sky))
	_paints[domain]=mat
	return mat
