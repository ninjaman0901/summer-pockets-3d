extends SceneTree
## Distinguish a ray to the study crest from visibility in the exact rendered
## camera. The first sheltered spawn is intentionally kept under its canopy.
var actor: CharacterBody3D
var island: Node3D
var study: Node3D
var fails:=0
func _initialize()->void:
    run.call_deferred()
func check(ok:bool,what:String)->void:
    if not ok:fails+=1
    print("PASS " if ok else "FAIL ",what)
func ray(a:Vector3,b:Vector3)->Dictionary:
    var q:=PhysicsRayQueryParameters3D.create(a,b,1,[actor.get_rid()])
    q.hit_back_faces=true
    return actor.get_world_3d().direct_space_state.intersect_ray(q)
func pad(row:Array,height:float,label:String)->void:
    var n:=0
    var bad:=0
    var highest:=0.
    var x:=float(row[0])+.42
    while x<float(row[1])-.35:
        var z:=float(row[2])+.42
        while z<float(row[3])-.35:
            var hit:=ray(Vector3(x,height+.22,z),Vector3(x,height-.72,z))
            n+=1
            if hit.is_empty() or not study.is_ancestor_of(hit.collider):
                bad+=1
            else:
                var delta:float=absf(hit.position.y-height)
                highest=maxf(delta,highest)
                if delta>.05:bad+=1
            z+=.54
        x+=.54
    check(bad==0,"%s samples=%d missing=%d max_abs_m=%.5f"%[label,n,bad,highest])

func headroom(meta:Dictionary)->void:
    # Overlay the actual surviving rooted models on a conservative head-height
    # envelope. This is a sampled supplement to the rendered gate/approach.
    var roots:Array=island.get_node("Roadside/RoadsideDressing").get("_roots")
    var near:Array=[]
    var samples:=0
    var bad:=0
    var zones:Array=[meta.slit,meta.turn,meta.saddle,[[-72.,43.6,-10.68],[-76.54,43.6,-12.59]]]
    for seed in roots:
        if seed[0]<-195. or seed[0]>-38. or seed[2]<-48. or seed[2]>17.:continue
        near.append(seed)
    for route in zones:
        for i in range(1,route.size()):
            var a:=Vector3(route[i-1][0],route[i-1][1],route[i-1][2])
            var b:=Vector3(route[i][0],route[i][1],route[i][2])
            var n:=ceili(a.distance_to(b)/.15)
            for j in range(n+1):
                var foot:=a.lerp(b,j*1./n)
                samples+=1
                for tree in near:
                    var h:=float(tree[4])
                    var xz:=Vector2(foot.x-tree[0],foot.z-tree[2])
                    var rise:float=foot.y-tree[1]
                    if rise>h*1.20+.23 or rise< -2.12:continue
                    var radius:=.53+float(tree[3])*(.57 if rise+2.1>.41*h else .107)
                    if xz.length()<radius:
                        if bad<5:print("CROWN_NEAR ",foot," vs ",tree," distance=",xz.length()," limit=",radius)
                        bad+=1
    check(near.size()>0 and bad==0,"sampled trial-path and gate headroom, rooted tree models=%d samples=%d overlaps=%d"%[near.size(),samples,bad])

func run()->void:
    island=load(ProjectSettings.get_setting("application/run/main_scene")).instantiate()
    root.add_child(island)
    for i in 42:await physics_frame
    actor=island.get_node("Player")
    study=island.get_node("Landmarks/HarborRidgeStudy")
    var meta:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://assets/village/harbor_ridge_study.json"))
    headroom(meta)
    var expected:=Vector3(meta.peak_new[0],meta.peak_new[1],meta.peak_new[2])
    var top:=ray(expected+Vector3.UP*5.,expected-Vector3.UP*5.)
    check(not top.is_empty() and study.is_ancestor_of(top.collider) and expected.distance_to(top.position)<.02,"physical crest at "+str(top.get("position")))
    pad(meta.plate_xz,meta.site[1],"garden")
    for n in meta.empty_reserves.size():
        var row:Array=meta.empty_reserves[n]
        pad(row,float(row[4]),"future_%d"%(n+1))
    var sight:=0
    for x in [40.,29.,23.,18.,11.98]:
        var ground:=ray(Vector3(x,5.4,5.),Vector3(x,.1,5.))
        if ground.is_empty():continue
        var eye:Vector3=ground.position+Vector3.UP*1.65
        var test:=ray(eye,expected-Vector3.UP*.75)
        var hit:bool=not test.is_empty() and study.is_ancestor_of(test.collider)
        if hit and x<30.:sight+=1
        print("AXIS x=",x," eye=",eye," study_hit=",hit," collider=",test.collider.get_path() if not test.is_empty() else "none")
    check(sight>=2,"ray at walking height to upper relief from at least two positions outside the shelter")
    var ep:Dictionary=preload("res://assets/village/kato_walk.json").data
    var contract:Dictionary=preload("res://assets/village/terrain_contract.json").data
    var paths:Dictionary={"pier":contract.port_connector_xyz,"low":ep.rise,"scenic":ep.scenic,"country":contract.trails.CountryRoad,"school":contract.trails.SchoolRoad,"valley":contract.trails.ValleyRoad,"valley_north":contract.trails.ValleyNorth}
    for key in paths:
        var n:=0
        var bad:=0
        for r in paths[key]:
            if r[0]<-226. or r[2]<-68. or r[2]>60.:continue
            var source:=Vector3(r[0],r[1],r[2])
            var h:=ray(source+Vector3.UP*90.,source-Vector3.UP*4.)
            n+=1
            if not h.is_empty() and study.is_ancestor_of(h.collider):bad+=1
        check(n>0 and bad==0,"no overhead at %s centreline samples=%d intrusions=%d"%[key,n,bad])
    # The central back area must be genuinely open, unlike an invisible
    # backdrop or a surface over a wall. Aim from well above the C2 canopy.
    var n_rear:=0
    var b_rear:=0
    var high:=-999.0
    var low:=999.0
    for ix in range(0,63):
        for iz in range(0,15):
            var point:=Vector3(-189.+.50*ix,85.,-15.5+6.90*iz/14.)
            var hit:=ray(point,point-Vector3.UP*88.)
            n_rear+=1
            if hit.is_empty() or not study.is_ancestor_of(hit.collider):
                print("REAR_SAMPLE_MISS ",point," -> ",hit)
                for dx in [-.002,.002]:
                    for dz in [-.002,.002]:
                        var other:=point+Vector3(dx,0.,dz)
                        var found:=ray(other,other-Vector3.UP*88.)
                        print("REAR_SIDE ",other," -> ",found)
                b_rear+=1
                continue
            high=maxf(high,hit.position.y)
            low=minf(low,hit.position.y)
            if hit.normal.y<.978:
                print("REAR_SLOPE ",point," -> ",hit.position," ",hit.normal)
                b_rear+=1
    check(b_rear==0 and high-low<2.1,"rear physical shelf samples=%d bad=%d min=%.3f max=%.3f"%[n_rear,b_rear,low,high])
    for zone in [[-143.,-121.,-10.,7.],[-95.,-59.,29.,51.],[-171.,-127.,22.,58.]]:
        var total:=0
        var wrong:=0
        for ix in range(int(zone[0]),int(zone[1])+1):
            for iz in range(int(zone[2]),int(zone[3])+1):
                var point:=Vector3(ix,90.,iz)
                var hit:=ray(point,point-Vector3.UP*95.)
                total+=1
                if not hit.is_empty() and study.is_ancestor_of(hit.collider):wrong+=1
        check(wrong==0, "retained field at %s samples=%d intrusions=%d"%[str(zone),total,wrong])
    var k:=island.get_node("Landmarks/A02_Kato") as Node3D
    check(k.global_position.distance_to(Vector3(-329.,4.20,44.))<.001,"real house held; independent of study")
    print("HARBOR_PLATE failures=",fails)
    quit(0 if fails==0 else 1)


