## First-person P0 visitor controller. The CharacterBody3D origin is at floor height.
extends CharacterBody3D

signal fly_mode_changed(active: bool)
signal photo_mode_changed(active: bool)
signal mouse_capture_changed(active: bool)

const ACTIONS := {
	&"sp_left": [KEY_A],
	&"sp_right": [KEY_D],
	&"sp_forward": [KEY_W],
	&"sp_back": [KEY_S],
	&"sp_run": [KEY_SHIFT],
	&"sp_fly_up": [KEY_SPACE],
	&"sp_fly_down": [KEY_CTRL, KEY_Q],
	&"sp_switch_fly": [KEY_F],
	&"sp_photo": [KEY_H],
	&"sp_release_pointer": [KEY_ESCAPE],
}

@export_range(1.0, 10.0, 0.1) var walk_speed: float = 3.2
@export_range(1.0, 14.0, 0.1) var run_speed: float = 5.4
@export_range(1.0, 32.0, 0.1) var fly_speed: float = 8.0
@export_range(1.0, 64.0, 0.1) var fly_fast_speed: float = 18.0
@export_range(0.0005, 0.02, 0.0005) var mouse_sensitivity: float = 0.0022
@export var capture_mouse_on_start: bool = true
@export var water_surface_y: float = 0.0
@export var reset_below_y: float = -0.25
@export_flags_3d_physics var landing_collision_mask: int = 1
const MOUNTAIN = preload("res://scripts/mountain_access.gd")

@onready var _look: Node3D = $LookPivot
@onready var _capsule: CollisionShape3D = $Capsule

# Set only by the browser bridge. Native keyboard / mouse bindings stay intact.
var web_touch := false
var web_blocked := false
var web_move := Vector2.ZERO
var web_run := false
var web_lift := 0.0
var is_flying: bool = false
var is_photo_mode: bool = false
var _fly_toggle_pending: bool = false
var _last_grounded_feet: Vector3
var _starting_feet: Vector3
var _gravity: float
var _is_headless: bool
const InlandWaterGuard := preload("res://scripts/inland_water_guard.gd")
var _inland: InlandWaterGuard


func _ready() -> void:
	_inland = InlandWaterGuard.new(get_parent().get_node_or_null("IslandTerrain"))
	for action: StringName in ACTIONS:
		if InputMap.has_action(action):
			continue
		InputMap.add_action(action)
		for key_code: Key in ACTIONS[action]:
			var binding := InputEventKey.new()
			binding.physical_keycode = key_code
			InputMap.action_add_event(action, binding)
	_gravity = float(ProjectSettings.get_setting("physics/3d/default_gravity", 9.8))
	_last_grounded_feet = global_position
	_starting_feet = global_position
	_is_headless = DisplayServer.get_name() == "headless"
	if capture_mouse_on_start and not _is_headless and not OS.has_feature("web"):
		_set_mouse_capture(true)


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_WINDOW_FOCUS_OUT and is_node_ready() and not _is_headless:
		_set_mouse_capture(false)


func _unhandled_input(event: InputEvent) -> void:
	if web_blocked or (web_touch and event is InputEventMouse):
		return
	if event.is_action_pressed(&"sp_release_pointer"):
		_set_mouse_capture(false)
	elif event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT and event.pressed and Input.mouse_mode != Input.MOUSE_MODE_CAPTURED:
		_set_mouse_capture(true)
	elif Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		if event is InputEventMouseMotion:
			rotate_y(-event.screen_relative.x * mouse_sensitivity)
			_look.rotation.x = clampf(_look.rotation.x - event.screen_relative.y * mouse_sensitivity, -1.52, 1.52)
		elif event.is_action_pressed(&"sp_switch_fly"):
			_fly_toggle_pending = true
		elif event.is_action_pressed(&"sp_photo"):
			is_photo_mode = not is_photo_mode
			photo_mode_changed.emit(is_photo_mode)
		else:
			return
	else:
		return
	get_viewport().set_input_as_handled()


## Changes mode on the next physics tick, where space-state queries are safe.
func request_flight_toggle() -> void:
	_fly_toggle_pending = true


func _set_mouse_capture(active: bool) -> void:
	if _is_headless:
		return
	if (Input.mouse_mode == Input.MOUSE_MODE_CAPTURED) != active:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED if active else Input.MOUSE_MODE_VISIBLE
		mouse_capture_changed.emit(active)


func _physics_process(delta: float) -> void:
	if _fly_toggle_pending:
		_fly_toggle_pending = false
		_set_flight_mode(not is_flying)
	var has_controls: bool = not web_blocked and (_is_headless or web_touch or Input.mouse_mode == Input.MOUSE_MODE_CAPTURED)
	var movement := Vector2.ZERO
	if has_controls:
		movement = Input.get_vector(&"sp_left", &"sp_right", &"sp_forward", &"sp_back", 0.0)
	if web_touch and has_controls:
		movement = (movement + web_move).limit_length()
	var fast: bool = has_controls and (Input.is_action_pressed(&"sp_run") or (web_touch and web_run))
	if is_flying:
		_step_free_flight(movement, fast, has_controls, delta)
	else:
		_step_on_foot(movement, fast, delta)


func _step_on_foot(movement: Vector2, fast: bool, delta: float) -> void:
	var direction: Vector3 = global_basis * Vector3(movement.x, 0.0, movement.y)
	var speed: float = run_speed if fast else walk_speed
	var response: float = (30.0 if not movement.is_zero_approx() else 44.0) * delta
	velocity.x = move_toward(velocity.x, direction.x * speed, response)
	velocity.z = move_toward(velocity.z, direction.z * speed, response)
	if not is_on_floor():
		velocity.y -= _gravity * delta
	move_and_slide()
	var feet_on_floor := global_position
	if is_on_floor() and get_floor_normal().y > 0.7:
		# The capsule's rounded foot is above the ground plane on a slope.
		# Keep the dry fallback consistent with the landing ray below it.
		var radius := (_capsule.shape as CapsuleShape3D).radius
		feet_on_floor.y -= radius * (1.0 / get_floor_normal().y - 1.0) + 0.008
	if _inland.submerged(feet_on_floor):
		# Reject the single wet step, never the whole shore. Keep the last
		# supported dry position for turning back or toggling free flight.
		global_position = _last_grounded_feet
		velocity = Vector3.ZERO
		return
	if is_on_floor() and global_position.y >= water_surface_y - 0.015:
		_last_grounded_feet = global_position
	if global_position.y < reset_below_y:
		global_position = _last_grounded_feet + Vector3.UP * 0.06
		reset_physics_interpolation()
		velocity = Vector3.ZERO


func _step_free_flight(movement: Vector2, fast: bool, has_controls: bool, delta: float) -> void:
	var lift: float = Input.get_axis(&"sp_fly_down", &"sp_fly_up") if has_controls else 0.0
	if web_touch and has_controls:
		lift = clampf(lift + web_lift, -1.0, 1.0)
	var direction: Vector3 = (_look.global_basis * Vector3(movement.x, 0.0, movement.y) + Vector3.UP * lift).limit_length()
	global_position += direction * (fly_fast_speed if fast else fly_speed) * delta


func _set_flight_mode(active: bool) -> void:
	if active:
		if is_on_floor() and global_position.y >= water_surface_y - 0.015:
			_last_grounded_feet = global_position
	else:
		# Do not drop from height, snap inside a wall, or drop straight through water.
		var candidate: Variant = _landing_feet(global_position, 3.0)
		if candidate == null:
			candidate = _landing_feet(_last_grounded_feet, 0.65)
		if candidate == null:
			# The pool guard can be exactly tangent to the last dry capsule.
			# Test a small clearance back onto that apron before falling back
			# to the island spawn. This never chooses a point over open water.
			var school:=get_parent().get_node_or_null("Landmarks/B03_School") as Node3D
			if school!=null:
				var foot:=school.to_local(_last_grounded_feet)
				if absf(foot.y-.16)<.09:
					var rim:=Vector3(clampf(foot.x,-41.75,-16.75),foot.y,clampf(foot.z,13.,23.08))
					var step:=foot-rim
					if step.length()>.25 and step.length()<.46:
						candidate=_landing_feet(school.to_global(foot+step.normalized()*.075),.65)
		if candidate == null:
			candidate = _landing_feet(_starting_feet, 1.1)
		global_position = candidate if candidate != null else _starting_feet
		reset_physics_interpolation()
	is_flying = active
	velocity = Vector3.ZERO
	fly_mode_changed.emit(active)


func _landing_feet(around: Vector3, drop_limit: float) -> Variant:
	var space: PhysicsDirectSpaceState3D = get_world_3d().direct_space_state
	var own: Array[RID] = [get_rid()]
	var floor_probe := PhysicsRayQueryParameters3D.create(around + Vector3.UP * 0.22, around - Vector3.UP * drop_limit, landing_collision_mask, own)
	var floor_hit: Dictionary = space.intersect_ray(floor_probe)
	if floor_hit.is_empty():
		return null
	if floor_hit["collider"].get_meta(&"no_landing", false):
		return null
	var floor_point: Vector3 = floor_hit["position"]
	var on_ridge:=(Rect2(-218.,-60.,174.,84.).has_point(Vector2(floor_point.x,floor_point.z)) or Rect2(-131.,-87.,144.,64.).has_point(Vector2(floor_point.x,floor_point.z))) and get_parent().has_node("Landmarks/HarborRidgeStudy")
	if on_ridge or (MOUNTAIN.zone().has_point(Vector2(floor_point.x,floor_point.z)) and get_parent().has_node("Landmarks/MountainTrail")):
		if MOUNTAIN.covered(space,floor_point,.025):
			return null
	var floor_normal: Vector3 = floor_hit["normal"]
	if floor_point.y < water_surface_y - 0.015 or _inland.submerged(floor_point) or floor_normal.dot(Vector3.UP) < cos(floor_max_angle):
		return null
	var fit := PhysicsShapeQueryParameters3D.new()
	fit.shape = _capsule.shape
	fit.exclude = own
	fit.collision_mask = landing_collision_mask
	# Lift a little more along steep slopes, enough for the lower round capsule.
	var rise_needed: float = 0.05 + 0.3 * (1.0 / floor_normal.y - 1.0)
	var feet: Vector3 = floor_point + Vector3.UP * rise_needed
	fit.transform = Transform3D(global_basis, feet) * _capsule.transform
	if not space.intersect_shape(fit, 1).is_empty():
		return null
	return feet
