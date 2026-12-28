extends "res://tests/verify_massif_links.gd"
## Ascend a compact helix by walking and steering, not by moving the player.
func _go(points:Array[Vector3],mode:bool)->bool:
	_input_key(KEY_W,true)
	for p in points:
		if not await _drive_point(p,.101):
			for j in player.get_slide_collision_count():
				var c:=player.get_slide_collision(j)
				print("CONTACT ",c.get_collider().get_path()," ",c.get_position()," n=",c.get_normal())
			_input_key(KEY_W,false)
			return false
	_input_key(KEY_W,false)
	await _wait(12)
	return true
func _run()->void:
	await _begin()
	label="BEACON_FULL_CLIMB"
	var tower:=island.get_node("Landmarks/A04_Lighthouse") as Node3D
	var entrance:Array[Vector3]=[]
	for p in [Vector3(3.32,.08,1.85),Vector3(3.32,.08,.65),Vector3(3.32,.08,-.45)]:
		entrance.push_back(tower.to_global(p))
	_expect(player.is_on_floor() and player.global_position.distance_to(entrance[0])<.36,"start at tower court, normal capsule")
	var foot:Array[Vector3]=[]
	for a:float in [1.31,1.12,.92,.73,.55]:
		foot.push_back(tower.to_global(Vector3(3.32+1.047*cos(a),.10,-1.53+1.047*sin(a))))
	var ups:Array[Vector3]=[]
	for j in range(117):
		var a:=.55-TAU*2.2*j/116.
		ups.push_back(tower.to_global(Vector3(3.32+1.047*cos(a),.10+10.47*j/116.,-1.53+1.047*sin(a))))
	var top:Array[Vector3]=[]
	for a:float in [-.82,-1.,-1.13,-1.31,-1.45,-1.57]:
		top.push_back(tower.to_global(Vector3(3.32+1.037*cos(a),10.57,-1.53+1.037*sin(a))))
	for row in [["tower ground door",entrance],["approach core",foot],["58 risers and open headroom",ups],["turn onto lantern landing",top]]:
		if not await _leg(row[0],row[1],false,.18):
			_finish(false)
			return
	for row in [["from lantern",top],["reverse all 58 risers",ups],["turn toward foyer",foot],["back to court",entrance]]:
		row[1].reverse()
		if not await _leg(row[0],row[1],false,.18):
			_finish(false)
			return
	_finish(true)
