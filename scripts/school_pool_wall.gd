extends RefCounted
## The concrete is entirely bent geometry. The shader adds mineral flecks,
## not fake wall height, cracks, outline diamonds or alpha holes.
static func dress(wall:Node3D) -> void:
	for child in wall.find_children("*","MeshInstance3D",true,false):
		var mesh := child as MeshInstance3D
		var finish:=ShaderMaterial.new()
		finish.shader=preload("res://lighting/school_pool_wall.gdshader")
		finish.set_shader_parameter("coat",1 if String(mesh.name)=="PoolWallBands" else 0)
		mesh.material_override=finish
		mesh.lod_bias=8.0
