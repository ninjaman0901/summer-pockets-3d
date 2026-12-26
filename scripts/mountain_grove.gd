extends RefCounted
## Authored geometry for the forest passage, grounded against MountainTrail.
## Distinct walking landmarks, not quest givers or a story sequence.
const SCENE = preload("res://assets/village/MountainGrove.glb")
const SURFACE = preload("res://lighting/mountain_grove.gdshader")

static func apply_to(parent: Node3D) -> void:
	if parent.has_node("MountainGrove"):
		return
	var grove := SCENE.instantiate() as Node3D
	grove.name = "MountainGrove"
	grove.position = Vector3(-146.,0.,130.)
	var shaders: Array[ShaderMaterial] = []
	for i in range(5):
		var surface := ShaderMaterial.new()
		surface.shader = SURFACE
		surface.set_shader_parameter("finish",i)
		shaders.append(surface)
	for child in grove.find_children("*","MeshInstance3D",true,false):
		var part := child as MeshInstance3D
		part.lod_bias = 2.15
		var kind := 0
		match String(part.name):
			"OldFork", "TrailWood":
				part.lod_bias = 3.1
			"CitronCrown", "ForestCover", "LayeredHedge":
				kind = 1
			"StoneAlcove", "MossStone":
				kind = 2
				part.lod_bias = 3.5
			"Runnel":
				kind = 3
				part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				part.visibility_range_end = 45.
			"NestHouse":
				kind = 4
				part.lod_bias = 12.
			"PebbleOffering":
				part.visibility_range_end = 48.
				part.lod_bias = 6.
			"CitronSprays", "HedgeSprays", "SwordGrass":
				part.visibility_range_end = 128.
				part.visibility_range_end_margin = 12.
				part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				part.lod_bias = 1.35
			_:
				continue
		if part.name not in [&"CitronSprays",&"HedgeSprays",&"SwordGrass",&"PebbleOffering"]:
			part.material_override = shaders[kind]
	parent.add_child(grove)

