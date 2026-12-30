extends Node3D
## Attached once to the actual B02_Shop shell. The glass, both panels and
## both solid leaves share one position, including the closed state in photos.
const PANE := preload("res://lighting/marin_glass.gdshader")
const SURFACE := preload("res://lighting/marin_room.gdshader")
const FRONT_Z := 1.61
const TRACK := 0.93
var fraction := 0.0
var _leaves: Array[AnimatableBody3D] = []
var _joinery: Array[MeshInstance3D] = []
var _panes: Array[MeshInstance3D] = []
var _player: Node3D


func mount(building: Node3D) -> void:
	name = &"MarinAccess"
	building.add_child(self)
	var frost := ShaderMaterial.new()
	frost.shader = PANE
	for label in ["MarinSash", "MarinDoorLPane", "MarinDoorRPane", "MarinVent"]:
		var pane := building.get_node(NodePath(label)) as MeshInstance3D
		pane.material_override = frost
		pane.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		pane.add_to_group("NorthPaint")
	for label in ["MarinTV", "MarinFloor"]:
		var mesh := building.get_node(NodePath(label)) as MeshInstance3D
		var mat := ShaderMaterial.new()
		mat.shader = SURFACE
		mat.set_shader_parameter("screen_glass", label == "MarinTV")
		mesh.material_override = mat
		mesh.add_to_group("NorthPaint")
	for side in ["L", "R"]:
		var frame := building.get_node(NodePath("MarinDoor" + side)) as MeshInstance3D
		var pane := building.get_node(NodePath("MarinDoor" + side + "Pane")) as MeshInstance3D
		_joinery.append(frame)
		_panes.append(pane)
		var leaf := AnimatableBody3D.new()
		leaf.name = "Slide" + side
		leaf.collision_layer = 1
		leaf.collision_mask = 0
		leaf.sync_to_physics = false
		var solid := CollisionShape3D.new()
		var box := BoxShape3D.new()
		box.size = Vector3(1.248, 2.34, 0.088)
		solid.shape = box
		leaf.add_child(solid)
		add_child(leaf)
		_leaves.append(leaf)
	_move_panels()


func _move_panels() -> void:
	for i in 2:
		var normal_x := -1.0 if i == 0 else 1.0
		var offset := TRACK * fraction * normal_x
		_joinery[i].position.x = offset
		_panes[i].position.x = offset
		_leaves[i].position = Vector3(-1.0 + normal_x * 0.625 + offset, 1.22, FRONT_Z)


func _physics_process(delta: float) -> void:
	# Player is added after village placement. Avoid a per-frame scene search,
	# and keep the doors usable after a return to the island.
	if not is_instance_valid(_player):
		_player = get_node_or_null("../../../Player") as Node3D
	var inside := false
	if is_instance_valid(_player) and _player.is_inside_tree():
		var p := to_local(_player.global_position)
		var hold := 0.22 if fraction > 0.0 else 0.0
		inside = absf(p.y) < 2.0 and absf(p.x + 1.0) < 1.6 + hold and absf(p.z - FRONT_Z) < 1.85 + hold
	var next := move_toward(fraction, 1.0 if inside else 0.0, delta * (5.6 if inside else 2.1))
	if next != fraction:
		fraction = next
		_move_panels()
