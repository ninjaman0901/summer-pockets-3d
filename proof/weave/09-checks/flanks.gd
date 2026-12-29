extends "res://tests/verify_kato_walk.gd"
## Begin at the real ridgegate launch. Check the three new links 35 cm to
## the side. Reverse the route, not the sign, for the opposite shoulder.
func _off(points:Array[Vector3])->Array[Vector3]:
    var q:=points.duplicate()
    for i in range(1,points.size()-1):
        var d:=_horizontal(points[i+1]-points[i-1]).normalized()
        var a:=_horizontal(points[i]-points[0]).length()
        var b:=_horizontal(points[i]-points[-1]).length()
        q[i]=points[i]+Vector3(-d.y,0.,d.x)*.35*clampf(minf(a,b)/1.4,0.,1.)
    return q

func _run()->void:
    fast="--sprint" in OS.get_cmdline_user_args()
    var save:=OS.get_environment("KATO_TRACE")
    if save.is_absolute_path():
        trace=FileAccess.open(save,FileAccess.WRITE)
        trace.store_line("tick,x,y,z,grounded")
    map_data=DATA.data
    island=load(ProjectSettings.get_setting("application/run/main_scene")).instantiate()
    root.add_child(island)
    await _wait(42)
    player=island.get_node("Player")
    var start:=player.position
    _expect(player.is_on_floor() and _horizontal(start-Vector3(-95.82,18.84,-19.8)).length()<.04,"real ridgegate start "+str(start))
    var r:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://assets/village/harbor_ridge_study.json"))
    var a:=_positions(r.saddle)
    var b:=_positions(r.back_lane)
    var c:=_positions(r.court_join)
    var d:=_positions(r.field_turn)
    var row:=_positions(STREET.data.alleys[4])
    var mouth:=_nearest_index(b,c[-1])
    var fifth:=_track(row,b[-1],row[0])
    while not fifth.is_empty() and fifth[0].z<b[-1].z: fifth.pop_front()
    var course: Array[Vector3]=[start]
    course.append_array(a.slice(_nearest_index(a,start)))
    var parts:Array=[
      ["launch",course,false],["past bend",b.slice(0,mouth+1),true],
      ["side court",_back09(c),true],["side court return",c,true],
      ["rear exit",b.slice(mouth),true],["row five",fifth,false],
      ["farm turn",d,true]]
    physics_frame.connect(_record_tick)
    sample_live=true
    motion_peak=1.
    for turn in range(2):
        if turn:parts.reverse()
        for leg in parts:
            var arr:Array[Vector3]=leg[1]
            if turn:arr=_back09(arr)
            if leg[2]:arr=_off(arr)
            if not await _leg(("return " if turn else "out ")+str(leg[0]),arr,fast,.38):
                for j in player.get_slide_collision_count():
                    var hit:=player.get_slide_collision(j)
                    print("HIT ",hit.get_collider().get_path()," ",hit.get_position()," ",hit.get_normal())
                _finish_walk()
                return
    _expect(start.distance_to(player.position)<.42 and player.is_on_floor(),"walked back to original gate")
    _expect(longest_air==0 and max_frame_distance<.13 and below_one==0,"normal grounded movement")
    _finish_walk()

func _back09(p:Array[Vector3])->Array[Vector3]:
    var q:=p.duplicate()
    q.reverse()
    return q
func _finish_walk()->void:
    sample_live=false
    _input_key(KEY_W,false)
    _input_key(KEY_SHIFT,false)
    if trace:trace.close()
    print("PUBLIC_FLANKS_09 %d/%d legs=%d frames=%d metres=%.3f max_frame_m=%.5f longest_air=%d worst_normal=%.4f minimum_y=%.4f sprint=%s"%[passes,checks,count_legs,frames,travelled,max_frame_distance,longest_air,motion_peak,ground_min,fast])
    quit(0 if passes==checks and count_legs==14 else 1)
