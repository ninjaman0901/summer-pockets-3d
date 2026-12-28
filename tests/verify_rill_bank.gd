extends "res://tests/verify_massif_links.gd"
## Optional, independent H bank check. Does not replace the glades.c walk.
## -- --harbor=railrest [--sprint] [--no-rill]
func _run() -> void:
	await _begin()
	label = "OLD_GLADE_DRY_RILL"
	var args := OS.get_cmdline_user_args()
	var enabled := not ("--no-rill" in args)
	var creek := island.get_node_or_null("Landmarks/KamomeCove/ForestRill")
	_expect((creek!=null)==enabled,"rill switch respected")
	if enabled and creek!=null:
		_expect(creek.find_children("*","CollisionObject3D",true,false).is_empty(),"no replacement gameplay collisions")
		var parts := creek.find_children("*","MeshInstance3D",true,false)
		_expect(parts.size()==4,"independent water, gravel, stones, sedge")
		for part in parts:
			_expect(part.material_override is ShaderMaterial and part.is_in_group("NorthPaint"),"live material "+str(part.name))
	var data:Dictionary = preload("res://assets/village/kamome_route_waypoints.json").data
	var arm := _positions(data.glades.c)
	var bank:Array[Vector3] = [arm[9],Vector3(-513.36000,22.51564,263.82000),Vector3(-513.56000,22.35671,262.84000),Vector3(-513.69000,22.20440,261.71000),Vector3(-513.76000,22.10524,260.80000),Vector3(-513.81000,22.03857,260.11000)]
	_expect(player.is_on_floor() and player.position.distance_to(arm[5])<.25,"start at actual --harbor=railrest")
	if passes!=checks:
		_finish(false)
		return
	var sprint := "--sprint" in args
	var lanes:Array = [
		["original dry forest edge",arm.slice(5,10)],
		["walk to bank, not into the stream",bank],
		["rejoin dry arm",_track(bank,bank[-1],bank[0])],
		["original forest return",_track(arm,arm[9],arm[5])]]
	for leg in lanes:
		var p:Array[Vector3] = []
		p.assign(leg[1])
		if not await _leg(leg[0],p,sprint,.32):
			_finish(false)
			return
	_expect(player.position.distance_to(arm[5])<.5 and player.is_on_floor(),"same starting point, no respawn")
	_finish(true)
