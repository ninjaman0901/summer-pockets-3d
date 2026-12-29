extends "res://tests/verify_hillside.gd"
## 08: start and end at the ordinary boarding point. The existing input
## driver operates W, Shift and yaw. No player reposition or changed physics.
const CHANGES := preload("res://assets/village/byway_wear.json")
const WOOD := preload("res://assets/village/woodlane.json")

func _adjust(points: Array[Vector3], key: String, offset: float) -> Array[Vector3]:
    var modified := points.duplicate()
    for span in CHANGES.data.parts:
        if span.source!=key:continue
        var p := _positions(span.points)
        for i in range(p.size()):
            var pos:Vector3=p[i]
            if i>0 and i<p.size()-1:
                var diff:Vector3=p[i+1]-p[i-1]
                var n:=Vector3(-diff.z,0.,diff.x).normalized()
                var edge:=smoothstep(.05,4.,float(mini(i,p.size()-1-i)))
                pos+=n*offset*edge
            modified[int(span.first)+i]=pos
    return modified

func _legs(offset: float)->Array:
    var port := _adjust(_positions(map_data.trails.HarborRoad),"HarborRoad",offset)
    var office := _adjust(_positions(map_data.lighthouse_spur_xyz),"HeadlandFootpath",offset)
    var market := _adjust(ring,"IslandRingRoad",offset)
    var valley := _adjust(_positions(WOOD.data.lane),"woodlane",offset)
    for i in range(valley.size()):market[int(WOOD.data.d)-i]=valley[i]
    var pier:Array[Vector3]=[DOCK,Vector3(19.86,2.,5.),Vector3(-2.06,6.14,5.),JUNCTION]
    return [["ferry",pier],["port-junction",ring.slice(0,38)],["port-residents",port.slice(0,194)],
        ["port-relay",port.slice(193)],["office-turn",_track(office,office[59],office[0])],
        ["east-doors",market.slice(87,179)],["field-branch",market.slice(178,223)],
        ["forest-mouth",market.slice(222,237)],["meadow-branch",market.slice(236,300)],
        ["west-doors",market.slice(299,526)],["west-market",market.slice(525,556)],
        ["west-T",market.slice(555,567)],["west-fork",market.slice(566,597)]]


func _footing_checks() -> void:
    var bad_roots:=0
    var peak:=0.
    var ground:=player.get_world_3d().direct_space_state
    var n:=0
    for plant in CHANGES.data.plants:
        var p:=Vector3(plant[0],plant[1],plant[2])
        var q:=PhysicsRayQueryParameters3D.create(p+Vector3.UP*.24,p-Vector3.UP*.24,1,[player.get_rid()])
        var hit:=ground.intersect_ray(q)
        if hit.is_empty():
            bad_roots+=1
            continue
        var err:=absf(hit.position.y-p.y)
        peak=maxf(peak,err)
        n+=1
        if err>.021:
            if bad_roots<3:print("BLADE ROOT ",p," vs ",hit.position," surface ",hit.collider.get_path())
            bad_roots+=1
    print("HERBS tested=",n," peak_error=",peak," misses=",bad_roots)
    _expect(n>1000 and bad_roots==0,"surface under all low herb clusters")
    var all_visual:=island.get_node("IslandTerrain/MeadowToes08")
    _expect(all_visual is MeshInstance3D and all_visual.get_child_count()==0,"visual only; no new body")
    var protected:=true
    for route in ["SchoolRoad","SchoolLane","VillageStreet","CountryRoad","CapeRoad","WestRoad","PortRingConnector","ValleyRoad"]:
        var mesh:=island.get_node("IslandTerrain").find_child(route,true,false) as MeshInstance3D
        var mat:=mesh.material_override as ShaderMaterial
        if not mat or mat.get_shader_parameter("byway_local")==true:
            protected=false
            print("UNEXPECTED MASK MATERIAL ",route)
    _expect(protected, "no local ribbon material on protected paths")

func _run()->void:
    fast="--sprint" in OS.get_cmdline_user_args()
    var offsets:bool="--shoulder" in OS.get_cmdline_user_args()
    label="BYWAY_WALK_"+("RUN" if fast else "WALK")+("_FLANK" if offsets else "_CORE")
    await _begin()
    _footing_checks()
    _expect(player.is_on_floor() and (player.position-DOCK).length()<.10,"ordinary ferry spawn")
    for turn in 2:
        var measure:float=(.43 if turn else -.43) if offsets else 0.
        var legs:=_legs(measure)
        if turn:legs.reverse()
        for leg in legs:
            var way:Array[Vector3]=leg[1]
            if turn:way.reverse()
            var before:=ticks
            var clearance:=rays
            var was:=travelled
            if (player.position-way[0]).length()>.66:
                print("BREAK ",leg[0]," ",player.position," vs ",way[0])
                _finish(false)
                return
            var tag:String=("back " if turn else "out ")+leg[0]
            var ok:=await _leg(tag,way,fast,.43)
            print("SEGMENT ",tag," frames=",ticks-before," m=",travelled-was,
                " head-checks=",rays-clearance," offset=",measure)
            if not ok:
                for i in player.get_slide_collision_count():
                    var hit:=player.get_slide_collision(i)
                    print("OBSTRUCTION ",hit.get_collider().get_path()," ",hit.get_position())
                _finish(false)
                return
    _expect(player.position.distance_to(DOCK)<.51 and count_legs==26,"continuous return to original ferry")
    _expect(travelled>1400. and max_frame_distance<.16 and overheads==0,"original controller and headroom")
    _finish(true)
