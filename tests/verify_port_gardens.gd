extends "res://tests/verify_round_island_walk.gd"
## Leave the actual port spawn on foot. No teleports, no flight. Go behind
## the tiled and blue houses, around the pole and back via the east yard.
func _run()->void:
	var world:=preload("res://scenes/main_island.tscn").instantiate()
	root.add_child(world)
	await _wait(24)
	player=world.get_node("Player")
	_expect(player.is_on_floor() and player.global_position.distance_to(DOCK)<.12,"arrive at ferry")
	var main:Array[Vector3]=[Vector3(19.85,2,5),Vector3(-1.5,6.15,5),JUNCTION,Vector3(-10.65,6.81,5),Vector3(-10.65,6.92,1.25),Vector3(-10.65,7.67,-4.85)]
	var yards:Array[Vector3]=[Vector3(-11.57,7.8,-6.4),Vector3(-11.58,7.9,-8.54),Vector3(-11.57,7.7,-11.37),Vector3(-11.56,7.8,-8.4),Vector3(-11.46,7.87,-5.99),Vector3(-9.0,7.87,-6),Vector3(-2,8,-6),Vector3(-2.12,8.5,-10.82),Vector3(-2.13,8.38,-12.71),Vector3(-2.11,8.5,-10.91),Vector3(1.48,8.42,-10.54),Vector3(4.94,8.5,-9.02),Vector3(3.05,8.44,-6.44),Vector3(.25,8.24,-5.96),Vector3(-8.5,7.9,-6),Vector3(-10.65,7.67,-4.85)]
	_expect(await _go(main,false),"port stairs to the upper street")
	var before:=travelled
	_expect(await _go(yards,false),"between the houses; through both former humps and back")
	print("COURTYARDS metres=",travelled-before," at ",player.position)
	main.reverse()
	main.append(DOCK)
	_expect(await _go(main,false) and player.global_position.distance_to(DOCK)<.5,"home to the ferry")
	_expect(not bool(player.get("is_flying")) and longest_air<7 and max_frame_distance<.25 and player.is_on_floor(),"normal grounded movement")
	print("PORT_GARDENS ",passes,"/",checks," frames=",frames," metres=",travelled," unsupported=",longest_air," max_move=",max_frame_distance)
	quit(0 if passes==checks else 1)
