extends "res://tests/verify_kato_walk.gd"
## The same input, character, tolerances and steering as the prior local proof.
## No reposition or flight. Also compare the old gate's transform.
func _finish_walk()->void:
    sample_live=false
    _input_key(KEY_W,false)
    _input_key(KEY_SHIFT,false)
    if trace:trace.close()
    print("PUBLIC_LANE_09 %d/%d legs=%d frames=%d metres=%.3f max_frame_m=%.5f longest_air=%d worst_normal=%.4f minimum_y=%.4f sprint=%s"%[passes,checks,count_legs,frames,travelled,max_frame_distance,longest_air,motion_peak,ground_min,fast])
    quit(0 if passes==checks and count_legs>=14 else 1)

func _run()->void:
    fast="--sprint" in OS.get_cmdline_user_args()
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
    var home:=island.get_node("Landmarks/A02_Kato") as Node3D
    var home_gate:=home.to_global(Vector3(5.15,0.,2.52))
    _expect(home_gate.distance_to(Vector3(-99.85,18.75,-19.48))<.01,"single residence, transported gate at "+str(home_gate))
    var ridge:=island.get_node_or_null("Landmarks/HarborRidgeStudy")
    _expect(ridge and ridge.find_children("*","StaticBody3D",true,false).size()==1,"native terrain and no prototype gate")
    if not ridge:
        _finish_walk()
        return
    var rec:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://assets/village/harbor_ridge_study.json"))
    var p0:Array[Vector3]=[DOCK,Vector3(23.,2.,5.),Vector3(19.86,2.,5.),Vector3(-2.06,6.14,5.),JUNCTION]
    var p1:=_track(ring,JUNCTION,Vector3(-8.8,7.48,22.))
    var paths:Array=[p0,p1,_positions(rec.climb),_positions(rec.higher),_positions(rec.slit)]
    var labels:=["pier and stone steps","first house","residential lookout","continue along upper lane","between 24 and 25"]
    var tail:=_positions(rec.turn)

    var fork:=_positions(rec.saddle)
    var courtyard:=_positions(rec.court)
    var alley:=_positions(rec.back_lane)
    var join:=_positions(rec.court_join)
    var field:=_positions(rec.field_turn)
    var fifth:=_positions(STREET.data.alleys[4])
    var corner:=_nearest_index(tail,fork[0])
    var mouth:=_nearest_index(alley,join[-1])
    var b:=_nearest_index(fork,Vector3(-95.08,18.75,-19.49))
    paths.append(tail.slice(0,corner+1)); labels.append("front public street")
    paths.append(fork.slice(0,b+1)); labels.append("A02 gate outside, no entry")
    paths.append(fork.slice(b)); labels.append("continue beyond the house")
    paths.append(alley.slice(0,mouth+1)); labels.append("turn behind the neighbouring house")
    join.reverse()
    paths.append(join.duplicate()); labels.append("join former side-lane end")
    courtyard.reverse()
    paths.append(courtyard.duplicate()); labels.append("through court to public street")
    courtyard.reverse()
    paths.append(courtyard.duplicate()); labels.append("up court")
    join.reverse()
    paths.append(join.duplicate()); labels.append("return to rear bend")
    paths.append(alley.slice(mouth)); labels.append("between two houses to lane five")
    var resident:=_track(fifth,alley[-1],fifth[0])
    while not resident.is_empty() and resident[0].z<alley[-1].z: resident.pop_front()
    paths.append(resident);labels.append("fifth row to lower village")
    paths.append(field);labels.append("earth foot-turn to CountryRoad")
    paths.append(_track(_positions(map_data.trails.CountryRoad),field[-1],Vector3(-108.78,4.84,14.82)));labels.append("existing farm path below former slab")
    sample_live=true
    motion_peak=1.
    physics_frame.connect(_record_tick)
    for turn in range(2):
        for i in paths.size():
            var path:Array[Vector3]=paths[i]
            if turn:path.reverse()
            var loc:String=labels[i]
            inside=false
            if not await _leg(("return " if turn else "out ")+loc,path,fast,.38):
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
    _expect(travelled>300. and max_frame_distance<.24 and not player.get("is_flying"),"full walk; no jump in coordinates")
    _expect(longest_air==0 and below_one==0,"no unsupported walking ticks or water rejections")
    _finish_walk()

var inside:=false
func _go(points:Array[Vector3], sprint:bool)->bool:
    _input_key(KEY_SHIFT,sprint)
    _input_key(KEY_W,true)
    for p in points:
        if not await _drive_point(p,.18 if inside else .29):
            _input_key(KEY_SHIFT,false)
            _input_key(KEY_W,false)
            return false
    _input_key(KEY_W,false)
    _input_key(KEY_SHIFT,false)
    await _wait(11)
    return true
