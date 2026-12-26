extends "res://tests/verify_school_ascent.gd"
## Uses the live school entry and production input, no scene swaps.
## Adds independent evidence at the adjacent outlook after E-open before moving.
var closed_height:=0.0
var closed_feet:=Vector3.ZERO
var settled_eyes:=0.0
var snapshot_count:=0
var photo_dir:=OS.get_environment("SCHOOL_PHOTOS")
var closure_seen:=false
var openness_seen:=false
var shaft_motion:float=0.0

func _local_eye_points() -> bool:
	var lens:=root.get_camera_3d()
	if lens!=player.get_node("LookPivot/Camera3D") or not is_equal_approx(lens.fov,65.):return false
	settled_eyes=lens.global_position.y-player.global_position.y
	var p:=school.to_local(lens.global_position)
	print("ACTUAL ATTIC EYE ",p," offset=",settled_eyes," fov=",lens.fov)
	return absf(settled_eyes-1.65)<.01 and player.is_on_floor() and not player.get("is_flying")

func _lookout_frame(file:String) -> bool:
	var cam:=root.get_camera_3d()
	# Change orientation only. Player eye remains wherever the actual walk stopped.
	var at:=Vector3(-55.12,4.56,35.114)
	var setting:=OS.get_environment("SCHOOL_LOOK_XYZ").split(",")
	if setting.size()==3:at=Vector3(float(setting[0]),float(setting[1]),float(setting[2]))
	var wanted:Vector3=school.to_global(at)
	var axis:=wanted-cam.global_position
	player.rotation.y=atan2(-axis.x,-axis.z)
	var pivot:=player.get_node("LookPivot") as Node3D
	pivot.rotation.x=atan2(axis.y,Vector2(axis.x,axis.z).length())
	# Allow production lean to reach its own clamp before showing the photo.
	await _wait(38)
	print("SCHOOL_PHOTO_REAL_EYE ",file," local=",school.to_local(cam.global_position)," feet=",school.to_local(player.global_position)," target=",at)
	player.photo_mode_changed.emit(true)
	for i in range(3):
		await process_frame
		RenderingServer.force_draw(false,1./60.)
	var im:=root.get_texture().get_image()
	var ok:=im.save_png(photo_dir.path_join(file))==OK
	player.photo_mode_changed.emit(false)
	await _wait(5)
	if ok:snapshot_count+=1
	return ok

func _walk(tag:String,points:Array)->bool:
	if tag=="walk back to original raised sash":
		# Production test operates E three times and leaves the adjacent sash open.
		openness_seen=true
		var height:float=climb.sash_mesh[0].position.y
		shaft_motion=height-closed_height
		_expect(climb.sash_open and shaft_motion>=1.20,"actual lower sash rises at least 1.2m")
		_expect(player.global_position.distance_to(closed_feet)<.06,"opening neighboring window does not move feet")
		_expect(_local_eye_points(),"outlook uses grounded visitor eyes, normal FOV")
		if not photo_dir.is_empty():
			_expect(await _lookout_frame("02_outlook_open.png"),"live eye through the opened window")
	var ok:=await super._walk(tag,points)
	if tag=="walk inside to adjacent window":
		await _wait(36)
		closure_seen=true
		closed_feet=player.global_position
		closed_height=climb.sash_mesh[0].position.y
		_expect(not climb.sash_open and climb.sash_mesh[0].visible,"adjacent sliding pane begins down")
		_expect(_local_eye_points(),"closed window same grounded camera")
		if not photo_dir.is_empty():
			_expect(await _lookout_frame("01_outlook_closed.png"),"live eye delivered closed-window proof")
	_expect(not player.get("is_flying"),"no flight on "+tag)
	return ok

func _act(index:int)->bool:
	# Independent walk uses one ordinary E press, not inherited simultaneous
	# key stress (which in a desktop scene can open the actual atlas).
	await _wait(12)
	var before:int=climb.completed
	_expect(climb.marker==index,"lookout movement anchor "+str(index))
	if climb.marker!=index:return false
	_input_key(KEY_E,true)
	await physics_frame
	_input_key(KEY_E,false)
	for frame in range(230):
		var start:Vector3=player.global_position
		await physics_frame
		var delta:float=start.distance_to(player.global_position)
		cover+=delta
		max_frame_distance=maxf(max_frame_distance,delta)
		if frame>=10 and not climb.active:break
	await _wait(18)
	var expected:Vector3=climb.EDGES[index>>1][1-index%2]
	var ok:bool=climb.completed==before+1 and player.is_on_floor() and school.to_local(player.global_position).distance_to(expected)<.29 and not player.get("is_flying")
	_expect(ok,"real E transfers through left dormer "+str(index))
	return ok

func _run()->void:
	node_added.connect(func(n:Node):
		if n.name=="Player" and n is CharacterBody3D:n.set("capture_mouse_on_start",false))
	var island:=preload("res://scenes/main_island.tscn").instantiate()
	root.add_child(island)
	player=island.get_node("Player")
	player.set_process_unhandled_input(false)
	player.set("_is_headless",true)
	Input.mouse_mode=Input.MOUSE_MODE_VISIBLE
	await _wait(25)
	player=island.get_node("Player")
	school=island.get_node("Landmarks/B03_School")
	climb=island.get_node("SchoolAscent")
	_expect(player.global_position.distance_to(island.QUAY_STARTS.dormer[0])<.16,"actual start at official 18")
	var near:Array=climb.EDGES[4]
	var outer:Vector3=near[0]
	if not await _walk("walk from 18 to exterior left sash",[[outer.x,outer.z]]):
		quit(3)
		return
	if not await _act(8):
		quit(3)
		return
	_expect(absf(climb.capsule.shape.height-1.8)<.01 and absf(climb.pivot.position.y-1.65)<.01,"normal stance restores after entering")
	if not await _walk("walk inside to adjacent window",[[7.859,-9.16],[7.824,-5.56],[4.622,-5.664]]):
		quit(3)
		return
	await _wait(16)
	print("ATTIC_INTERACTION marker=",climb.marker," allowed=",climb.call("_allowed")," mouse=",Input.mouse_mode)
	_expect(climb.marker==10 and climb.sash_mesh.size()==2,"reach actual neighboring sash at ground eye level")
	var local_look:=OS.get_environment("SCHOOL_LOOK_XYZ").split(",")
	if local_look.size()==3:
		var local_target:=Vector3(float(local_look[0]),float(local_look[1]),float(local_look[2]))
		var v0:=school.to_global(local_target)-root.get_camera_3d().global_position
		player.rotation.y=atan2(-v0.x,-v0.z)
	for state in [true,false,true]:
		_input_key(KEY_E,true)
		await _wait(3)
		_input_key(KEY_E,false)
		await _wait(58)
		_expect(climb.sash_open==state and climb.sash_mesh[0].visible!=state and player.is_on_floor(),"independent real E toggles window "+str(state))
	_expect(await _walk("walk back to original raised sash",[[7.82,-5.56],[7.85,-9.16],[5.427,-9.16]]),"walk original entry course backwards")
	_expect(await _act(9),"exit through same physical left opening")
	_expect(absf(climb.capsule.shape.height-1.8)<.01 and absf(climb.pivot.position.y-1.65)<.01,"normal stance restores after leaving")
	_expect(closure_seen and openness_seen and climb.completed==2 and max_frame_distance<.16 and longest_air<14,"real roof-to-attic-and-back, no hard jump")
	print("WINDOW_QA ",passes,"/",checks," walked=",travelled," assisted metres=",cover," max_tick=",max_frame_distance," sash_delta=",shaft_motion," photos=",snapshot_count)
	quit(0 if checks==passes else 1)
