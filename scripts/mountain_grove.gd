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


	# M. This grove and its collisions are constructed before the player is
	# released. The grove is parented at the original production origin.
	var bend := preload("res://assets/village/AoBend.glb").instantiate() as Node3D
	bend.name="GrayBend"
	bend.position=-grove.position
	grove.add_child(bend)
	var tree := preload("res://assets/village/AoCitron.glb").instantiate() as Node3D
	tree.name="OrangeGrove"
	tree.position=Vector3(-96.5,43.68,110.85)-grove.position
	tree.rotation.y=-PI*.5
	grove.add_child(tree)
	var solid:=StaticBody3D.new()
	solid.name="TreeFeet"
	solid.position=-grove.position
	grove.add_child(solid)
	for row in preload("res://assets/village/ao_woods.json").data.stems+preload("res://assets/village/ao_poles.json").data:
		var trunk:=CylinderShape3D.new()
		trunk.height=4.2
		trunk.radius=row[3]
		var c:=CollisionShape3D.new()
		c.position=Vector3(row[0],row[1]+1.7,row[2])
		c.shape=trunk
		solid.add_child(c)
