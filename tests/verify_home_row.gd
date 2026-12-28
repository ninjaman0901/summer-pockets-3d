extends "res://tests/verify_massif_links.gd"
## Begin at the actual western junction. Visit every entrance in one journey
## under player control. No teleport reset, resampling, or teleport to door.
func _run()->void:
    await _begin()
    label="TIMBER_HAMLET"
    var o:Dictionary=preload("res://assets/village/woodlane.json").data
    var fast_mode:bool="--sprint" in OS.get_cmdline_user_args()
    var street:=_positions(o.lane)
    _expect(player.is_on_floor() and player.position.distance_to(street[0])<.17,"west fork")
    var doors:=0
    for leg in o.door_legs:
        var path:=_positions(leg[1])
        if leg[0].ends_with(" door"):doors+=1
        if not await _leg(leg[0],path,fast_mode,.38):
            for i in player.get_slide_collision_count():
                var hit:=player.get_slide_collision(i)
                print("CONTACT ",hit.get_collider().get_path()," ",hit.get_position()," ",hit.get_normal())
            _finish(false)
            return
    _expect(doors==27 and player.is_on_floor() and player.position.distance_to(street[0])<.45,"all 27 thresholds and front of office, back on foot")
    _finish(true)

