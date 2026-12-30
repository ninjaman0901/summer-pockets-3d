extends Node3D
## Optical viewpoints of the same 3D world. Never move the visitor's
## capsule to a roof, or turn either viewpoint into a flight landing site.
signal view_changed(index:int)
const EXTERIOR := [Vector3(-87.,19.8,328.),Vector3(-71.4,16.7,320.33),48.5]
const BALCONY := [Vector3(-68.5,17.03,321.69),Vector3(-51.5,4.1,298.),48.]
# All shoreline views use this same live world. The body stays on dry ground.
const SURF := [Vector3(77.497701084,1.350000000,244.874760675),Vector3(73.189372463,4.460000000,230.266502583),39.]
const ABOVE_BEND := [Vector3(66.812553907,17.010000000,215.599512943),Vector3(77.315368862,2.500000000,230.242971483),39.]
const PAVEMENT := [Vector3(58.673236448,13.590000000,204.346552830),Vector3(75.591621703,8.490000000,219.951290584),58.]
# Look orthogonally across the water, leaving the physical visitor ashore.
const SEABOARD := [Vector3(68.328453425,1.530000000,268.746027867),Vector3(59.057815906,1.530000000,260.815373418),24.]
const CAMPUS := [Vector3(-293.4397, 41.5093, -195.6803),Vector3(-288.4684, 24.0439, -160.0398),41.7130]
const SEAWALL := [Vector3(-506.87867,2.22418,-195.18444),Vector3(-504.91330,2.05218,-215.61261),22.14]
const MARINA := [Vector3(76.21699,8.91686,-5.662137),Vector3(69.34647,7.042821,-19.989871),65.]
const LENSES := [[],EXTERIOR,BALCONY,SURF,ABOVE_BEND,PAVEMENT,SEABOARD,CAMPUS,SEAWALL,MARINA]
var gallery: Camera3D
var visitor: CharacterBody3D
var ground_eye: Camera3D
var active := false
var index := 0
var _resume_physics := true
var _origin_position := Vector3.ZERO
var _origin_direction := Vector3.ZERO
var _startup_lens := false

func _ready() -> void:
	visitor=get_parent().get_node("Player")
	ground_eye=visitor.get_node("LookPivot/Camera3D")
	gallery=Camera3D.new()
	gallery.name="GalleryEye"
	gallery.far=2100.
	add_child(gallery)
	_origin_position=visitor.global_position
	_origin_direction=-ground_eye.global_basis.z
	# Eye height and field of view can recover at different times.
	var pivot:=ground_eye.get_parent() as Node3D
	_startup_lens=not is_equal_approx(ground_eye.fov,65.) or not is_equal_approx(pivot.position.y,1.65)
	set_process(_startup_lens)
	visitor.fly_mode_changed.connect(_restore_lens)
	var args:=OS.get_cmdline_user_args()
	if "--gallery" in args:
		set_view(2)
	elif "--lookout" in args:
		set_view(1)
	elif "--harbor=water" in args:
		set_view(3)
	elif "--harbor=pan" in args:
		set_view(4)
	elif "--harbor=low" in args:
		set_view(5)
	elif "--harbor=campusview" in args:
		set_view(7)
	elif "--harbor=marinaview" in args:
		set_view(9)
	elif "--harbor=seawallview" in args:
		set_view(8)
	elif "--harbor=seaboard" in args:
		set_view(6)

func _restore_lens(_flying:bool) -> void:
	if _startup_lens:
		_startup_lens=false
		ground_eye.fov=65.
		visitor.get_node("LookPivot").position.y=1.65
		set_process(false)

func _process(delta:float) -> void:
	# A selected entry opens with a photographic lens. Recover the ordinary
	# field of view smoothly as soon as the visitor moves or turns away.
	if active:
		return
	if visitor.global_position.distance_squared_to(_origin_position)>.08 or -ground_eye.global_basis.z.dot(_origin_direction)<.997:
		_origin_direction=Vector3.ZERO
		var pivot:=ground_eye.get_parent() as Node3D
		pivot.position.y=move_toward(pivot.position.y,1.65,delta*1.38)
		ground_eye.fov=move_toward(ground_eye.fov,65.,delta*36.)
		if is_equal_approx(ground_eye.fov,65.) and is_equal_approx(pivot.position.y,1.65):
			_restore_lens(false)

func set_view(i:int) -> void:
	index=posmod(i,LENSES.size())
	if index:
		if not active:
			_resume_physics=visitor.is_physics_processing()
			visitor.set_physics_process(false)
			visitor.velocity=Vector3.ZERO
		var pose:Array=LENSES[index]
		gallery.global_position=pose[0]
		gallery.look_at(pose[1])
		gallery.fov=pose[2]
		gallery.make_current()
		active=true
	elif active:
		ground_eye.make_current()
		visitor.set_physics_process(_resume_physics)
		active=false
	view_changed.emit(index)

func toggle() -> void:
	set_view(0 if index==2 else (2 if index==1 else 1))

func _input(event: InputEvent) -> void:
	if active and event is InputEventMouseMotion:
		# Keep the normal H key and click-to-focus event path, but do not let
		# the mouse rotate the hidden visitor during a photographic view.
		get_viewport().set_input_as_handled()
		return
	if not event is InputEventKey or not event.pressed or event.echo:
		return
	var key:Key=event.physical_keycode
	if key not in [KEY_J,KEY_L,KEY_ESCAPE,KEY_V,KEY_F]:
		return
	var atlas := get_parent().find_child("IslandAtlas",true,false) as Control
	if atlas!=null and atlas.visible:
		if key==KEY_ESCAPE:
			atlas.hide()
		get_viewport().set_input_as_handled()
		return
	if key==KEY_J:
		set_view(3 if index<3 else (index+1 if index<5 else 0))
		get_viewport().set_input_as_handled()
	elif key==KEY_L:
		toggle()
		get_viewport().set_input_as_handled()
	elif active and key==KEY_ESCAPE:
		set_view(0)
		get_viewport().set_input_as_handled()
	elif active and key in [KEY_V,KEY_F]:
		set_view(0)
		# The actual request is still handled once by the normal player or
		# whole-island controller, using its original collision/return checks.
