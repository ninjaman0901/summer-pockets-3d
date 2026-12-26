extends "res://tests/verify_school_ascent.gd"
## Independent extra clearance test: same start, real W/E, both galleries.
## Never writes a player position. Requires --harbor=poolside.
func _go_trip()->bool:
    if not await _walk("court to open middle bay", [
            [-11.33,16.98],[-11.33,7.45],[-11.33,2.74],[-15.22,2.74]]):return false
    if not await _walk("under blue transom and old rear bridge",[
            [-15.22,-2.90],[-15.22,-6.56],[-15.22,-11.68]]):return false
    if not await _walk("return under western bay and across three bays",[
            [-19.44,-11.68],[-19.44,-7.21],[-19.44,-2.96],[-15.22,-2.96],
            [-11.47,-2.96],[-11.47,2.63],[-11.38,17.40]]):return false
    return await super._go_trip()
func _walk(tag:String,pairs:Array)->bool:
    if tag=="walk metal ridge":
        if not await super._walk("outer front seam and its west end",[
                [-17.48,-1.88],[-19.63,-1.88],[-19.63,-2.85],[-19.63,-4.51]]):return false
        var pos:=school.to_local(player.position)
        _expect(pos.y>4.33 and pos.y<4.55,"rear slope actually supports feet")
        if not await super._walk("both new slopes to the east and back",[
                [-11.76,-4.51],[-11.76,-2.85],[-11.76,-1.75],[-17.48,-1.75]]):return false
        pos=school.to_local(player.position)
        _expect(pos.y>4.23 and pos.y<4.54,"front slope actually supports feet")
    return await super._walk(tag,pairs)
