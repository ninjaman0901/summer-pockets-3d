extends "res://tests/verify_massif_links.gd"
## Read a ground-truth walking itinerary, never a route used by the game.
## Reject points that would require repositioning, flying or leaving the surface.
func _run()->void:
    var opt:=OS.get_cmdline_user_args()
    var job:="school"
    for arg in opt:
        if arg.begins_with("--walk="):job=arg.trim_prefix("--walk=")
    var file=FileAccess.open("res://tests/hillside_"+job+".json",FileAccess.READ)
    var route:Array=JSON.parse_string(file.get_as_text())
    file.close()
    var running:bool="--sprint" in opt
    var reverse:bool="--reverse" in opt
    if reverse:route.reverse()
    label="J_HILL_"+job.to_upper()+("_RUN" if running else "_WALK")
    await _begin()
    var start_pt:=player.position
    _expect(player.is_on_floor(),"grounded arrival")
    # _drive_point accumulates horizontal distance; compare like for like.
    # A separate 3D integral is computed against the saved physics-frame trace.
    var dist_sum:=0.
    for phase in route:
        var pts:=_positions(phase[1])
        if reverse:pts.reverse()
        var gap:=player.position.distance_to(pts[0])
        if gap>.64:
            print("BREAK ",phase[0]," ",player.position," to ",pts[0]," gap ",gap)
            _finish(false)
            return
        for i in range(1,pts.size()):
            dist_sum+=_horizontal(pts[i]-pts[i-1]).length()
        var t:=ticks
        var o:=airborne
        var start_m:=travelled
        var ok:=await _leg(phase[0],pts,running,.41)
        print("J_STEP ",phase[0]," ticks=",t,"-",ticks," movement_m=",travelled-start_m," position=",player.position," lost=",airborne-o)
        if not ok:
            for i in player.get_slide_collision_count():
                var hit:=player.get_slide_collision(i)
                print("CONTACT ",hit.get_collider().get_path()," at ",hit.get_position()," normal=",hit.get_normal())
            _finish(false)
            return
    _expect(start_pt.distance_to(player.position)<.55 and travelled>dist_sum*.965 and count_legs>=2,"return to first point on foot "+str(start_pt.distance_to(player.position)))
    _finish(true)


# In J the entire excursion is in the clearance test, not an arbitrary subset.
func _frame()->void:
    super._frame()
    if not sample_live or ticks%3!=0:return
    var p:=player.global_position
    var q:=PhysicsRayQueryParameters3D.create(p+Vector3.UP*.28,p+Vector3.UP*1.67,1,[player.get_rid()])
    q.hit_back_faces=true
    q.hit_from_inside=true
    var hit:=player.get_world_3d().direct_space_state.intersect_ray(q)
    rays+=1
    if not hit.is_empty():
        if overheads<3:print("BODY ", hit.collider.get_path()," body=",p," contact=", hit.position)
        overheads+=1

func _finish(ok:bool)->void:
    _expect(rays>5,"vertical actor clearance queries are enabled")
    super._finish(ok)
