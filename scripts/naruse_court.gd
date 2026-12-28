extends RefCounted
## A private courtyard above WestRoad. The door is an exterior, not a portal.
## A new composite site: no assumption of a canonical walk to the shoreline.
const STUDY = preload("res://assets/village/NaruseCourt.glb")
const FINISH := preload("res://lighting/naruse_court.gdshader")
const PARTS := ["Stonework", "Cypress", "PaperGlass", "Kawara", "Reed", "Garden", "Lime", "SmallDetails"]

static func build(parent: Node3D) -> void:
	if parent.has_node("NaruseCourt"):
		return
	var yard := STUDY.instantiate() as Node3D
	yard.name = "NaruseCourt"
	yard.position = Vector3(-383.0, 4.52, -45.0)
	yard.rotation.y = -PI * 0.5
	for node in yard.find_children("*", "MeshInstance3D", true, false):
		var item := node as MeshInstance3D
		var material := ShaderMaterial.new()
		material.shader = FINISH
		material.set_shader_parameter("part", PARTS.find(String(item.name)))
		item.material_override = material
		item.lod_bias = 3.0
		item.visibility_range_end = 228.0
		match String(item.name):
			"Stonework":
				item.lod_bias = 6.0
			"SmallDetails":
				item.visibility_range_end = 54.0
				item.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			"PaperGlass":
				item.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	# The GLB proxy is a triangle skin; a flight probe that starts behind
	# a shut door must still fail the capsule-fit check and return outside.
	var sealed := StaticBody3D.new()
	sealed.name = "ExteriorOnly"
	sealed.set_meta(&"no_landing", true)
	yard.add_child(sealed)
	_fill(sealed,Vector3(0,-.797,0),Vector3(15.98,1.56,15.95))
	_fill(sealed,Vector3(-1.455,2.51,-3.414),Vector3(10.456,5.07,5.36))
	_fill(sealed,Vector3(1.614,2.13,-.356),Vector3(4.31,4.31,.716))
	_fill(sealed,Vector3(5.426,2.835,-.86),Vector3(3.29,5.75,10.214))
	_fill(sealed,Vector3(5.688,1.210,4.831),Vector3(3.55,2.411,1.357))
	parent.add_child(yard)

static func _fill(body: StaticBody3D, p: Vector3, size: Vector3) -> void:
	var solid := BoxShape3D.new()
	solid.size = size
	var piece := CollisionShape3D.new()
	piece.shape = solid
	piece.position = p
	body.add_child(piece)
