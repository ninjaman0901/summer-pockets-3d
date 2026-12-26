extends SceneTree
## Run against the UNCHANGED MountainWalk project, not against the new terrain.
## See tools/build_foothills.py. We sample the same deferred contact script as
## the running scene; there is no second implementation of its random stream.
class Survey extends "res://scripts/roadside_dressing.gd":
	var probes := []
	var _surveying := false
	func _place_hill_plants() -> void:
		_surveying = true
		super._place_hill_plants()
		_surveying = false
	func _ground(p: Vector3) -> Dictionary:
		var hit := super._ground(p)
		if _surveying:
			var valid: bool = not hit.is_empty() and hit.position.y >= 1.35 and hit.normal.y >= 0.50
			probes.append([p.x, p.z, hit.position.y if valid else null])
		return hit

func _initialize() -> void:
	call_deferred("_run")

func _run() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size()!=1 or not args[0].is_absolute_path() or FileAccess.file_exists(args[0]):
		push_error("Pass an unused absolute JSON output path after --")
		quit(2)
		return
	var packed := load(ProjectSettings.get_setting("application/run/main_scene")) as PackedScene
	var island := packed.instantiate() as Node3D
	root.add_child(island)
	var previous := island.get_node("Roadside/RoadsideDressing")
	var parent := previous.get_parent()
	previous.free()
	var survey := Survey.new()
	survey.name = "RoadsideDressing"
	parent.add_child(survey)
	for i in range(12):
		await physics_frame
	if survey.probes.is_empty():
		push_error("No old roadside contacts")
		quit(2)
		return
	var f := FileAccess.open(args[0],FileAccess.WRITE)
	if f == null:
		push_error("Cannot write baseline contacts")
		quit(2)
		return
	f.store_string(JSON.stringify(survey.probes,"",false,true))
	f.close()
	print("FOOTHILL_CONTACTS ",survey.probes.size())
	quit(0)
