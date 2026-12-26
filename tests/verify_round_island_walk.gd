extends SceneTree
## Tests the shipping normal entry with input-driven movement, not a navmesh,
## ray-only shortcut, camera puppet, or teleported player.

const TERRAIN_CONTRACT := "res://assets/village/terrain_contract.json"
const DOCK := Vector3(40.0, 2.0, 5.0)
const JUNCTION := Vector3(-8.0, 6.5, 5.0)
const KATO_ON_RING := Vector3(-320, 4.2, 44)
const KATO_COURT := Vector3(-326.5, 4.2, 48)
const BEACON_JUNCTION := Vector3(-24, 4.1, 70)
const LIGHTHOUSE_PAD := Vector3(-65.3, 4.5, 317.32)

var player: CharacterBody3D
var checks: int = 0
var passes: int = 0
var frames: int = 0
var longest_air: int = 0
var air: int = 0
var max_frame_distance: float = 0.0
var travelled: float = 0.0


func _initialize() -> void:
	call_deferred("_run")


func _expect(ok: bool, label: String) -> void:
	checks += 1
	if ok:
		passes += 1
	print(("PASS " if ok else "FAIL ") + label)



# Open a school gate through the normal E interaction, from a clear legal
# approach point. Used by legacy full-island and apron regressions.
func _school_gate(school:Node3D)->bool:
	var vicinity:=school.to_global(Vector3(-8.35,.008,21.66))
	var path:Array[Vector3]=[vicinity]
	var gate:=school.get_parent().get_node("CampusVerge/SchoolGate")
	if gate.open:return true
	if not await _go(path,false):return false
	await _wait(4)
	_input_key(KEY_E,true)
	await _wait(2)
	_input_key(KEY_E,false)
	await _wait(64)
	return bool(gate.open)

func _result() -> void:
	print("SP_PORT4_RING ", passes, "/", checks, " frames=", frames, " total_m=", travelled,
		" max_frame_m=", max_frame_distance, " max_unsupported=", longest_air)
	quit(0 if checks == passes else 1)


func _wait(n: int) -> void:
	for i in range(n):
		await physics_frame


func _input_key(code: Key, enabled: bool) -> void:
	var event := InputEventKey.new()
	event.pressed = enabled
	event.physical_keycode = code
	Input.parse_input_event(event)
	Input.flush_buffered_events()


func _horizontal(vector: Vector3) -> Vector2:
	return Vector2(vector.x, vector.z)


func _positions(item: Variant) -> Array[Vector3]:
	var result: Array[Vector3] = []
	if item is Array:
		for coord: Variant in item:
			if coord is Array and coord.size() == 3:
				result.append(Vector3(float(coord[0]), float(coord[1]), float(coord[2])))
	return result


func _nearest_index(points: Array[Vector3], reference: Vector3) -> int:
	var best: int = -1
	var record: float = INF
	for i in range(points.size()):
		var distance: float = _horizontal(points[i] - reference).length_squared()
		if distance < record:
			record = distance
			best = i
	return best


func _distance(points: Array[Vector3]) -> float:
	var length: float = 0
	for i in range(1, points.size()):
		length += _horizontal(points[i] - points[i - 1]).length()
	return length


func _stride(points: Array[Vector3], must_keep: Array[int]) -> Array[Vector3]:
	# Keep dense control points at ≤~2.8m, including both branch anchors.
	# A 15-segment straight-line approximation could cut across switchbacks.
	var res: Array[Vector3] = [points[0]]
	for idx in range(1, points.size()):
		if idx in must_keep or idx == points.size() - 1 or _horizontal(points[idx] - res[-1]).length() > 2.15:
			res.append(points[idx])
	return res


func _drive_point(target: Vector3, reach: float = 0.30) -> bool:
	var best: float = INF
	var stalled: int = 0
	for tick in range(1100):
		var before: Vector3 = player.global_position
		var vector: Vector2 = _horizontal(target - before)
		var distance: float = vector.length()
		if distance <= reach:
			return true
		if distance < best - 0.04:
			stalled = 0
			best = distance
		else:
			stalled += 1
		if stalled > 88:
			break
		player.rotation.y = atan2(-vector.x, -vector.y)
		await physics_frame
		var now: Vector3 = player.global_position
		frames += 1
		travelled += _horizontal(now - before).length()
		max_frame_distance = maxf(max_frame_distance, now.distance_to(before))
		air = 0 if player.is_on_floor() else air + 1
		longest_air = maxi(longest_air, air)
	print("ROUTE BLOCKED aiming ", target, ", actual=", player.global_position)
	return false


func _go(points: Array[Vector3], sprint: bool) -> bool:
	_input_key(KEY_SHIFT, sprint)
	_input_key(KEY_W, true)
	var ok := true
	for p in points:
		if not await _drive_point(p):
			ok = false
			break
	_input_key(KEY_W, false)
	_input_key(KEY_SHIFT, false)
	await _wait(11)
	return ok


func _route_walk(ring: Array[Vector3], spur: Array[Vector3], clockwise: bool) -> bool:
	var path: Array[Vector3] = ring.duplicate()
	if not clockwise:
		path.reverse()
	var kato_idx: int = _nearest_index(path, KATO_ON_RING)
	var beacon_idx: int = _nearest_index(path, BEACON_JUNCTION)
	var walked_before: float = travelled
	var already_seen := 0
	for i in range(1, path.size()):
		_input_key(KEY_SHIFT, true)
		_input_key(KEY_W, true)
		if not await _drive_point(path[i], 0.26):
			_input_key(KEY_W, false)
			_input_key(KEY_SHIFT, false)
			return false
		if i == kato_idx or i == beacon_idx:
			_input_key(KEY_W, false)
			_input_key(KEY_SHIFT, false)
			await _wait(10)
		if i == kato_idx:
			var side: Array[Vector3] = [Vector3(-323, 4.2, 46.1), KATO_COURT]
			if not await _go(side, false):
				return false
			if absf(player.global_position.y - KATO_COURT.y) > 0.45 or not player.is_on_floor():
				return false
			side.reverse()
			side.append(path[i])
			if not await _go(side, false):
				return false
			already_seen |= 1
		if i == beacon_idx:
			var route: Array[Vector3] = spur.duplicate()
			route.append(LIGHTHOUSE_PAD)
			if not await _go(route, false):
				return false
			if absf(player.global_position.y - LIGHTHOUSE_PAD.y) > 0.40 or not player.is_on_floor():
				return false
			route.reverse()
			route.append(path[i])
			if not await _go(route, false):
				return false
			already_seen |= 2
	_input_key(KEY_W, false)
	_input_key(KEY_SHIFT, false)
	await _wait(11)
	var completed: bool = (already_seen == 3
		and _horizontal(player.global_position - JUNCTION).length() < 0.56
		and absf(player.global_position.y - JUNCTION.y) < 0.60
		and travelled - walked_before >= _distance(path) * 0.94)
	print("RING ", "forward" if clockwise else "reverse", " visited both locations=", already_seen == 3,
		" length_m=", travelled - walked_before, " end=", player.global_position)
	return completed


func _run() -> void:
	var datum: Variant = JSON.parse_string(FileAccess.get_file_as_string(TERRAIN_CONTRACT))
	if not datum is Dictionary:
		push_error("No runtime terrain contract: " + TERRAIN_CONTRACT)
		quit(2)
		return
	var dense_ring: Array[Vector3] = _positions(datum.get("ring_centerline_xyz"))
	var full_spur: Array[Vector3] = _positions(datum.get("lighthouse_spur_xyz"))
	var connector: Array[Vector3] = _positions(datum.get("port_connector_xyz"))
	_expect(dense_ring.size() > 25 and _distance(dense_ring) > 275.0, "contract describes a long round-island loop, not a short local alias")
	_expect(full_spur.size() >= 4 and connector.size() >= 2, "contract separates designed ferry-to-ring and lighthouse road")
	if dense_ring.size() < 2 or full_spur.size() < 2 or connector.size() < 2:
		_result()
		return
	_expect(_horizontal(dense_ring[0] - JUNCTION).length() < 0.4
		and _horizontal(dense_ring[-1] - JUNCTION).length() < 0.4,
		"ring geometrically closes back to the same junction")
	var immutable: Vector3 = dense_ring[_nearest_index(dense_ring, full_spur[0])]
	_expect(_horizontal(immutable - full_spur[0]).length() < 0.52
		and _horizontal(full_spur[0] - BEACON_JUNCTION).length() < 0.52,
		"lighthouse route meets the ring at the documented B junction, not the port")
	var merges: int = 0
	for p in full_spur:
		if _horizontal(p - BEACON_JUNCTION).length() < 6.2:
			continue
		if _horizontal(dense_ring[_nearest_index(dense_ring, p)] - p).length() < 1.2:
			merges += 1
	_expect(merges == 0, "lighthouse side road does not form a second designed ring junction")
	var sphere := load(String(ProjectSettings.get_setting("application/run/main_scene", ""))) as PackedScene
	if sphere == null:
		_expect(false, "production normal scene loads")
		_result()
		return
	var island := sphere.instantiate()
	root.add_child(island)
	await _wait(24)
	player = island.get_node_or_null("Player") as CharacterBody3D
	_expect(player != null, "production normal scene spawns visitor")
	var sign := island.get_node_or_null("IslandRoadSigns/SingleLighthouseFork") as Node3D
	_expect(sign != null and _horizontal(sign.global_position - BEACON_JUNCTION).length() < 4.1
		and String(sign.get("top_caption")) == "LIGHTHOUSE" and bool(sign.get("top_double_faced")),
		"signed lighthouse turn is actually instantiated by the B junction and labels both directions")
	if player == null:
		_result()
		return
	_expect(_horizontal(player.global_position - DOCK).length() < 0.30 and player.is_on_floor()
		and Vector3.LEFT.dot(-player.global_basis.z) > 0.998,
		"ordinary start faces the axial stone stair from centered pier, actual " + str(player.global_position))

	# A user cannot just point at the lighthouse and walk off the pier.
	# Try a fixed direct heading long enough to hit the actual rails or terrain.
	var direct: Vector2 = _horizontal(LIGHTHOUSE_PAD - player.global_position).normalized()
	var direct_start: Vector3 = player.global_position
	player.rotation.y = atan2(-direct.x, -direct.y)
	_input_key(KEY_W, true)
	await _wait(205)
	_input_key(KEY_W, false)
	await _wait(10)
	var direct_pos: Vector3 = player.global_position
	_expect(_horizontal(direct_pos - direct_start).length() < 9.0
		and absf(direct_pos.y - DOCK.y) < 0.20 and player.is_on_floor(),
		"straight approach toward lighthouse is physically blocked at the dock, actual " + str(direct_pos))
	if not await _go([DOCK], false):
		_result()
		return
	var access: Array[Vector3] = [Vector3(19.85, 2, 5), Vector3(-1.5, 6.15, 5.0)]
	for p in _stride(connector, []):
		access.append(p)
	access.append(JUNCTION)
	var connected: bool = await _go(access, false)
	_expect(connected and player.is_on_floor(), "walk from dock straight upstairs and into round-island road")
	if not connected:
		_result()
		return
	var keep: Array[int] = [_nearest_index(dense_ring, KATO_ON_RING), _nearest_index(dense_ring, BEACON_JUNCTION)]
	var ring: Array[Vector3] = _stride(dense_ring, keep)
	var spur: Array[Vector3] = _stride(full_spur, [])
	var forward: bool = await _route_walk(ring, spur, true)
	_expect(forward, "physically complete one clockwise lap, including Kato court and lighthouse spur out/back")
	if forward:
		var reverse: bool = await _route_walk(ring, spur, false)
		_expect(reverse, "physically complete reverse lap to the same junction including Kato and lighthouse")
		if reverse:
			access.reverse()
			access.append(DOCK)
			var returned: bool = await _go(access, false)
			_expect(returned and player.is_on_floor() and absf(player.global_position.y - DOCK.y) < 0.33,
				"return back to the pier over the same stair connector")
	_expect(not bool(player.get("is_flying")) and max_frame_distance < 0.32 and longest_air <= 15,
		"all accepted walk routes are continuous movement without flight/teleport or meaningful fall")
	_result()
