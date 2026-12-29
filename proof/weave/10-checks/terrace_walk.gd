extends "res://tests/verify_kato_walk.gd"
## Three modes, two existing starts. Run normal and sprint separately. This supplies steering
## and W/Shift only. The main loop neither enters homes nor needs an excursion
## to the two houses at the short side court. No teleports or script motions.
var mode:="circuit"
var margin:=.44
var encounters:=0
var precise:=false
var traced_air:=0

func _offset(q:Array[Vector3])->Array[Vector3]:
    var p:=q.duplicate()
    for i in range(1,q.size()-1):
        var d:=_horizontal(q[i+1]-q[i-1]).normalized()
        var a:=_horizontal(q[i]-q[0]).length()
        var b:=_horizontal(q[i]-q[-1]).length()
        p[i]=q[i]+Vector3(-d.y,0.,d.x)*margin*clampf(minf(a,b)/1.40,0.,1.)
    return p

func _inv(p:Array[Vector3])->Array[Vector3]:
    var q:=p.duplicate()
    q.reverse()
    return q

func _go(points:Array[Vector3],sprint:bool)->bool:
    _input_key(KEY_SHIFT,sprint)
    _input_key(KEY_W,true)
    for p in points:
        if not await _drive_point(p,.126 if precise else .215):
            _input_key(KEY_SHIFT,false)
            _input_key(KEY_W,false)
            return false
    _input_key(KEY_W,false)
    _input_key(KEY_SHIFT,false)
    await _wait(11)
    return true

func _trace10()->void:
    _record_tick()
    if sample_live and player and not player.is_on_floor():traced_air+=1

func _home_visits(parts:Array,terr:Dictionary,lane:Array[Vector3],order:Array,from:int,until:int)->void:
    var k:=from
    for n in order:
        var approach:=_positions(terr.aprons[n])
        var next:=_nearest_index(lane,approach[0])
        if abs(next-k)>1:parts.append(["street to lot %02d"%n,_track(lane,lane[k],lane[next]),false])
        parts.append(["lot %02d door"%n,approach,false,n])
        parts.append(["lot %02d street"%n,_inv(approach),false])
        k=next
    if abs(k-until)>1:parts.append(["through the shoulder",_track(lane,lane[k],lane[until]),false])

func _run()->void:
    var opts:=OS.get_cmdline_user_args()
    fast="--sprint" in opts
    if "--edge" in opts:mode="edges"
    if "--homes" in opts:mode="homes"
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
    var start:=player.position
    if mode=="circuit":
        _expect(player.is_on_floor() and start.distance_to(DOCK)<.08 and Vector3.LEFT.dot(-player.global_basis.z)>.998,"normal ferry spawn "+str(start))
    else:
        _expect(player.is_on_floor() and _horizontal(start-Vector3(-95.82,18.84,-19.8)).length()<.04,"normal ridgegate spawn "+str(start))
    var k:=island.get_node("Landmarks/A02_Kato") as Node3D
    _expect(k.to_global(Vector3(5.15,0.,2.52)).distance_to(Vector3(-99.85,18.75,-19.48))<.008,"original Kato gate transform")
    var layer:=island.get_node("Landmarks/HarborRidgeStudy")
    var village:=island.get_node("Landmarks/PortTerrace")
    _expect(layer.find_children("*","StaticBody3D",true,false).size()==1,"a single native soil collider")
    _expect(village.find_children("*","StaticBody3D",true,false).size()==1,"separate residence and wall hull batch")
    var r:Dictionary=preload("res://assets/village/harbor_ridge_study.json").data
    var t:Dictionary=r.terraces
    var bend:=_positions(t.bend)
    var axis:=_positions(t.axis)
    var rear:=_positions(r.back_lane)
    var rise:=_positions(r.turn)
    var high:=_positions(r.saddle)
    var fifth:=_positions(STREET.data.alleys[4])
    var junction:=_nearest_index(axis,bend[-1])
    var junction09:=_nearest_index(rear,bend[0])
    var pier:Array[Vector3]=[DOCK,Vector3(23.,2.,5.),Vector3(19.86,2.,5.),Vector3(-2.06,6.14,5.),JUNCTION]
    var ring_in:=_track(ring,JUNCTION,Vector3(-8.8,7.48,22.))
    var old_up:=_positions(r.climb)
    var old_street:=_positions(r.higher)
    var slit:=_positions(r.slit)
    var parts:Array=[]
    if mode=="circuit":
        parts.append_array([["pier",pier,false],["resident fork",ring_in,false],["lower homes",old_up,false],
            ["lower cross",old_street,false],["among five frontages",slit,false],
            ["climb through upper houses",_track(rise,rise[0],high[0]),false],
            ["gate street",high,false]])
    else:
        var startpath:Array[Vector3]=[start]
        startpath.append_array(high.slice(_nearest_index(high,start)))
        parts.append(["real gate entry",startpath,false])
    parts.append(["past gate bend",rear.slice(0,junction09+1),false])
    parts.append(["upper connector",bend,true])
    if mode=="homes":
        _home_visits(parts,t,axis,[1,0],junction,0)
        _home_visits(parts,t,axis,[2,8,3,9,4,10,5,11,6,7],0,axis.size()-1)
    else:
        if mode=="edges":
            parts.append(["court",_inv(axis.slice(0,junction+1)),true])
            parts.append(["court return",axis.slice(0,junction+1),true])
        var fall:=_nearest_index(axis,Vector3(-80.,15.3,-40.46))
        parts.append(["level homes",axis.slice(junction,fall+1),true])
        parts.append(["lower homes on descent",axis.slice(fall),true])
    if mode=="circuit":
        var toslit:=_inv(fifth.slice(5))
        toslit.append(slit[-1])
        parts.append_array([["fifth frontage",toslit,false],["back to inhabited corner",_inv(slit),false],
            ["cross return",_inv(old_street),false],["lower street",_inv(old_up),false],
            ["port resident junction",_inv(ring_in),false],["to pier",_inv(pier),false]])
    else:
        var through:=_inv(fifth.slice(7))
        through.append(rear[-1])
        parts.append(["east connection to old lane",through,false])
        if mode=="homes":
            _home_visits(parts,t,rear,[13,12],rear.size()-1,0)
        else:
            parts.append(["09 return",_inv(rear),false])
        parts.append(["gate",_inv(parts[0][1]),false])
    sample_live=true
    motion_peak=1.
    physics_frame.connect(_trace10)
    for direction in range(2):
        if direction:parts.reverse()
        for part in parts:
            var course:Array[Vector3]=part[1]
            if direction:course=_inv(course)
            if mode=="edges" and part[2]:course=_offset(course)
            precise=mode=="homes" or (mode=="edges" and part[2])
            var title:String=("reverse " if direction else "out ")+part[0]
            if not await _leg(title,course,fast,.38):
                for j in player.get_slide_collision_count():
                    var hit:=player.get_slide_collision(j)
                    print("HIT ",hit.get_collider().get_path()," ",hit.get_position()," ",hit.get_normal())
                _finish_walk()
                return
            if mode=="homes" and ((not direction and part.size()==4) or (direction and part[0].begins_with("lot") and part[0].ends_with("street"))):
                var ix:=int(str(part[0]).split(" ")[1])
                var pt:=Vector3(t.plots[ix].x,t.plots[ix].y,t.plots[ix].z)
                var ddl:=_horizontal(player.position-pt).length()
                _expect(ddl<.94 and ddl>.45 and absf(player.position.y-pt.y)<.18,"ALIGNED %02d threshold %.3fm at %s"%[ix,ddl,player.position])
                encounters+=1
        _expect(start.distance_to(player.position)<.43 and player.is_on_floor(),"returned to original start")
        print("CIRCUIT ",direction," accumulated=",travelled,"m")
    _expect(longest_air==0 and traced_air==0 and below_one==0,"ground every physics tick")
    _expect(max_frame_distance<.16 and not player.get("is_flying"),"no flight or jumps")
    if mode=="homes":_expect(encounters==28,"all 14 external doors both ways")
    _finish_walk()

func _finish_walk()->void:
    sample_live=false
    _input_key(KEY_W,false)
    _input_key(KEY_SHIFT,false)
    if trace:trace.close()
    print("PORT10_%s %d/%d legs=%d frames=%d metres=%.3f max_frame_m=%.5f longest_air=%d all_air=%d worst_normal=%.4f minimum_y=%.4f sprint=%s door_visits=%d"%[mode,passes,checks,count_legs,frames,travelled,max_frame_distance,longest_air,traced_air,motion_peak,ground_min,fast,encounters])
    quit(0 if passes==checks and count_legs>=14 else 1)
