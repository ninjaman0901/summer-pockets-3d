extends "res://tests/verify_lane_walk.gd"
func _run()->void:
	var world:Node=load(String(ProjectSettings.get_setting("application/run/main_scene"))).instantiate()
	root.add_child(world)
	await _wait(36)
	player=world.get_node("Player")
	_expect(world.has_node("Landmarks/LaneWharf"),"shore region attached")
	_expect(world.has_node("Landmarks/LaneHamlet"),"hamlet region attached")
	_expect(player.global_position.distance_to(Vector3(-519.8,1.45,-338.66))<.10 and player.is_on_floor() and not player.is_flying,"normal quay start")
	prior=player.global_position
	sampling=true
	physics_frame.connect(_sample)
	var quay:Array[Vector3]=[Vector3(-519.8,1.45,-338.66),Vector3(-575.11,1.45,-338.66)]
	var approach:Array[Vector3]=[quay[-1],Vector3(-575.11,1.44,-336.9),Vector3(-575.11,1.7,-334.31),Vector3(-575.03,2.58,-330.73),Vector3(-574.72,3.07,-326.84),Vector3(-575.,3.53,-323.38),Vector3(-575.,3.83,-320.),Vector3(-575.3,4.6,-311.32)]
	var across:Array[Vector3]=[approach[-1],Vector3(-605.,4.52,-311.32)]
	var loop:Array[Vector3]=[approach[-1],Vector3(-550.34,4.57,-311.32),Vector3(-550.34,5.31,-302.92),Vector3(-575.59,5.3,-302.92),Vector3(-605.,5.3,-302.92)]
	var back:Array[Vector3]=[loop[-1],loop[3],approach[-1]]
	if not await _leg("quay to step",quay,true):return
	if not await _leg("shore to coastal alleys",approach):return
	if not await _leg("second tier east to west",across):return
	if not await _leg("west to east",_back(across),true):return
	if not await _leg("eastern cross lane and third tier",loop):return
	if not await _leg("return to middle",back):return
	if not await _leg("return to water",_back(approach),true):return
	if not await _leg("return to quay start",_back(quay),true):return
	_finish()
