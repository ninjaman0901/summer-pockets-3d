extends RefCounted
## Pool-side relief in B03_School local metres. Decorate the existing narrow
## pair, not the separate wide bay. This is not an entry or an interior.
const WALL_Z := 10.14

static func dress(school: Node3D) -> void:
	if school.has_node(^"PoolRestroomTrim"):
		return
	var wall := school.find_child("B03Plaster", true, false) as MeshInstance3D
	if wall == null or not wall.material_override is ShaderMaterial:
		return
	var mesh := SurfaceTool.new()
	mesh.begin(Mesh.PRIMITIVE_TRIANGLES)
	# From the deck (+Z), blue pictogram to the left, coral to the right.
	_plaque(mesh, -30.297, false)
	_plaque(mesh, -29.903, true)
	# Avoid the original square upper grilles, trim, cap and awning.
	for x: float in [-35.010, -34.565, -32.390, -31.976]:
		_disc(mesh, Color("96948f"), x, 2.388, 0.067, 0.009)
		_disc(mesh, Color("49484b"), x, 2.388, 0.051, 0.014)
		_rect(mesh, Color("c6c3bd"), x, 2.403, 0.110, 0.022, 0.021)
	# Short outward extractor box on the empty left reveal.
	_box(mesh, Color("c8c1b2"), -35.341, 1.967, 0.226, 0.210, 0.154)
	_rect(mesh, Color("454340"), -35.341, 1.958, 0.168, 0.134, 0.158)
	_rect(mesh, Color("888174"), -35.341, 1.964, 0.168, 0.016, 0.164)
	_rect(mesh, Color("e1dacb"), -35.341, 2.049, 0.216, 0.025, 0.169)
	var part := MeshInstance3D.new()
	part.name = "PoolRestroomTrim"
	mesh.index()
	part.mesh = mesh.commit()
	part.material_override = wall.material_override
	part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	part.visibility_range_end = 76.0
	part.visibility_range_end_margin = 6.0
	school.add_child(part)

static func _plaque(mesh: SurfaceTool, x: float, skirt: bool) -> void:
	var ink := Color("b94558") if skirt else Color("245486")
	_box(mesh, Color("bab9b1"), x, 1.660, 0.177, 0.208, 0.010)
	_rect(mesh, Color("f5f3ed"), x, 1.660, 0.166, 0.198, 0.014)
	_disc(mesh, ink, x, 1.718, 0.018, 0.019)
	if skirt:
		_quad(mesh, ink, Vector3(x-0.019, 1.692, 0.019), Vector3(x+0.019, 1.692, 0.019),
			Vector3(x+0.046, 1.622, 0.019), Vector3(x-0.046, 1.622, 0.019))
	else:
		_rect(mesh, ink, x, 1.658, 0.047, 0.068, 0.019)
		for side: float in [-1.0, 1.0]:
			_rect(mesh, ink, x+side*0.035, 1.665, 0.013, 0.049, 0.019)
	for side: float in [-1.0, 1.0]:
		_rect(mesh, ink, x+side*0.013, 1.604, 0.017, 0.038 if skirt else 0.040, 0.019)

static func _disc(mesh: SurfaceTool, tint: Color, x: float, y: float, r: float, z: float) -> void:
	var center := Vector3(x, y, z + WALL_Z)
	mesh.set_color(tint.srgb_to_linear())
	mesh.set_normal(Vector3.BACK)
	for i in 12:
		var a := -TAU * i / 12.0
		var b := -TAU * (i+1) / 12.0
		mesh.add_vertex(center)
		mesh.add_vertex(center + Vector3(cos(a), sin(a), 0.0)*r)
		mesh.add_vertex(center + Vector3(cos(b), sin(b), 0.0)*r)

static func _rect(mesh: SurfaceTool, tint: Color, x: float, y: float, w: float, h: float, z: float) -> void:
	_quad(mesh, tint, Vector3(x-w/2, y+h/2, z), Vector3(x+w/2, y+h/2, z),
		Vector3(x+w/2, y-h/2, z), Vector3(x-w/2, y-h/2, z))

static func _box(mesh: SurfaceTool, tint: Color, x: float, y: float, w: float, h: float, z: float) -> void:
	var corners := [Vector3(x-w/2, y+h/2, z), Vector3(x+w/2, y+h/2, z),
		Vector3(x+w/2, y-h/2, z), Vector3(x-w/2, y-h/2, z)]
	var depth := Vector3(0, 0, z+0.002)
	_quad(mesh, tint, corners[0], corners[1], corners[2], corners[3])
	for i in 4:
		var a: Vector3 = corners[i]
		var b: Vector3 = corners[(i+1)%4]
		_quad(mesh, tint, b, a, a-depth, b-depth)

static func _quad(mesh: SurfaceTool, tint: Color, a: Vector3, b: Vector3, c: Vector3, d: Vector3) -> void:
	mesh.set_normal((c-a).cross(b-a).normalized())
	mesh.set_color(tint.srgb_to_linear())
	for p: Vector3 in [a,b,c,a,c,d]:
		mesh.add_vertex(p + Vector3(0,0,WALL_Z))
