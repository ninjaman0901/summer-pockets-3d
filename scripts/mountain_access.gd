extends RefCounted
## Shared limits for a local cut in the old *decoration*, not for navigation.
## Layer 18 identifies only the new terrain. Its original layer 1 remains solid.
const PLAN = preload("res://assets/village/mountain_route.json")
const SURFACE_LAYER := 18
const SURFACE_MASK := 1 << (SURFACE_LAYER-1)
const CELL := 8.0
var _segments: Dictionary = {}
var _limits: Rect2
var _crown: Vector2
var _space: PhysicsDirectSpaceState3D
var _active := false

static func zone() -> Rect2:
	var b: Array = PLAN.data.bounds_xz
	return Rect2(b[0], b[1], b[2]-b[0], b[3]-b[1])

static func mark_surface(section: Node3D) -> void:
	for child in section.find_children("*", "StaticBody3D", true, false):
		(child as StaticBody3D).set_collision_layer_value(SURFACE_LAYER,true)

static func covered(space: PhysicsDirectSpaceState3D, foot: Vector3, tolerance: float) -> bool:
	# A short landing ray below a raised path might find the old floor. A
	# second, unidirectional probe sees only mountain soil, never the canopy.
	var probe := PhysicsRayQueryParameters3D.create(
			Vector3(foot.x, 90.0, foot.z), Vector3(foot.x, foot.y + tolerance, foot.z), SURFACE_MASK)
	return not space.intersect_ray(probe).is_empty()

func prepare(island: Node3D, exclude: Array[RID]) -> void:
	if not island.has_node("Landmarks/MountainTrail"):
		return
	_active = true
	_space = island.get_world_3d().direct_space_state
	_limits = zone().grow(20.0)
	for key in ["MountainTrail","MountainGrove"]:
		var section := island.get_node_or_null("Landmarks/" + key)
		if section != null:
			for child in section.find_children("*", "StaticBody3D", true, false):
				exclude.append((child as StaticBody3D).get_rid())
	var route: Array = PLAN.data.centerline
	_crown = Vector2(route[-1][0],route[-1][2])
	# Preserve tight turns: the source spacing is 25 cm. Index one-metre
	# chords near the path so unrelated plants do no expensive work.
	var a := Vector2(route[0][0],route[0][2])
	var idx := 0
	while idx < route.size()-1:
		idx = mini(idx+4,route.size()-1)
		var b := Vector2(route[idx][0],route[idx][2])
		var cell := Vector2i((a/CELL).floor())
		if not _segments.has(cell):
			_segments[cell] = []
		_segments[cell].append([a,b])
		a = b

func contains(p: Vector3) -> bool:
	return _active and _limits.has_point(Vector2(p.x,p.z))

func clear_old_plant(p: Vector3, woody: bool) -> bool:
	if not contains(p):
		return false
	var point := Vector2(p.x,p.z)
	var to_point := point - _crown
	var radius_squared := to_point.length_squared()
	if radius_squared < 13.0*13.0 or (woody and radius_squared < 24.0*24.0 and to_point.normalized().dot(Vector2(.76,-.65))>.864):
		return true
	# Leave one narrow window of sky behind the summit tree.
	if woody and radius_squared < 40.0*40.0 and to_point.normalized().dot(Vector2(.97437,.22495))>.9063:
		return true
	var clearance := 5.1 if woody else 2.7
	var cell := Vector2i((point/CELL).floor())
	for x in range(-1,2):
		for z in range(-1,2):
			for pair in _segments.get(cell+Vector2i(x,z),[]):
				if Geometry2D.get_closest_point_to_segment(point,pair[0],pair[1]).distance_squared_to(point) < clearance*clearance:
					return true
	# Do not leave old buried tree-tops poking through a new bank.
	return covered(_space,p,.55 if woody else .24)
