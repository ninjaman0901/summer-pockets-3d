extends SceneTree

var body: CharacterBody3D
var fails: int = 0
var noway: int = 0
var top_floor: float = -10.0
var bot_floor: float = 10.0

func _initialize() -> void:
	call_deferred("_run")

func tick() -> void:
	await physics_frame

func check(ok: bool, msg: String) -> void:
	print(("PASS " if ok else "FAIL ") + msg)
	if not ok:
		fails += 1

func leg(dest: Vector3, frames: int) -> void:
	var goal := Vector2(dest.x,dest.z)
	for i: int in range(frames):
		await physics_frame
		var pos := Vector2(body.position.x,body.position.z)
		var vec := pos.direction_to(goal) * minf(3.65,pos.distance_to(goal)*60.0)
		body.velocity = Vector3(vec.x,body.velocity.y-.5,vec.y)
		body.move_and_slide()
		if body.is_on_floor():
			top_floor = maxf(top_floor,body.position.y)
			bot_floor = minf(bot_floor,body.position.y)
		else:
			noway += 1
	
func _run() -> void:
	var scene: PackedScene = load("res://assets/landmarks/port.glb")
	var dock := scene.instantiate() as Node3D
	root.add_child(dock)
	dock.position = Vector3(18.0,2.0,67.0)
	body = CharacterBody3D.new()
	body.collision_layer = 2
	body.collision_mask = 1
	body.floor_snap_length = .34
	body.floor_constant_speed = true
	var shape := CollisionShape3D.new()
	var cap := CapsuleShape3D.new()
	cap.radius=.29
	cap.height=1.80
	shape.shape=cap
	body.add_child(shape)
	shape.position.y=.90
	root.add_child(body)
	body.position = Vector3(18.0,2.14,78.0)
	await leg(Vector3(18,2,86.80),170)
	check(body.is_on_floor() and body.position.distance_to(Vector3(18,2,86.8)) < .16, "walk to boarding station: " + str(body.position))
	await leg(Vector3(24.25,1.63,86.8),125)
	check(body.is_on_floor() and body.position.distance_to(Vector3(24.25,1.63,86.8)) < .16, "clear open gap and walk onto physical ferry deck: " + str(body.position))
	await leg(Vector3(18,2,86.8),125)
	check(body.is_on_floor() and body.position.distance_to(Vector3(18,2,86.8)) < .16, "return to quay over same ramp: " + str(body.position))
	await leg(Vector3(12.3,2,86.8),115)
	check(body.is_on_floor() and body.position.x > 13.7 and body.position.x < 14.4, "nonboarding edge protection blocks: " + str(body.position))
	check(top_floor < 2.18 and bot_floor > 1.50 and noway < 14, "no fall or vertical teleport while crossing; landed range " + str(bot_floor) + " to " + str(top_floor) + ", air " + str(noway))
	quit(1 if fails else 0)
