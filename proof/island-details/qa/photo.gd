extends SceneTree
var island:Node
var player:CharacterBody3D
var school:Node3D
var pivot:Node3D
var cam:Camera3D
var climb:Node
var out:String
var fails:int=0
var total:=0
var shot_mode:="all"
func _initialize()->void:go.call_deferred()
func tick(n:=6):
	for i in n:await physics_frame
func snap(key:String,target:Vector3,frames:=4)->void:
	var dir:Vector3=target-cam.global_position
	player.rotation.y=atan2(-dir.x,-dir.z)
	pivot.rotation.x=atan2(dir.y,Vector2(dir.x,dir.z).length())
	await tick(frames)
	var valid:bool=player.is_on_floor() and not player.get("is_flying") and cam==root.get_camera_3d()
	if not valid:
		print("CAP_BAD ",key," at ",player.global_position)
		fails+=1
		return
	print("CAP ",key," feet ",player.global_position," local ",school.to_local(player.global_position)," eyes ",school.to_local(cam.global_position)," fov ",cam.fov)
	if DisplayServer.get_name()!="headless":
		for i in range(2):
			await process_frame
			RenderingServer.force_draw(false,1./60.)
		var file:=out.path_join(key+".png")
		var im:=root.get_texture().get_image()
		if not im or im.save_png(file)!=OK:fails+=1
	total+=1
func place(p:Vector3)->bool:
	var hit:Variant=player.call("_landing_feet",p+Vector3.UP*.80,1.8)
	if hit==null:
		print("UNSUPPORTED ",p,school.to_local(p))
		return false
	player.global_position=hit
	player.velocity=Vector3.ZERO
	player.reset_physics_interpolation()
	await tick(14)
	return true
func s(key:String,p:Vector3,t:Vector3):
	if await place(school.to_global(p)):await snap(key,school.to_global(t))
	else:fails+=1
func press_e():
	for b in [true,false]:
		var e:=InputEventKey.new()
		e.keycode=KEY_E
		e.physical_keycode=KEY_E
		e.pressed=b
		Input.parse_input_event(e)
		Input.flush_buffered_events()
		await tick(3)
	await tick(56)
func go()->void:
	var args:=OS.get_cmdline_user_args()
	out=args[0];shot_mode=args[1]
	DirAccess.make_dir_recursive_absolute(out)
	island=load("res://scenes/main_island.tscn").instantiate()
	root.add_child(island)
	player=island.get_node("Player")
	player.set_process_unhandled_input(false)
	school=island.get_node("Landmarks/B03_School")
	climb=island.get_node("SchoolAscent")
	pivot=player.get_node("LookPivot")
	cam=pivot.get_node("Camera3D")
	await tick(18)
	if shot_mode in ["all","school","outlook"]:
		var wished:=Vector3(7.403,7.56061,-4.55)
		if not await place(school.to_global(wished)):
			quit(2)
			return
		await tick(28)
		print("CLOSED ",climb.marker," at ",school.to_local(player.global_position))
		if climb.marker==10:
			await press_e()
		else:
			print("Optical test: offscreen preview uses the normal sash actuator, not an input test")
			climb.call("_push_sash")
			await tick(58)
		if not climb.sash_open:
			print("SASH FAILED ",climb.marker," / ",Input.mouse_mode)
			quit(2);return
		player.photo_mode_changed.emit(true)
		for k in range(5):
			var point:Vector3=[Vector3(-24,5.2,-5.),Vector3(-24,5.,0.),Vector3(-24,5.7,5.),Vector3(-24,5.3,11.),Vector3(-24,6.5,20.)][k]
			await snap("O"+str(k),school.to_global(point),36)
	player.photo_mode_changed.emit(true)
	Input.mouse_mode=Input.MOUSE_MODE_VISIBLE
	if shot_mode in ["all","school","shell"]:
		await s("A01",Vector3(-9.,.01,18.),Vector3(-14.,-4.,60.))
		await s("A04",Vector3(-12.,0.,17.4),Vector3(-20.,1.3,13.))
		await s("A06",Vector3(-17.,.16,11.91),Vector3(-21.,2.62,5.5))
		await s("A10",Vector3(-23.,.16,10.51),Vector3(-18.9,2.02,5.31))
		await s("A11",Vector3(-17.5,2.64,9.9),Vector3(-21.,.03,15.))
		await s("A12",Vector3(-18.93,2.64,8.35),Vector3(4.,5.,-6.))
		await s("A13",Vector3(-15.,.01,3.20),Vector3(-15.,3.5,-2.21))
		await s("A14",Vector3(-17.45,2.8,.18),Vector3(-13.5,4.3,-2.44))
		await s("A15",Vector3(-10.23,4.46,-4.65),Vector3(-4.,7.9,-6.))
		await s("A16",Vector3(-2.,8.51,-8.11),Vector3(8.6,8.72,-5.7))
		await s("B04",Vector3(8.46,7.42,-4.29),Vector3(8.66,8.37,-9.1))
		await s("B09",Vector3(8.61,7.42,-8.),Vector3(9.17,8.45,-3.51))
		await s("B13",Vector3(3.15,8.01,-6.7),Vector3(6.9,8.73,-5.6))
		await s("GYM",Vector3(-15.82,.02,-4.61),Vector3(-21.,5.,-9.))
	if shot_mode in ["all","walk"]:
		for key in ["lane","rooftops","bay","alley","slope","mirror","uphill","roof","descent","green","quay","shopwalk","lower","shoproad","reverse","shop","flag","eaves","campus","schoolgate","pooldescent","lowerlane"]:
			var row:Array=island.QUAY_STARTS[key]
			if await place(row[0]):await snap("P_"+key,row[1])
			else:fails+=1
	print("PHOTO_QA ",total," failed=",fails)
	quit(1 if fails else 0)
