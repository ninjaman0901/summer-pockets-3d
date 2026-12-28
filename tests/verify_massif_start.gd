extends SceneTree
## Test optional study starts with the real player and the final settled eye.
func _initialize()->void:
	run.call_deferred()

func run()->void:
	var inactive:bool="--old-hill" in OS.get_cmdline_user_args()
	var requested:=""
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--harbor="):requested=arg.trim_prefix("--harbor=")
	var coords:={"ridgeview":"headup","ridgegate":"gate","ridgebench":"sea","ridgewest":"bench","ridgepass":"pass","ridgeslot":"slot"}
	var key:String="ridgeview" if inactive else requested
	var selected:=""
	if key in coords:selected=coords[key]
	var island:=load(ProjectSettings.get_setting("application/run/main_scene")).instantiate() as Node3D
	root.add_child(island)
	var player:=island.get_node("Player") as CharacterBody3D
	var eye:=player.get_node("LookPivot/Camera3D") as Camera3D
	for i in 48:await physics_frame
	var poses:Array=JSON.parse_string(FileAccess.get_file_as_string("res://proof/harbor-ridge/after.json"))
	var good:=false
	var delta:=1.0
	for row in poses:
		if row[0]!=selected:continue
		var forward:=Vector3(row[4],row[5],row[6]).normalized()
		var body:=player.global_position
		var height:=eye.global_position-body
		delta=(forward+eye.global_basis.z).length()
		var loc:Vector2=Vector2(row[1],row[3])
		good=loc.distance_to(Vector2(body.x,body.z))<.06 and height.distance_to(Vector3(0,1.65,0))<.002 and absf(eye.fov-row[7])<.003 and delta<.0004
	good=good and root.get_camera_3d()==eye and player.is_on_floor() and not bool(player.get("is_flying"))
	good=good and island.has_node("Landmarks/A01_Port/BerthedFerry") and island.has_node("Landmarks/HarborRidgeStudy")!=inactive
	if inactive:
		good=good and island.find_children("*RidgeMantle*","",true,false).is_empty()
	print("SETTLED_EYE ",requested," resolved=",selected," eye=",eye.global_position," forward=",-eye.global_basis.z," FOV=",eye.fov," direction_error=",delta)
	print("CAPE_START ",requested," actual=",key," feet=",player.global_position," inactive=",inactive," ok=",good)
	quit(0 if good else 1)

