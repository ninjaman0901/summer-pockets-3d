extends SceneTree
## Static review at production starting points and the project's actual optical presets.
## Player relocation is explicit. This never counts as a walk or an input test.
func _initialize():
	go.call_deferred()
func frames(n:int):
	for i in n:await physics_frame
func go():
	var out:=OS.get_cmdline_user_args()[0]
	var empty:bool="--vacant" in OS.get_cmdline_user_args()
	var island=load("res://scenes/main_island.tscn").instantiate()
	root.add_child(island)
	await frames(33)
	var feet:CharacterBody3D=island.get_node("Player")
	var lens= island.get_node("CapeView")
	var sky = island.get_node("CapeLight")
	var piv:Node3D=feet.get_node("LookPivot")
	var cam:Camera3D=piv.get_node("Camera3D")
	feet.set_process_unhandled_input(false)
	feet.photo_mode_changed.emit(true)
	Input.mouse_mode=Input.MOUSE_MODE_VISIBLE
	var ids:=["coastal","boats","inlet","return","across","shrine","light","tower","lane","water","shopwalk","shop","schoolwalk","schoolgate","campus","poolside","campusview","dormer","attic","pooldescent","lowerlane","gateexit","alley","rooftops","bay","pan","low","quay","mirror","green","reverse","shoproad","eaves","flag","seaboard","slope","uphill","descent","roof","bend","lower","split","arrival"]
	var defects:=0
	var samples:=0
	for key in ids:
		if (key in ["return","across"])!=empty or key=="attic":continue
		if lens.active:lens.set_view(0)
		sky.set_time(2 if key=="coastal" else (1 if key=="tower" else 0))
		var row:Array=island.QUAY_STARTS[key]
		var h:float=row[3] if row.size()>3 else 1.65
		feet.position=row[0]
		piv.position.y=h
		feet.velocity=Vector3.ZERO
		var vec:Vector3=row[1]-feet.position-Vector3.UP*h
		feet.rotation.y=atan2(-vec.x,-vec.z)
		piv.rotation.x=atan2(vec.y,Vector2(vec.x,vec.z).length())
		cam.fov=row[2] if row.size()>2 else 65.
		feet.reset_physics_interpolation()
		await frames(14)
		var ok:bool=feet.is_on_floor() and feet.position.distance_to(row[0])<.15 and root.get_camera_3d()==cam
		ok=ok and not feet.is_flying and cam.global_position.direction_to(row[1]).dot(-cam.global_basis.z)>.998
		var idx:int={"tower":1,"water":3,"pan":4,"low":5,"seaboard":6,"campusview":7}.get(key,0)
		if idx:
			lens.set_view(idx)
			await frames(5)
			ok=ok and root.get_camera_3d()==lens.gallery and not feet.is_physics_processing()
		for k in 2:
			await process_frame
			RenderingServer.force_draw(false,1./60.)
		var im:=root.get_texture().get_image()
		var file:=out.path_join("%02d-%s.png"%[ids.find(key)+1,key])
		if not im or im.get_size()!=Vector2i(1280,720) or im.save_png(file)!=OK:ok=false
		if not ok:defects+=1
		samples+=1
		print("EYE ",key," feet ",feet.position, " angle ",root.get_camera_3d().fov," optical ",idx," ok ",ok)
	print("REAL_EYES ",samples," failures ",defects," vacant ",empty)
	quit(1 if defects>0 else 0)

