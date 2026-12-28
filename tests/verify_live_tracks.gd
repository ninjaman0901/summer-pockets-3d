extends "res://tests/verify_live_fronts.gd"
## Densify every proposed segment on the installed terrain, retaining its
## layer height. These are physics queries, not an autoplayed controller.
func _fit(p:Vector3)->Dictionary:
	var hit:=_cast(p,.88)
	if not hit.get("free",false):return hit
	if absf(float(hit.pt[1])-p.y)>.72:hit.free=false
	return hit
func _run()->void:
	var world:Node=load(String(ProjectSettings.get_setting("application/run/main_scene"))).instantiate()
	root.add_child(world)
	await _wait(44)
	player=world.get_node("Player")
	spaces=player.get_world_3d().direct_space_state
	var cs:CollisionShape3D=player.find_children("*","CollisionShape3D",true,false)[0]
	var cap:=cs.shape as CapsuleShape3D
	height=cap.height
	r=cap.radius
	probe.shape=cap
	probe.exclude=[player.get_rid()]
	probe.collision_mask=player.collision_mask
	var walked:bool="--aligned" in OS.get_cmdline_user_args()
	var hints:="adjusted-replay" if walked else "route-replay"
	if walked:
		var gate=world.get_node("Landmarks/CampusVerge/SchoolGate")
		_input_key(KEY_E,true)
		await _wait(2)
		_input_key(KEY_E,false)
		await _wait(77)
		if not gate.open:
			push_error("School gate did not open from the test start.")
			quit(1)
			return
		print("E: school gate opened with player at ",player.global_position)
	var tracks:Array=JSON.parse_string(FileAccess.get_file_as_string("res://proof/natural-walk/checks/"+hints+".json"))
	var summaries:Array=[]
	var all_points:=0
	var all_off_axis:=0
	var all_gap:=0
	for row:Dictionary in tracks:
		var v:=_positions(row.points)
		var errors:Array=[]
		var count:=0
		var nudge:=0
		var gap:=0
		for j in range(v.size()-1):
			var dv:=v[j+1]-v[j]
			var n:=maxi(1,ceili(_horizontal(dv).length()/.36))
			var side:=Vector3(dv.z,0,-dv.x).normalized()
			for i in range(n+int(j==v.size()-2)):
				var pt:=v[j].lerp(v[j+1],i*1./n)
				count+=1
				var hit:=_fit(pt)
				if hit.get("free",false):continue
				var offset:=999.
				for u:float in [-.31,.31,-.57,.57]:
					var lateral:=_fit(pt+side*u)
					if lateral.get("free",false):
						offset=u
						break
				if offset==999.:gap+=1
				else:nudge+=1
				errors.push_back({"p":[pt.x,pt.y,pt.z],"off":offset,"axis":hit})
		print("SEGMENT ",int(row.id)," ",row.name," count=",count," lateral=",nudge," flags=",gap)
		summaries.push_back({"id":int(row.id),"count":count,"lateral":nudge,"flags":gap,"samples":errors})
		all_points+=count
		all_gap+=gap
		all_off_axis+=nudge
	var report:="actual-segments" if walked else "live-segments"
	var dest:=FileAccess.open("res://proof/natural-walk/checks/"+report+".json",FileAccess.WRITE)
	dest.store_string(JSON.stringify(summaries))
	dest.close()
	print("ACTIVE_SEGMENT_SURVEY sections=",summaries.size()," center samples=",all_points," lateral=",all_off_axis," flags=",all_gap," rays=",rays," capsule=",caps)
	quit(0 if summaries.size()==79 else 1)
