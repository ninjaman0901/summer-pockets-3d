extends "res://tests/verify_round_island_walk.gd"
## One isolated spawn per changed door; on each actual round trip use only W,
## heading and the stock CharacterBody. This is separate from coast continuity.
func _run()->void:
	var world:Node=load(String(ProjectSettings.get_setting("application/run/main_scene"))).instantiate()
	root.add_child(world);await _wait(36)
	player=world.get_node("Player")
	for row in preload("res://assets/village/settled.json").data:
		if not row.replaced:continue
		var path:=_positions(row.walk)
		var foot:=path[-1]
		if row.id=="Sc02":path.append(Vector3(-287.2,4.45,-218.01))
		var bottom:=path[-1]
		var porch:=path[0]
		player.global_position=bottom+Vector3.UP*.175
		player.velocity=Vector3.ZERO
		await _wait(25)
		path.reverse()
		var a:=await _go(path,false)
		var high:=player.position
		var turn:=_horizontal(porch-high).length()
		var b:=false
		if a:
			path.reverse()
			b=await _go(path,false)
		var back:=player.position
		_expect(a and b and player.is_on_floor() and not player.is_flying and turn<.41 and absf(high.y-porch.y)<.122 and _horizontal(back-bottom).length()<.42, "%s up=%s down=%s target=%s foot=%s top=%s return=%s"%[row.id,a,b,porch,foot,high,back])
	print("THRESHOLDS ",passes,"/",checks," frames ",frames," length ",travelled," unsupported ",longest_air," max_tick ",max_frame_distance)
	quit(0 if passes==checks else 1)
