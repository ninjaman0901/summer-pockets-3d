extends "res://tests/verify_massif_links.gd"
func _run()->void:
	await _begin()
	label="LITTLE_SHOP_RETURN"
	var shop:=island.get_node("Landmarks/LittleShop") as Node3D
	var path:Array[Vector3]=[]
	for p in [Vector3(6.25,.076,1.1),Vector3(6.25,.076,-.35),Vector3(6.25,.32,-1.75),Vector3(6.25,.42,-3.2)]:
		path.push_back(shop.to_global(p))
	_expect(player.is_on_floor() and player.position.distance_to(path[0])<.25,"start on the real apron")
	if not await _leg("through counter to raised floor",path,false,.06):
		_finish(false)
		return
	path.reverse()
	if not await _leg("back out to stone porch",path,false,.15):
		_finish(false)
		return
	_finish(true)
