extends Node
## Optional overview using the original first person camera and F safety checks.
## No parallel scene, replacement coastline or image plane. Ground start is unchanged.
const EYE := Vector3(-185.5,496.9,-677.5)
const FOCUS := Vector3(-314.4,0.0,-160.5)
const VIEW_FOV := 42.0
const HIGH_CAMERA_Y := 350.0
const CLOSE_CAMERA_Y := 70.0

@onready var player := get_parent().get_node("Player") as CharacterBody3D
@onready var look := player.get_node("LookPivot") as Node3D
@onready var camera := look.get_node("Camera3D") as Camera3D
@onready var sky := get_parent().get_node_or_null("SummerDaylight/PaintedSkyAndAir") as WorldEnvironment
var _home_feet := Vector3.ZERO
var _home_angles := Vector2.ZERO
var _lens := Vector3.ZERO
var _speeds := Vector2.ZERO
var _depth := Vector2.ZERO
var _active := false
var _waiting := false
var _terrain: Array[MeshInstance3D] = []
var _biases: Array[float] = []
var _exact := false
var _last_zoom := -1.0
var _long_lens := 3300.0
var _original_environment: Environment

func _ready() -> void:
	set_physics_process(false)
	player.connect("fly_mode_changed", _flight_changed)
	# Only the terrain and its painted ribbons need protection from distance LOD
	# at this scale. Keep the housing, player, harbour and canopy LODs untouched.
	for mesh in get_parent().get_node("IslandTerrain").find_children("*","MeshInstance3D", true, false):
		_terrain.append(mesh)
		_biases.append(mesh.lod_bias)
	if "--whole-island" in OS.get_cmdline_user_args():
		frame_island()

func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo and event.physical_keycode == KEY_V:
		if Input.mouse_mode != Input.MOUSE_MODE_CAPTURED and DisplayServer.get_name()!="headless":
			return
		var atlas := get_parent().find_child("IslandAtlas",true,false) as Control
		if atlas != null and atlas.visible:
			return
		frame_island()
		get_viewport().set_input_as_handled()

func frame_island() -> void:
	if _waiting:
		return
	if not player.get("is_flying"):
		_waiting = true
		player.call("request_flight_toggle")
	else:
		_enter()

func _flight_changed(flying: bool) -> void:
	if flying:
		_home_feet = player.global_position
		_home_angles = Vector2(player.rotation.y, look.rotation.x)
		if _waiting:
			_waiting = false
			_enter()
	elif _active:
		_restore()

func _enter() -> void:
	if not _active:
		_lens = Vector3(camera.near,camera.far,camera.fov)
		_speeds = Vector2(player.get("fly_speed"),player.get("fly_fast_speed"))
		if sky != null:
			_original_environment = sky.environment
			sky.environment = _original_environment.duplicate() as Environment
			_depth = Vector2(sky.environment.fog_depth_begin, sky.environment.fog_depth_end)
		_active = true
	var direction := (FOCUS-EYE).normalized()
	var size := get_viewport().get_visible_rect().size
	var extra := maxf(1.0,(16.0/9.0)*size.y/maxf(1.,size.x))
	_long_lens = maxf(3300.,1900.*extra)
	_last_zoom = -1.0
	var aim := FOCUS - direction * EYE.distance_to(FOCUS) * extra
	player.rotation.y = atan2(-direction.x,-direction.z)
	look.rotation.x = asin(direction.y)
	player.global_position = aim - Vector3.UP * look.position.y
	player.velocity = Vector3.ZERO
	player.reset_physics_interpolation()
	_adjust()
	set_physics_process(true)

func _physics_process(_delta: float) -> void:
	_adjust()

func _adjust() -> void:
	var t := smoothstep(CLOSE_CAMERA_Y,HIGH_CAMERA_Y,camera.global_position.y)
	if t == _last_zoom:
		return
	_last_zoom = t
	# Increase precision and cruise speed only up in open air. At the tops of
	# trees and on the hiking path use the same view and speed as ordinary F.
	camera.near = lerpf(_lens.x, 1.25,t)
	camera.far = lerpf(_lens.y, _long_lens,t)
	camera.fov = lerpf(_lens.z, VIEW_FOV,t)
	player.set("fly_speed",lerpf(_speeds.x,36.,t))
	player.set("fly_fast_speed",lerpf(_speeds.y,112.,t))
	if sky != null:
		sky.environment.fog_depth_begin = lerpf(_depth.x,50.,t)
		sky.environment.fog_depth_end = lerpf(_depth.y,_long_lens-150.,t)
	_use_exact(t>0.)

func _use_exact(exact: bool) -> void:
	if exact == _exact:
		return
	_exact = exact
	for i in _terrain.size():
		_terrain[i].lod_bias = 65535.0 if exact else _biases[i]

func _restore() -> void:
	_active = false
	set_physics_process(false)
	_use_exact(false)
	camera.near = _lens.x
	camera.far = _lens.y
	camera.fov = _lens.z
	player.set("fly_speed",_speeds.x)
	player.set("fly_fast_speed",_speeds.y)
	if sky != null:
		sky.environment = _original_environment
		_original_environment = null
	# F from high above water returns to the last dry spot. Face the original
	# direction rather than leaving the visitor staring at their own shoes.
	if player.global_position.distance_to(_home_feet) < 0.7:
		player.rotation.y = _home_angles.x
		look.rotation.x = _home_angles.y
	player.reset_physics_interpolation()
