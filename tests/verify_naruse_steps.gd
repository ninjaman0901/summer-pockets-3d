extends "res://tests/verify_massif_links.gd"
## Follow the ordinary player without teleport reset, artificial velocity or
## flight. Return the same way to the village street, not into the sealed house.
func _run()->void:
    await _begin()
    label="NARUSE_DOORYARD"
    var fast_mode:bool="--sprint" in OS.get_cmdline_user_args()
    var west:Array[Vector3]=[Vector3(-399.32,3.27,-43.),Vector3(-395.16,3.27,-43.),Vector3(-391.73,4.52,-43.)]
    var to_gate:Array[Vector3]=[west[-1],Vector3(-389.29,4.52,-43.),Vector3(-385.14,4.52,-43.)]
    var side:Array[Vector3]=[to_gate[-1],Vector3(-385.31,4.52,-45.),Vector3(-385.08,4.52,-49.91)]
    var lanes:Array=[
        ["cross the apron, climb steps between posts",west],
        ["walk under the eaves beside the pine",to_gate],
        ["turn into the garden and reach the far veranda",side],
        ["return through the garden",_track(side,side[-1],side[0])],
        ["pass back through the gateway",_track(to_gate,to_gate[-1],to_gate[0])],
        ["walk down to WestRoad",_track(west,west[-1],west[0])]]
    _expect(player.is_on_floor() and player.position.distance_to(west[0])<.22,"start on the village street")
    for record in lanes:
        var route:Array[Vector3]
        route.assign(record[1])
        if not await _leg(record[0],route,fast_mode,.29):
            for i in player.get_slide_collision_count():
                var hit:=player.get_slide_collision(i)
                print("CONTACT ",hit.get_collider().get_path()," ",hit.get_position()," ",hit.get_normal())
            _finish(false)
            return
    _expect(player.is_on_floor() and player.position.distance_to(west[0])<.36,"returned to WestRoad, no teleport")
    _finish(true)

