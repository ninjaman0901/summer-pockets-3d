extends CanvasLayer
## Optional on-foot climbs. Contact points only: no global pickup or scene jump.
## Roof maintenance links are authored gap fillers, not asserted episode jumps.
const EDGES := [
	[Vector3(-13.18,0.,17.4), Vector3(-15.36,.16,17.4), 2.45,"翻过池畔铁网","翻回操场"],
	[Vector3(-37.477,.16,8.35), Vector3(-39.087,2.84,8.35),3.29,"爬上白色设备屋","下到池畔"],
	[Vector3(-23.475,3.09,1.481), Vector3(-23.12,7.247,-.63),7.668,"沿外梯攀上体育馆","下到体育馆前檐"],
	[Vector3(-10.42,6.884,-10.50),Vector3(-8.58,7.414,-10.50),7.881,"跨上校舍灰瓦","回到后方连廊"],
	[Vector3(3.584,8.035,-9.16),Vector3(5.427,8.03,-9.16),8.877,"俯身翻窗进阁楼","翻窗回到屋顶"]
]
const RADIUS := [1.25,1.12,.98,1.16,.87]
@onready var school := get_parent().get_node("Landmarks/B03_School") as Node3D
@onready var player := get_parent().get_node("Player") as CharacterBody3D
@onready var pivot := player.get_node("LookPivot") as Node3D
@onready var cape := get_parent().get_node("CapeView")
@onready var capsule := player.get_node("Capsule") as CollisionShape3D
var standing:CapsuleShape3D
var crouching:CapsuleShape3D
@onready var gate := get_parent().get_node("Landmarks/CampusVerge/SchoolGate")
var in_window:=false
var sash_open:=false
var sash_tween:Tween
var sash_mesh:Array[MeshInstance3D]=[]
var entry_mesh:Array[MeshInstance3D]=[]
var entry_lift:=0.
var entry_tween:Tween
var lean:=Vector2.ZERO
var at_sash:=false

func _slide(height:float)->void:
	for mesh in sash_mesh:
		mesh.position.y=height
		mesh.material_override.set_shader_parameter("clip_at",11.342-height)
		mesh.visible=height<1.377

func _slide_entry(height:float)->void:
	entry_lift=height
	for mesh in entry_mesh:
		mesh.position.y=height
		mesh.material_override.set_shader_parameter("clip_at",10.121-height)
		mesh.visible=height<1.377

func _open_entry(open:bool)->void:
	if is_instance_valid(entry_tween):entry_tween.kill()
	entry_tween=create_tween().set_ease(Tween.EASE_IN_OUT).set_trans(Tween.TRANS_SINE)
	entry_tween.tween_method(_slide_entry,entry_lift,1.394 if open else 0.,.616)

func _push_sash()->void:
	sash_open=not sash_open
	if is_instance_valid(sash_tween):sash_tween.kill()
	sash_tween=create_tween().set_ease(Tween.EASE_IN_OUT).set_trans(Tween.TRANS_SINE)
	sash_tween.tween_method(_slide,sash_mesh[0].position.y,1.394 if sash_open else 0.,.72)

var last_exit:=-1
var reminder:=0.
var guiding := false
var route := PackedVector3Array()
var remains := PackedFloat32Array()
var route_note := ""
var scan_timeout := 0.
var _atlas_search := false
var _school_source := -1 # 0 = northern shore (13), -1 = no local guidance
var _school_left := 0.

func _init() -> void:
	guiding="--harbor=schoolwalk" in OS.get_cmdline_user_args() or "--harbor=poolside" in OS.get_cmdline_user_args()
	for p in preload("res://assets/village/school_grade.json").data.route:
		route.append(Vector3(p[0],p[1],p[2]))
	remains=_to_gate(route)

func _to_gate(line:PackedVector3Array)->PackedFloat32Array:
	var distances:=PackedFloat32Array()
	distances.resize(line.size())
	for i in range(line.size()-2,-1,-1):
		distances[i]=distances[i+1]+line[i].distance_to(line[i+1])
	return distances

# Project onto the real 3D path even when surveyed vertices are far apart.
# Result = (metres off course, segment start index, fractional progress).
func _match_school(here:Vector3,line:PackedVector3Array)->Vector3:
	var best:=INF
	var idx:=0
	for i in range(line.size()-1):
		var foot:=Geometry3D.get_closest_point_to_segment(here,line[i],line[i+1])
		var d:=here.distance_squared_to(foot)
		if d<best:
			best=d
			idx=i
	var span:=line[idx+1]-line[idx]
	var t:=clampf((here-line[idx]).dot(span)/maxf(.000001,span.length_squared()),0.,1.)
	return Vector3(sqrt(best),idx,t)

func _school_target(here:Vector3)->Vector3:
	# 09: the green north approach is the only signed school walk.
	# The ferry and residential streets remain ordinary walkable ground.
	var line:=route
	var mark:=_match_school(here,line)
	if mark.x>25.:
		_school_source=-1
		_school_left=0.
		return Vector3.INF
	_school_source=0
	var i:=int(mark.y)
	var foot:=line[i].lerp(line[i+1],mark.z)
	_school_left=mark.x+remains[i+1]+foot.distance_to(line[i+1])
	if mark.x>3.:return foot
	# Preserve the north approach's turn cadence and sprint lookahead.
	var ahead:=2.4
	var turn_reach:=.85
	for j in range(i+1,line.size()):
		var length_m:=foot.distance_to(line[j])
		if length_m>ahead:return foot.lerp(line[j],ahead/length_m)
		if j+1<line.size() and here.distance_to(line[j])>turn_reach:
			var before:=line[j-1].direction_to(line[j])
			if before.dot(line[j].direction_to(line[j+1]))<.74:return line[j]
		ahead-=length_m
		foot=line[j]
	return line[-1]

func _guide(delta:float) -> String:
	if not guiding:return ""
	scan_timeout-=delta
	if scan_timeout>0.:return route_note
	scan_timeout=.12
	var here:=player.global_position
	var target:=_school_target(here)
	if not target.is_finite():
		route_note="M 查看北岸路线    ·    G 收起"
		return route_note
	# The real gate sensor, not a distance estimate, is responsible for E.
	var face:=player.global_basis.inverse()*(target-here)
	var bearing:=atan2(face.x,-face.z)
	var compass:=["↑","↗","→","↘","↓","↙","←","↖"]
	var arrow:String=compass[posmod(roundi(bearing/(PI/4.)),8)]
	route_note="%s  学校   %d m    ·    G 收起"%[arrow,roundi(_school_left)]
	return route_note

var hint := Label.new()
var active := false
var request := false
var marker := -1
var completed := 0
var _course := PackedVector3Array()
var _step := 0
var _clock := 0.
var _duration := 0.
var _last_hint := ""
var _atlas:Control
var _hidden_for_picture := false
var _message_for := 0.

func _ready() -> void:
	for label in ["EntrySashTimber","EntrySashGlass"]:
		var leaf:=school.find_child(label,true,false) as MeshInstance3D
		if leaf:entry_mesh.append(leaf)
	_slide_entry(0.)
	for key in ["SchoolSashTimber","SchoolSashGlass"]:
		var mesh:=school.find_child(key,true,false) as MeshInstance3D
		if mesh:sash_mesh.append(mesh)
	_slide(0.)
	standing=capsule.shape as CapsuleShape3D
	crouching=standing.duplicate() as CapsuleShape3D
	crouching.height=1.01
	layer=4
	var font:=SystemFont.new()
	font.font_names=PackedStringArray(["Noto Sans CJK SC","Source Han Sans CN","Microsoft YaHei","sans-serif"])
	hint.add_theme_font_override("font",font)
	hint.add_theme_font_size_override("font_size",18)
	var bg:=StyleBoxFlat.new()
	bg.bg_color=Color(.045,.14,.16,.84)
	bg.set_content_margin_all(11)
	bg.set_corner_radius_all(7)
	hint.add_theme_stylebox_override("normal",bg)
	hint.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	hint.mouse_filter=Control.MOUSE_FILTER_IGNORE
	add_child(hint)
	hint.set_anchors_preset(Control.PRESET_CENTER_BOTTOM)
	hint.offset_left=-179
	hint.offset_right=179
	hint.offset_top=-120
	hint.offset_bottom=-69
	hint.hide()
	player.photo_mode_changed.connect(func(on:bool): _hidden_for_picture=on)

func _allowed() -> bool:
	return not player.get("is_flying") and not cape.get("active") and not (_atlas and _atlas.visible) and not _hidden_for_picture and not player.get("is_photo_mode") and not player.get("web_blocked") and (player.get("_is_headless") or player.get("web_touch") or Input.mouse_mode==Input.MOUSE_MODE_CAPTURED)

func _input(event:InputEvent) -> void:
	if not event is InputEventKey:
		return
	if event.physical_keycode==KEY_G and event.pressed and not event.echo and _allowed() and not active:
		guiding=not guiding
		_school_source=-1
		scan_timeout=0.
		get_viewport().set_input_as_handled()
		return
	if active and event.physical_keycode in [KEY_E,KEY_F,KEY_V,KEY_J,KEY_L,KEY_M]:
		get_viewport().set_input_as_handled()
	elif event.physical_keycode==KEY_E and event.pressed and not event.echo and marker>=0 and _allowed():
		request=true
		get_viewport().set_input_as_handled()

func _nearest(pos:Vector3)->int:
	var found:=-1
	var low:=INF
	for i in range(EDGES.size()):
		for end in [0,1]:
			var anchor:Vector3=EDGES[i][end]
			if absf(pos.y-anchor.y)>.58:continue
			var d:=pos.distance_to(anchor)
			if i==4 and ((end==0 and pos.x>4.42) or (end==1 and pos.x<4.44)):continue
			if d<RADIUS[i] and d<low:
				found=i*2+end
				low=d
	return found

func _link_note(pos:Vector3)->String:
	# An inbound visitor has not reached the physical handle yet. Never send
	# them back downhill. Preserve downhill descriptions with G off, and all
	# indoor/pool prompts. Marker 11 (the actual gate) always wins over these.
	if guiding and pos.z>20. and pos.z<22.5 and absf(pos.x+8.35)<3.18 and absf(pos.y)<.4:
		if gate.opening:return "校门开启中"
		if gate.open:return "穿过校门 · 进门左边是泳池"
	if pos.z>21.75 and pos.z<33.48 and pos.x>-16.2 and pos.x<-4.8 and absf(pos.y)<3.49:
		return "" if guiding else "右转沿泳池挡墙下坡 · 前方是村子"
	if pos.x< -16.2 and pos.x> -44.3 and pos.z>28.55 and pos.z<35.1 and pos.y<.5 and pos.y> -7.3:
		return "" if guiding else "上层是泳池 · 沿墙走到坡下住宅"
	if pos.x > -14. and pos.x < -7.3 and pos.z>13. and pos.z<25.5 and pos.y<.55:
		return "" if guiding and pos.z>20. else "池畔铁网  ·  靠近网中段翻越"
	if pos.x < -14. and pos.x> -44.3 and pos.z<28.54 and pos.z>5. and pos.y<.56:
		if pos.z>12.03 and pos.x> -17.4: return _to(pos,Vector2(-15.50,11.817),"绕过泳池短边")
		if pos.x> -36.77:return _to(pos,Vector2(-37.27,11.781),"沿池边去最左的白屋")
		return _to(pos,Vector2(-37.477,8.35),"白屋侧梯")
	if pos.x < -20. and pos.x> -43.6 and pos.z<11. and pos.z> -5. and pos.y>2.4 and pos.y<3.68:
		if pos.z>-.652 and pos.x< -38.173: return _to(pos,Vector2(-38.741,-.997),"过树间木棚到体育馆前檐")
		return _to(pos,Vector2(-23.475,1.481),"沿白色平顶走向外梯")
	if pos.x< -9.4 and pos.x> -42. and pos.z> -22. and pos.z<1.9 and pos.y>5.84:
		if pos.x< -21.3:
			if pos.z> -10.247:return _to(pos,Vector2(-28.85,-10.5),"走上蓝灰屋脊，去体育馆后侧")
			if pos.z< -10.873:return _to(pos,Vector2(-23.,-10.5),"下到连廊上方的屋檐")
		return _to(pos,Vector2(-10.42,-10.50),"沿后连廊到木校舍")
	if pos.x>4.43 and pos.x<12.77 and pos.y>7.7 and pos.y<9.65 and pos.z> -15.4 and pos.z< -3.27:
		if pos.x<7.693 and pos.z< -7.6:return _to(pos,Vector2(8.017,-9.16),"进入学校阁楼 · 桌在左边柜前")
		if (pos.z< -5.832 or pos.z> -5.242) and pos.x>6.056:return _to(pos,Vector2(7.979,-5.57),"沿木箱旁的走道到隔壁窗")
		return _to(pos,Vector2(4.811,-5.57),"走上木台 · 到邻窗看海")
	if pos.x > -9.6 and pos.x < 33. and pos.z< -3.3 and pos.z> -13. and pos.y>6.:
		if pos.x< -6.528:return _to(pos,Vector2(-6.266,-8.12),"登上灰瓦屋脊")
		return _to(pos,Vector2(3.584,-9.16),"钟楼靠左的天窗")
	return ""

func _to(pos:Vector3,goal:Vector2,label:String)->String:
	if not guiding:return label
	var vector:=Vector3(goal.x-pos.x,0.,goal.y-pos.z)
	var dir:=player.global_basis.inverse()*school.global_basis*vector
	var compass:=["↑","↗","→","↘","↓","↙","←","↖"]
	var arrow:String=compass[posmod(roundi(atan2(dir.x,-dir.z)/(PI/4.)),8)]
	return "%s   %s   %d m"%[arrow,label,roundi(vector.length())]

func _physics_process(delta:float) -> void:
	if not _atlas_search:
		_atlas_search=true
		_atlas=get_parent().find_child("IslandAtlas",true,false) as Control
	if active:
		_animate(delta)
		return
	var here:=school.to_local(player.global_position)
	at_sash=not sash_mesh.is_empty() and here.x>4.4 and here.x<5.938 and absf(here.z+5.57)<.81 and here.y>9.277 and here.y<9.78
	# The rebuilt dormer has full standing clearance at 1.65 m. No eye-height
	# override, zoom, flight or substitute backdrop is required to see the bay.
	var toward:=Vector2.ZERO
	if at_sash and sash_open and not player.get("is_flying") and here.x<5.179 and absf(here.z+5.57)<.631:
		# Lean only 29 cm, remaining on the near side of the frame. Player
		# positions and actual bearings remain under normal walking controls.
		var face:=school.global_basis.inverse()*(-player.global_basis.z)
		if face.x<-.09:
			toward=Vector2(clampf(4.533-here.x,-.294,0.),clampf(-5.657-here.z,-.077,.052))
	if not lean.is_zero_approx() or not toward.is_zero_approx():
		lean=lean.move_toward(toward,delta*.65)
		var offset:=player.global_basis.inverse()*school.global_basis*Vector3(lean.x,0.,lean.y)
		pivot.position.x=offset.x
		pivot.position.z=offset.z
	if not _allowed() or not player.is_on_floor() or (not guiding and player.global_position.distance_squared_to(school.global_position)>3800.):
		hint.hide()
		marker=-1
		request=false
		return
	var local:=here
	# Stop outdoor navigation only after actually crossing the open gate.
	# Starting directly beside the pool must not disable its own tutorial.
	if guiding and _school_source>=0 and gate.open and local.z<20. and local.z>16. and absf(local.x+8.35)<3.2 and absf(local.y)<.6:
		guiding=false
		_school_source=-1
		scan_timeout=0.
	marker=11 if gate.can_request(local) else (10 if at_sash else _nearest(local))
	reminder-=delta
	var note:=""
	if marker==11:
		note="E   ·   推开校门"
		if request:gate.open_gate(local)
	elif marker==10:
		if request:_push_sash()
		note="E   ·   关窗" if sash_open else "E   ·   推窗看海"
	elif marker==last_exit and marker>=0 and reminder>0. and not request:
		note=_link_note(local)
	elif marker>=0:
		note="E   ·   "+str(EDGES[marker>>1][3+marker%2])
		if request:
			_begin(marker)
			request=false
			return
	else:
		note=_link_note(local)
		if note.is_empty():note=_guide(delta)
	request=false
	if _last_hint!=note:
		_last_hint=note
		_message_for=4.8
	_message_for-=delta
	hint.visible=not note.is_empty() and ((marker>=0 and marker!=10) or guiding or _message_for>0.)
	if hint.visible:
		hint.text=note

func _begin(index:int)->void:
	var row:Array=EDGES[index>>1]
	var end:=index%2
	var dest:Vector3=school.to_global(row[1-end])
	var landing:Variant=player.call("_landing_feet",dest+Vector3.UP*.21,.84)
	if landing==null:
		print("SCHOOL_NO_LANDING ",index," ",dest)
		return
	in_window=index>=8
	# Probe the destination with the full standing shape first. Only the short
	# passage through the raised sash uses the visitor’s lower crouching pose.
	if in_window:
		capsule.shape=crouching
		capsule.position.y=crouching.height*.5
	var origin:=player.global_position
	var start:Vector3=school.to_global(row[end])
	var roof_y:float=school.global_position.y+float(row[2])
	var on_axis:=Vector3(start.x,maxf(start.y,origin.y)+.065,start.z)
	var high_a:=Vector3(start.x,roof_y,start.z)
	var high_b:=Vector3(dest.x,roof_y,dest.z)
	_course=PackedVector3Array([origin,on_axis,high_a,high_b,landing])
	# Sweep the whole capsule before taking over movement; never push through a wall.
	for i in range(_course.size()-1):
		var frame:=Transform3D(player.global_basis,_course[i])
		var motion:=_course[i+1]-_course[i]
		var hit:=KinematicCollision3D.new()
		if player.test_move(frame,motion,hit,.0002):
			_restore_stance()
			print("SCHOOL_BLOCKED ",index," segment=",i," at=",hit.get_position()," ",hit.get_collider().name)
			return
	player.velocity=Vector3.ZERO
	last_exit=index^1
	if in_window:_open_entry(true)
	player.set_physics_process(false)
	_step=0
	_clock=0.
	_duration=_length(0)
	active=true
	marker=-1
	hint.hide()

func _restore_stance()->void:
	if not in_window:return
	capsule.shape=standing
	capsule.position.y=standing.height*.5
	pivot.position.y=1.65
	in_window=false

func _length(i:int)->float:
	if in_window:
		return maxf(.35,_course[i].distance_to(_course[i+1])*.66)
	return maxf(.07,_course[i].distance_to(_course[i+1])*.365)

func _animate(delta:float)->void:
	_clock+=delta
	var f:=clampf(_clock/_duration,0.,1.)
	var t:=f*f*(3.-2.*f)
	if in_window:
		var bow:=t if _step==0 else (1.-t if _step==3 else 1.)
		pivot.position.y=lerpf(1.65,.88,bow)
	player.global_position=_course[_step].lerp(_course[_step+1],t)
	if f>=1.:
		_step+=1
		if _step==_course.size()-1:
			if in_window and last_exit==8:_open_entry(false)
			_restore_stance()
			reminder=2.65
			player.velocity=Vector3.DOWN*.08
			player.set_physics_process(true)
			active=false
			completed+=1
			return
		_clock=0.
		_duration=_length(_step)
