extends RefCounted
## A sheltered outer shore beyond the end of JettyLane. Authored locally;
## the walk to it is an interpretation, not surveyed world coordinates.
const MODEL = preload("res://assets/village/OuterShelf.glb")
const MINERAL = preload("res://lighting/outer_shelf.gdshader")
const LEAF = preload("res://lighting/headland_finish.gdshader")

static func apply_to(parent: Node3D) -> void:
	if parent.has_node("OuterShelf"):
		return
	var shore := MODEL.instantiate() as Node3D
	shore.name = "OuterShelf"
	shore.position = Vector3(-252, 0, -292)
	shore.rotation_degrees.y = -90.0
	var finish := {"SeaApron":0, "SaltGranite":1, "WeatheredCement":2, "DykeAndMortar":3}
	for child in shore.find_children("*", "MeshInstance3D", true, false):
		var part := child as MeshInstance3D
		var key := String(part.name)
		part.visibility_range_end = 210.0
		if finish.has(key):
			var mat := ShaderMaterial.new()
			mat.shader = MINERAL
			mat.set_shader_parameter("surface",finish[key])
			part.material_override = mat
		if key == "ShoreLaurel":
			var mat := ShaderMaterial.new()
			mat.shader = LEAF
			mat.set_shader_parameter("face_type",0)
			part.material_override = mat
		if key in ["SeaApron","DykeAndMortar","WeatheredCement","SandPaint"]:
			part.lod_bias = 256.0
		if key in ["SandPaint","RootGrass","SmallShapes"]:
			part.visibility_range_end = 81.0
		if key in ["SeaApron","RootGrass","SandPaint"]:
			part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	# Keep flight-mode landings on the visible ground rather than on soft
	# scenery, inside the rock stack or on reinforced concrete lintels.
	for body in shore.find_children("*", "StaticBody3D", true, false):
		if body.name in [&"CapeRock", &"ShelterWall"]:
			body.set_meta(&"no_landing", true)
	parent.add_child(shore)

