extends "res://tests/verify_massif_links.gd"
## No teleports, from western walk along crest to the two wet/dry exits and back.
func _bank_rays()->void:
	var space:=player.get_world_3d().direct_space_state
	var real:=0
	var dry:=0
	var shortest:=100.
	var covered:=0
	var high:=0.
	for i in range(0,60):
		var z:float=-120.6-.52*i
		var crest:=0.
		var span:=0.
		for j in 127:
			var x:float=-252.85+.29*j
			var query:=PhysicsRayQueryParameters3D.create(Vector3(x,57.,z),Vector3(x,-3.,z),1,[player.get_rid()])
			query.hit_back_faces=true
			var hit:=space.intersect_ray(query)
			if hit.is_empty():continue
			real+=1
			var y:float=hit.position.y
			if y<5.5:
				shortest=minf(shortest,x+252.85)
				break
			if y>=18.:span+=.29
			if hit.collider.get_parent().name=="IslandGround":crest=maxf(crest,y)
			dry+=1
		if span>14. and crest>26.55:covered+=1
		high=maxf(crest,high)
	print("SCHOOL_TO_DAM real=",real," dry=",dry," 60 across with true forest hill=",covered," min_gap_m=",shortest," highest_native=", high)
	_expect(shortest>=27. and shortest<34. and covered>55 and high>31.,"60 profiles across separate inland wooded ridge, not a cover mesh")
func _run()->void:
	await _begin()
	label="LAKE_CROSSING"
	var path:=_positions(map_data.trails.ReservoirWalk)
	_expect(player.is_on_floor() and player.position.distance_to(path[0])<.18,"west entrance at retained winding road")
	_bank_rays()
	var side:=_positions(map_data.trails.ValleyNorth)
	var leg0:=_track(side,path[-1],side[-1])
	var leg1:=_track(side,side[-1],path[-1])
	var leg2:=_track(side,path[-1],side[0])
	var leg3:=_track(side,side[0],path[-1])
	var back:=_track(path,path[-1],path[0])
	if not await _dam():
		_finish(false)
		return
	# _dam() ends at the old north ring without jumping back to the crest.
	for rec in [["north entrance back to fork",leg1],["east footpath to T",leg2],["T back to fork",leg3],["lake to western exit",back]]:
		if not await _leg(rec[0],rec[1],true,.39):
			_finish(false)
			return
	_expect(player.position.distance_to(path[0])<.4,"back to the same west entrance")
	_finish(true)
