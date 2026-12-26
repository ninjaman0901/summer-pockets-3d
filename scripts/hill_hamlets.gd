extends RefCounted
## An instance-only refit on both sides of the MarketStreet bend.
## Preserve all shared H_* models, building transforms, wall and post hulls.
const KIT := preload("res://assets/village/HillHamlets.glb")
const FINISH := preload("res://lighting/hill_hamlets.gdshader")
const FIRST := 14
const LOT_X := [-343, -351, -359, -367, -345, -353, -361, -369, -377]
const PLINTH_H := [0.79, 0.54, 0.93, 0.62, 0.53, 0.94, 0.71, 0.65, 0.87]

static func dress(building: Node3D, index: int) -> void:
	var i := index - FIRST
	if i < 0 or i >= LOT_X.size() or building.has_node("MarketFacade"):
		return
	# If the manifest is ever reordered, leave the existing house in place.
	var expected := Vector3(LOT_X[i], 4.1, -3 if i < 4 else -21)
	var front := Vector3.FORWARD if i < 4 else Vector3.BACK
	if not building.position.is_equal_approx(expected) or not building.basis.z.is_equal_approx(front):
		return
	var scene := KIT.instantiate()
	var facade := scene.get_node_or_null("Terrace_%02d" % index) as MeshInstance3D
	if facade == null or facade.mesh == null:
		scene.free()
		push_warning("Missing MarketStreet house %d. Keeping the original." % index)
		return
	scene.remove_child(facade)
	scene.free()
	# House hulls are separate static nodes. Hide only the original renderers.
	for child in building.find_children("*", "MeshInstance3D", true, false):
		(child as MeshInstance3D).visible = false
	facade.name = "MarketFacade"
	facade.lod_bias = 4.0
	var mat := ShaderMaterial.new()
	mat.shader = FINISH
	facade.material_override = mat
	building.add_child(facade)

	# A planted fieldstone bed to the right, never across the recessed door.
	var body := StaticBody3D.new()
	body.name = "RaisedStoneBed"
	var shape := BoxShape3D.new()
	var end_z := 2.95 if index % 2 else 2.87
	var height := float(PLINTH_H[i]) + 0.04
	shape.size = Vector3(2.37, height + 0.42, end_z - 1.91)
	var collision := CollisionShape3D.new()
	collision.shape = shape
	collision.position = Vector3(1.265, (height - 0.42) * 0.5, (end_z + 1.91) * 0.5)
	body.add_child(collision)
	# The small porch roof keeps the occupied strip under the eaves clear
	# when stepping out of flight mode. The street and doorway stay open.
	var eave := CollisionShape3D.new()
	var eave_box := BoxShape3D.new()
	eave_box.size = Vector3(5.8, 0.14, 1.07)
	eave.shape = eave_box
	eave.position = Vector3(0.0, 2.60, 2.456)
	body.add_child(eave)
	building.add_child(body)

