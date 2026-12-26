extends "res://tests/verify_round_island_walk.gd"
## Physical P1 shoulder traversal: real player at normal spawn, only heading and keys
## are controlled. At no point is the player warped or the fly mode enabled.
## Requires generated production terrain_contract.json, not the old P0 fallback.

var level: Node3D
var ring: Array[Vector3]
var worst_side_error: float = 0.0
var measured_waypoints: int = 0

func _fresh() -> bool:
	_input_key(KEY_SHIFT, false)
	_input_key(KEY_W, false)
	if is_instance_valid(level):
		level.queue_free()
		await _wait(3)
	var main: String = ProjectSettings.get_setting("application/run/main_scene")
	level = (load(main) as PackedScene).instantiate() as Node3D
	root.add_child(level)
	await _wait(24)
	player = level.get_node("Player") as CharacterBody3D
	var cam := player.get_node("LookPivot/Camera3D") as Camera3D
	if not (is_instance_valid(player) and cam == root.get_camera_3d() and is_equal_approx(cam.fov,65.0)
			and is_equal_approx(cam.global_position.y-player.global_position.y,1.65)
			and player.global_position.distance_to(DOCK)<.08 and -player.global_basis.z.dot(Vector3.LEFT)>.999):
		return false
	# First leg holds W only with unchanged spawn heading.
	_input_key(KEY_W,true)
	var contact := true
	for i in range(422):
		await physics_frame
		contact = contact and player.is_on_floor() and absf(player.position.z-5.0)<.16
		if player.position.x<=19.9:
			break
	_input_key(KEY_W,false)
	await _wait(10)
	if not contact or absf(player.position.x-19.8)>.2 or absf(player.position.y-2.0)>.12:
		print("BAD start ",player.position)
		return false
	var route: Array[Vector3] = [Vector3(-1.5,6.15,5.0),JUNCTION]
	return await _go(route,false) and player.is_on_floor() and player.position.distance_to(JUNCTION)<.48

func _normal(i:int) -> Vector3:
	var n := ring.size()-1
	var t := ring[(i+1)%n] - ring[(i+n-1)%n]
	return Vector3(-t.z,0,t.x).normalized()

func _reach_lane(tag:String, first:int, last:int, lateral:float, sprint:bool) -> bool:
	var step := 1 if first < last else -1
	var passed := true
	var peak := 0.0
	var vertical := 0.0
	var low_side := INF
	var high_side := -INF
	var start_distance := travelled
	var mark: Vector3
	var real_at_mark := INF
	var mark_error := INF
	var marked := false
	var n := ring.size()-1
	_input_key(KEY_SHIFT,sprint)
	_input_key(KEY_W,true)
	for i in range(first,last+step,step):
		var normal := _normal(i)
		# Four samples at the very end of each leg blend the approach from/to center.
		var weight := clampf(minf(absf(first-i),absf(last-i))*.25,0,1)
		var target := ring[i]+normal*lateral*weight
		if not await _drive_point(target,.15):
			print("P1 BLOCK index=",i," wanted=",target," actual=",player.position," on_floor=",player.is_on_floor()," velocity=",player.velocity)
			for k in player.get_slide_collision_count():
				var c:=player.get_slide_collision(k)
				print("contact ",c.get_collider().get_path()," point=",c.get_position()," normal=",c.get_normal()," angle=",rad_to_deg(c.get_normal().angle_to(Vector3.UP)))
			passed=false
			break
		var actual := player.position - ring[i]
		var side := normal.dot(actual)
		if weight>=.999:
			low_side=minf(low_side,side)
			high_side=maxf(high_side,side)
			var error := absf(side-lateral)
			peak=maxf(peak,error)
			measured_waypoints+=1
			worst_side_error=maxf(worst_side_error,error)
		if _horizontal(ring[i]-Vector3(4,8.47,-7.7)).length() < .26:
			marked=true
			mark=player.global_position
			real_at_mark=side
			mark_error=absf(side-lateral)
		vertical=maxf(vertical,absf(actual.y))
		if bool(player.get("is_flying")) or absf(actual.y)>.75:
			print("P1 bad floor index=",i," wanted=",target," actual=",player.position)
			passed=false
			break
	_input_key(KEY_W,false)
	_input_key(KEY_SHIFT,false)
	await _wait(11)
	print("P1 LEG ",tag," traversed_m=",snappedf(travelled-start_distance,.01),
		" lateral_range=",Vector2(low_side,high_side)," side_error_max=",snappedf(peak,.001),
		" floor_delta=",snappedf(vertical,.001),
		" witness=",(str(mark)+" measured_offset="+str(snappedf(real_at_mark,.001))) if marked else "not crossed")
	var require_mark := maxi(first,last)==n
	return passed and player.is_on_floor() and peak<.16 and (not require_mark or (marked and mark_error<.14))

func _run() -> void:
	ring=_positions(preload("res://assets/village/terrain_contract.json").data.ring_centerline_xyz)
	var n:=ring.size()-1
	var near_n:=_nearest_index(ring,Vector3(12.68,4.39,-38.8))
	var near_s:=_nearest_index(ring,Vector3(-10,4.1,57))
	_expect(n>1200 and _horizontal(ring[0]-JUNCTION).length()<.02 and _horizontal(ring[n]-JUNCTION).length()<.02,"P1 ring data (not P0 fallback)")
	if passes<checks:
		quit(1)
		return
	var fresh:=await _fresh()
	_expect(fresh,"unaltered normal player spawn FOV65 1.65m, W alone to stair foot, then to J")
	if not fresh:
		quit(1)
		return
	for pair in [[n,near_n,"N"],[0,near_s,"S"]]:
		for sprint:bool in [false,true]:
			for lateral:float in [-1.25,1.25,-1.5,1.5,-1.75,1.75]:
				if not fresh:
					fresh=await _fresh()
					if not fresh:
						_expect(false,"could not reach J")
						quit(1)
						return
				var tag: String="%s %s offset %+.2f"%[pair[2],"run" if sprint else "walk",lateral]
				var outward:=await _reach_lane(tag+" out",pair[0],pair[1],lateral,sprint)
				_expect(outward,tag+" out")
				var back:=outward and await _reach_lane(tag+" back",pair[1],pair[0],lateral,sprint)
				_expect(back,tag+" back")
				fresh=back and player.position.distance_to(JUNCTION)<.7
	_expect(longest_air<12 and max_frame_distance<.23,"no measured fall, teleport or flight on any leg")
	print("SP_P1_SHOULDERS ",passes,"/",checks," sample_count=",measured_waypoints," worst_side_error=",worst_side_error,
		" frames=",frames," total_m=",travelled," longest_air=",longest_air," largest_step=",max_frame_distance)
	quit(0 if checks==passes else 1)
