extends RefCounted

const SITES = preload("res://assets/village/sites.json")

const PLACES = preload("res://assets/village/places.json")
const OPEN_SITES := ["C01_Headland", "C02_Dam", "C03_Seahouse", "C04_Breakwater", "C06_Fields", "C07_Hideout"]

## One placement table serves the scene, the map and the walk tests. Never
## advertise an unfinished grading pad as a visitable landmark.
static func active_places() -> Array:
	var ready: Array = []
	for site in PLACES.data:
		if site.id in OPEN_SITES and ResourceLoader.exists("res://assets/village/%s.glb" % site.id):
			ready.append(site)
	return ready

const STREET = preload("res://assets/village/harbor.json")
const HAMLETS = preload("res://assets/village/hamlets.json")

static func place(parent: Node3D) -> void:
	var locations: Array = SITES.data.duplicate()
	locations.append_array(active_places())
	var hamlet_start := locations.size() + int(STREET.data.lots.size())
	for lot in STREET.data.lots + HAMLETS.data:
		locations.append({"id":"H_"+lot.id,"p":lot.p,"yaw":lot.yaw})
	locations.append({"id":"H_Lines","p":[0,0,0],"yaw":0})
	for placement_index in locations.size():
		var site: Dictionary = locations[placement_index]
		var asset_id: String = "MarinCanteen" if site.id == "B02_Shop" else String(site.id)
		var model := load("res://assets/village/%s.glb" % asset_id) as PackedScene
		var building := model.instantiate() as Node3D
		# Only these two lots on the outboard side of the rail were too
		# tall. Fit compatible one-storey timber and pitched roofs while
		# retaining each shopfront, lettering, counter, door and footprint.
		if site.id in ["H_Grocery","H_Blue"] and is_equal_approx(float(site.p[0]),-15.6) and is_equal_approx(float(site.yaw),90.):
			_low_eaves(building, site.id=="H_Grocery")
		building.name = site.id
		building.position = Vector3(site.p[0], site.p[1], site.p[2])
		building.rotation_degrees.y = site.yaw
		if site.id in ["B02_Shop", "C07_Hideout"]:
			preload("res://scripts/anime_landmarks.gd").dress(building)
		parent.add_child(building, true)
		var lot_index := placement_index - hamlet_start
		if lot_index>=-STREET.data.lots.size() and lot_index<0 and site.id in ["H_Tile","H_Blue"] and int(site.yaw) in [0,180]:
			preload("res://scripts/port_garden.gd").settle(building,false)
		if lot_index >= 0 and lot_index < HAMLETS.data.size():
			preload("res://scripts/hill_hamlets.gd").dress(building, lot_index)
			preload("res://scripts/woodland_street.gd").frontage(building, lot_index)
			preload("res://scripts/hamlet_finish.gd").dress(building, lot_index)
		if site.id == "C02_Dam":
			# Colour follows the live grade in terrace_blend, not a pair
			# of thin, differently tessellated stand-alone road quads.
			for overlay in building.find_children("Dirt_Approach_*","MeshInstance3D",true,false):
				overlay.hide()
		if site.id == "C01_Headland":
			preload("res://scripts/headland_finish.gd").apply_to(building)
		if site.id == "B03_School":
			preload("res://scripts/school_water.gd").apply_to(building)
			preload("res://scripts/attic_table.gd").place(building)
			if ResourceLoader.exists("res://assets/village/SchoolInterior.glb"):
				var sch_in := (load("res://assets/village/SchoolInterior.glb") as PackedScene).instantiate() as Node3D
				sch_in.name = "SchoolInterior"
				preload("res://scripts/anime_landmarks.gd").dress(sch_in)
				building.add_child(sch_in)

	# Decorative worn stone and drainage follow the existing road grade.
	# Their edges are at ankle height, without raised collision lips.
	var edge := preload("res://assets/village/LaneDetails.glb").instantiate() as Node3D
	edge.name = "MarketLaneDetails"
	edge.position = Vector3(-357, 4, -12)
	var paint := ShaderMaterial.new()
	paint.shader = preload("res://lighting/lane_details.gdshader")
	var mineral := paint.duplicate() as ShaderMaterial
	mineral.set_shader_parameter("mineral", true)
	for child in edge.find_children("*", "MeshInstance3D", true, false):
		var mesh := child as MeshInstance3D
		mesh.material_override = mineral if mesh.name in ["LaneRunoff", "EntryStones"] else paint
		mesh.visibility_range_end = 90
		mesh.visibility_range_end_margin = 8
		mesh.lod_bias = 4
		if mesh.name in ["LaneRunoff", "EntryStones", "GrateIron", "HillWires"]:
			mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			mesh.lod_bias = 128.0
	parent.add_child(edge)
	preload("res://scripts/shore_edge.gd").apply_to(parent)
	preload("res://scripts/naruse_court.gd").build(parent)
	preload("res://scripts/outer_shelf.gd").apply_to(parent)
	preload("res://scripts/fishing_track.gd").apply_to(parent)
	preload("res://scripts/mountain_trail.gd").apply_to(parent)
	preload("res://scripts/mountain_access.gd").mark_surface(parent.get_node("MountainTrail"))
	preload("res://scripts/mountain_grove.gd").apply_to(parent)
	preload("res://scripts/swale.gd").mount(parent)
	preload("res://scripts/weave.gd").mount(parent)


static func inside_lot(point: Vector2, scatter_seed:bool=false) -> bool:
	# Historical exclusion only for the old tree RNG. Live placement uses the new spur.
	if scatter_seed and Rect2(-204.4,-109.,5.4,20.1).has_point(point):
		return true
	if not scatter_seed and Rect2(-555.,-266.,11.,26.).has_point(point):
		return true
	if point.x > -6.0 and point.x < 21.0 and absf(point.y-5.0)<5.0:
		return true
	for lot in STREET.data.lots + HAMLETS.data:
		var centre:=Vector2(lot.p[0],lot.p[2])
		# Consume the historical foliage stream before applying the live cuts.
		if scatter_seed and lot.has("seed_xz"):centre=Vector2(lot.seed_xz[0],lot.seed_xz[1])
		if point.distance_squared_to(centre)<26.0:
			return true
	for lane in STREET.data.lanes:
		for i in range(1, lane.size()):
			var a := Vector2(lane[i-1][0],lane[i-1][1])
			var b := Vector2(lane[i][0],lane[i][1])
			if point.distance_squared_to(Geometry2D.get_closest_point_to_segment(point,a,b)) < 8.0:
				return true
	return _in_sites(point, SITES.data) or _in_sites(point, active_places(), scatter_seed)

static func _in_sites(point: Vector2, sites: Array, scatter_seed:bool=false) -> bool:
	for site in sites:
		var centre:=Vector2(site.p[0],site.p[2])
		if scatter_seed and site.has("seed_xz"):centre=Vector2(site.seed_xz[0],site.seed_xz[1])
		var delta := (point-centre).rotated(deg_to_rad(site.yaw))
		if absf(delta.x) < site.half[0]+1.5 and absf(delta.y) < site.half[1]+1.5:
			return true
	return false

static func _low_eaves(site: Node3D, shop: bool) -> void:
	var source = preload("res://assets/village/H_Cafe.glb") if shop else preload("res://assets/village/H_Tile.glb")
	var spare := source.instantiate() as Node3D
	var count:=0
	for old in site.get_children():
		var key:=String(old.name)
		if key=="Veranda":
			site.remove_child(old)
			old.free()
			continue
		if key not in ["Timber","Kawara","Windows"] and not key.begins_with("TimberHull"):
			continue
		var part:=spare.get_node_or_null(NodePath(key))
		if part==null:
			push_error("Missing eave module: "+key)
			continue
		part.owner=null
		for c in part.find_children("*","",true,false):c.owner=null
		spare.remove_child(part)
		site.remove_child(old)
		old.free()
		site.add_child(part)
		count+=1
	spare.free()
	print("PORCH_EAVES shop=",shop," fitted=",count)
	if count!=4: push_error("Expected three wall modules and a hull")
