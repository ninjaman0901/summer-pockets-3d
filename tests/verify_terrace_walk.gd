extends "res://tests/verify_kato_walk.gd"
## The same input, character, tolerances and steering as the prior local proof.
## No reposition or flight. Also compare the old gate's transform.
func _finish_walk()->void:
    sample_live=false
    _input_key(KEY_W,false)
    _input_key(KEY_SHIFT,false)
    if trace:trace.close()
    print("HARBOR_TERRACE %d/%d legs=%d frames=%d metres=%.3f max_frame_m=%.5f longest_air=%d worst_normal=%.4f minimum_y=%.4f sprint=%s"%[passes,checks,count_legs,frames,travelled,max_frame_distance,longest_air,motion_peak,ground_min,fast])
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
    var opt:=OS.get_cmdline_user_args()
    if "--branches" in opt:
        var courtyard:=_positions(rec.court)
        var fork:=_positions(rec.saddle)
        fork.append_array(_positions(rec.wood_probe))
        var mark:=_nearest_index(tail,courtyard[0])
        paths.append(tail.slice(0,mark+1))
        labels.append("lower bend")
        paths.append(courtyard.duplicate())
        labels.append("side-alley torii")
        courtyard.reverse()
        paths.append(courtyard)
        labels.append("rejoin after torii")
        paths.append(tail.slice(mark,_nearest_index(tail,fork[0])+1))
        labels.append("upper branch before Kato")
        paths.append(fork)
        labels.append("old western woodland clearing, not a rear gate")
    elif "--old-west" in opt:
        var s:Dictionary=STREET.data
        var hill:=_positions(s.scenic)
        var crest:=_nearest_index(hill,Vector3(-45.59,11.16,3.05))
        var land:=_positions(s.final)
        var through:=_positions(s.village)
        var cross:=_nearest_index(through,Vector3(-263.,2.45,4.))
        var old:Array[Vector3]=[land[-1],Vector3(-320.,4.20,46.2),Vector3(-324.0,4.2,46.4),Vector3(-327.,4.20,46.95)]
        paths=[p0,p1,hill.slice(0,crest+1),hill.slice(crest),through.slice(0,cross+1),through.slice(cross),land,old]
        labels=["pier and stone steps","ring to first house","residential climb","down to actual CountryRoad","fields to west","past west village","west village approach","former yard"]
    else:
        var entry:=_nearest_index(tail,Vector3(-65.03,13.86,-6.66))
        var upper:=_nearest_index(tail,Vector3(-87.,17.9,-14.30))
        paths.append(tail.slice(0,entry+1)); labels.append("pass white torii")
        paths.append(tail.slice(entry,upper+1)); labels.append("through upper cottages")
        paths.append(tail.slice(upper)); labels.append("turn into A02 frontage")
        var porch:Array=[[5.15,0,2.52],[4.31,0,2.612],[3.318,0,2.947],[2.731,0,3.686],[2.144,0,4.484],[1.538,0,4.865],[0.878,0,5.011],[0.713,0,6.113],[0.127,0,7.333],[-0.278,0,7.43]]
        var room:Array=[[-1.975,0.45,7.58],[-3.425,0.46,7.63],[-3.875,0.46,6.58],[-4.225,0.46,8.83]]
        var to_shed:Array=[[-1.975,0.45,7.58],[-0.303,0,7.437],[0.208,0,7.602],[-0.021,0,9.23],[-0.235,0,11.354],[-0.903,0,11.862],[-8.216,0,11.787],[-8.79,0,11.388],[-8.806,0,10.55],[-8.811,0,0.823],[-8.63,0,-0.07],[-7.981,0,-0.516],[-3.888,0,-2.732],[-2.62,0,-3.62],[-2.41,0,-4.135],[-2.15,0,-4.18],[-1.905,0.025,-4.387],[-1.7,0.065,-4.533],[-1.22,0.2,-4.56],[-0.33,0.258,-4.56],[-0.33,0.44,-5.7],[-0.33,0.44,-7.1],[-0.365,0.44,-7.77]]
        paths.append(global_path(home,porch+room));labels.append("A02 front gate to living room")
        room.reverse()
        paths.append(global_path(home,room+to_shed));labels.append("A02 living room round garden to storehouse")
    sample_live=true
    motion_peak=1.
    physics_frame.connect(_record_tick)
    for turn in range(2):
        for i in paths.size():
            var path:Array[Vector3]=paths[i]
            if turn:path.reverse()
            var loc:String=labels[i]
            inside=loc.begins_with("A02")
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
func global_path(home:Node3D, raw:Array)->Array[Vector3]:
    var out:Array[Vector3]=[]
    for p in _positions(raw):out.append(home.to_global(p))
    return out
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
