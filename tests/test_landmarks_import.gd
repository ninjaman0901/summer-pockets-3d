extends SceneTree
const BODIES = {"port":58, "kato_house":14, "lighthouse":6}
const VISIBLE = {"port":36, "kato_house":14, "lighthouse":24}
func _init() -> void:
	var failed := false
	for asset: String in BODIES.keys():
		var scene: PackedScene = load("res://assets/landmarks/" + asset + ".glb")
		if scene == null:
			push_error("Missing imported GLB for " + asset)
			failed = true
			continue
		var item: Node = scene.instantiate()
		var n_body := item.find_children("*", "StaticBody3D", true, false).size()
		var n_vis := item.find_children("*", "MeshInstance3D", true, false).size()
		var shapes: Array[Node] = item.find_children("*", "CollisionShape3D", true, false)
		var ok: bool = n_vis == VISIBLE[asset] and n_body == BODIES[asset] and shapes.size() == n_body
		for shape in shapes:
			ok = ok and shape.shape != null and not shape.disabled
		print(asset,": visible=",n_vis,", static=",n_body,", collision shapes=",shapes.size(),", valid=",ok)
		failed = failed or not ok
		item.free()
	quit(1 if failed else 0)
