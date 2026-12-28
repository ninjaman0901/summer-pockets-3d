extends "res://tests/verify_massif_links.gd"
## Actuate the real player along the mainland. No ship, tunnel, old embankment
## or hidden-rail segment belongs to the way back to the orchard leg.
func _run()->void:
    await _begin()
    label="H_MAINLAND_RETURN"
    var e:Array=preload("res://assets/village/coast_walk.json").data.loop
    var watch:Array=preload("res://assets/village/headland_return.json").data.names
    var pace:bool="--sprint" in OS.get_cmdline_user_args()
    var legs:Array=[]
    for n in range(13,21):
        var seq:=_positions(e[n].points)
        if n==13:seq=seq.slice(122)
        if n==20:seq=seq.slice(0,32)
        _expect(e[n].key==watch[n-13],str(watch[n-13]))
        legs.append([e[n].key,seq])
    var start:Vector3=legs[0][1][0]
    _expect(player.is_on_floor() and player.position.distance_to(start)<.15,"island shore, real start")
    for i in 2:
        if i:legs.reverse()
        for pair in legs:
            var q:Array[Vector3]=pair[1].duplicate()
            if i:q.reverse()
            if not await _leg(("out-" if not i else "back-")+str(pair[0]),q,pace,.49):
                for j in range(player.get_slide_collision_count()):
                    var hit:=player.get_slide_collision(j)
                    print("CONTACT ",hit.get_collider().get_path()," ",hit.get_position()," ",hit.get_normal())
                _finish(false)
                return
    _expect(travelled>755 and player.is_on_floor() and player.position.distance_to(start)<.5,"full traverse both directions")
    _finish(true)
