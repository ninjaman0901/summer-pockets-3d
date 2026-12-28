extends "res://tests/verify_grade_atlas.gd"
func verify()->void:
	node_added.connect(func(n:Node):
		if n.name=="Player" and n is CharacterBody3D:n.set("capture_mouse_on_start",false))
	var island:=preload("res://scenes/main_island.tscn").instantiate()
	root.add_child(island)
	for i in 35:await physics_frame
	var player:=island.get_node("Player") as CharacterBody3D
	if DisplayServer.get_name()=="headless":
		island.call("_make_hud",player)
		await physics_frame
	var atlas:=island.find_child("IslandAtlas",true,false) as Control
	if atlas==null:quit(1);return
	var start:=player.position
	var ok:bool=not atlas.visible and player.is_on_floor() and not player.is_flying
	var line:PackedVector2Array=atlas.get("_seawall")
	var length:float=atlas.get("_seaside_m")
	ok=ok and line.size()>3100 and line[0].distance_to(line[-1])<.015 and absf(length-3266.397)<.08
	ok=ok and atlas.get("_seaside_branches").size()==2
	ok=ok and atlas.get("_woodland_gap").size()>=20
	for reach in preload("res://assets/village/coast_walk.json").data.loop:
		if reach.key in ["lowlight","sand"] or (reach.key in ["grove","cape_wood"] and not reach.old):ok=false
	for a in line:
		if not Rect2(303,1,976,718).has_point(a): ok=false;break
	press(KEY_M)
	for i in 4:await physics_frame
	ok=ok and atlas.visible
	var path:=OS.get_environment("WALL_MAP")
	if not path.is_empty() and DisplayServer.get_name()!="headless":
		for i in 4:await process_frame;RenderingServer.force_draw(false,1./60.)
		ok=ok and root.get_texture().get_image().save_png(path)==OK
	press(KEY_M)
	for i in range(4):await physics_frame
	ok=ok and not atlas.visible and player.is_on_floor() and start.distance_to(player.position)<.12
	print("SEAWALL_ATLAS length=",length," nodes=",line.size()," spurs=",atlas.get("_seaside_branches").size()," floor and M test=",ok)
	quit(0 if ok else 1)
