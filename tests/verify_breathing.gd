extends "res://tests/verify_massif_links.gd"
## I. From the existing timber-hamlet junction use the actual W-input capsule
## at all eight doors. Backtrack on the public lane, across the fields, around
## the new mainland lobe, across open grass, down to the old shore and home.
const DOORS = ["Hm31","Hm32","Hm33","Hm34","Hm37","Hm38","Hm39","Hm40"]
var speedwalk:=false
func march(tag:String,p:Array[Vector3])->bool:
    if p.is_empty() or _horizontal(player.position-p[0]).length() > .7:
        _expect(false,"unconnected route start "+tag+str(player.position)+str(p[0]))
        return false
    var t0:=ticks
    var air0:=airborne
    var start_m:=travelled
    var ok:=await _leg(tag,p,speedwalk,.38)
    print("I_PHASE ",tag," m=",travelled-start_m," ticks=",t0,"..",ticks," air=",airborne-air0," end=",player.position)
    if not ok:
        for j in player.get_slide_collision_count():
            var hit:=player.get_slide_collision(j)
            print("CONTACT ",hit.get_collider().get_path()," ",hit.get_position()," ",hit.get_normal())
    return ok
func _run()->void:
    await _begin()
    label="I_EIGHT_DOORS_WEST_LAND"
    speedwalk="--sprint" in OS.get_cmdline_user_args()
    var o:Dictionary=preload("res://assets/village/woodlane.json").data
    var e:Array=preload("res://assets/village/coast_walk.json").data.loop
    var q:Dictionary=preload("res://tests/west_headland_qa.json").data
    var j:Dictionary=preload("res://assets/village/west_headland_routes.json").data
    var street:=_positions(o.lane)
    var visited:=0
    var walklegs:Array=[]
    var road:=_positions(e[18].points)
    if not "--coast-only" in OS.get_cmdline_user_args():
        _expect(player.is_on_floor() and player.position.distance_to(street[0])<.17,"occupied lane start")
        var end_street:Vector3=street[0]
        for pair in o.door_legs:
            var title:String=pair[0]
            if title.begins_with("village to") or title.get_slice(" ",0) in DOORS:
                var pts:=_positions(pair[1])
                if title.ends_with(" door"):visited+=1
                walklegs.append([title,pts])
                end_street=pts[-1]
            if title=="Hm34 street":break
        _expect(visited==8,"8 forecourts")
        walklegs.append(["shared village lane",_track(street,end_street,street[0])])
        walklegs.append(["old orchard approach",road])
    else:
        _expect(player.is_on_floor() and player.position.distance_to(road[-1])<.25,"orchard start")
    for key in ["west_loop","east_loop","cross_loop","free_loop"]:
        var full:=_positions(q[key])
        _expect(full[0].distance_to(road[-1])<.1 and full[0].distance_to(full[-1])<.1,"closed mainland transect "+key)
        if "--reverse" in OS.get_cmdline_user_args():full.reverse()
        walklegs.append([key,full])
    var shore:=_positions(e[19].points)
    shore.append(_positions(e[20].points)[1])
    var beach:=_positions(j.c452_beach.gentle)
    var beach_up:Array[Vector3]=beach.duplicate()
    beach_up.reverse()
    var reverse_coast:Array[Vector3]=shore.duplicate()
    reverse_coast.reverse()
    walklegs.append(["retained seawall to C452",shore])
    walklegs.append(["C452 sand",beach])
    walklegs.append(["back up beach",beach_up])
    walklegs.append(["orchard gate again",reverse_coast])
    if visited==8:
        var road_back:Array[Vector3]=road.duplicate()
        road_back.reverse()
        walklegs.append(["fields back to village",road_back])
    for pair in walklegs:
        if not await march(pair[0],pair[1]):
            _finish(false)
            return
    _expect(player.position.distance_to(walklegs[0][1][0])<.55 and travelled>(1100. if visited==8 else 900.),"whole on-foot circuit")
    _finish(true)

