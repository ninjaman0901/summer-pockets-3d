## Port2 legacy only: the side ramp and projecting pier have been retired.
## For the current U berth run verify_harbor.gd and verify_vacant.gd.
extends SceneTree
## Independent headless walk. Starts from the shipping main scene, uses the
## same physical WASD keys as a visitor, and never repositions the player.

const AXIS_X: float = 18.0
const SPAWN_Z: float = 78.0
const ENTRY_TOP_Z: float = 36.9
const PIER_OUTER_Z: float = 92.6
const GANGWAY_Z: float = 86.8
const FERRY_X: float = 24.25
const DOCK_Y: float = 2.0

var _player: CharacterBody3D
var _rotated_port: bool = false
var _checks: int = 0
var _failures := PackedStringArray()
var _worst_frame: float = 0.0
var _max_air: int = 0
var _air: int = 0
var _max_abs_axis_delta: float = 0.0
var _step_y: Array[float] = []


func _initialize() -> void:
	call_deferred("_run")


func _test(passed: bool, meaning: String) -> void:
	_checks += 1
	print(("PASS " if passed else "FAIL ") + meaning)
	if not passed:
		_failures.append(meaning)


func _ticks(n: int) -> void:
	for i in range(n):
		await physics_frame


func _key(key: Key, down: bool) -> void:
	var event := InputEventKey.new()
	event.physical_keycode = key
	event.pressed = down
	Input.parse_input_event(event)
	Input.flush_buffered_events()


func _to_world(v: Vector3) -> Vector3:
	return Vector3(v.z - 38.0, v.y, 23.0 - v.x) if _rotated_port else v


func _from_world(v: Vector3) -> Vector3:
	return Vector3(23.0 - v.z, v.y, v.x + 38.0) if _rotated_port else v


func _dock_pos() -> Vector3:
	return _from_world(_player.global_position)


func _metric(axis: int) -> float:
	return _dock_pos()[axis]


func _hold_to(key: Key, axis: int, threshold: float, geometric_direction: float, axial: bool) -> bool:
	_key(key, true)
	var done := false
	var furthest: float = _metric(axis) * geometric_direction
	var idle: int = 0
	for tick in range(1610):
		var before: Vector3 = _dock_pos()
		if _metric(axis) * geometric_direction >= threshold * geometric_direction:
			done = true
			break
		await physics_frame
		var now: Vector3 = _dock_pos()
		var physical_distance: float = now.distance_to(before)
		_worst_frame = maxf(_worst_frame, physical_distance)
		_air = 0 if _player.is_on_floor() else _air + 1
		_max_air = maxi(_max_air, _air)
		if axial:
			_max_abs_axis_delta = maxf(_max_abs_axis_delta, absf(now.x - AXIS_X))
			if before.z > now.z and now.z <= 59.0 and now.z >= 36.0:
				_step_y.append(now.y)
		var progress: float = _metric(axis) * geometric_direction
		if progress > furthest + 0.025:
			furthest = progress
			idle = 0
		else:
			idle += 1
		if idle >= 76:
			break
	_key(key, false)
	await _ticks(9)
	return done


func _ground(at: Vector3, depth: float) -> Dictionary:
	var exclude: Array[RID] = [_player.get_rid()]
	var origin: Vector3 = _to_world(at)
	var query := PhysicsRayQueryParameters3D.create(origin, origin - Vector3.UP * depth, 1, exclude)
	return _player.get_world_3d().direct_space_state.intersect_ray(query)


func _ground_name(hit: Dictionary) -> String:
	if hit.is_empty():
		return ""
	var collider := hit.collider as Node
	return String(collider.get_path()) if collider else ""


func _run() -> void:
	var path := String(ProjectSettings.get_setting("application/run/main_scene", ""))
	var scene := load(path) as PackedScene
	if scene == null:
		push_error("No ordinary island entry scene: " + path)
		quit(2)
		return
	var island := scene.instantiate()
	root.add_child(island)
	await _ticks(24)
	_player = island.get_node_or_null("Player") as CharacterBody3D
	_test(_player != null, "normal game entry starts mannequin-free Player")
	if _player == null:
		quit(2)
		return
	_rotated_port = absf(_player.global_position.z - 5.0) < 0.3
	if _rotated_port:
		print("Ordinary world spawn: ", _player.global_position, "; subsequent result positions in structure-relative port frame.")
	var initial: Vector3 = _dock_pos()
	var actual_forward: Vector3 = -_player.global_basis.z
	var expected_spawn: bool = absf(initial.x - AXIS_X) < 0.10 and absf(initial.z - SPAWN_Z) < 0.16 and absf(initial.y - DOCK_Y) < 0.10
	_test(expected_spawn and _player.is_on_floor(), "start on the center of the new quay: " + str(initial))
	_test(actual_forward.dot(Vector3.LEFT if _rotated_port else Vector3.FORWARD) > 0.9986, "unmodified spawn faces inland along the port axis")
	if not expected_spawn:
		push_error("This is not Port V2.")
		quit(2)
		return

	var a_ok: bool = await _hold_to(KEY_W, 2, ENTRY_TOP_Z, -1.0, true)
	var upper: Vector3 = _dock_pos()
	_test(a_ok and upper.y > 6.0 and upper.y < 6.45, "only W climbs actual center stairs from pier to upper stone landing: " + str(upper))
	_test(_player.is_on_floor() and not bool(_player.get("is_flying")), "upper landing is on-foot and supported")
	var rises: int = 0
	for level: float in [2.4, 3.4, 4.4, 5.4, 6.02]:
		for y: float in _step_y:
			if absf(level - y) < 0.09:
				rises += 1
				break
	_test(rises == 5, "step ascent passed through five distributed height bands without teleport")
	var r_ok: bool = await _hold_to(KEY_S, 2, SPAWN_Z, 1.0, true)
	_test(r_ok and absf(_dock_pos().y - DOCK_Y) < 0.12 and _player.is_on_floor(), "only S walks directly back down the same axial stair: " + str(_dock_pos()))
	_test(_max_abs_axis_delta < 0.19, "combined axial walk drift stayed below 0.19 m: " + str(_max_abs_axis_delta))
	if not a_ok or not r_ok:
		print("SP_PORT_V2 ", _checks - _failures.size(), "/", _checks)
		quit(1)
		return

	var pier_ok: bool = await _hold_to(KEY_S, 2, PIER_OUTER_Z, 1.0, true)
	var pier: Vector3 = _dock_pos()
	var pier_bottom: Dictionary = _ground(Vector3(AXIS_X, 3.3, PIER_OUTER_Z), 5.0)
	var outside_bottom: Dictionary = _ground(Vector3(AXIS_X - 5.5, 3.3, PIER_OUTER_Z), 8.0)
	_test(pier_ok and absf(pier.y - DOCK_Y) < 0.12 and _player.is_on_floor(), "center quay has a walkable protruding seaward floor: " + str(pier))
	_test(not pier_bottom.is_empty() and absf(float(pier_bottom.position.y) - DOCK_Y) < 0.13,
		"seaward axis stands on an actual dock collision surface: " + _ground_name(pier_bottom))
	_test(outside_bottom.is_empty() or float(outside_bottom.position.y) < -0.12,
		"adjacent offshore column is water/seabed, not solid raised terrain")
	var quay_ok: bool = await _hold_to(KEY_W, 2, GANGWAY_Z, -1.0, true)
	_test(quay_ok, "return along the quay to the boarding opening")
	var gangway := island.find_child("PassableGangway", true, false) as Node3D
	var low_z := INF
	var high_z := -INF
	if gangway != null:
		for node in gangway.find_children("*", "CollisionShape3D", true, false):
			var collider := node as CollisionShape3D
			var shape := collider.shape as ConcavePolygonShape3D
			if shape == null:
				continue
			for point: Vector3 in shape.get_faces():
				var local_z: float = _from_world(collider.to_global(point)).z
				low_z = minf(low_z, local_z)
				high_z = maxf(high_z, local_z)
	var plank_width: float = high_z - low_z
	_test(plank_width > 2.80 and plank_width < 3.12, "actual approximately 3 m gangway collision width is preserved: " + str(plank_width))
	var plank_edge_a: Dictionary = _ground(Vector3(22.75, 3.3, 85.54), 1.6)
	var plank_edge_b: Dictionary = _ground(Vector3(22.75, 3.3, 88.18), 1.6)
	_test("PassableGangway" in _ground_name(plank_edge_a) and "PassableGangway" in _ground_name(plank_edge_b),
		"both sides of boarding aperture still have real sloped plank beneath them")
	var approach_z: float = _dock_pos().z
	for passage in range(2):
		print("FERRY_PASSAGE ", passage + 1)
		var boarding_ok: bool = await _hold_to(KEY_D, 0, FERRY_X, 1.0, false)
		var aboard: Vector3 = _dock_pos()
		var ferry_bottom: Dictionary = _ground(aboard + Vector3.UP * 0.28, 1.15)
		var ferry_below: Dictionary = _ground(Vector3(aboard.x, -0.07, aboard.z), 10.0)
		_test(boarding_ok and aboard.y > 1.38 and aboard.y < 1.85 and absf(aboard.z - approach_z) < 0.22 and _player.is_on_floor(),
			"only D crosses actual open boarding ramp and reaches ferry deck: " + str(aboard))
		_test(not ferry_bottom.is_empty() and absf(aboard.y - float(ferry_bottom.position.y)) < 0.12,
			"ferry deck has physical support: " + _ground_name(ferry_bottom))
		_test(ferry_below.is_empty() or float(ferry_below.position.y) < -0.78,
			"shore/pier ground is not clipping upward through the hull berth")
		var disembark_ok: bool = await _hold_to(KEY_A, 0, AXIS_X, -1.0, false)
		_test(disembark_ok and absf(_dock_pos().y - DOCK_Y) < 0.13,
			"only A crosses the ferry ramp back onto the quay: " + str(_dock_pos()))
	var west_bad: bool = await _hold_to(KEY_A, 0, 13.18, -1.0, false)
	_test(not west_bad and _player.is_on_floor() and _dock_pos().x > 13.2 and _dock_pos().x < 15.3,
		"protected west edge blocks walking off; boarding gap was on opposite side")
	_test(_worst_frame < 0.32, "no sudden hops or resets on accepted paths, max frame metres " + str(_worst_frame))
	_test(_max_air <= 12, "no unsupported drop lasting >0.2 s, max air ticks " + str(_max_air))
	_test(not bool(_player.get("is_flying")), "entire centered port and ferry cycle completed without fly or teleport")
	print("SP_PORT_V2 ", _checks - _failures.size(), "/", _checks)
	quit(0 if _failures.is_empty() else 1)
