extends RefCounted
## O: use only during scatter assembly. No changes to movement or physics.
const RESERVE = preload("res://assets/village/o_clearance.json")
var _paths:=preload("res://scripts/walk_exclusion.gd").new()
var _yards:Array=[]

func _init()->void:
	for row in RESERVE.data.axes:
		_paths.add(row.points,float(row.width))
	for pt in RESERVE.data.sites:
		_yards.append([Vector2(pt[0],pt[1]),Vector2(pt[2],pt[3]),Vector2(pt[4],pt[5]),Vector2(pt[6],pt[7])])

static func retired_copy(clump:Array)->bool:
	for p in RESERVE.data.retired_school_copies_xz:
		if absf(float(clump[0])-float(p[0]))<.002 and absf(float(clump[2])-float(p[1]))<.002:return true
	return false

func local_area(p:Vector3)->bool:
	return (p.x>=-137. and p.x<=-12. and p.z>=126. and p.z<=195.) or (p.x>=-53. and p.x<=-8. and p.z>=172. and p.z<=264.) or (p.x>=-29. and p.x<=16. and p.z>=243. and p.z<=281.)

func _yard(p:Vector3)->float:
	if p.x< -48. or p.z<184.:return 1.0e3
	var best:=1.0e3
	var q:=Vector2(p.x,p.z)
	for yard in _yards:
		var u:Vector2=q-yard[0]
		if u.length_squared()>196.:continue
		var delta:Vector2=Vector2(absf(u.dot(yard[1])),absf(u.dot(yard[2])))-yard[3]
		best=minf(best,Vector2(maxf(0.,delta.x),maxf(0.,delta.y)).length())
	return best-.94

func overlaps(p:Vector3,r:float)->bool:
	return _paths.cuts(p,r) or _yard(p)<r

func room(p:Vector3,h:float)->float:
	var gap:=_yard(p)
	if gap<.16+.129*h:return 0.
	var scale:=maxf(0.,(gap-.114)/maxf(.12,h*.689))
	return minf(scale,_paths.headroom(p,h))
