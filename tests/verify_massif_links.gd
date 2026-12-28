extends "res://tests/verify_kato_walk.gd"
## Exercise the existing paths at their nominal height. No player teleports.
## The full journey is logged from first W to the last brake, not just each
## controller's active-drive part. This is an extra loop, not a Kato commute.
var ticks:=0
var exposed:=0
var airborne:=0
var clipped:=0
var overheads:=0
var last_position:=Vector3.ZERO
var worst_jump:=0.
var in_corridor:=false
var layer:Node3D
var rays:=0
var label:="MASSIF_LINKS"

func _frame()->void:
	_record_tick()
	if not sample_live:return
	var here:=player.global_position
	if ticks>0:worst_jump=maxf(worst_jump,(here-last_position).length())
	ticks+=1
	last_position=here
	if bool(player.get("is_flying")):exposed+=1
	if not player.is_on_floor():airborne+=1
	if not in_corridor:return
	for n in player.get_slide_collision_count():
		if layer.is_ancestor_of(player.get_slide_collision(n).get_collider()):clipped+=1
	if ticks%3:return
	var space:=player.get_world_3d().direct_space_state
	var q:=PhysicsRayQueryParameters3D.create(here+Vector3.UP*89.,here-Vector3.UP*.3,1,[player.get_rid()])
	q.hit_back_faces=true
	var hit:=space.intersect_ray(q)
	rays+=1
	if not hit.is_empty() and layer.is_ancestor_of(hit.collider):overheads+=1

func _finish(ok:bool)->void:
	sample_live=false
	_input_key(KEY_W,false)
	_input_key(KEY_SHIFT,false)
	if trace:trace.close()
	_expect(worst_jump<.16 and airborne==0 and exposed==0,"controller grounded across drive, turns and braking")
	_expect(clipped==0 and overheads==0 and ((not in_corridor) or rays>20),"no study collision or overhead on the preserved path")
	print(label," ",passes,"/",checks," legs=",count_legs," ticks=",ticks," movement_m=",travelled," worst_step=",worst_jump," airborne=",airborne," study_hits=",clipped," overhead=",overheads," rays=",rays)
	quit(0 if ok and checks==passes else 1)

func _begin()->void:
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
	layer=island.get_node("Landmarks/HarborRidgeStudy")
	sample_live=true
	physics_frame.connect(_frame)

func _run()->void:
	await _begin()
	_expect(player.is_on_floor() and (player.position-DOCK).length()<.08,"start under original shelter")
	var buried:Variant=player.call("_landing_feet",Vector3(-117.,5.36,-14.),2.2)
	_expect(buried==null,"flight cannot settle inside the old cut")
	var s:Dictionary=STREET.data
	var pier:Array[Vector3]=[DOCK,Vector3(19.86,2.,5.),Vector3(-2.06,6.14,5.),JUNCTION]
	var first:=_track(ring,JUNCTION,Vector3(-8.8,7.48,22.))
	var hillside:=_positions(s.scenic)
	var outer:=_positions(s.alleys[4])
	var other:=_positions(s.alleys[5])
	var c:=_positions(map_data.trails.CountryRoad)
	var v:=_positions(map_data.trails.ValleyRoad)
	var t:=_positions(map_data.trails.SchoolRoad)
	var vn:=_positions(map_data.trails.ValleyNorth)
	var old:Array[Vector3]=[other[4],other[3],other[4]]
	# The former 148-m path no longer exists. Verify the surviving paved
	# alternative as a continuous route including both heads of the crossing.
	var retained:Array[Vector3]=vn.duplicate()
	retained.append_array(_track(ring,vn[-1],ring[1268]))
	var homeward:Array[Vector3]=retained.duplicate()
	homeward.reverse()
	var fields:Array[Vector3]=[Vector3(-149.,4.8,31.),Vector3(-149.,4.8,43.),Vector3(-168.,4.8,43.),Vector3(-130.,4.8,43.),Vector3(-149.,4.8,43.),Vector3(-149.,4.8,55.),Vector3(-146.5,4.68,57.),Vector3(-149.,4.8,55.),Vector3(-149.,4.8,43.),Vector3(-149.,4.8,31.),c[202]]
	var lanes:Array=[
		["landing",pier],["old lower lane",first],["above harbor",hillside.slice(0,67)],["gap approach",outer],["upper lane junction",old],["gap return",_track(outer,outer[-1],outer[0])],
		["to original country junction",hillside.slice(66)],
		["country east",_track(c,c[253],c[318])],["east return",_track(c,c[318],c[250])],
		["south spur",_track(v,v[67],v[0])],["south T",v],
		["west detour: country",_track(c,c[250],c[104])],["west detour: north flank",_track(t,t[80],t[222])],
		["north T to reservoir and north ring",vn],["back to north T",_track(vn,vn[-1],vn[0])],
		["T to east shoulder via north lane and ring",retained],["ring and north lane back to T",homeward],
		["west detour return: north flank",_track(t,t[222],t[80])],
		["west detour return: south flank",_track(c,c[104],c[250])],
		["from T to field junction",_track(c,c[250],c[104])],
		["country west to C06",_track(c,c[104],c[202])],["C06 north, west, east and south",fields],
		["country east to valley",_track(c,c[202],c[253])],
		["return old climb",_track(hillside,hillside[-1],hillside[0])],["return lower lane",_track(first,first[-1],first[0])],["return ferry",_track(pier,pier[-1],pier[0])]]
	for index in lanes.size():
		in_corridor=index>=7 and index<=24
		if not await _leg(lanes[index][0],lanes[index][1],in_corridor and index!=21,.48):
			_finish(false)
			return
	_expect(player.position.distance_to(DOCK)<.5 and rays>800,"complete circuit from real harbor and back")
	_finish(true)

