extends "res://tests/verify_hillside.gd"
func _begin()->void:
    await super._begin()
    var door:=island.get_node("Landmarks/CampusVerge/SchoolGate")
    _expect("--harbor=gateexit" in OS.get_cmdline_user_args() and player.position.distance_to(Vector3(-288.65,26.40848,-163.65))<.15 and island.get_node("SchoolAscent").get("marker")==11 and not door.get("open"),"K_GATE inside, closed, E in range")
    _input_key(KEY_E,true)
    await _wait(2)
    _input_key(KEY_E,false)
    await _wait(77)
    _expect(bool(door.get("open")),"K_GATE opened with E")

# Preserve the real controller, speed and 11 brake frames. Require tighter
# approaches at each bend and doorstep (previous test rounded many corners).
func _go(points:Array[Vector3],sprint:bool)->bool:
    _input_key(KEY_SHIFT,sprint)
    _input_key(KEY_W,true)
    var success_:=true
    for p in points:
        if not await _drive_point(p,.215 if sprint else .153):
            success_=false
            break
    _input_key(KEY_W,false)
    _input_key(KEY_SHIFT,false)
    await _wait(11)
    return success_
