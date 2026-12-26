extends SceneTree

const PLAYER := preload("res://scenes/player/player.tscn")
var _failures: PackedStringArray = []
var _checks: int = 0


func _initialize() -> void:
	call_deferred("_run")


func _solid(parent: Node3D, at: Vector3, dimensions: Vector3, pitch: float = 0.0) -> void:
	var body := StaticBody3D.new()
	body.position = at
	body.rotation.x = pitch
	var shape_node := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = dimensions
	shape_node.shape = box
	body.add_child(shape_node)
	parent.add_child(body)


func _check(condition: bool, label: String) -> void:
	_checks += 1
	print(("PASS " if condition else "FAIL ") + label)
	if not condition:
		_failures.append(label)


func _ticks(count: int) -> void:
	for index in count:
		await physics_frame


func _warp(player: CharacterBody3D, target: Vector3) -> void:
	player.global_position = target
	player.velocity = Vector3.ZERO
	await _ticks(18)


func _press(key: Key, down: bool) -> void:
	var event := InputEventKey.new()
	event.physical_keycode = key
	event.pressed = down
	Input.parse_input_event(event)
	Input.flush_buffered_events()


func _run() -> void:
	var fixture := Node3D.new()
	root.add_child(fixture)
	_solid(fixture, Vector3(0.0, -0.25, 4.0), Vector3(24.0, 0.5, 22.0))
	_solid(fixture, Vector3(0.0, 0.843, -10.0), Vector3(10.0, 0.33, sqrt(40.0) + 0.24), atan2(2.0, 6.0))
	_solid(fixture, Vector3(0.0, 1.747, -19.0), Vector3(22.0, 0.5, 12.0))
	_solid(fixture, Vector3(3.2, 1.5, 4.0), Vector3(0.4, 3.0, 8.0))
	_solid(fixture, Vector3(-5.0, 1.6, 3.0), Vector3(2.6, 0.4, 2.6))
	_solid(fixture, Vector3(30.0, -1.15, 3.0), Vector3(8.0, 0.5, 8.0))
	var player := PLAYER.instantiate() as CharacterBody3D
	player.position = Vector3(0.0, 0.1, 8.0)
	player.set("capture_mouse_on_start", false)
	fixture.add_child(player)
	await _ticks(20)

	_check(player.is_on_floor(), "spawn supported by walking floor")
	_check(is_equal_approx((player.get_node("LookPivot") as Node3D).position.y, 1.65), "eye height is 1.65 metres")
	_press(KEY_W, true)
	await _ticks(60)
	_press(KEY_W, false)
	await _ticks(10)
	var walk_distance: float = 8.0 - player.global_position.z
	_check(walk_distance > 3.0 and walk_distance < 3.4, "physical W walks about 3.2 m/s")
	await _warp(player, Vector3(0.0, 0.08, 8.0))
	_press(KEY_SHIFT, true)
	_press(KEY_W, true)
	await _ticks(60)
	_press(KEY_W, false)
	_press(KEY_SHIFT, false)
	await _ticks(10)
	var run_distance: float = 8.0 - player.global_position.z
	_check(run_distance > 4.9 and run_distance < 5.7, "physical Shift+W runs about 5.4 m/s")
	_check(run_distance > walk_distance * 1.5, "run and walk have distinct speeds")
	_press(KEY_D, true)
	await _ticks(100)
	_press(KEY_D, false)
	await _ticks(10)
	_check(player.global_position.x > 2.55 and player.global_position.x < 2.74, "capsule stops at real wall before its center touches it")

	await _warp(player, Vector3(0.0, 0.08, -5.8))
	Input.action_press(&"sp_forward")
	await _ticks(162)
	Input.action_release(&"sp_forward")
	await _ticks(10)
	_check(player.global_position.z < -13.5 and player.global_position.y > 1.98, "continuous step climbs connected slope without a teleport")
	_check(player.is_on_floor(), "capsule is supported after the climb")
	Input.action_press(&"sp_back")
	await _ticks(162)
	Input.action_release(&"sp_back")
	await _ticks(10)
	_check(player.global_position.z > -7.0 and player.global_position.y < 0.1, "connected slope descends back to the starting floor")
	_check(player.is_on_floor(), "capsule remains grounded at slope exit")

	await _warp(player, Vector3(0.0, 0.08, 8.3))
	var base: Vector3 = player.global_position
	player.call("request_flight_toggle")
	await _ticks(4)
	_check(bool(player.get("is_flying")), "F flight request engages during physics")
	var air_start: Vector3 = player.global_position
	Input.action_press(&"sp_fly_up")
	await _ticks(60)
	Input.action_release(&"sp_fly_up")
	_check(player.global_position.y > air_start.y + 7.7, "held flight ascent moves under input")
	player.call("request_flight_toggle")
	await _ticks(18)
	_check(not bool(player.get("is_flying")) and player.is_on_floor() and player.global_position.distance_to(base) < 0.1, "excessive drop returns safely to walking position")

	player.call("request_flight_toggle")
	await _ticks(4)
	player.global_position = Vector3(-5.0, 0.8, 3.0)
	player.call("request_flight_toggle")
	await _ticks(18)
	_check(player.is_on_floor() and player.global_position.distance_to(base) < 0.1, "landing with ceiling intrusion returns safely")

	player.call("request_flight_toggle")
	await _ticks(4)
	player.global_position = Vector3(-2.0, 1.6, 3.0)
	player.call("request_flight_toggle")
	await _ticks(24)
	_check(not bool(player.get("is_flying")) and player.is_on_floor() and absf(player.global_position.x + 2.0) < 0.08, "nearby unobstructed ground accepts the landing")

	var last_safe: Vector3 = player.global_position
	player.call("request_flight_toggle")
	await _ticks(4)
	player.global_position = Vector3(30.0, 0.9, 3.0)
	player.call("request_flight_toggle")
	await _ticks(25)
	_check(player.is_on_floor() and player.global_position.distance_to(last_safe) < 0.1, "landing rejects a collidable but submerged seabed")
	player.call("request_flight_toggle")
	await _ticks(4)
	player.global_position = Vector3(52.0, 1.6, 200.0)
	player.call("request_flight_toggle")
	await _ticks(25)
	_check(player.is_on_floor() and player.global_position.distance_to(last_safe) < 0.1, "flying over empty water never lands below the world")
	player.global_position = Vector3(60.0, last_safe.y, 60.0)
	await _ticks(75)
	_check(player.is_on_floor() and player.global_position.distance_to(last_safe) < 0.1, "walking fall recovers to last valid ground")

	print("SP_PLAYER_FIXTURE " + str(_checks - _failures.size()) + "/" + str(_checks))
	quit(0 if _failures.is_empty() else 1)
