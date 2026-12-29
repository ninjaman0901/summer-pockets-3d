extends "res://tests/verify_massif_links.gd"
## Real walking from --harbor=weirwest to the isolated reservoir and back via
## the untouched valley. _dam() also pushes against both the railing and sluice.
func _bank_rays()->void:
	var space:=player.get_world_3d().direct_space_state
	var inland=player.get("_inland")
	var real:=0
	var dry:=0
	var covered:=0
	var high:=0.
	# Keep the original 60 transects and require a real ridge behind school.
	# They must now all finish on dry land; there is no nearby waterline.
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
			if y>=18.:span+=.29
			if hit.collider.get_parent().name=="IslandGround":crest=maxf(crest,y)
			if y>0. and not inland.submerged(Vector3(x,1.,z)):dry+=1
		if span>14. and crest>26.55:covered+=1
		high=maxf(crest,high)
	print("SCHOOL_TO_FOOTHILL real=",real," dry=",dry," profiles with true forest hill=",covered," highest_native=",high)
	_expect(real==60*127 and dry==real and covered>55 and high>31.,"60 dry profiles across the original wooded hill")
	# At the former water and the old dam approach, check actual physics and
	# reject a raised lid, a stale mask, or an abandoned pit under the old site.
	var samples:=0
	var folded:=0
	var centre_height:=0.
	for ix in range(-10,11):
		for iz in range(-8,9):
			var offset:=Vector2(ix/10.,iz/8.)
			if offset.length_squared()>1.:continue
			var p:=Vector3(-190.4+ix*2.80,1.,-136.4+iz*2.75)
			var q:=PhysicsRayQueryParameters3D.create(p+Vector3.UP*59.,p-Vector3.UP*4.,1,[player.get_rid()])
			q.hit_back_faces=true
			var surface:=space.intersect_ray(q)
			samples+=1
			if surface.is_empty():continue
			var ground_y:float=surface.position.y
			if ix==0 and iz==0:centre_height=ground_y
			if surface.collider.get_parent().name=="IslandGround" and ground_y>2. and not inland.submerged(p):folded+=1
	print("RETIRED_RESERVOIR native_dry=",folded,"/",samples," centre_y=",centre_height)
	_expect(folded==samples and centre_height>5.5,"former reservoir floor filled with native land, no phantom water")
	var anchor:=island.get_node("Landmarks/C02_Dam") as Node3D
	var lake:=Vector3(-540.4,5.5,-292.4)
	var bed:=space.intersect_ray(PhysicsRayQueryParameters3D.create(lake+Vector3.UP*42.,lake-Vector3.UP*8.,1,[player.get_rid()]))
	_expect(anchor.global_position.distance_to(Vector3(-551.,6.65,-262.))<.03,"dam moved with new reservoir")
	_expect(not bed.is_empty() and bed.collider.get_parent().name=="OReturnHill" and bed.position.y<lake.y-1. and inland.submerged(bed.position) and not inland.submerged(lake+Vector3.UP*.04),"new water above native bed, vertical rejection limited to calibrated level")

func _run()->void:
	await _begin()
	label="LAKE_CROSSING"
	var path:=_positions(map_data.trails.ReservoirWalk)
	_expect(player.is_on_floor() and player.position.distance_to(path[0])<.18,"west entrance at retained winding road")
	_bank_rays()
	var side:=_positions(map_data.trails.ValleyNorth)
	var leg1:=_track(side,side[-1],path[-1])
	var leg2:=_track(side,path[-1],side[0])
	var leg3:=_track(side,side[0],path[-1])
	var back:=_track(path,path[-1],path[0])
	if not await _dam():
		_finish(false)
		return
	# _dam() ends at the old north ring without jumping back to the crest.
	for rec in [["north entrance back to fork",leg1],["east footpath to T",leg2],["T back to fork",leg3],["old path to western exit",back]]:
		if not await _leg(rec[0],rec[1],true,.39):
			_finish(false)
			return
	_expect(player.position.distance_to(path[0])<.4,"back to the same west entrance")
	_finish(true)
