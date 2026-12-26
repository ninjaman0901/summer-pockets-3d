extends "res://tests/verify_round_island_walk.gd"
## Two separate checks. First examine the live island's three traces of
## supporting collision at <=0.5 m per step across all fourteen joins. Then
## push the shipping body at each new sea-facing rail and walk it back.
## Pressure checks use individual dry setups. They are NOT the continuous lap.
var space:PhysicsDirectSpaceState3D
var missed:=0
var too_steep:=0
var probes:=0
var wall_hits:=0
var max_cant:=0.
var max_offset:=0.
var max_grade:=0.
var worst:=Vector3.ZERO
var rail_points:Array=[]
var lane_count:=0
func _check(line:Dictionary)->void:
	var route:=_positions(line.points)
	var paths:=[[],[],[]]
	var tolerated:=0
	var gmax:=0.
	var seam:=0.
	var before_misses:=missed
	var before_slopes:=too_steep
	var before_probes:=probes
	var iref:=roundi(.535*float(route.size()))
	var n:=route.size()
	for i in range(1,n):
		var a:=route[i-1]
		var b:=route[i]
		var normal:=Vector3(-(b.z-a.z),0.,b.x-a.x).normalized()
		var d:=_horizontal(b-a).length()
		var m:=maxi(1,ceili(d/.49))
		var rad:=minf(.76,line.width*.27)
		if not line.old and not line.has("meet") and i==iref:
			rail_points.append([line.key,a,-normal,line.width])
		for j in range(0 if i==1 else 1,m+1):
			var centre:=a.lerp(b,float(j)/m)
			var heights:=[]
			for side in range(-1,2):
				var pos:=centre+side*rad*normal
				var q:=PhysicsRayQueryParameters3D.create(pos+Vector3.UP*.362,pos-Vector3.UP*.334)
				q.exclude=[player.get_rid()]
				var body:=space.intersect_ray(q)
				probes+=1
				if body.is_empty():
					if missed<14:print("MISS ",line.key," side=",side," p=",pos)
					missed+=1
					continue
				var p:Vector3=body.position
				var c:Vector3=body.normal
				var dy:=absf(p.y-centre.y)
				if side==0:max_offset=maxf(max_offset,dy)
				if c.y<.674:
					if too_steep<18:print("GRADE ",line.key," side=",side," p=",p," n=",c," body=",body.collider.get_path())
					too_steep+=1
				heights.append(p.y)
				if i<=3 or i>=n-3:seam=maxf(seam,dy)
				var track:Array=paths[side+1]
				for k in range(track.size()-1,-1,-1):
					var back:Vector3=track[k]
					var run:=_horizontal(p-back).length()
					if run<1.53:continue
					var grade:=absf(p.y-back.y)/run
					if grade>gmax:
						gmax=grade
						if grade>max_grade:
							max_grade=grade;worst=p
					break
				track.append(p)
			if heights.size()==3:max_cant=maxf(max_cant,absf(heights[2]-heights[0]))
	_expect(before_misses==missed and before_slopes==too_steep,"%s %d rays; missed=%d steep=%d 1.53m_max_grade=%.2f%% ends_max_dy=%.3f m"%[line.key,probes-before_probes,missed-before_misses,too_steep-before_slopes,100.*gmax,seam])
func _press(record:Array,run:bool)->void:
	var source:Vector3=record[1]
	var dir:Vector3=record[2]
	player.global_position=source+Vector3.UP*.165
	player.velocity=Vector3.ZERO
	await _wait(26)
	var origin:=player.position
	player.rotation.y=atan2(-dir.x,-dir.z)
	_input_key(KEY_SHIFT,run)
	_input_key(KEY_W,true)
	var met:=false
	var supported:=true
	var far:=0.
	for j in 62:
		var old:=player.position
		await physics_frame
		far=maxf(far,(player.position-origin).dot(dir))
		if player.position.distance_to(old)>.143 or player.is_flying or not player.is_on_floor():supported=false
		for i in player.get_slide_collision_count():
			var col:=player.get_slide_collision(i)
			if String(col.get_collider().name).begins_with("Rail_") or String(col.get_collider().name).begins_with("RailRear_"):met=true
	_input_key(KEY_W,false)
	_input_key(KEY_SHIFT,false)
	await _wait(8)
	var ok:=await _go([origin],false)
	_expect(met and supported and ok and player.is_on_floor() and far<.5*record[3] and far>.57,"%s run=%s contact=%s grounded=%s return=%s max_out=%.3fm"%[record[0],run,met,supported,ok,far])
func _run()->void:
	var island:=preload("res://scenes/main_island.tscn").instantiate()
	root.add_child(island)
	await _wait(30)
	player=island.get_node("Player")
	space=player.get_world_3d().direct_space_state
	var data:Dictionary=preload("res://assets/village/coast_walk.json").data
	for line in data.loop+data.spurs:_check(line)
	print("SUPPORT rays=",probes," missed=",missed," steep=",too_steep," lateral_height_span=",max_cant," centre_err=",max_offset," max_1.53_grade=",max_grade," at ",worst)
	for sample in rail_points:
		for run in [false,true]:
			await _press(sample,run)
	print("BOUNDARY ",passes,"/",checks," rail_dry_starts=",rail_points.size()*2)
	quit(0 if passes==checks else 1)
