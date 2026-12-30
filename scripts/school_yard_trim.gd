extends RefCounted
## B03 local metres. Existing flat court is y=.008. The arrangement is
## inferred from the pool reverse sightline, not a surveyed island position.
const GOLD := Color("e6bd4e")
const AQUA := Color("66b2d1")
const PALE := Color("d5d3c8")
const TAP := Color("8d8d88")
const STEPS := 6

static func dress(school: Node3D) -> void:
	if school.has_node(^"SchoolYardTrim"):
		return
	var steel := school.find_child("B03Steel", true, false) as MeshInstance3D
	if steel == null or not steel.material_override is ShaderMaterial:
		return
	var mesh := SurfaceTool.new()
	mesh.begin(Mesh.PRIMITIVE_TRIANGLES)
	var body := StaticBody3D.new()
	body.name = "YardBars"
	body.set_meta(&"no_landing", true)
	_square_grid(mesh, body, Vector3(29.0, 0.0, 2.9))
	_blue_rails(mesh, body, Vector3(29.0, 0.0, 9.1))
	# Midway between the existing two spouts on the shorter blue-tile trough.
	_rod(mesh, TAP, Vector3(-24.2658,.746,10.64), Vector3(-24.2658,.746,10.801), .029)
	_rod(mesh, TAP, Vector3(-24.2658,.746,10.798), Vector3(-24.2658,.669,10.802), .027)
	var part := MeshInstance3D.new()
	part.name = "SchoolYardTrim"
	mesh.index()
	part.mesh = mesh.commit()
	part.material_override = steel.material_override
	part.visibility_range_end = 153.0
	part.visibility_range_end_margin = 8.0
	part.add_child(body)
	school.add_child(part)

static func _square_grid(m: SurfaceTool, body: StaticBody3D, p: Vector3) -> void:
	# Two higher middle bays on both faces, a lower shoulder on each side.
	for i in range(-3,4):
		var z := i * .40
		var top := 2.4 if abs(i) <= 1 else 1.6
		for x: float in [-.4,.4]:
			_rod(m, GOLD, p+Vector3(x,0,z), p+Vector3(x,top,z), .023)
		for tier in range(1, 7 if abs(i) <= 1 else 5):
			var y := tier * .40
			_rod(m, GOLD, p+Vector3(-.4,y,z), p+Vector3(.4,y,z), .020)
	for tier in range(1,7):
		var y := tier * .40
		var half_z := .4 if tier > 4 else 1.2
		for x: float in [-.4,.4]:
			_rod(m, GOLD, p+Vector3(x,y,-half_z), p+Vector3(x,y,half_z), .022)
	_block(body, p+Vector3(0,.81,0), Vector3(.844,1.62,2.444))
	_block(body, p+Vector3(0,2.02,0), Vector3(.844,.80,.844))

static func _blue_rails(m: SurfaceTool, body: StaticBody3D, p: Vector3) -> void:
	for side: float in [-1.0,1.0]:
		var base := p + Vector3(0,0,side*1.44)
		for z: float in [-.197,.197]:
			_rod(m, AQUA, base+Vector3(0,0,z), base+Vector3(0,2.75,z), .034)
		for i in range(1,8):
			_rod(m, AQUA, base+Vector3(0,i*.355,-.197), base+Vector3(0,i*.355,.197), .024)
		var last := base+Vector3(0,2.75,.197)
		for i in range(1,9):
			var a := PI*i/8.0
			var point := base + Vector3(0,2.75+.197*sin(a),.197*cos(a))
			var lip := (point-last).normalized()*.008
			_rod(m, AQUA, last-lip,point+lip,.034)
			last = point
		_block(body, base+Vector3(0,1.47,0), Vector3(.068,2.94,.46))
	_rod(m, PALE, p+Vector3(0,2.57,-1.636), p+Vector3(0,2.57,1.636), .032)
	_block(body, p+Vector3(0,2.57,0), Vector3(.064,.064,2.42))
	for z: float in [-.883,-.294,.294,.883]:
		var foot := p+Vector3(0,0,z)
		_rod(m, PALE, foot, foot+Vector3(0,2.921,0), .043)
		_block(body, foot+Vector3(0,1.46,0), Vector3(.086,2.92,.086))

static func _block(body: StaticBody3D, pos: Vector3, size: Vector3) -> void:
	var shape := BoxShape3D.new()
	shape.size = size
	var slot := CollisionShape3D.new()
	slot.shape = shape
	slot.position = pos
	body.add_child(slot)

static func _rod(m: SurfaceTool, tone: Color, a: Vector3, b: Vector3, r: float) -> void:
	var axis := (b-a).normalized()
	var right := axis.cross(Vector3.RIGHT if absf(axis.x) < .92 else Vector3.UP).normalized()
	var up := axis.cross(right)
	var normal := right
	m.set_color(tone.srgb_to_linear())
	for i in range(1,STEPS+1):
		var t := TAU*i/STEPS
		var n := right*cos(t)+up*sin(t) if i < STEPS else right
		m.set_normal(normal)
		m.add_vertex(a+normal*r)
		m.add_vertex(b+normal*r)
		m.set_normal(n)
		m.add_vertex(b+n*r)
		m.set_normal(normal)
		m.add_vertex(a+normal*r)
		m.set_normal(n)
		m.add_vertex(b+n*r)
		m.add_vertex(a+n*r)
		normal = n
