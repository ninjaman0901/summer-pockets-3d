extends Node
## An input adapter, not a second player, map scene or simulation.
## Browser events are drained on the physics tick. JS never moves the body directly.
const TRAVEL := ["arrival", "ridgegate", "portterrace", "park", "lane", "oshop", "canteen", "lowerlane", "schoolwalk", "gateexit", "poolside", "dormer", "table", "attic", "clinic", "naruseentry", "reservoir", "seawall", "hideout", "aoroot", "aofield", "shrine", "tower", "strand", "southreach", "railcamp", "forestpool", "piratecove", "piratecabin"]
@onready var game := get_parent()
@onready var p := get_node("../Player") as CharacterBody3D
@onready var pivot := get_node("../Player/LookPivot") as Node3D
@onready var eye := get_node("../Player/LookPivot/Camera3D") as Camera3D
@onready var cape := get_node("../CapeView")
@onready var sky := get_node("../CapeLight")
@onready var ascent := get_node("../SchoolAscent")
@onready var overview := get_node("../IslandOverview")
@onready var sun := get_node("../SummerDaylight/SummerSun") as DirectionalLight3D
@onready var web := JavaScriptBridge.get_interface("Kamome")
var _cb: JavaScriptObject
var _events: Array[Array] = []
var _ready_for_input := false
var _quality := 1
var _clock := 0.0
var _last_state := ""
var _last_start := "arrival"
var _level_rules: Array = []
var _software := false
var _dirty := true
var _last_view := Transform3D.IDENTITY
var _last_fov := 0.
var _last_gate := false
var _last_lift := -1.
var _last_sash := -1.
var _last_time := -1
var _draw_cooldown := 0.
var _aerial := false
var _portrait := false
var _movement := Vector2.ZERO
var _pan := Vector2.ZERO
var _lift := 0.0
var _run := false

func _ready() -> void:
	# Keep the logic behind the school hint; render the string with the
	# system CJK font at CSS-pixel resolution, outside Godot's virtual canvas.
	ascent.visible = false
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--harbor="):
			var id := arg.trim_prefix("--harbor=")
			if id in TRAVEL:
				_last_start = id
	_software = bool(web.software)
	p.web_touch = bool(web.startTouch)
	p.web_blocked = true
	_cb = JavaScriptBridge.create_callback(_input_batch)
	web.bindGame(_cb)
	_quality = clampi(int(web.quality), 0, 2)
	_cache_limits(game)
	_apply_quality(_quality)
	get_viewport().size_changed.connect(_resize)
	_resize()
	web.progress("world")

func _resize() -> void:
	_dirty = true
	var size := get_viewport().get_visible_rect().size
	_portrait = size.y > size.x * 1.15
	eye.keep_aspect = Camera3D.KEEP_WIDTH if _portrait else Camera3D.KEEP_HEIGHT
	cape.gallery.keep_aspect = eye.keep_aspect

func _input_batch(a: Array) -> void:
	if a.is_empty():
		return
	var key := str(a[0])
	match key:
		"axes":
			_movement = Vector2(a[1], a[2]).limit_length()
			_lift = clampf(a[3], -1., 1.)
			_run = bool(a[4])
		"pan":
			_pan += Vector2(a[1], a[2])
		"clear":
			_clear_motion()
		"block":
			p.web_blocked = bool(a[1]) or not _ready_for_input
			_dirty = not p.web_blocked
			_clear_motion()
		"touch":
			p.web_touch = bool(a[1])
			if p.web_touch and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
				Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
			_clear_motion()
		_:
			if _events.size() < 12:
				_events.append(a)

func _clear_motion() -> void:
	_movement = Vector2.ZERO
	_pan = Vector2.ZERO
	_lift = 0.0
	_run = false
	p.web_move = Vector2.ZERO
	p.web_lift = 0.
	p.web_run = false

func vegetation_ready() -> void:
	_cache_limits(game.get_node("Roadside"), true)
	_apply_quality(_quality)
	web.progress("finish")
	# Ensure a fully dressed world and a real frame behind the loading screen.
	await RenderingServer.frame_post_draw
	await RenderingServer.frame_post_draw
	_ready_for_input = true
	p.web_blocked = false
	_sync()
	web.playable()

func _physics_process(_delta: float) -> void:
	if not _ready_for_input:
		return
	while not _events.is_empty():
		var a: Array = _events.pop_front()
		_dirty = true
		var key := str(a[0])
		if key == "quality":
			_apply_quality(clampi(int(a[1]), 0, 2))
			continue
		if ascent.active:
			continue
		match key:
			"action":
				if ascent.marker >= 0 and ascent._allowed():
					ascent.request = true
			"guide":
				ascent.guiding = not ascent.guiding
				ascent.scan_timeout = 0.
				ascent._school_source = -1
			"time":
				sky.set_time(int(sky.time_of_day) + 1)
			"fly":
				cape.set_view(0)
				p.request_flight_toggle()
			"island":
				cape.set_view(0)
				overview.frame_island()
			"tower":
				cape.toggle()
			"bay":
				cape.set_view(3 if cape.index < 3 or cape.index > 5 else (cape.index + 1 if cape.index < 5 else 0))
			"back":
				cape.set_view(0)
			"photo":
				p.is_photo_mode = not p.is_photo_mode
				p.photo_mode_changed.emit(p.is_photo_mode)
			"travel":
				_travel(str(a[1]))
			"reset":
				_travel(_last_start)
	if p.web_blocked or cape.active or ascent.active:
		_clear_motion()
		return
	if p.web_touch:
		p.web_move = _movement
		p.web_lift = _lift
		p.web_run = _run
		if not _pan.is_zero_approx():
			p.rotate_y(-_pan.x)
			pivot.rotation.x = clampf(pivot.rotation.x - _pan.y, -1.52, 1.52)
	_pan = Vector2.ZERO

func _travel(id: String) -> void:
	if not id in TRAVEL or not game.QUAY_STARTS.has(id):
		return
	var pose: Array = game.QUAY_STARTS[id]
	var goal: Vector3 = pose[0]
	# Use the game's own water, no-landing, capsule clearance and ground tests.
	var clear: Variant = p._landing_feet(goal + Vector3.UP * .12, .74)
	if clear == null:
		web.travelled(id, false)
		return
	_clear_motion()
	cape.set_view(0)
	if p.is_flying:
		p._set_flight_mode(false)
	p._fly_toggle_pending = false
	p.velocity = Vector3.ZERO
	p.global_position = clear
	p._last_grounded_feet = p.global_position
	p.reset_physics_interpolation()
	ascent.lean = Vector2.ZERO
	ascent.request = false
	ascent.marker = -1
	ascent.last_exit = -1
	ascent.scan_timeout = 0.
	ascent._school_source = -1
	ascent.guiding = id in ["schoolwalk", "poolside"]
	cape._restore_lens(false)
	pivot.position = Vector3.UP * (float(pose[3]) if pose.size() > 3 else 1.65)
	eye.fov = float(pose[2]) if pose.size() > 2 else 65.
	var direction: Vector3 = pose[1] - goal - pivot.position
	p.rotation.y = atan2(-direction.x, -direction.z)
	pivot.rotation.x = atan2(direction.y, Vector2(direction.x,direction.z).length())
	cape._origin_position = p.global_position
	cape._origin_direction = -eye.global_basis.z
	cape._startup_lens = not is_equal_approx(eye.fov,65.) or not is_equal_approx(pivot.position.y,1.65)
	cape.set_process(cape._startup_lens)
	_last_start = id
	web.travelled(id, true)

func _process(delta: float) -> void:
	if not _ready_for_input:
		return
	_pace_frame(delta)
	_clock -= delta
	if _clock > 0.:
		return
	_clock = .06
	_sync()

# Keep browser controls responsive in the map and avoid rendering the
# hidden background at full power. Only software rasterizers hold stationary
# frames for longer: normal WebGL devices retain animated water and sunlight.
func _pace_frame(delta: float) -> void:
	var cam := get_viewport().get_camera_3d()
	if cam == null:
		return
	var lifted: bool = overview._active and cam.global_position.y > 125.
	if lifted != _aerial:
		_aerial = lifted
		_apply_quality(_quality)
	var moving: bool = _last_time != sky.time_of_day or not cam.global_transform.is_equal_approx(_last_view) or not is_equal_approx(cam.fov, _last_fov)
	var sash: float = ascent.sash_mesh[0].position.y if not ascent.sash_mesh.is_empty() else 0.
	if not is_equal_approx(_last_sash, sash) or not is_equal_approx(_last_lift, ascent.entry_lift) or ascent.gate.opening or _last_gate != ascent.gate.open:
		moving = true
	_last_time = sky.time_of_day
	_last_lift = ascent.entry_lift
	_last_gate = ascent.gate.open
	_last_sash = sash
	_draw_cooldown -= delta
	var draw: bool = _dirty or (not p.web_blocked and (moving or _draw_cooldown <= 0.))
	if draw:
		_dirty = false
		_last_view = cam.global_transform
		_last_fov = cam.fov
		_draw_cooldown = 8.0 if _software else (1. / 20. if p.web_touch and _quality == 0 else 0.)
	if RenderingServer.render_loop_enabled != draw:
		RenderingServer.render_loop_enabled = draw

func _exit_tree() -> void:
	RenderingServer.render_loop_enabled = true

func _sync() -> void:
	var note := ""
	if ascent.hint.visible and not ascent.active:
		note = str(ascent.hint.text)
	var marker: int = ascent.marker
	var action := ""
	if marker >= 0:
		if marker == 11:
			action = "推开校门"
		elif marker == 10:
			action = "关窗" if ascent.sash_open else "推窗看海"
		else:
			action = str(ascent.EDGES[marker >> 1][3 + marker % 2])
	if note.begins_with("E "):
		note = ""
	var state := JSON.stringify([p.is_flying,p.is_photo_mode,cape.index,ascent.active,ascent.guiding,action,note,sky.time_of_day,ascent.sash_open,ascent.completed,ascent.gate.open,_last_start])
	if state != _last_state:
		web.hud(state)
		_last_state = state
	web.position(p.global_position.x, p.global_position.y, p.global_position.z, p.rotation.y, pivot.rotation.x, p.is_on_floor(), Engine.get_frames_per_second(), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME))

# Distances are measured from the centre of a mesh's AABB. Include its
# radius so a long retaining wall never disappears under the visitor.
func _cache_limits(root: Node, plants := false) -> void:
	for obj in root.find_children("*", "GeometryInstance3D", true, false):
		var m := obj as GeometryInstance3D
		if not m.is_visible_in_tree() or not (m is MultiMeshInstance3D or m is MeshInstance3D or m is Label3D):
			continue
		var key := str(m.name)
		var path := str(m.get_path())
		var span := (m.global_transform * m.get_aabb()).size
		var radius := .5 * span.length()
		var far := 140.
		var skyline: bool = span.y > 4. or span.length() > 62.
		var bias := 1.0
		if plants:
			if key.begins_with("stand"):
				far = 175.
				skyline = true
				bias = .37
			elif key.begins_with("grass"):
				far = 28.
				skyline = false
			elif key.begins_with("rock"):
				far = 68.
				skyline = false
			else:
				far = 115.
				skyline = false
		elif path.contains("/SummerDaylight/") or path.contains("/CapeLight/"):
			continue
		elif path.contains("/IslandTerrain/"):
			if key == "IslandGround" or key.begins_with("Pond"):
				continue
			far = 113.
			bias = minf(m.lod_bias, 6.)
		elif path.contains("/IslandRoadSigns/") or key.begins_with("Attic") or key.begins_with("SchoolSash"):
			far = 50.
		elif path.contains("/A04_Lighthouse/") or path.contains("/B03_School/"):
			far = 370.
			bias = minf(m.lod_bias, 2.5)
		elif path.contains("/Seawall/") or path.contains("/CapeForest/"):
			far = 159.
			bias = minf(m.lod_bias, 6.)
		elif key == "ShopIvy" or key == "HamStones":
			far = 55.
			bias = 1.4
		elif span.y > 5.:
			far = 215.
			bias = minf(m.lod_bias, 2.)
		else:
			bias = minf(m.lod_bias, 2.)
			if span.length() < 5.:
				far = 65.
		_level_rules.append([m, m.visibility_range_end, m.visibility_range_end_margin, m.lod_bias, radius, far, bias, skyline])

func _apply_quality(level: int) -> void:
	_quality = level
	sun.shadow_enabled = level > 0
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL if level == 1 else DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	sun.directional_shadow_max_distance = 36. if level == 1 else 68.
	get_viewport().mesh_lod_threshold = [2.8, 1.55, 1.][level]
	for row in _level_rules:
		var mesh: GeometryInstance3D = row[0]
		var cutoff: float = row[4] + row[5] * [0.59, 1., 1.85][level]
		if float(row[1]) > 0.:
			cutoff = minf(cutoff, row[1])
		mesh.visibility_range_end_margin = minf(5.,cutoff * .08)
		mesh.visibility_range_end = 0. if _aerial and bool(row[7]) and float(row[1]) == 0. else cutoff
		mesh.lod_bias = float(row[3]) if level == 2 else float(row[6])
