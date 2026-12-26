extends "res://tests/verify_school_ascent.gd"
## Exercise the actual 16 entry. The original Player stays on its player eye.
## The optional gallery exposure uses the shipping optical stop, labelled 17.
var pictures:String
var island:Node
var lens:Camera3D
var snaps:=0

func _aim(at:Vector3)->void:
	var v:=school.to_global(at)-lens.global_position
	player.rotation.y=atan2(-v.x,-v.z)
	var pivot:=player.get_node("LookPivot") as Node3D
	pivot.rotation.x=atan2(v.y,Vector2(v.x,v.z).length())

func _image(tag:String)->void:
	if pictures.is_empty() or DisplayServer.get_name()=="headless":return
	player.photo_mode_changed.emit(true)
	await _wait(2)
	for i in 3:
		await process_frame
		RenderingServer.force_draw(false,1./60.)
	var im:=root.get_texture().get_image()
	var ok:=im!=null and im.save_png(pictures.path_join(tag+".png"))==OK
	_expect(ok,"rendered actual engine output: "+tag)
	snaps+=int(ok)
	player.photo_mode_changed.emit(false)
	await _wait(5)

func _capture(tag:String,at:Vector3)->void:
	var feet:=player.global_position
	_aim(at)
	await _wait(39)
	var pose_ok:bool=not player.get("is_flying") and player.is_on_floor() and is_same(root.get_camera_3d(),lens)
	pose_ok=pose_ok and absf(lens.fov-65.)<.03 and absf(lens.global_position.y-player.global_position.y-1.65)<.019
	pose_ok=pose_ok and player.global_position.distance_to(feet)<.032
	_expect(pose_ok,"normal 1.65 m, 65-degree walking eye: "+tag)
	print("GROUND_VIEW ",tag," feet=",school.to_local(player.global_position)," eye=",school.to_local(lens.global_position)," local target=",at," fov=",lens.fov)
	await _image(tag)

func _probe_breakwater()->void:
	var space:=player.get_world_3d().direct_space_state
	var hits:=0
	# Unrendered player restraint is intentionally retained in gameplay to
	# prevent falling through the open hole. It is not a visible pane of glass.
	var omit:Array[RID]=[player.get_rid()]
	var guard:=school.find_child("OutlookSill",true,false) as StaticBody3D
	if guard and climb.sash_open:omit.append(guard.get_rid())
	for end in [Vector3(-111.,1.477,-231.5),Vector3(-111.,1.477,-253.5),Vector3(-109.992,4.11,-251.714)]:
		print("C04_PROJECTION target=",end," screen=",lens.unproject_position(end)," in_frame=",lens.is_position_in_frustum(end))
	for k in [6,9,12,15,18,21]:
		var aim:=Vector3(-111.,1.932,-232.-k)
		var ray:=PhysicsRayQueryParameters3D.create(lens.global_position,aim,1,omit)
		var hit:=space.intersect_ray(ray)
		var target:Node=hit.get("collider")
		if not target:continue
		if "C04_Breakwater" in str(target.get_path()):hits+=1
		print("C04_RAY ",k," first=",target.get_path()," at ",hit.position)
	# Collision sight and visual prominence are different things; record both.
	print("C04_PHYSICAL_LINES ",hits,"/6")

func _walk(tag:String,pairs:Array)->bool:
	if tag=="walk back to original raised sash":
		_expect(climb.sash_open and not climb.sash_mesh[0].visible,"independent opened sash before B11/B12")
		await _capture("B11-bay",Vector3(-55.12,6.485,24.418))
		_probe_breakwater()
		await _capture("B12-village",Vector3(-48.218,2.314,36.385))
		await _capture("B12-wide",Vector3(-57.94,9.873,17.226))
	var ok:=await super._walk(tag,pairs)
	if not ok:return false
	await _wait(7)
	match tag:
		"court to fence":await _capture("A05-pool-screen",Vector3(-28.912,1.42,15.088))
		"tile apron to west equipment room":await _capture("A07-equipment",Vector3(-40.,2.877,8.43))
		"timber cover to west end of gym annex":await _capture("R1-white-annex",Vector3(-23.475,4.978,1.481))
		"whole gym frontage to ladder":await _capture("R1-gym-ladder",Vector3(-23.12,7.247,-.63))
		"ascent to blue metal spine":await _capture("R1-rear-bridge",Vector3(-7.86,7.27,-10.496))
		"walk down to only rear connector":await _capture("A14-metal",Vector3(-5.006,7.92,-10.478))
		"walk up tiled western ridge":await _capture("A15-gray-tile",Vector3(5.74,9.843,-8.82))
		"ridge to pool-side left dormer":await _capture("A17-left-sash",Vector3(6.34,9.315,-9.16))
		"walk inside to adjacent window":
			_expect(not climb.sash_open and climb.sash_mesh[0].visible,"independent closed sash")
			await _capture("B10-closed",Vector3(-55.12,5.45,35.114))
	return true

func _act(index:int)->bool:
	var ok:=await super._act(index)
	if ok:
		match index:
			2:await _capture("A10-cover",Vector3(-37.851,3.307,-1.159))
			4:await _capture("R1-blue-gym",Vector3(-29.197,9.103,-10.479))
			8:await _capture("B09-inside",Vector3(8.9,9.012,-11.84))
	return ok

func _run()->void:
	pictures=OS.get_environment("CAMPUS_SHOTS")
	if pictures!="":DirAccess.make_dir_recursive_absolute(pictures)
	# Do not capture a desktop pointer or require foreground access in QA.
	node_added.connect(func(n:Node):
		if n.name=="Player" and n is CharacterBody3D:n.set("capture_mouse_on_start",false))
	island=preload("res://scenes/main_island.tscn").instantiate()
	root.add_child(island)
	player=island.get_node("Player")
	player.set_process_unhandled_input(false)
	player.set("_is_headless",true)
	Input.mouse_mode=Input.MOUSE_MODE_VISIBLE
	school=island.get_node("Landmarks/B03_School")
	lens=player.get_node("LookPivot/Camera3D")
	climb=island.get_node("SchoolAscent")
	await _wait(27)
	_expect(player.global_position.distance_to(island.QUAY_STARTS.poolside[0])<.105,"official 16 starting point")
	var ok:=await _go_trip()
	_expect(ok and climb.completed==10 and max_frame_distance<.16 and longest_air<14,"full bidirectional climb without jumps")
	if ok:
		var walk_return:=travelled
		print("CAMPUS_TO_WINDOW_AND_BACK ",walk_return," metres + E links ",cover," metres; air=",longest_air)
		var bark:=island.get_node("Landmarks/LowerPoolLane/ForestBark")
		_expect(bark.get_meta(&"trimmed_twig_vertices",0)>0,"the notched sweep includes the real branch mesh")
		var gallery:=island.get_node("CapeView")
		gallery.set_view(7)
		await _wait(7)
		_expect(gallery.active and gallery.index==7 and is_same(root.get_camera_3d(),gallery.gallery),"official 17 optical gallery view")
		await _image("17-campus")
		# An extra optical-only reference to the previous release at identical
		# camera coordinates, axis and FOV. Not used as a walking vista.
		gallery.gallery.global_position=Vector3(-295.2,44.25,-203.5)
		gallery.gallery.look_at(Vector3(-291.48,29.457,-166.93))
		gallery.gallery.fov=32.8
		await _image("17-previous-axis")
		gallery.set_view(0)
		await _wait(12)
		_expect(not gallery.active and is_same(root.get_camera_3d(),lens),"back to same on-foot player")
		_expect(await _walk("return to see the wooden classroom",[[-6.42,10.3]]),"standing angle to clock tower")
		await _capture("A12-clock",Vector3(5.917,6.979,-3.741))
		_expect(await _walk("back to the gate after looking up",[[-8.35,17.974]]),"return to user gate")
		await _wait(14)
		_input_key(KEY_E,true)
		await _wait(2)
		_input_key(KEY_E,false)
		await _wait(72)
		_expect(climb.gate.open,"real gate on same route")
		if climb.gate.open:
			_expect(await _walk("outside the gate, looking down",[[-8.35,21.62]]),"stood on the correct side of the gate")
			await _capture("A01-gate",Vector3(-21.209,-10.41,94.))

	print("CAMPUS_ROUTE ",passes,"/",checks," ordinary_walk=",travelled," climbs=",cover," max_tick=",max_frame_distance," max_unsupported=",longest_air," images=",snaps)
	quit(0 if checks==passes else 1)
