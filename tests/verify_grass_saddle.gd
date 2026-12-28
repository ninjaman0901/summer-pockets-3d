extends "res://tests/verify_massif_links.gd"
## The old straight cut is gone. Traverse the new full vegetation-covered
## saddle both ways, plus four off-axis excursions and both original joints.
func _run()->void:
    await _begin()
    label="GRASS_SADDLE"
    var sprint:bool="--sprint" in OS.get_cmdline_user_args()
    var legs:Dictionary=preload("res://assets/village/saddle_traverses.json").data
    var full:=_positions(legs.grass_saddle)
    var vn:=_positions(map_data.trails.ValleyNorth)
    var east:=_track(ring,ring[1268],ring[1255])
    var west:=_track(vn,vn[0],vn[14])
    _expect(map_data.trails.SchoolRoad.size()==223 and full[0].distance_to(vn[0])<.03 and full[-1].distance_to(east[0])<.03,"old cut absent, both functioning heads intact")
    _expect(player.global_position.distance_to(full[0])<.17 and player.is_on_floor(),"start on old SchoolRoad / north lane meeting")
    var last:int=0
    for zone in ["-84","-44"]:
        var axis:=_positions(legs.side[zone+"_north"])
        var idx:=_nearest_index(full,axis[0])
        if not await _leg(zone+" grass traverse",full.slice(last,idx+1),sprint,.29):
            _finish(false)
            return
        last=idx
        for dir in ["north","south"]:
            var walk:=_positions(legs.side[zone+"_"+dir])
            if not await _leg(zone+" off-axis "+dir,walk,sprint,.4):
                _finish(false)
                return
            walk.reverse()
            if not await _leg(zone+" return "+dir,walk,sprint,.4):
                _finish(false)
                return
    if not await _leg("down to east ring",full.slice(last),sprint,.33):
        _finish(false)
        return
    for lap in [east,full,west]:
        var path:Array[Vector3]=lap.duplicate()
        if lap==full:path.reverse()
        if not await _leg("retained entrance or continuous traverse",path,sprint,.36):
            _finish(false)
            return
        if lap!=full:
            path.reverse()
            if not await _leg("back to the actual joining walk",path,sprint,.36):
                _finish(false)
                return
    _expect(player.position.distance_to(full[0])<.51,"full return to west T")
    _finish(true)

