extends RefCounted
## Suppress old scatter within the replacement frontage and wooded edge.
static func covers(p:Vector3)->bool:
	if p.x > -251.8 and p.x < -210.0 and p.z < -215.0 and p.z > -287.0:
		return true
	if p.x > -327.0 and p.x < -257.0 and p.z > -288.0 and p.z < -261.5:
		return true
	if p.x > -345.8 and p.x < -232.0 and p.z > -207.2 and p.z < -164.0:
		return true
	if p.x > -343.0 and p.x < -240.0 and p.z > -263.0 and p.z < -110.0:
		return true
	if p.x < -471.0 or p.x > -424. or p.z < -296. or p.z > -251.:
		return false
	if p.z < -282.0 and p.x < -466.9:
		return false
	if p.x < -455.0 and p.z > -279.0:
		return false
	for step in preload("res://assets/village/school_grade.json").data.branch:
		if Vector2(p.x-step[0],p.z-step[2]).length_squared() < 46.24:
			return true
	return false

static func dress(root:Node3D)->void:
	for m in root.find_children("*","MeshInstance3D",true,false):
		var mat:=ShaderMaterial.new()
		var key:=String(m.name)
		if key=="SchoolBark":preload("res://scripts/school_trees.gd").transplant(m)
		if key in ["SchoolLaneCut","SchoolBank","SchoolEastBank","SchoolWestBank"]:
			mat.shader=preload("res://lighting/school_banks_natural.gdshader")
			preload("res://scripts/home_approaches.gd").bind(mat)
			mat.set_shader_parameter("brush",preload("res://scripts/summer_sward.gd").paint(0).get_shader_parameter("brush"))
		elif key=="SchoolShortcut":
			mat.shader=preload("res://lighting/lane_concrete.gdshader")
			m.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		else:
			mat.shader=preload("res://lighting/lane_paint.gdshader")
			mat.set_shader_parameter("finish",{"TinEaves":1,"MetalDrips":3,"HamGlass":4,"HamRidges":1,"HamStones":2,"SchoolBlock":2,"SchoolSteel":3}.get(key,0))
			m.add_to_group("NorthPaint")
		m.material_override=mat
		m.lod_bias=128. if key=="SchoolBark" else 12.

static func dress_campus(root:Node3D)->void:
	for m in root.find_children("*","MeshInstance3D",true,false):
		var mat:=ShaderMaterial.new()
		var key:=String(m.name)
		if key=="SchoolBark":preload("res://scripts/school_trees.gd").transplant(m)
		if key=="GateRoad":
			mat.shader=preload("res://lighting/campus_entry.gdshader")
			mat.set_shader_parameter("brush",preload("res://scripts/summer_sward.gd").paint(0).get_shader_parameter("brush"))
			m.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		else:
			mat.shader=preload("res://lighting/lane_paint.gdshader")
			mat.set_shader_parameter("finish",2 if key in ["GatePiers","RetainingStone"] else 0)
			m.add_to_group("NorthPaint")
		m.material_override=mat
		m.lod_bias=9.5
