extends "res://tests/verify_round_island_walk.gd"
## Real W/Shift input in the main scene from ferry landing to hill, beach,
## keeper's yard and back. No player position assignments or flight.

const TOWER := Vector3(-69.32,4.5,323.53)

func _leg(label: String, route: Array[Vector3], run := false) -> bool:
	var before := travelled
	var ok := await _go(route,run)
	var landed:bool = player.is_on_floor() and not player.is_flying and player.position.distance_to(route[-1]) < .58
	_expect(ok and landed,"%s, %.1fm, reached %s" % [label, travelled-before,str(player.position)])
	if not ok or not landed:
		_input_key(KEY_W,false)
		_input_key(KEY_SHIFT,false)
		_result()
	return ok and landed

func _sight() -> void:
	var eye:Vector3 = player.get_node("LookPivot/Camera3D").global_position
	var space := player.get_world_3d().direct_space_state
	_expect(eye.y>35.5 and eye.y<35.8, "shrine landing altitude")
	for height in [1.5,5.5,10.5]:
		var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(eye,TOWER+Vector3.UP*height,1,[player.get_rid()]))
		_expect(not hit.is_empty() and "A04_Lighthouse" in str(hit.collider.get_path()),"clear tower sight from actual visitor eye +%.1fm" % height)

func _run() -> void:
	var scene := load(String(ProjectSettings.get_setting("application/run/main_scene"))) as PackedScene
	var world := scene.instantiate()
	root.add_child(world)
	await _wait(30)
	player=world.get_node("Player")
	_expect(player.position.distance_to(DOCK)<.1 and player.is_on_floor(),"ordinary arrival, not a bookmark")
	var cfg:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(TERRAIN_CONTRACT))
	var ring:=_positions(cfg.ring_centerline_xyz)
	var spur:=_positions(cfg.lighthouse_spur_xyz)
	var up:=_positions(cfg.trails.ShrineSteps)
	var down:=_positions(cfg.trails.ShrineDescent)
	var sand:=_positions(cfg.trails.LanternBeach)
	var start:=_nearest_index(spur,up[0])
	var finish:=_nearest_index(spur,down[-1])
	var strand:=_nearest_index(spur,sand[0])
	var entry:Array[Vector3]=[DOCK,Vector3(19.85,2,5),Vector3(-1.5,6.15,5.0)]
	entry.append_array(_positions(cfg.port_connector_xyz))
	entry.append_array(ring.slice(0,_nearest_index(ring,spur[0])+1))
	entry.append_array(spur.slice(0,start+1))
	if not await _leg("from ferry to shrine turn",entry,true):return
	if not await _leg("switchback to the torii",up):return
	_sight()
	if not await _leg("pass between pillars to coast",down):return
	var coast:=spur.slice(finish,strand+1)
	if not await _leg("round wooded knoll",coast,true):return
	if not await _leg("through rail opening to sand",sand):return
	sand.reverse()
	if not await _leg("climb from beach",sand):return
	var court:=spur.slice(strand)
	court.append_array([LIGHTHOUSE_PAD,Vector3(-69.3,4.5,317.5),Vector3(-69.3,4.5,320.15)])
	if not await _leg("lighthouse door",court):return
	var lookout:Array[Vector3]=[Vector3(-69.3,4.5,317.5),Vector3(-70.85,4.5,316.42)]
	if not await _leg("west overlook bench",lookout):return
	lookout.reverse()
	lookout.append(LIGHTHOUSE_PAD)
	if not await _leg("return to yard",lookout):return
	var back:=spur.slice(start)
	back.reverse()
	if not await _leg("return via revetment bend",back,true):return
	entry.reverse()
	if not await _leg("walk back to landing",entry,true):return
	_expect(longest_air<13 and max_frame_distance<.23 and not player.is_flying,"no sustained unsupported frames or teleport")
	print("CAPE_WALK ",passes,"/",checks," frames=",frames," m=",travelled," largest stride=",max_frame_distance," unsupported=",longest_air)
	quit(0 if checks==passes else 1)
