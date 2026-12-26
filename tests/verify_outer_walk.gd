extends "res://tests/verify_p1_continuous_coast.gd"
## Ordinary walk around the west and south sides. Real Player & body, W/Shift only;
## steering around bends is the only transform change made by this test.
## All authored endpoints below are in the integrated scene's world frame.

const STREET := Vector3(-399.32,3.25,-43.0)
const RAMP := Vector3(-395.2,3.26,-43.0)
const GATE := Vector3(-391,4.32,-43.0)
const FRONT := Vector3(-384.5,4.52,-43.0)
var ticks := 0
var air_now := 0
var air_max := 0
var fly := 0
var last := Vector3.ZERO
var path_m := 0.0
var biggest := 0.0
var grade_step := 0.0
var min_height := INF

func _sample() -> void:
	var pos := player.global_position
	var diff := pos - last
	path_m += _horizontal(diff).length()
	biggest = maxf(biggest,diff.length())
	grade_step = maxf(grade_step,absf(diff.y))
	min_height = minf(min_height,pos.y)
	air_now = 0 if player.is_on_floor() else air_now+1
	air_max = maxi(air_max,air_now)
	fly += int(bool(player.get("is_flying")))
	ticks += 1
	last = pos

func _pass(name_:String, points:Array[Vector3], sprint:=false, tol:=0.25) -> bool:
	var ok := await _leg(name_,points,sprint,tol)
	if not ok:
		for i in player.get_slide_collision_count():
			var touch := player.get_slide_collision(i)
			print("blocked by ",touch.get_collider().get_path()," ",touch.get_position()," normal ",touch.get_normal())
	return ok

func _reverse(points:Array[Vector3]) -> Array[Vector3]:
	var result:Array[Vector3] = points.duplicate()
	result.reverse()
	return result

func _court() -> bool:
	if not await _pass("road to gate",[RAMP,GATE],false,.19):
		return false
	if not await _pass("through gate to entry",[FRONT],false,.18):
		return false
	var veranda:Array[Vector3]=[Vector3(-385.14,4.52,-43),Vector3(-385.31,4.52,-45),Vector3(-385.08,4.52,-49.91)]
	if not await _pass("courtyard side path",veranda,false,.08):
		return false
	if not await _pass("back to main door",_reverse(veranda),false,.08):
		return false
	if not await _pass("court to WestRoad",[GATE,RAMP,STREET],true,.12):
		return false
	return true

func _shelf() -> bool:
	var path:Array[Vector3]=[Vector3(-252,2.25,-292),Vector3(-251.1,2.36,-294),Vector3(-249,2.45,-296),
		Vector3(-247,2.72,-299.2),Vector3(-244.15,2.96,-301.9),Vector3(-242.7,2.63,-305.2),
		Vector3(-242.1,1.96,-309.7),Vector3(-241.5,1.45,-312.3),Vector3(-241.7,1.45,-316),
		Vector3(-244,1.45,-319),Vector3(-246,1.45,-319),Vector3(-249,1.45,-319.5)]
	if not await _pass("dyke to fishing rock",path,false,.16):
		return false
	var refuge:Array[Vector3]=[Vector3(-245.46,1.45,-319.32),Vector3(-245.46,1.45,-315.06)]
	if not await _pass("upper shelter from rock",refuge,false,.10):
		return false
	if not await _pass("upper shelter to rock",_reverse(refuge),false,.10):
		return false
	var bunker:Array[Vector3]=[Vector3(-251.50,1.45,-319.24),Vector3(-251.50,1.45,-315.28)]
	if not await _pass("lower shelter from rock",bunker,false,.10):
		return false
	if not await _pass("lower shelter to rock",_reverse(bunker),false,.10):
		return false
	if not await _pass("fishing rock to shoreline",_reverse(path),true,.15):
		return false
	return true

func _western_tour() -> bool:
	var market:=_positions(map_data.trails.MarketStreet)
	var west:=_positions(map_data.trails.WestRoad)
	var jetty:=_positions(map_data.trails.JettyLane)
	if not await _pass("pier to ring",[Vector3(19.85,2,5),Vector3(-1.5,6.15,5),JUNCTION]):
		return false
	if not await _pass("ring to market",_track(ring,JUNCTION,market[0]),true):
		return false
	if not await _pass("west through village",market,true):
		return false
	if not await _pass("WestRoad to home",_track(west,market[-1],STREET),true):
		return false
	if not await _court():
		return false
	if not await _pass("WestRoad back to ring",_track(west,STREET,west[-1]),true):
		return false
	if not await _pass("ring to jetty turn",_track(ring,west[-1],jetty[0]),true):
		return false
	if not await _pass("JettyLane from ring",jetty):
		return false
	if not await _shelf():
		return false
	if not await _pass("JettyLane to ring",_reverse(jetty),true):
		return false
	var idx:=_nearest_index(ring,jetty[0])
	if not await _pass("ring back to town",ring.slice(idx),true):
		return false
	return await _pass("town to pier",[Vector3(-1.5,6.15,5),Vector3(19.85,2,5),DOCK])

func _run() -> void:
	map_data=DATA.data
	ring=_positions(map_data.ring_centerline_xyz)
	island=(load(ProjectSettings.get_setting("application/run/main_scene")) as PackedScene).instantiate() as Node3D
	root.add_child(island)
	await _wait(25)
	player=island.get_node("Player") as CharacterBody3D
	var cam:=root.get_camera_3d()
	_expect(player.is_on_floor() and player.position.distance_to(DOCK)<.02 and cam.global_position.distance_to(Vector3(40,3.650624,5))<.01 and -cam.global_basis.z.dot(Vector3.LEFT)>.999 and is_equal_approx(cam.fov,65.),"old port start")
	for id in ["NaruseCourt","OuterShelf"]:
		var site:=island.get_node_or_null("Landmarks/"+id) as Node3D
		_expect(site!=null and site.is_visible_in_tree() and not site.find_children("*","MeshInstance3D",true,false).is_empty(),"populated "+id)
	last=player.global_position
	physics_frame.connect(_sample)
	var ok:=await _western_tour()
	physics_frame.disconnect(_sample)
	_expect(ok and path_m>1200 and player.position.distance_to(DOCK)<.44,"loop closed")
	_expect(fly==0 and min_height>.12 and biggest<.235 and air_max<=8,"no flight, deep fall, immersion or reset")
	print("WEST_SOUTH_TOUR ",passes,"/",checks," legs=",count_legs," ticks=",ticks," metres=",path_m,
		" flight=",fly," longest_air=",air_max," max_step=",biggest," max_dy=",grade_step," min_y=",min_height)
	quit(0 if checks==passes else 1)
