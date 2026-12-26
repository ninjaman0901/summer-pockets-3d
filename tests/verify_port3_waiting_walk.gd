extends SceneTree
## From the real starting scene, independently route a visitor into the relocated
## landward shelter. No player teleports, free-flight, or detached camera.

const AXIS_X := 18.0
const WALK_ROUTE: Array[Vector2] = [
	Vector2(18.0, 72.0), # off the protruding pier onto continuous bank
	Vector2(13.18, 70.20), # south of the shade, not on a platform surrounded by water
	Vector2(13.18, 67.65), # under the south canopy, east of the bench
	Vector2(13.18, 65.42),
	Vector2(13.18, 61.78), # north end, after walking past the bench
	Vector2(15.55, 61.78), # East opening, between real posts
	Vector2(18.0, 58.85), # physically reconnect to the same central stairs
	Vector2(18.0, 36.60), # top landing
]

var _player: CharacterBody3D
var _rotated_port: bool = false
var _checks: int = 0
var _passed: int = 0
var _frame_distance: float = 0.0
var _unsupported_ticks: int = 0
var _max_unsupported_ticks: int = 0


func _initialize() -> void:
	call_deferred("_run")


func _assert_result(ok: bool, description: String) -> void:
	_checks += 1
	if ok:
		_passed += 1
	print(("PASS " if ok else "FAIL ") + description)


func _ticks(n: int) -> void:
	for i in range(n):
		await physics_frame


func _physical_w(down: bool) -> void:
	var key := InputEventKey.new()
	key.physical_keycode = KEY_W
	key.pressed = down
	Input.parse_input_event(key)
	Input.flush_buffered_events()


func _to_world(v: Vector3) -> Vector3:
	return Vector3(v.z - 38.0, v.y, 23.0 - v.x) if _rotated_port else v


func _from_world(v: Vector3) -> Vector3:
	return Vector3(23.0 - v.z, v.y, v.x + 38.0) if _rotated_port else v


func _dock_pos() -> Vector3:
	return _from_world(_player.global_position)


func _dock_bounds(global_bounds: AABB) -> AABB:
	var local := AABB(_from_world(global_bounds.get_endpoint(0)), Vector3.ZERO)
	for index in range(1,8):
		local = local.expand(_from_world(global_bounds.get_endpoint(index)))
	return local


func _walk(target: Vector2) -> bool:
	_physical_w(true)
	var best := INF
	var stalled: int = 0
	var reached: bool = false
	for i in range(700):
		var before: Vector3 = _dock_pos()
		var p := Vector2(before.x, before.z)
		var remaining: float = p.distance_to(target)
		if remaining < 0.22:
			reached = true
			break
		if remaining < best - 0.025:
			best = remaining
			stalled = 0
		else:
			stalled += 1
		if stalled > 92:
			break
		var direction: Vector2 = target - p
		if _rotated_port:
			direction = Vector2(direction.y, -direction.x)
		_player.rotation.y = atan2(-direction.x, -direction.y)
		await physics_frame
		_frame_distance = maxf(_frame_distance, before.distance_to(_dock_pos()))
		_unsupported_ticks = 0 if _player.is_on_floor() else _unsupported_ticks + 1
		_max_unsupported_ticks = maxi(_max_unsupported_ticks, _unsupported_ticks)
	_physical_w(false)
	await _ticks(8)
	return reached


func _ground(at: Vector2, exclude: Array[RID]) -> Dictionary:
	var ray := PhysicsRayQueryParameters3D.create(_to_world(Vector3(at.x, 5.6, at.y)), _to_world(Vector3(at.x, -1.0, at.y)), 1, exclude)
	return _player.get_world_3d().direct_space_state.intersect_ray(ray)


func _overhead(mesh: MeshInstance3D, offset_z: float) -> float:
	# Intersect actual render triangles, rather than attributing a tree/sky ray
	# or testing against the unroofed movement collision.
	var origin: Vector3 = _dock_pos() + Vector3(0.0, 1.65, offset_z)
	var faces: PackedVector3Array = mesh.mesh.get_faces()
	for index in range(0, faces.size(), 3):
		var a: Vector3 = _from_world(mesh.to_global(faces[index]))
		var b: Vector3 = _from_world(mesh.to_global(faces[index + 1]))
		var c: Vector3 = _from_world(mesh.to_global(faces[index + 2]))
		# Test the XZ projection so single-sided roof winding cannot affect
		# whether the real overhead triangle geometrically covers the visitor.
		var denominator: float = (b.z-c.z)*(a.x-c.x) + (c.x-b.x)*(a.z-c.z)
		if absf(denominator) < 0.000001:
			continue
		var u: float = ((b.z-c.z)*(origin.x-c.x) + (c.x-b.x)*(origin.z-c.z)) / denominator
		var v: float = ((c.z-a.z)*(origin.x-c.x) + (a.x-c.x)*(origin.z-c.z)) / denominator
		var w: float = 1.0 - u - v
		if minf(u,minf(v,w)) < -0.0001:
			continue
		var hit_height: float = a.y*u + b.y*v + c.y*w
		if hit_height >= origin.y + 0.55 and hit_height <= origin.y + 1.9:
			return hit_height
	return -1.0


func _finish() -> void:
	print("SP_PORT_V3_WAIT ", _passed, "/", _checks, " max_frame_m=", _frame_distance, " unsupported_ticks=", _max_unsupported_ticks)
	quit(0 if _passed == _checks else 1)


func _run() -> void:
	var path := String(ProjectSettings.get_setting("application/run/main_scene", ""))
	var scene := load(path) as PackedScene
	if scene == null:
		push_error("No ordinary island main scene: " + path)
		quit(2)
		return
	var island := scene.instantiate()
	root.add_child(island)
	await _ticks(24)
	_player = island.get_node_or_null("Player") as CharacterBody3D
	var port := island.get_node_or_null("Landmarks/A01_Port") as Node3D
	_assert_result(_player != null and port != null, "ordinary map initializes real player and port")
	if _player == null or port == null:
		_finish()
		return
	var roof := port.find_child("PaleCorrugatedFerryWaitingCanopy", true, false) as MeshInstance3D
	_assert_result(roof != null and roof.mesh != null, "waiting pavilion has real imported canopy geometry")
	if roof == null or roof.mesh == null:
		_finish()
		return
	_rotated_port = absf(_player.global_position.z - 5.0) < 0.3
	if _rotated_port:
		print("Ordinary world spawn: ", _player.global_position, "; subsequent result positions in structure-relative port frame.")
	var bounds: AABB = _dock_bounds(roof.global_transform * roof.get_aabb())
	var roof_place_ok: bool = bounds.position.x > 9.9 and bounds.end.x < 14.8 and bounds.position.z > 59.4 and bounds.end.z < 69.4
	_assert_result(roof_place_ok, "entire canopy's world bounds are on the relocated inland court, footprint " + str(bounds))
	var exclude: Array[RID] = [_player.get_rid()]
	for body in port.find_children("*", "StaticBody3D", true, false):
		exclude.append(body.get_rid())
	for around: Vector2 in [Vector2(9.64, 64.34), Vector2(15.65, 64.34), Vector2(12.31, 58.72), Vector2(12.31, 70.22)]:
		var contact: Dictionary = _ground(around, exclude)
		_assert_result(not contact.is_empty() and float(contact.position.y) > 1.8 and float(contact.position.y) < 2.25,
			"standable dry island terrain without any port prop colliders, at " + str(around))
	var from := Vector3(13.02, 2.48, 65.42)
	var to := Vector3(10.94, 2.48, 65.42)
	var bench_probe := PhysicsRayQueryParameters3D.create(_to_world(from), _to_world(to), 1, [_player.get_rid()])
	var bench_hit := _player.get_world_3d().direct_space_state.intersect_ray(bench_probe)
	var bench_name: String = String(bench_hit.collider.name) if not bench_hit.is_empty() else ""
	_assert_result("ShadedWaitingBenchBody" in bench_name,
		"bench retains actual collision under the moved canopy, ray hit " + bench_name)
	_assert_result(_player.is_on_floor() and absf(_dock_pos().x - AXIS_X) < 0.15
		and absf(_dock_pos().z - 78.0) < 0.16, "runtime starts on the front pier")
	for index in range(WALK_ROUTE.size()):
		var travelled: bool = await _walk(WALK_ROUTE[index])
		_assert_result(travelled and _player.is_on_floor(), "ordinary walking waypoint " + str(index) + ": " + str(_dock_pos()))
		if not travelled:
			break
		if index in [2,3,4]:
			# Existing corrugated slats and their gaps are both intentional. Sample
			# a half-metre aperture around the real walking position, not a full roof.
			var cover: int = 0
			var highest: float = -1.0
			for sample in range(-4, 5):
				var roof_y: float = _overhead(roof, float(sample) * 0.06)
				if roof_y > 4.2:
					cover += 1
					highest = maxf(highest, roof_y)
			_assert_result(cover > 0 and cover < 9, "imported shade slats overhead along the aisle: " + str(cover) + "/9 covered probes, highest Y=" + str(highest))
	_assert_result(_dock_pos().y > 6.0 and absf(_dock_pos().x - AXIS_X) < 0.24,
		"exit the shade back to the center stair and reach the real upper landing")
	_assert_result(not bool(_player.get("is_flying")) and _frame_distance < 0.32 and _max_unsupported_ticks < 12,
		"full shelter-to-stairs trip is collision-supported and on foot throughout")
	_finish()
