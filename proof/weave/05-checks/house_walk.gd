extends "res://tests/verify_kato_walk.gd"
## The same input, character, tolerances and steering as the prior local proof.
## No reposition or flight. Also compare the old gate's transform.
func _finish_walk()->void:
    sample_live=false
    _input_key(KEY_W,false)
    _input_key(KEY_SHIFT,false)
    if trace:trace.close()
    print("KATO_COURTS_05 %d/%d legs=%d frames=%d metres=%.3f max_frame_m=%.5f longest_air=%d worst_normal=%.4f minimum_y=%.4f sprint=%s"%[passes,checks,count_legs,frames,travelled,max_frame_distance,longest_air,motion_peak,ground_min,fast])
    quit(0 if passes==checks and count_legs==(30 if "--direct" in OS.get_cmdline_user_args() else 42) else 1)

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
    var entry:=_nearest_index(tail,Vector3(-65.03,13.86,-6.66))
    var upper:=_nearest_index(tail,Vector3(-87.,17.9,-14.30))
    var street:=_positions(rec.saddle)
    var cut:=_nearest_index(tail,street[0])
    var undo:=street.duplicate()
    undo.reverse()
    paths.append(tail.slice(0,entry+1)); labels.append("pass white torii")
    paths.append(tail.slice(entry,upper+1)); labels.append("through upper cottages")
    paths.append(tail.slice(upper,cut+1)); labels.append("reach the cross lane")
    paths.append(street.duplicate()); labels.append("pass the full frontage without entering the house")
    paths.append(undo); labels.append("return along village frontage")
    paths.append(tail.slice(cut)); labels.append("turn into A02 gate")
    var porch:Array=[[5.15,0,2.52],[4.31,0,2.612],[3.318,0,2.947],[2.731,0,3.686],[2.144,0,4.484],[1.538,0,4.865],[0.878,0,5.011],[0.12,0,4.938],[0.058,0,4.718],[0.06,0.11,3.898],[0.022,0.109,2.669]]
    var slider:Array=[[0.022,0.109,2.669],[-0.687,0.109,2.682],[-1.928,0.45,2.698],[-2.781,0.45,2.712],[-3.68,0.45,2.77],[-4.868,0.45,2.802],[-5.956,0.45,2.812]]
    var wash:Array=[[-5.956,0.45,2.812],[-5.885,0.45,3.944],[-5.801,0.45,4.767],[-5.876,0.45,6.381],[-6.804,0.45,6.651],[-6.992,0.45,6.663]]
    var living:Array=[[-6.992,0.45,6.663],[-6.05,0.45,6.667],[-5.936,0.45,7.444],[-4.287,0.45,7.559],[-3.873,0.45,6.66],[-3.876,0.45,5.74]]
    var guest:Array=[[-3.876,0.45,5.74],[-3.832,0.45,6.858],[-4.288,0.45,8.177],[-4.362,0.45,9.104],[-5.99,0.45,9.448],[-6.621,0.45,9.636]]
    var veranda:Array=[[-6.621,0.45,9.636],[-5.956,0.45,9.41],[-4.449,0.45,9.04],[-3.582,0.45,8.869],[-2.604,0.45,8.853],[-1.973,0.45,8.853],[-1.975,0.45,7.58]]
    var lawn:Array=[[-1.975,0.45,7.58],[-0.315,0,7.441],[0.417,0,7.554],[0.754,0,8.585],[0.463,0,9.369],[-0.215,0,10.271],[-0.376,0,10.847],[-0.593,0,11.311],[-1.994,0,11.649],[-4.908,0,11.61]]
    var cross:Array=[[-4.908,0,11.61],[-2.324,0,11.611],[-0.871,0,11.584],[0.073,0,10.101],[0.067,0,8.807],[0.179,0,7.584],[1.261,0,6.453],[2.061,0,5.704],[2.456,0,4.796],[2.646,0,3.651],[2.696,0,1.617],[2.594,0,-0.377],[2.498,0,-1.939],[0.34,0,-2.798],[-2.327,0,-3.107]]
    var former:Array=[[-2.327,0,-3.107],[-4.0,0,-4.055],[-4.003,0,-5.204],[-4.0,0,-6.6],[-4.035,0,-7.27]]
    var to_shed:Array=[[-4.035,0,-7.27],[-4.04,0,-6.2],[-3.854,0,-4.956],[-3.437,0,-4.075],[-2.976,0,-3.926],[-2.41,0,-4.135],[-2.15,0,-4.18],[-1.905,0.025,-4.387],[-1.7,0.065,-4.533],[-1.22,0.2,-4.56],[-0.33,0.258,-4.56],[-0.33,0.44,-5.7],[-0.33,0.44,-7.1],[-0.365,0.44,-7.77]]
    paths.append(global_path(home,porch));labels.append("A02 outer lattice - stones - tiled entry")
    paths.append(global_path(home,slider));labels.append("A02 genkan - kitchen dining")
    paths.append(global_path(home,wash));labels.append("A02 kitchen sink at west bank")
    paths.append(global_path(home,living));labels.append("A02 round low table - TV side")
    paths.append(global_path(home,guest));labels.append("A02 tatami guest room to alcove")
    paths.append(global_path(home,veranda));labels.append("A02 guest sliding doors and timber veranda")
    paths.append(global_path(home,lawn));labels.append("A02 south grass and guest stepping stones")
    paths.append(global_path(home,cross));labels.append("A02 across lawn to pale earth court")
    paths.append(global_path(home,former));labels.append("A02 former steps and old storehouse interior now outdoors")
    paths.append(global_path(home,to_shed));labels.append("A02 new shed via its original side stone to its furnishings")
    if "--direct" in OS.get_cmdline_user_args():
        paths.resize(12)
        labels.resize(12)
        # From the door of the genkan, ordinary walking to the kura front.
        # The old yard positions and the optional west approach are not used.
        var straight:Array=[[.060,.11,3.898],[.058,0,4.718],[.12,0,4.938],[.878,0,5.011],[1.538,0,4.865],[2.144,0,4.484],[2.646,0,3.651],[2.696,0,1.617],[2.594,0,-.377],[2.498,0,-1.939],[.89,0,-2.58],[-.33,0,-3.06],[-.33,0,-3.907],[-.33,.258,-4.56],[-.33,.44,-5.25]]
        var enter:Array=[[-.33,.44,-5.25],[-.33,.44,-5.834],[-.33,.44,-7.10],[-.365,.44,-7.77]]
        var inside_entry:Array=porch.slice(9)
        inside_entry.reverse()
        paths.append(global_path(home,inside_entry)); labels.append("A02 leave tile hall")
        paths.append(global_path(home,straight)); labels.append("A02 threshold to threshold")
        paths.append(global_path(home,enter)); labels.append("A02 beyond threshold to the kura")
    sample_live=true
    motion_peak=1.
    physics_frame.connect(_record_tick)
    for turn in range(2):
        for i in paths.size():
            var path:Array[Vector3]=paths[i]
            if turn:path.reverse()
            var loc:String=labels[i]
            inside=loc.begins_with("A02")
            print("TRACE_05 ",int(turn)," ",loc," ",travelled," ",Engine.get_physics_frames())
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
