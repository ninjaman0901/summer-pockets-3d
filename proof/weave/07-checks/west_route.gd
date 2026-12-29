extends "res://tests/verify_hillside.gd"
## Single continuous ferry or hamletlook walk; no resets or camera teleports.
## --inside=/path/steps.json adds [[x,z,label],...] in world coordinates after T.
## --floor=4.72 is the expected floor at the last indoor target.
## --guard runs additional public-road & six doorstep out/backs at the T.
## --export-road=/tmp/file.json: road only. KATO_TRACE: actual player feet.
var indoor_names:Array[String]=[]
var indoor_path:Array[Vector3]=[]
var want_guard:=false
var waypoints: Array=[]
var previous: Vector3
func _add(title:String,pts:Array[Vector3])->void:
    if previous.distance_to(pts[0])>.015:pts.push_front(previous)
    previous=pts[-1]
    waypoints.append([title,pts])

func _run()->void:
    var opt:=OS.get_cmdline_user_args()
    var local:bool="--harbor=hamletlook" in opt
    fast="--sprint" in opt
    label="WEST_CLINIC_"+("HAMLET" if local else "FERRY")+("_RUN" if fast else "_WALK")
    await _begin()
    var start:=player.position
    _expect(start.distance_to(Vector3(-271.4,4.09,70.05) if local else DOCK)<.2 and player.is_on_floor(),"actual default arrival "+str(start))
    previous=start
    var village:=_positions(map_data.trails.VillageStreet)
    if local:
        _add("westward on ring at village edge",_track(ring,start,village[0]))
    else:
        _add("pier and steps",[DOCK,Vector3(23.,2.,5.),Vector3(19.86,2.,5.),Vector3(-2.06,6.14,5.),JUNCTION])
        _add("turn left to first cottages",_track(ring,JUNCTION,Vector3(-8.8,7.48,22.)))
        var hill:=_positions(STREET.data.scenic)
        _add("lookout before uphill fork",hill.slice(0,56))
        _add("downhill instead of Kato",hill.slice(55))
        var road:=_positions(map_data.trails.CountryRoad)
        _add("pass cultivated fields",_track(road,previous,road[104]))
        _add("west through bend and ring",_track(road,previous,village[0]))
    _add("west village lane round the houses",village.slice(0,65))
    _add("last tiled house and west T",village.slice(64))
    for arg in opt:
        if arg.begins_with("--export-road="):
            var save:=FileAccess.open(arg.trim_prefix("--export-road="),FileAccess.WRITE)
            var copy:Array=[]
            for phase in waypoints:
                var arr:Array=[]
                for p in phase[1]:arr.append([snappedf(p.x,.0001),snappedf(p.y,.0001),snappedf(p.z,.0001)])
                copy.append([phase[0],arr])
            save.store_string(JSON.stringify(copy))
            save.close()
    var floor_m:=4.72
    var steps_path:=""
    for arg in opt:
        if arg.begins_with("--inside="):steps_path=arg.trim_prefix("--inside=")
        if arg.begins_with("--floor="):floor_m=arg.trim_prefix("--floor=").to_float()
    want_guard="--guard" in opt
    if not steps_path.is_empty():
        var entry:Variant=JSON.parse_string(FileAccess.get_file_as_string(steps_path))
        if not entry is Array or entry.is_empty():
            _expect(false,"no interior route at "+steps_path)
            _finish(false)
            return
        indoor_path.append(previous)
        indoor_names.append("WestRoad T")
        for row in entry:
            if not row is Array or row.size()<3:
                _expect(false,"must provide [x,z,label] for each interior approach")
                _finish(false)
                return
            indoor_path.append(Vector3(float(row[0]),floor_m,float(row[1])))
            indoor_names.append(str(row[2]))
    await _execute_walk(start)

func _guard() -> bool:
    var road:=_positions(map_data.trails.WestRoad)
    var village:=_positions(map_data.trails.VillageStreet)
    var junction:Vector3=village[-1]
    for finish_pt in [road[143],road[245]]:
        var section:=_track(road,junction,finish_pt)
        for way in ["from T","toward T"]:
            if not await _leg("public WestRoad "+way,section,fast,.31):return false
            section.reverse()
    var cursor:=junction
    for idx in range(11,5,-1):
        var rec:Dictionary=preload("res://assets/village/hamlets.json").data[idx]
        var pos:Array=rec.p
        var entry:=Vector3(pos[0]-1.395,pos[1],pos[2]+2.91)
        var approach:=_track(village,cursor,entry)
        cursor=approach[-1]
        approach.append(Vector3(entry.x,cursor.y,cursor.z))
        approach.append(entry)
        if not await _leg("neighbor frontage "+str(idx),approach,fast,.30):return false
        if not await _leg("back on VillageStreet "+str(idx),[cursor],fast,.31):return false
    return await _leg("village return to T",_track(village,cursor,junction),fast,.31)

func _inside(back:bool)->bool:
    if indoor_path.is_empty():return true
    var indexes:=range(indoor_path.size())
    if back:indexes.reverse()
    var tag:="BACK" if back else "OUT"
    count_legs+=1
    _input_key(KEY_SHIFT,fast)
    _input_key(KEY_W,true)
    var ok:=true
    for index in indexes:
        var target:=indoor_path[index]
        ok=await _drive_point(target,.18 if fast else .125)
        print("CLINIC_POINT ",tag," ",indoor_names[index]," t=",ticks," m=",travelled," pos=",player.position," grounded=",player.is_on_floor())
        if not ok:
            for j in player.get_slide_collision_count():
                var hit:=player.get_slide_collision(j)
                print("CONTACT ",hit.get_collider().get_path()," pos=",hit.get_position()," normal=",hit.get_normal())
            break
    _input_key(KEY_W,false)
    _input_key(KEY_SHIFT,false)
    await _wait(11)
    var stop:=indoor_path[indexes[-1]]
    ok=ok and _horizontal(player.position-stop).length()<.39 and absf(player.position.y-stop.y)<.18 and player.is_on_floor() and not bool(player.get("is_flying"))
    _expect(ok,tag+" clinic via each prescribed point; stop "+str(player.position)+" expected "+str(stop))
    return ok

func _execute_walk(start:Vector3)->void:
    for way in ["OUT","BACK"]:
        for phase in waypoints:
            var pts:Array[Vector3]=phase[1].duplicate()
            if way=="BACK":pts.reverse()
            var gap:=player.position.distance_to(pts[0])
            var ok:=gap<.59 and await _leg(way+" "+phase[0],pts,fast,.36)
            print("WEST_STEP ",phase[0]," t=",ticks," m=",travelled," pos=",player.position," air=",airborne," gap=",gap)
            if not ok:
                for i in player.get_slide_collision_count():
                    var hit:=player.get_slide_collision(i)
                    print("CONTACT ",hit.get_collider().get_path()," pos=",hit.get_position()," normal=",hit.get_normal())
                _finish(false)
                return
        if way=="OUT":
            if want_guard and not await _guard():
                _finish(false)
                return
            if not indoor_path.is_empty():
                if not await _inside(false) or not await _inside(true):
                    _finish(false)
                    return
        waypoints.reverse()
    _expect(start.distance_to(player.position)<.5,"walked back without repositioning")
    _finish(true)
