extends SceneTree
## Fast guide geometry/wording test; no imported island or physics walking.
## Run verify_hillside --walk=oshort and verify_singlegrade for locomotion.
const HUD := preload("res://scripts/school_ascent.gd")
const SENSOR := preload("res://scripts/school_gate.gd")
var guide := HUD.new()
var gate := SENSOR.new()
var passed:=0
var checked:=0

func _check(ok:bool, text:String)->void:
	checked+=1
	if ok:passed+=1
	else:push_error("SCHOOL GUIDE: "+text)

func _check_path(line:PackedVector3Array,source:int)->void:
	guide._school_source=-1
	var stable:=true
	var ahead:=true
	var decreasing:=true
	var prompt:=true
	var last:=INF
	var covered:=0
	for i in range(line.size()-1):
		var p:=line[i]
		var local:=Vector3(-297.-p.x,p.y-26.4,-146.-p.z)
		var target:=guide._school_target(p)
		if guide._school_source!=source:stable=false
		# At an acute switchback a later point can lie behind the current
		# heading. Compare chainage, not the direction of a 3 cm segment.
		var next:=guide._match_school(target,line)
		if not target.is_finite() or next.y+next.z<=float(i) or next.x>.01:ahead=false
		if guide._school_left>last+.01:decreasing=false
		last=guide._school_left
		if gate.can_request(local):continue
		if local.z<35.1 and local.z>20. and local.x> -44.3 and local.x< -4.8 and absf(local.y)<7.3:
			covered+=1
			if not guide._link_note(local).is_empty():prompt=false
	_check(stable,"north approach identity "+str(source))
	_check(ahead,"no backward target at vertices "+str(source))
	_check(decreasing,"distance decreases "+str(source))
	_check(prompt and covered>10,"no downhill instruction on final climb "+str(source))

func _initialize()->void:
	check_guide.call_deferred()

func check_guide()->void:
	guide.gate=gate
	guide.guiding=true
	var north:=guide.route
	_check(north.size()==420 and absf(guide.remains[0]-318.5703)<.01,"north 13")
	_check_path(north,0)
	var surveyed:Array=JSON.parse_string(FileAccess.get_file_as_string("res://tests/hillside_oshort.json"))
	var samples:=0
	var outside:=0
	var near_north:=0
	var wrong:=0
	var drift:=0.
	# Recover the old route from a walking fixture, NOT a runtime dependency.
	# Merely crossing the former trace must not acquire any second guide.
	for leg in surveyed.slice(0,6):
		for raw in leg[1]:
			var p:=Vector3(raw[0],raw[1],raw[2])
			var mark:=guide._match_school(p,north)
			var target:=guide._school_target(p)
			if mark.x>25.:
				outside+=1
				if target.is_finite() or guide._school_source!=-1 or guide._school_left!=0.:wrong+=1
			else:
				near_north+=1
				if not target.is_finite() or guide._school_source!=0:
					wrong+=1
				else:
					drift=maxf(drift,guide._match_school(target,north).x)
			samples+=1
	_check(samples==716 and outside==545 and near_north==171,"full 06 approach surveyed; near the north course only at its end")
	_check(wrong==0 and drift<.01,"no ferry-specific target, direction or stale distance")
	for leg in surveyed.slice(0,4):
		var raw_pts:Array=leg[1]
		for n in [0,raw_pts.size()>>1,raw_pts.size()-1]:
			var v:Array=raw_pts[n]
			var pos:=Vector3(v[0],v[1],v[2])
			guide._school_target(north[0])
			_check(not guide._school_target(pos).is_finite() and guide._school_source==-1,"no arrow on old route: "+str(leg[0])+" "+str(n))
	guide._school_target(north[0])
	_check(guide._school_source==0,"reacquire north")
	var consistent:=true
	for i in range(60):
		var foot:=north[364]+Vector3(.2 if i%2==0 else -.2,.01,.2)
		if guide._school_target(foot).z<=foot.z or guide._school_source!=0:consistent=false
	_check(consistent,"no mixed arrows across the old merge")
	_check(not guide._school_target(Vector3(23.86,3.3,248.27)).is_finite() and guide._school_source==-1,"relocated shop is not a school start")
	var end:=north[-1]
	var local:=Vector3(-297.-end.x,end.y-26.4,-146.-end.z)
	_check(gate.can_request(local) and not gate.can_request(local+Vector3(0,0,2)),"physical handle only")
	gate.open=true
	_check(guide._link_note(local).begins_with("穿过校门"),"open gate")
	guide.guiding=false
	_check(guide._link_note(Vector3(-21.,-4.2,31.2)).contains("坡下住宅"),"G off retains downhill directions")
	print("SCHOOL_GUIDE ",passed,"/",checked," north=",guide.remains[0]," samples=",samples," outside=",outside," within_north=",near_north," wrong=",wrong," target_drift=",drift)
	guide.hint.free()
	guide.free()
	gate.free()
	quit(0 if passed==checked else 1)
