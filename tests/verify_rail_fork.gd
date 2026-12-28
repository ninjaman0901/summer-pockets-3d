extends "res://tests/verify_massif_links.gd"
## One uninterrupted traverse from the existing forest entrance. Inspect both
## ends of each siding and both tents. Return to the ring at the OTHER foot.
func _run()->void:
    await _begin()
    label="OLD_RAIL_Y"
    var o:Dictionary=preload("res://assets/village/kamome_route_waypoints.json").data
    var k:=_positions(o.walk_waypoints)
    var way:=_positions(o.approach)
    var f:=_positions(preload("res://assets/village/woodlane.json").data.forest)
    var shed:=_positions(o.store_siding)
    # Stop before the actual closed door, not through it.
    shed[-1]=Vector3(-437.45000,25.34651,297.71750)
    var branch:=_positions(o.siding)
    var bend:=_positions(o.forest_curve)
    var tents:=_positions(o.camp_entry)
    tents.append_array(_positions(o.camp_walk).slice(1))
    var fast_mode:bool="--sprint" in OS.get_cmdline_user_args()
    _expect(player.is_on_floor() and player.position.distance_to(f[0])<.15,"real start on inner-street fork")
    var lanes:Array=[
        ["up from the street",f.slice(0,97)],
        ["woodland to convex mirror",_track(f,f[96],f[150])],
        ["mirror to clearing",_track(f,f[150],f[162])],
        ["leave through path",way],
        ["concealed stone walk then first iron",k.slice(0,15)],
        ["shed threshold",shed],
        ["back through short turnout",_track(shed,shed[-1],shed[0])],
        ["main line to points",_track(k,k[14],k[25])],
        ["left into woods",branch],
        ["turnout return",_track(branch,branch[-1],branch[0])],
        ["other arm to clearing",_track(k,k[25],k[38])],
        ["tents at the right of cave",tents],
        ["back from tents",_track(tents,tents[-1],tents[0])],
        ["railway curves left",bend],
        ["back to walking trail",_track(bend,bend[-1],bend[0])],
        ["walk straight to the portal",_track(k,k[38],k[41])],
        ["full old forest line return",_track(k,k[41],k[0])],
        ["through trail",_track(way,way[-1],way[0])],
        ["west slope back to inhabited street",f.slice(162)]]
    for record in lanes:
        var route:Array[Vector3]
        route.assign(record[1])
        if not await _leg(record[0],route,fast_mode,.47):
            for i in player.get_slide_collision_count():
                var hit:=player.get_slide_collision(i)
                print("CONTACT ",hit.get_collider().get_path()," ",hit.get_position()," ",hit.get_normal())
            _finish(false)
            return
    _expect(player.is_on_floor() and player.position.distance_to(f[-1])<.52,"both forest-pass junctions remain connected")
    _finish(true)

