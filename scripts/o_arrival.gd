extends RefCounted
## One proper rotation for road, houses, shop, trellis and paint. The actual
## contact surfaces are static mesh collisions, not camera-dependent ramps.
const ANGLE := 2.278451355
const OFFSET := Vector3(-517.460642432,0.000000000,413.248398695)

static func transfer()->Transform3D:
	return Transform3D(Basis(Vector3.UP,-ANGLE),OFFSET)

static func local_point(p:Vector3)->Vector3:
	return Basis(Vector3.UP,ANGLE)*(p-OFFSET)

static func dress(node:Node3D)->void:
	if node.name==&"NorthRevival":
		preload("res://scripts/shore_finish.gd").dress(node)
	for entry in node.find_children("*","MeshInstance3D",true,false):
		var part:=entry as MeshInstance3D
		var key:=String(part.name)
		var mat:=ShaderMaterial.new()
		if key=="OReturnHill":
			mat.shader=preload("res://lighting/o_return.gdshader")
		elif key in ["ORollingBank","SchoolLaneCut"]:
			mat.shader=preload("res://lighting/o_lane_banks.gdshader")
		elif key in ["SchoolShortcut","OTrack"]:
			mat.shader=preload("res://lighting/lane_concrete.gdshader")
			part.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		elif key in ["SchoolBlock","SchoolSteel","SchoolBark"]:
			mat.shader=preload("res://lighting/o_lane_paint.gdshader")
			mat.set_shader_parameter("finish",{"SchoolBlock":2,"SchoolSteel":3}.get(key,0))
			part.add_to_group("NorthPaint")
		else:
			continue
		# The original shore pass registers these before the shader swap.
		if key in ["OReturnHill","OTrack"] and part.is_in_group("NorthPaint"):
			part.remove_from_group("NorthPaint")
		part.material_override=mat
		part.lod_bias=3.0 if key=="OReturnHill" else 128.0
