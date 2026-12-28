extends "res://tests/verify_massif_links.gd"
## A separate selectable grounded visit. This is not a hidden link over the valley.
func _run()->void:
	label="MASSIF_BENCH"
	await _begin()
	_expect(player.is_on_floor() and player.position.distance_to(Vector3(-174.,50.41,-12.))<.12,"bench shortcut landed")
	var marks:Array[Vector3]=[Vector3(-188.,49.30,-12.),Vector3(-188.,49.13,-8.9),Vector3(-158.4,49.05,-8.9),Vector3(-158.4,49.37,-15.2),Vector3(-188.7,49.38,-15.2),Vector3(-188.7,49.31,-12.),Vector3(-174.,50.41,-12.)]
	for index in marks.size():
		var point:Array[Vector3]=[marks[index]]
		if not await _leg("rear bench %d"%(index+1),point,false,.55):
			_finish(false)
			return
	_expect(travelled>94.,"walked the new shelf outline")
	_finish(true)

