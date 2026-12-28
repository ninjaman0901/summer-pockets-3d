extends "res://tests/verify_round_island_walk.gd"
## Test views over the village from the actual foot surfaces. Open rays
## are only candidates: vegetation and tiles still need visual inspection.
func _run()->void:
    var island:=load(ProjectSettings.get_setting("application/run/main_scene")).instantiate() as Node3D
    root.add_child(island)
    await _wait(40)
    player=island.get_node("Player")
    var env:=player.get_world_3d().direct_space_state
    var ridge:Dictionary=preload("res://assets/village/harbor_ridge_study.json").data
    var candidates:Array=[]
    for key in ["climb","higher","slit","turn"]:
        var path:=_positions(ridge[key])
        for i in range(1,path.size()):
            var count:=ceili(path[i-1].distance_to(path[i])/.8)
            for q in range(count):
                var anchor:=path[i-1].lerp(path[i],float(q)/count)
                candidates.append(anchor)
    for z in range(-27,5,2):
        for x in range(-94,-43,2):candidates.append(Vector3(x,16.,z))
    var destination:=OS.get_environment("VISTA_RAYS")
    if destination.is_empty():destination="user://terrace-sightlines.jsonl"
    var out:=FileAccess.open(destination,FileAccess.WRITE)
    if out==null:
        push_error("Cannot write candidate sight lines: "+destination)
        quit(2)
        return
    for a:Vector3 in candidates:
        var g:=env.intersect_ray(PhysicsRayQueryParameters3D.create(a+Vector3.UP*15.,a-Vector3.UP*17.,1,[player.get_rid()]))
        if not g or abs(g.position.y-a.y)>5.:continue
        var eye:Vector3=g.position+Vector3.UP*1.65
        var heights:Array=[]
        for far_y in [0.8,5.3,11.,21.]:
            var visible:Array[int]=[]
            for slope in range(-30,34,2):
                var tip:=Vector3(97.,far_y,(97.-eye.x)*slope*.025+eye.z)
                if env.intersect_ray(PhysicsRayQueryParameters3D.create(eye,tip,1,[player.get_rid()])).is_empty():visible.append(slope)
            heights.append(visible)
        out.store_line(JSON.stringify([[eye.x,eye.y-1.65,eye.z],heights,String(g.collider.name)]))
    out.close()
    print("HARBOR views checked=",candidates.size())
    quit(0)
