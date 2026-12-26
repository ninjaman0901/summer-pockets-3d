extends "res://tests/verify_round_island_walk.gd"
## Start on the court with --harbor=poolside, use only W and the same E key
## presented to a visitor. No transform assignment, teleport or test-side aid.
var school:Node3D
var climb:Node
var photo_id:=0
var high:=0.
var low:=100.
var cover:=0.
func pt(x:float,z:float)->Vector3:
	return school.to_global(Vector3(x,0.,z))
func _walk(tag:String, pairs:Array)->bool:
	var seq:Array[Vector3]=[]
	for p in pairs:seq.append(pt(p[0],p[1]))
	var ok:=await _go(seq,false)
	var pos:=school.to_local(player.global_position)
	print(tag," end ",pos)
	_expect(ok and player.is_on_floor() and not player.get("is_flying"),tag)
	return ok
func _act(index:int)->bool:
	await _wait(9)
	print("climb ",index," nearest ",climb.marker," at ",school.to_local(player.position))
	if climb.marker!=index:
		_expect(false,"reach action "+str(index))
		return false
	var prev:int=climb.completed
	_input_key(KEY_E,true)
	await physics_frame
	_input_key(KEY_E,false)
	for frame in 210:
		var start:=player.global_position
		await physics_frame
		var d:=player.global_position.distance_to(start)
		cover+=d
		max_frame_distance=maxf(max_frame_distance,d)
		if frame==4 and climb.active:
			for k in [KEY_E,KEY_V,KEY_L,KEY_J,KEY_F,KEY_M]:
				_input_key(k,true)
				_input_key(k,false)
		if frame>8 and not climb.active:break
	await _wait(17)
	var pos:=school.to_local(player.position)
	var desired:Vector3=climb.EDGES[index>>1][1-index%2]
	var ok:bool=climb.completed==prev+1 and player.is_on_floor() and pos.distance_to(desired)<.28 and not player.get("is_flying")
	print("climb landed ",pos," target ",desired)
	_expect(ok,"E ground contact "+str(index))
	return ok
func _go_trip()->bool:
	if not await _walk("court to fence",[[-13.18,17.4]]):return false
	if not await _act(0):return false
	if not await _walk("tile apron to west equipment room",[[-15.49,11.85],[-37.43,11.81],[-37.477,8.35]]):return false
	if not await _act(2):return false
	if not await _walk("timber cover to west end of gym annex",[[-39.03,5.87],[-38.94,.672],[-38.52,-.968]]):return false
	if not await _walk("whole gym frontage to ladder",[[-32.35,-.081],[-28.,.591],[-23.475,1.481]]):return false
	if not await _act(4):return false
	if not await _walk("ascent to blue metal spine",[[-27.861,-4.46],[-29.279,-9.989]]):return false
	_expect(school.to_local(player.position).y>9.38,"actual height on the gym apex")
	if not await _walk("walk down to only rear connector",[[-25.15,-10.421],[-21.35,-10.5],[-18.231,-10.5]]):return false
	_expect(absf(school.to_local(player.position).y-6.884)<.14,"rear connector carries the player")
	if not await _walk("under the classroom eave",[[-10.42,-10.5]]):return false
	if not await _act(6):return false
	if not await _walk("walk up tiled western ridge",[[-8.46,-8.15],[-5.92,-8.15]]):return false
	_expect(school.to_local(player.position).y>8.34,"real grey ridge elevation")
	if not await _walk("ridge to pool-side left dormer",[[1.431,-8.113],[3.601,-9.161]]):return false
	if not await _act(8):return false
	_expect(absf(climb.capsule.shape.height-1.8)<.01 and absf(climb.pivot.position.y-1.65)<.01,"stand up after entering")
	if not await _walk("walk inside to adjacent window",[[7.861,-9.16],[7.824,-5.57],[4.623,-5.669]]):return false
	await _wait(16)
	_expect(climb.marker==10 and climb.sash_mesh.size()==2,"reach separate sliding sash")
	for opened in [true,false,true]:
		_input_key(KEY_E,true)
		await _wait(2)
		_input_key(KEY_E,false)
		await _wait(51)
		_expect(climb.sash_open==opened and climb.sash_mesh[0].visible!=opened and player.is_on_floor(),"physically open/close other sash "+str(opened))
	if not await _walk("walk back to original raised sash",[[7.82,-5.58],[7.809,-9.166],[5.427,-9.16]]):return false
	if not await _act(9):return false
	_expect(absf(climb.capsule.shape.height-1.8)<.01 and absf(climb.pivot.position.y-1.65)<.01,"stand up after leaving")
	if not await _walk("return to ridge",[[1.436,-8.145],[-5.91,-8.15]]):return false
	if not await _walk("return to wall ladder",[[-8.51,-8.1],[-8.58,-10.50]]):return false
	if not await _act(7):return false
	if not await _walk("back on blue roof",[[-18.231,-10.5],[-21.35,-10.5],[-25.15,-10.421],[-29.279,-9.989],[-27.861,-4.46],[-23.12,-.63]]):return false
	if not await _act(5):return false
	if not await _walk("gym front to timber cover",[[-28.,.591],[-32.35,-.081],[-38.52,-.968],[-38.94,.672]]):return false
	if not await _walk("cover to hut",[[-39.03,5.87],[-39.087,8.35]]):return false
	if not await _act(3):return false
	if not await _walk("hut to net",[[-37.43,11.81],[-15.49,11.85],[-15.36,17.4]]):return false
	if not await _act(1):return false
	if not await _walk("exit to the campus gate",[[-9.8,18.0]]):return false
	return true
func _run()->void:
	var island:=preload("res://scenes/main_island.tscn").instantiate()
	root.add_child(island)
	await _wait(24)
	player=island.get_node("Player")
	school=island.get_node("Landmarks/B03_School")
	climb=island.get_node("SchoolAscent")
	var ok:=await _go_trip()
	_expect(ok and climb.completed==10 and max_frame_distance<.16 and longest_air<14,"full bidirectional climb, no hard jump")
	print("ASCENT ",passes,"/",checks," walk=",travelled," climbs=",cover," maximum tick=",max_frame_distance," air on ordinary walks=",longest_air)
	quit(0 if checks==passes else 1)
