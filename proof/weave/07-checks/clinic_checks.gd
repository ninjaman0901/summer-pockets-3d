extends "res://tests/verify_hillside.gd"
## From the built-in T start, with no teleport, collision override or door calls.
## The two separate travel tests cover the original ferry and hamlet arrivals.
const FRONT:=Vector3(-409.126,4.72,60.7)
const ROOM:=Vector3(-415.85,4.72,59.529)
const TURN:=Vector3(-400.,3.6,44.)
var clinic:Node3D
var strikes:=0
var min_clearance:=INF
var max_clearance:=.0
var last_was_door:=false
var dcount:=0
var floor_seam:=0.
var nfloor:=0

func _frame()->void:
    super._frame()
    if not sample_live:return
    var here:=player.position
    for j in player.get_slide_collision_count():
        var touch:=player.get_slide_collision(j)
        var who:Object=touch.get_collider()
        if who is AnimatableBody3D:
            if strikes<3:print("LEAF_CONTACT ",who.name," at ",here)
            strikes+=1
    var near:bool=(absf(here.x-FRONT.x)<.21 and absf(here.z-FRONT.z)<.71) or (absf(here.z-ROOM.z)<.21 and absf(here.x-ROOM.x)<.82)
    if near and not last_was_door:dcount+=1
    last_was_door=near
    if near:floor_seam=maxf(floor_seam,absf(here.y-4.72))
    if near or here.x< -409.13 and here.z<61.2 and here.z>55.2:
        var high:=_cast(here+Vector3.UP*.348,here+Vector3.UP*4.14)
        if not high.is_empty():
            min_clearance=minf(min_clearance,high.position.y-here.y)
            max_clearance=maxf(max_clearance,high.position.y-here.y)
            nfloor+=1

func _cast(a:Vector3,b:Vector3)->Dictionary:
    var ray:=PhysicsRayQueryParameters3D.create(a,b,1,[player.get_rid()])
    ray.hit_back_faces=true
    ray.hit_from_inside=true
    return player.get_world_3d().direct_space_state.intersect_ray(ray)

func _door(name_:String,room:bool,opened:bool)->void:
    var center:=ROOM if room else FRONT
    var tangent:=Vector3.RIGHT if room else Vector3.BACK
    var pass_dir:=Vector3.BACK if room else Vector3.RIGHT
    var phase:float=clinic.ward_open if room else clinic.entry_open
    var ok:=absf(phase-(1. if opened else 0.))<.0001
    var half_open:=0.
    var samples:=0
    var passable:=[0.,0.]
    for i in 2:
        var s:=1. if i else -1.
        for k in range(1,102):
            var p:=center+tangent*(float(k)*s*.01)+Vector3.UP*.96
            var a:=p-pass_dir*.85
            var hit:=_cast(a,p+pass_dir*.53)
            if opened:
                if not hit.is_empty():break
                passable[i]=float(k)*.01
            elif k<67:
                ok=ok and not hit.is_empty() and hit.collider is AnimatableBody3D
            samples+=1
    half_open=minf(passable[0],passable[1])
    if opened:ok=ok and half_open>.66
    _expect(ok,name_+" phase="+str(phase)+" rays="+str(samples)+" contiguous_m="+str(passable[0]+passable[1]))

func _follow(name_:String,points:Array,run:bool)->bool:
    _input_key(KEY_SHIFT,run)
    _input_key(KEY_W,true)
    var ok:=true
    var n:=0
    var before:=travelled
    count_legs+=1
    for coord in points:
        n+=1
        var pt:=Vector3(coord[0],4.72,coord[1])
        var aim:=.124 if run else .055
        if n==points.size():aim=.325 if run else .110
        ok=await _drive_point(pt,aim)
        if not ok:
            for j in player.get_slide_collision_count():
                var hit:=player.get_slide_collision(j)
                print("BUMP ",hit.get_collider().get_path()," ",hit.get_position()," ",hit.get_normal())
            break
    _input_key(KEY_W,false)
    _input_key(KEY_SHIFT,false)
    await _wait(15)
    var target:=Vector3(points[-1][0],player.position.y,points[-1][1])
    ok=ok and player.is_on_floor() and player.position.distance_to(target)<.20
    _expect(ok,name_+" m="+str(snappedf(travelled-before,.001))+" actual="+str(player.position))
    return ok

func _obstruction(name_:String,from_:Vector3,to:Vector3)->void:
    var hit:=_cast(from_,to)
    _expect(not hit.is_empty() and clinic.is_ancestor_of(hit.collider),"solid "+name_+" "+str(hit.get("position")))

func _run()->void:
    fast="--sprint" in OS.get_cmdline_user_args()
    label="CLINIC_DETAIL_"+("RUN" if fast else "WALK")
    await _begin()
    clinic=island.get_node("Landmarks/WestClinic")
    _expect(player.is_on_floor() and player.position.distance_to(TURN)<.12,"start on old T "+str(player.position))
    _door("front closed",false,false)
    _door("ward closed",true,false)
    _obstruction("north glazing above sill",Vector3(-415.2,6.37,55.75),Vector3(-415.2,6.37,54.2))
    _obstruction("gallery south glazing",Vector3(-415.2,6.37,61.),Vector3(-415.2,6.37,62.7))
    _obstruction("service gate",Vector3(-405.67,4.47,69.6),Vector3(-407.54,4.47,69.6))
    _obstruction("near bed at shin",Vector3(-415.4,5.11,56.37),Vector3(-413.74,5.11,56.37))
    _obstruction("far bed at shin",Vector3(-415.4,5.11,58.18),Vector3(-413.74,5.11,58.18))
    _obstruction("blue stool",Vector3(-414.7,5.01,57.27),Vector3(-412.94,5.01,57.27))
    for off in [-.25,.25]:
        var k:float=off
        var label2:="shift "+str(k)
        var approach:=[[-400.03,48.47],[-400.44+k,50.10],[-401.93+k,51.72],[-403.62+k,54.15],[-405.09+k,57.49],[-406.47,59.81+k],[-407.67,60.70+k]]
        var cross:=[[-409.13,60.70+k],[-410.48,60.70+k],[-412.74,60.81],[-415.85+k,60.84]]
        var ward:=[[-415.85+k,59.38],[-415.85+k,58.64],[-415.1,57.30],[-415.20,55.75]]
        if not await _follow(label2+" public T to private entrance",approach,fast):
            _finish(false);return
        await _wait(25)
        _door(label2+" arriving at front",false,true)
        if not await _follow(label2+" vestibule to gallery",cross,fast):
            _finish(false);return
        await _wait(80)
        _door(label2+" front closed from corridor",false,false)
        _door(label2+" on approach to ward",true,true)
        if not await _follow(label2+" room to north window",ward,fast):
            _finish(false);return
        await _wait(80)
        _door(label2+" closed at window",true,false)
        if k<.0:
            # Walk slowly round the outside edges and to the centre of the beds.
            # Identical walking speed between beds even on the sprint approach.
            for z in [55.538,57.276,59.009]:
                var end:=-413.878 if z>56. and z<58. else -413.015
                var pts:=[[-415.1,z],[-414.7,z],[end,z]]
                if not await _follow("bed aisle Z="+str(z)+" in",pts,false):
                    _finish(false);return
                pts.reverse()
                if not await _follow("bed aisle Z="+str(z)+" back",pts,false):
                    _finish(false);return
            if not await _follow("back to window",[[-415.53,57.32],[-415.2,55.75]],false):
                _finish(false);return
        ward.reverse()
        ward.append([-415.85+k,60.84])
        if not await _follow(label2+" ward into hallway",ward,fast):
            _finish(false);return
        _door(label2+" reverse ward",true,true)
        cross.reverse()
        cross.append([-407.67,60.7+k])
        if not await _follow(label2+" return via outer door",cross,fast):
            _finish(false);return
        _door(label2+" reverse front",false,true)
        approach.reverse()
        approach.append([-400.,44.])
        if not await _follow(label2+" descend back to T",approach,fast):
            _finish(false);return
        await _wait(75)
        _door(label2+" front shut after exit",false,false)
        _door(label2+" ward shut after exit",true,false)
    _expect(dcount==8 and floor_seam<.022,"eight crossings / worst floor difference "+str([dcount,floor_seam]))
    _expect(strikes==0,"no dynamic door hits "+str(strikes))
    _expect(min_clearance>2.019 and nfloor>280,"headroom m "+str([min_clearance,max_clearance,nfloor]))
    _finish(true)
