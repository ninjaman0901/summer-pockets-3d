extends "res://tests/verify_school_ascent.gd"
## Independent usability check. No destination coordinates and no teleports:
## press W in the visible 8-way HUD direction and E at each new prompt.
const ARROWS:=["↑","↗","→","↘","↓","↙","←","↖"]
func _follow(target:int)->bool:
	var last:=""
	var ground_m:=0.
	_input_key(KEY_W,true)
	for step in range(211):
		if climb.marker==target:
			_input_key(KEY_W,false)
			await _wait(1)
			print("arrived ",target," metres=",ground_m," ",climb._last_hint," at ",school.to_local(player.position))
			return true
		var label:String=climb._last_hint
		var action:=ARROWS.find(label.left(1))
		if action<0 or not climb.hint.visible:
			print("no guide ",label," invisible=",not climb.hint.visible," at ",school.to_local(player.position))
			break
		var body:=label.substr(1,label.rfind(" ")-1).strip_edges()
		if body!=last:
			last=body
			if step%5==0:print("guide ",label," at ",school.to_local(player.position))
		player.rotation.y-=action*PI*.25
		var before:=player.global_position
		for n in 5:
			var base:=player.global_position
			await physics_frame
			travelled+=base.distance_to(player.global_position)
			max_frame_distance=maxf(max_frame_distance,base.distance_to(player.global_position))
			air=0 if player.is_on_floor() else air+1
			longest_air=maxi(air,longest_air)
		ground_m+=player.global_position.distance_to(before)
		if before.distance_to(player.global_position)<.042:
			print("STUCK ",label," at ",school.to_local(player.position))
			break
	_input_key(KEY_W,false)
	return false

func _run()->void:
	var island:=preload("res://scenes/main_island.tscn").instantiate()
	root.add_child(island)
	await _wait(26)
	player=island.get_node("Player")
	school=island.get_node("Landmarks/B03_School")
	climb=island.get_node("SchoolAscent")
	_expect(climb.guiding and climb.marker==0,"16 starts facing the first E prompt")
	for goal in [0,2,4,6,8,10]:
		if goal>0:
			var result:=await _follow(goal)
			_expect(result,"compass alone to "+str(goal))
			if not result:
				quit(1)
				return
		if goal!=10:
			if not await _act(goal):
				quit(1)
				return
		else:
			_input_key(KEY_E,true)
			await _wait(2)
			_input_key(KEY_E,false)
			await _wait(56)
			_expect(climb.sash_open and player.is_on_floor(),"push adjacent sash")
	_expect(longest_air<6 and max_frame_distance<.167 and not player.is_flying,"normal controls all the way to the bay")
	print("HUD_GUIDE ",passes,"/",checks," ordinary_walk=",travelled," assisted=",cover," air=",longest_air)
	quit(0 if passes==checks else 1)
