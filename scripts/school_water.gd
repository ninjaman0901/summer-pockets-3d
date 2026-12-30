extends RefCounted
## Pool screen is an opaque surface; no-swim and flight proxies are independent.
static func apply_to(building: Node3D) -> void:
	var paint := preload("res://lighting/lane_paint.gdshader")
	var finishes := { "B03Stone": 2, "B03Steel": 3, "B03Plaster": 2, "B03Glass": 4}
	for part in building.find_children("*", "MeshInstance3D", true, false):
		var instance := part as MeshInstance3D
		var material := ShaderMaterial.new()
		match String(part.name):
			"B03Green":
				material.shader=preload("res://lighting/lane_foliage.gdshader")
			"AtticWood","AtticBeam","AtticClutter","AtticCloth","AtticSteel","SchoolSashTimber","EntrySashTimber":
				material.shader=preload("res://lighting/school_attic.gdshader")
				instance.add_to_group("NorthPaint")
				if String(part.name)=="AtticBeam":material.set_shader_parameter("grain_type",3)
				if String(part.name)=="AtticSteel":
					material.set_shader_parameter("grain_type",1)
				elif String(part.name)=="AtticCloth":
					material.set_shader_parameter("grain_type",2)
			"AtticGlass","SchoolSashGlass","EntrySashGlass":
				material.shader=preload("res://lighting/attic_glass.gdshader")
				instance.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			"SchoolWinGlass":
				material.shader=preload("res://lighting/school_window_glass.gdshader")
				instance.add_to_group("NorthPaint")
				instance.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			"AtticLight","AtticDust":
				material.shader=preload("res://lighting/attic_shaft.gdshader")
				material.set_shader_parameter("mote",String(part.name)=="AtticDust")
				instance.add_to_group("NorthPaint")
				instance.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			"SchoolGymside","B03Tiles","B03Paving","B03Wood","B03Plaster","B03Steel","B03Glass":
				material.shader=preload("res://lighting/school_architecture.gdshader")
				var kinds:={"B03Paving": 1,"B03Wood": 2,"B03Steel": 3,"B03Glass": 4,"SchoolGymside": 5,"B03Tiles": 6}
				material.set_shader_parameter("finish",kinds.get(String(part.name),0))
				instance.add_to_group("NorthPaint")
			"PoolWater":
				material.shader=preload("res://lighting/school_water.gdshader")
				instance.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			_:
				material.shader=paint
				material.set_shader_parameter("finish",finishes.get(String(part.name),0))
				instance.add_to_group("NorthPaint")
		instance.material_override=material
		instance.lod_bias=12.
	for pattern in ["SchoolPoolNoLanding*", "LadderRail*", "OutlookSill*"]:
		for node in building.find_children(pattern, "StaticBody3D", true, false):
			node.set_meta(&"no_landing", true)
	preload("res://scripts/pool_restroom_trim.gd").dress(building)
	preload("res://scripts/school_yard_trim.gd").dress(building)
