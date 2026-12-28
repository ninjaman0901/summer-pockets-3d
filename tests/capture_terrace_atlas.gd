extends SceneTree

func _initialize() -> void:
	run.call_deferred()

func press_map() -> void:
	for down in [true,false]:
		var key := InputEventKey.new()
		key.physical_keycode=KEY_M
		key.pressed=down
		Input.parse_input_event(key)
		Input.flush_buffered_events()

func run() -> void:
	node_added.connect(func(n:Node):
		if n.name=="Player" and n is CharacterBody3D:n.set("capture_mouse_on_start",false))
	var island := preload("res://scenes/main_island.tscn").instantiate()
	root.add_child(island)
	for i in range(12):
		await physics_frame
	var atlas := island.find_child("IslandAtlas",true,false) as Control
	if atlas==null or atlas.visible:
		quit(1)
		return
	press_map()
	for i in range(3):
		await RenderingServer.frame_post_draw
	var ok := atlas.visible and root.get_texture().get_image().save_png("res://proof/harbor-terrace/atlas.png")==OK
	press_map()
	print("Map opens, captures and closes: ",ok and not atlas.visible)
	quit(0 if ok and not atlas.visible else 1)
