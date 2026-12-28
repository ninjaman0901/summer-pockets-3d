extends "res://tests/verify_p1_walkabout.gd"
## No teleports or camera overrides. Run the actual W input from the default
## ferry spawn to the engawa and back again. A second sweep tests the junctions.
const STREET=preload("res://assets/village/kato_walk.json")
var fast:=false
var ground_min:=100.
var motion_peak:=0.
var below_one:=0
var sample_live:=false
var trace:FileAccess
func _finish_walk()->void:
	sample_live=false
	_input_key(KEY_W,false)
	_input_key(KEY_SHIFT,false)
	if trace:trace.close()
	print("KATO_RETURN %d/%d legs=%d frames=%d metres=%.3f max_frame_m=%.5f longest_air=%d worst_normal=%.4f minimum_y=%.4f sprint=%s"%[passes,checks,count_legs,frames,travelled,max_frame_distance,longest_air,motion_peak,ground_min,fast])
	quit(0 if passes==checks and count_legs>=12 else 1)
func _record_tick()->void:
	if sample_live and player:
		var at:=player.global_position
		if trace:trace.store_csv_line([str(Engine.get_physics_frames()),str(at.x),str(at.y),str(at.z),str(player.is_on_floor())])
		ground_min=minf(ground_min,at.y)
		motion_peak=minf(motion_peak,player.get_floor_normal().y)
		if at.y<1.:below_one+=1
func _run()->void:
	var opt:=OS.get_cmdline_user_args()
	fast="--sprint" in opt
	var save:=OS.get_environment("KATO_TRACE")
	if save.is_absolute_path():
		trace=FileAccess.open(save,FileAccess.WRITE)
		trace.store_line("tick,x,y,z,grounded")
	map_data=DATA.data
	ring=_positions(map_data.ring_centerline_xyz)
	island=load(ProjectSettings.get_setting("application/run/main_scene")).instantiate()
	root.add_child(island)
	await _wait(42)
	player=island.get_node("Player")
	_expect(player.is_on_floor() and (player.position-DOCK).length()<.08 and Vector3.LEFT.dot(-player.global_basis.z)>.998,"actual centered ferry spawn "+str(player.position))
	var s:Dictionary=STREET.data
	var p0:Array[Vector3]=[DOCK,Vector3(19.86,2.,5.),Vector3(-2.06,6.14,5.),JUNCTION]
	var p1:=_track(ring,JUNCTION,Vector3(-8.8,7.48,22.))
	var hill:=_positions(s.rise if "--lower" in opt else s.scenic)
	var crest:=_nearest_index(hill,Vector3(-45.6,19.4,12.5)) if "--lower" in opt else _nearest_index(hill,Vector3(-45.59,26.87,3.05))
	var land:=_positions(s.final)
	var through:=_positions(s.village)
	var cross:=_nearest_index(through,Vector3(-263.,2.45,4.))
	var kato:=island.get_node("Landmarks/A02_Kato") as Node3D
	var door:Array[Vector3]=[land[-1],Vector3(-320.,4.20,46.2),kato.to_global(Vector3(5.,0.,2.4)),kato.to_global(Vector3(2.8,0.,2.95)),kato.to_global(Vector3(1.15,.45,3.1)),kato.to_global(Vector3(-.3,.46,3.15))]
	var paths:Array=[p0,p1,hill.slice(0,crest+1),hill.slice(crest),through.slice(0,cross+1),through.slice(cross),land,door]
	var labels:=["pier and stone steps","ring to the first house","residential climb","down to actual CountryRoad","fields to side-alley mouth","past the side gate","ascending alley between the last houses","Kato main gate to threshold"]
	sample_live=true
	motion_peak=1.
	physics_frame.connect(_record_tick)
	for turn in range(2):
		for i in paths.size():
			var path:Array[Vector3]=paths[i]
			if turn:path.reverse()
			if not await _leg(("return " if turn else "out ")+labels[i],path,fast,.38):
				for j in player.get_slide_collision_count():
					var hit:=player.get_slide_collision(j)
					print("HIT ",hit.get_collider().get_path()," ",hit.get_position()," ",hit.get_normal())
				_finish_walk()
				return
		if not turn:
			print("TRUE_ONE_WAY ",travelled,"m")
			paths.reverse()
			labels.reverse()
	_expect((player.position-DOCK).length()<.45 and player.is_on_floor(),"walked back to the original ferry")
	_expect(travelled>790. and max_frame_distance<.24 and not player.get("is_flying"),"full walk; no jump in coordinates")
	_expect(longest_air==0 and below_one==0,"no unsupported walking ticks or water rejections")
	_finish_walk()
