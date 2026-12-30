extends Node3D
## Standalone day facade. The closed bays keep their dark vertical rhythm. As the
## visitor reaches the porch the leaves travel in front of the side panels, not
## into the visitor. Their collision boxes are linked to the same displacement.
const HALF := 1.80
const TRACK := -10.26
var _hall: Node3D
var _visitor: CharacterBody3D
var _left: MeshInstance3D
var _right: MeshInstance3D
var _lbody: AnimatableBody3D
var _rbody: AnimatableBody3D
var _left_x := 0.0
var _right_x := 0.0
var _travel := 0.0
var _hold := 0.0

func _ready() -> void:
	name = "ShrineLattice"
	_hall = get_parent() as Node3D
	_left = _hall.find_child("HaidenLeft", true, false) as MeshInstance3D
	_right = _hall.find_child("HaidenRight", true, false) as MeshInstance3D
	if _left == null or _right == null:
		push_error("Missing shrine leaf, keeping traditional passage clear.")
		if _left: _left.hide()
		if _right: _right.hide()
		set_physics_process(false)
		return
	_left_x = _left.position.x
	_right_x = _right.position.x
	_lbody = _body("SlideLeft", -1.0)
	_rbody = _body("SlideRight", 1.0)
	process_physics_priority = -8

func _body(id: String, side: float) -> AnimatableBody3D:
	var door := AnimatableBody3D.new()
	door.name = id
	door.sync_to_physics = false
	var shell := CollisionShape3D.new()
	var solid := BoxShape3D.new()
	solid.size = Vector3(HALF, 2.15, 0.095)
	shell.shape = solid
	shell.position = Vector3(side * 0.5 * HALF, 1.955, TRACK)
	door.add_child(shell)
	add_child(door)
	return door

func _physics_process(delta: float) -> void:
	if not is_instance_valid(_visitor):
		_visitor = _hall.get_node_or_null("../../../Player") as CharacterBody3D
		if _visitor == null:
			return
	if _travel == 0.0 and _visitor.global_position.distance_squared_to(_hall.global_position) > 420.0:
		return
	var local := _hall.to_local(_visitor.global_position)
	var dz := absf(local.z - TRACK)
	var dx := absf(local.x)
	var nearby := dx < 2.12 and dz < 2.32 and local.y > -0.50 and local.y < 3.05
	# Keep doors clear when the visitor moves sideways near either pocket.
	if nearby or (_travel > 0.0 and dz < 0.76 and dx < 4.08):
		_hold = 0.55
	else:
		_hold = maxf(0.0, _hold - delta)
	var goal := HALF if _hold > 0.0 else 0.0
	var next := move_toward(_travel, goal, delta * (6.0 if goal > 0.0 else 2.1))
	# An arrival via a very fast step or a teleport must never spawn inside a leaf.
	if nearby and dz < 0.62:
		next = HALF
	if next == _travel:
		return
	_travel = next
	_left.position.x = _left_x - _travel
	_right.position.x = _right_x + _travel
	_lbody.position.x = -_travel
	_rbody.position.x = _travel
