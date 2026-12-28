extends Node3D
## Plant and shoulder dressing read the same baked centerlines as the walk QA.
const GRADE_CONTRACT := "res://assets/village/terrain_contract.json"
const PORT_GATE := Vector3(-8, 6.5, 5)
const LIGHTHOUSE_TURN := Vector3(-24, 4.1, 70)
var _paths: Array[PackedVector3Array] = []
var _road_cells: Dictionary = {}
var _rng := RandomNumberGenerator.new()
var _batches: Dictionary = {}
var _mesh: Dictionary = {}
var _colors: Dictionary = {}
const INLET = preload("res://scripts/west_inlet.gd")
var _exclude_from_planting: Array[RID] = []
var _mountain := preload("res://scripts/mountain_access.gd").new()
var _walks := preload("res://scripts/walk_exclusion.gd").new()
# The legacy RNG stream is shared by 2,498 probe sites and every tree crown.
# Keep old occupancy/spacing for modified terrain cells, never old visible Y.
const FOOTHILLS = preload("res://assets/village/foothills.json")
var _old_contacts := {}
var _skip_steep := false
var _north_pass := false

func _ready() -> void:
	_rng.seed = 724092
	_build.call_deferred()

func _build() -> void:
	for _i in range(3):
		await get_tree().physics_frame
	_init_meshes()
	if not _load_paths():
		push_warning("Port4: roadside skipped because the route contract is unavailable.")
		return
	_exclude_from_planting = INLET.new_bodies(get_parent().get_parent())
	_mountain.prepare(get_parent().get_parent(),_exclude_from_planting)
	_walks.build()
	if has_node("../../Landmarks/HarborRidgeStudy"):
		preload("res://scripts/harbor_ridge.gd").protect_study(_walks)
	_place_road_details()
	for row in FOOTHILLS.data.probes:
		_old_contacts[Vector2i(row[0],row[1])] = row[2]
	_place_hill_plants()
	_old_contacts.clear()
	_place_woodland_skirts()
	_place_foothills()
	_terrace_gardens()
	_accents()
	# A separate deterministic pass consumes no RNG from the original route.
	_north_pass=true
	_rng.seed=6321103
	_north_banks()
	_north_pass=false
	_dress_watergreen()
	_finish_civic_bank()
	if has_node("../../Landmarks/HarborRidgeStudy"):
		_dress_saddle()
	_flush()
	preload("res://scripts/lane_bowers.gd").dress(get_parent().get_parent(),self)

var _banking:=false
func _dress_watergreen()->void:
	var bank:Dictionary=preload("res://assets/village/school_forest.json").data
	var old_count:=planted
	_banking=true
	for row in bank.trees:
		_grow(Vector3(row[0],row[1],row[2]),row[3])
	for row in bank.bracken:
		var pos:=Vector3(row[0],row[1],row[2])
		var r:=float(row[3])
		_record("leaves",_pose(pos+Vector3.UP*r*.092,Vector3(r*1.5,r*.87,r*1.19),pos.x*.7+pos.z))
		if r<.86:_record("grass",_pose(pos,Vector3(r,.45*r,r*.92),pos.z),Color("94af49"))
	_banking=false
	print("FOREST_BUFFER roots=",planted-old_count," new inlet at ",bank.pool.slice(0,2))

func _dress_saddle() -> void:
	var ridge:Dictionary=preload("res://assets/village/harbor_ridge_study.json").data
	var prior:=planted
	for site in ridge.trees:
		var root:=Vector3(site[0],site[1],site[2])
		_grow(root,site[3])
	for site in ridge.bracken:
		var root:=Vector3(site[0],site[1],site[2])
		var radius:float=site[3]
		var dip:=Vector3.UP*.12*radius
		_record("leaves",_pose(root+dip,Vector3(1.35*radius,.81*radius,1.08*radius),site[0]*1.2+site[2]*.83))
		if radius<1.04:
			_record("grass",_pose(root,Vector3(radius*.86,.38*radius,radius*.94),site[0]),Color("a1b761"))
	print("RIDGE_WOODS rooted=",planted-prior," terrain shrub sites=",ridge.bracken.size())

func _init_meshes() -> void:
	var gray := _material(Color("a4aba2"))
	var alloy := _material(Color("ecebe2"))
	var cable := _material(Color("43494d"))
	var orange := _material(Color("bb9165"))
	var leaves := _material(Color.WHITE)
	leaves.vertex_color_use_as_albedo = true
	var plane := _material(Color.WHITE)
	plane.vertex_color_use_as_albedo = true
	plane.cull_mode = BaseMaterial3D.CULL_DISABLED
	var wire := CylinderMesh.new()
	wire.height = 1
	wire.radial_segments = 5
	wire.rings = 0
	wire.material = cable
	_mesh["cable"] = wire
	var pigment:=Image.create_from_data(768,768,false,Image.FORMAT_RG8,FileAccess.get_file_as_bytes("res://assets/village/leaf_ink.dat"))
	pigment.generate_mipmaps()
	var ink:=ImageTexture.create_from_image(pigment)
	var nature:=ShaderMaterial.new()
	nature.shader=preload("res://lighting/woodland_boughs.gdshader")
	nature.set_shader_parameter("strokes",ink)
	for i in 5:
		_mesh["stand"+str(i)]=preload("res://scripts/botanical_tree.gd").new().model(i,nature)
	var foliage:=ShaderMaterial.new()
	foliage.shader=preload("res://lighting/lane_sprays.gdshader")
	foliage.set_shader_parameter("strokes",ink)
	_mesh["leaves"]=preload("res://scripts/lane_bowers.gd")._spray(foliage,true)
	var rock := SphereMesh.new()
	rock.radial_segments = 6
	rock.rings = 2
	rock.material = leaves
	_mesh["rock"] = rock
	var grass := SurfaceTool.new()
	grass.begin(Mesh.PRIMITIVE_TRIANGLES)
	for blade in range(5):
		var theta := TAU * float(blade) / 5.0 + float(blade % 3) * 0.2
		var side := Vector3(cos(theta), 0, sin(theta))
		var bend := Vector3(-side.z, 0, side.x)
		var center := (side + bend) * 0.1
		grass.add_vertex(center - side * 0.095)
		grass.add_vertex(center + side * 0.095)
		grass.add_vertex(center + Vector3.UP * (0.75 + float(blade % 4)*0.09) + bend*0.35)
	grass.generate_normals()
	grass.set_material(plane)
	_mesh["grass"] = grass.commit()
	for item in [["stone", gray], ["rail", alloy], ["rust", orange]]:
		var box := BoxMesh.new()
		box.material = item[1]
		_mesh[item[0]] = box

func _material(color: Color) -> StandardMaterial3D:
	var mat := StandardMaterial3D.new()
	mat.albedo_color = color
	mat.roughness = 0.91
	return mat

func _ground(p: Vector3) -> Dictionary:
	var q := PhysicsRayQueryParameters3D.create(Vector3(p.x, 80, p.z), Vector3(p.x, -2, p.z))
	if (p.x < -365.0 and p.z < -24.0 and p.z > -92.0) or (p.x > -286.0 and p.x < -215.0 and p.z < -197.0) or _mountain.contains(p):
		q.exclude = _exclude_from_planting
	return get_world_3d().direct_space_state.intersect_ray(q)

func _pose(p: Vector3, scale_value: Vector3, yaw: float = 0) -> Transform3D:
	return Transform3D((Basis(Vector3.UP, yaw) * Basis.from_scale(scale_value)), p)

func _suppressed(p:Vector3,kind:String)->bool:
	# School trees are logged from the new grade; erase obsolete shoreline
	# scatter only in this pocket. Retain the school, stairs and main street.
	if _banking:return false
	if p.x> -322. and p.x< -151. and p.z> -164. and p.z< -77. and (p.x> -251.6 or p.z> -122.):return true
	# New house lots have their own rooted planting. Cull by oriented footprint,
	# not a rectangular chunk of town or the surrounding farm and wood.
	if p.x> -311. and p.x< -235. and p.z> -13. and p.z<47.:
		var pad:=1.77 if kind=="trunk" else .41
		for lot in preload("res://assets/village/kato_walk.json").data.houses:
			var x:float=p.x-lot[0]
			var z:float=p.z-lot[1]
			var back:float=-(x*lot[3]+z*lot[4])
			if back>=-pad and back<lot[6]+pad and absf(x*lot[4]-z*lot[3])<lot[5]*.5+pad:return true
		if p.x< -302. and p.x> -308. and p.z>19. and p.z<46.:return true
	if _garden and p.x> -56. and p.x< -16. and p.z> -44. and p.z<24.:
		if _walks.cuts(p,1.50):return true
	# The old terrace orchard and tidal boulders predated the marina. Do not
	# let stale toes grow through the concrete, sloping abutments or hulls.
	if p.x>33.27 and p.x<106.37 and p.z< -14. and p.z> -34.65:
		if kind=="rock" or (kind=="trunk" and not _garden):return true
		if p.z> -30.99 or p.x<39.:return true

	if preload("res://scripts/school_approach.gd").covers(p): return true
	# Suppress old random scatter inside relocated high-mountain C07_Hideout, Kamome's Cave/Cove,
	# C05_Shrine front veranda eaves (prevents green bush clipping into Haiden roof!), and LittleShop back interior!
	if p.x > -119.5 and p.x < -98.5 and p.z > 129.0 and p.z < 142.5:
		return true
	if p.x > -294.0 and p.x < -250.0 and p.z > 118.0 and p.z < 164.0:
		return true
	if p.x > -112.5 and p.x < -98.0 and p.z > 192.0 and p.z < 204.5:
		return true
	if p.x > -481.2 and p.x < -473.6 and p.z > -303.4 and p.z < -296.4:
		return true
	# The old shore scatter was baked at the former elevation. Defer to
	# the new site's rooted plants; still consume the legacy RNG stream.
	if _north_pass and p.x > -496.5 and p.x < -449.7 and p.z > -345. and p.z < -277.:
		return true
	if not _north_pass and p.x > -700. and p.x < -407. and p.z < -232.:
		if p.z < -265. or (p.z < -236. and (p.x < -666. or p.x > -436.)) or (p.x > -592. and p.x < -477.):
			return true
	if not _garden and kind in ["trunk","leaves"] and p.x > -55 and p.x < 32 and p.z > -44 and p.z < 16:
		return true
	# Suppress only the final draw calls so later random placements stay stable.
	if p.x > 74.0 and p.x < 107.0 and p.z < 39.0 and p.z > 10.0:
		return true
	if p.x > 30.0 and p.x < 79.0 and p.z > -14.8 and p.z < 17.3:
		return true
	if not _garden and p.x > -65.0 and p.x < 24.0 and p.z > -46.0 and p.z < 35.0:
		for lot in preload("res://assets/village/dock_homes.json").data:
			if absf(p.x-lot[0])<lot[4]*.5+1.15 and absf(p.z-lot[2])<lot[3]*.5+1.15:
				return true
	return false

func _record(kind: String, transform_value: Transform3D, color: Color = Color.WHITE) -> void:
	var p := transform_value.origin
	# Reject a tree as a unit at its root, not branch by branch. Detached
	# crowns and headless sticks are much more visible from high viewpoints.
	if _suppressed(p,kind):return
	if kind in ["grass","rock","leaves"]:
		var radius:=transform_value.basis.get_scale().length()
		if _walks.cuts(p,.22 if kind=="grass" else minf(4.91,.517*radius) if kind=="leaves" else minf(2.88,.465*radius)):return
	# At this stage all scatter RNG values have already been consumed.
	if _skip_steep or (kind == "grass" and _mountain.clear_old_plant(p,false)):
		return
	if kind == "grass" and p.x < -215.0 and INLET.is_paved(p):
		return
	var key := "%s/%d/%d" % [kind, floori(p.x / 32.0), floori(p.z / 32.0)]
	if not _batches.has(key):
		_batches[key] = []
		_colors[key] = []
	_batches[key].append(transform_value)
	_colors[key].append(color)

var planted:=0
var no_room:=0
var clipped_back:=0
var moved:=0
var stones_trimmed:=0
var _roots:Array=[]
var _garden:=false
var _seed:=RandomNumberGenerator.new()

func _grow(p:Vector3,h:float,replanted:bool=false)->void:
	# Sketch a separate crown model for the high and low bank, while retaining
	# the existing footpoints. A tree's branch span shrinks before it is culled.
	if _skip_steep or _suppressed(p,"trunk") or _mountain.clear_old_plant(p,true):return
	var fit:=_walks.headroom(p,h)
	if fit<.51:
		no_room+=1
		return
	var query:=PhysicsRayQueryParameters3D.create(p+Vector3.UP*.92,p-Vector3.UP*1.24)
	var hit:=get_world_3d().direct_space_state.intersect_ray(query)
	if hit.is_empty() or hit.normal.y<.465 or hit.position.y<.145:return
	var name_:=String(hit.collider.name)
	if name_.begins_with("Surf_") or name_.begins_with("Masonry_") or name_.contains("Roof") or name_.contains("Retaining"):return
	p.y=hit.position.y
	fit=minf(fit,_walks.headroom(p,h))
	if fit<.51:
		no_room+=1
		return
	if fit<.993:clipped_back+=1
	var id:=int(absf(7919.*p.x+533.79*p.z+8191.33*h))%5
	if h<2.84:id=4
	var twist:=fposmod(p.z*14.421+p.x*113.827,TAU)
	var span:=h*fit*(.942+.052*sin(p.x*31.638+p.z))
	var key:="stand%d/%d/%d"%[id,floori(p.x/52.),floori(p.z/52.)]
	if not _batches.has(key):
		_batches[key]=[]
		_colors[key]=[]
	_batches[key].append(_pose(p,Vector3(span,h,span*(.94+.06*cos(p.z))),twist))
	_roots.append([p.x,p.y,p.z,span,h])
	planted+=1
	if replanted:moved+=1

func _plant_tree(p:Vector3,h:float)->void:
	_grow(p,h)
	# Advance the old stream identically. Later civic props should not jump
	# to a different lot just because these trees now have a better model.
	_rng.randf_range(-.36,.36)
	_rng.randf_range(-.34,.34)
	var n:=_rng.randi_range(6,8)
	_rng.randf_range(.225,.275)
	for j in range(n):
		for k in 8:_rng.randf()

func _read_line(raw: Variant) -> PackedVector3Array:
	var path := PackedVector3Array()
	if not raw is Array:
		return path
	for item in raw:
		if item is Array and item.size() == 3:
			path.append(Vector3(item[0], item[1], item[2]))
	return path

func _load_paths() -> bool:
	if not FileAccess.file_exists(GRADE_CONTRACT):
		return false
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(GRADE_CONTRACT))
	if not parsed is Dictionary:
		return false
	var lines := [parsed.ring_centerline_xyz, parsed.lighthouse_spur_xyz, parsed.port_connector_xyz]
	lines.append_array(parsed.trails.values())
	for line in lines:
		var path := _read_line(line)
		if path.size() < 2:
			return false
		_paths.append(path)
		for i in range(1,path.size()):
			var a := Vector2(path[i-1].x,path[i-1].z)
			var b := Vector2(path[i].x,path[i].z)
			var cell := Vector2i((a / 12.0).floor())
			if not _road_cells.has(cell):
				_road_cells[cell] = []
			_road_cells[cell].append([a,b])
	return true

func _port_and_junction_clear(p: Vector3, clearance: float) -> bool:
	var q := Vector2(p.x, p.z)
	if p.z>175 and p.x>-143:
		if p.z>284 and p.x>-65: return false
		if p.z>188 and p.z<219 and p.x< -87: return false
		if p.z>204 and absf(p.x-(-102.0+.285*(p.z-210)))<7: return false
	for pond in preload("res://assets/village/groves.json").data.pools:
		var local := (q - Vector2(pond[0], pond[1])).rotated(-pond[4])
		local.y += .75*sin(local.x*.27)
		if (local / Vector2(pond[2],pond[3])).length() < 1.33:
			return false
	if preload("res://scripts/village.gd").inside_lot(q):
		return false
	if p.x > 12.0 and absf(p.z - 5.0) < 16.0:
		return false
	if q.distance_to(Vector2(PORT_GATE.x, PORT_GATE.z)) < clearance:
		return false
	if q.distance_to(Vector2(LIGHTHOUSE_TURN.x,LIGHTHOUSE_TURN.z)) < clearance:
		return false
	if q.distance_to(Vector2(-329,44)) < 9.3 or q.distance_to(Vector2(-66,322)) < 11.0:
		return false
	return true

func _place_road_details() -> void:
	# Small concrete bollards only on downward shoulders. They are visual
	# markers rather than a continuous rail that could cross a fork.
	var traveled := 0.0
	var next_post := 5.0
	var ring := _paths[0]
	for i in range(0, ring.size() - 1):
		var a := ring[i]
		var b := ring[i + 1]
		var t := b - a
		t.y = 0.0
		if t.length_squared() < 0.001:
			continue
		var length := t.length()
		if traveled + length < next_post:
			traveled += length
			continue
		var center := a.lerp(b, clampf((next_post - traveled) / length, 0.0, 1.0))
		traveled += length
		next_post += 6.5
		if not _port_and_junction_clear(center, 9.0):
			continue
		var normal := Vector3(-t.z,0,t.x).normalized()
		for side: float in [-1.0,1.0]:
			var marker: Vector3 = center + normal * side * 4.4
			var lip := _ground(marker)
			var outside := _ground(center + normal * side * 6.2)
			if lip.is_empty() or outside.is_empty() or lip.position.y < 1.4:
				continue
			if absf(lip.position.y - center.y) > 1.65 or lip.position.y - outside.position.y < 0.55:
				continue
			var foot: Vector3 = lip.position
			var angle := atan2(t.x,t.z)
			_record("stone",_pose(foot+Vector3.UP*0.25, Vector3(0.19,0.53,0.17),angle))
			_record("rail",_pose(foot+Vector3.UP*0.48, Vector3(0.195,0.065,0.18),angle))
			break

func _place_hill_plants() -> void:
	var trees: Array[Vector3] = []
	# Use a distance clock instead of one cluster per control point; the
	# sample density around a bend cannot accidentally increase decor budget.
	for line in _paths:
		var traveled := 0.0
		var next_cluster := 0.6
		for i in range(line.size() - 1):
			var a := line[i]
			var b := line[i+1]
			var t := b-a
			t.y = 0.0
			var length := t.length()
			if length < 0.025:
				continue
			var normal := Vector3(-t.z,0,t.x).normalized()
			if traveled+length < next_cluster:
				traveled += length
				continue
			var center := a.lerp(b,clampf((next_cluster-traveled)/length,0.0,1.0))
			traveled += length
			next_cluster += 5.5
			for j in range(4):
				var side := -1.0 if j % 2 == 0 else 1.0
				var off := _rng.randf_range(3.45,16.75)
				var test := center + t.normalized()*_rng.randf_range(-1.8,1.8) + normal*side*off
				if not _port_and_junction_clear(test, 4.8) or _near_route(test,4.65):
					continue
				var hit := _ground(test)
				var valid: bool = not hit.is_empty() and hit.position.y >= 1.35 and hit.normal.y >= 0.50
				var pos: Vector3 = hit.position if not hit.is_empty() else test
				var spacing := pos
				var site := Vector2i(roundi(test.x*32.0),roundi(test.z*32.0))
				if _old_contacts.has(site):
					var before: Variant = _old_contacts[site]
					if before == null:
						continue
					spacing.y = before
					# A new cliff can reject a plant, not re-seed the whole island.
					_skip_steep = not valid
				elif not valid:
					continue
				if j == 0 and trees.size() < 115 and off > 8.1 and _port_and_junction_clear(pos,8.5) and not _near_route(pos,7.5):
					var can_plant := true
					for planted in trees:
						if planted.distance_squared_to(spacing) < 21.0:
							can_plant = false
							break
					if can_plant:
						trees.append(spacing)
						_plant_tree(pos-Vector3.UP*0.13, _rng.randf_range(3.3,6.5))
				var scale_value := _rng.randf_range(0.19,0.55)
				var grass_color := Color.from_hsv(_rng.randf_range(0.19,0.28), _rng.randf_range(0.45,0.68), _rng.randf_range(0.34,0.52))
				var pose := _pose(pos,Vector3(scale_value*1.75,scale_value,scale_value*1.75),_rng.randf_range(-PI,PI))
				if _old_contacts.has(site) and valid:
					pose.basis = Basis(Quaternion(Vector3.UP,hit.normal)) * pose.basis
				# A single tuft on the east courtyard apron brushed the right
				# shin. Root the tuft as before; let it grow as low cover.
				if Vector2(pos.x,pos.z).distance_squared_to(Vector2(-1.,-10.59))<.49:
					pose.basis=pose.basis.scaled(Vector3(.65,.23,.65))
				_record("grass",pose,grass_color)
				_skip_steep = false

func _place_woodland_skirts() -> void:
	# Batched crowns use the same exclusion corridors as the baked relief.
	var data: Dictionary = preload("res://assets/village/groves.json").data
	for row in data.trees:
		var p := Vector3(row[0],row[1],row[2])
		var h := float(row[3])
		if p.x> -365. or not INLET.is_court(p):
			_grow(p,h)
		for k in 11:_rng.randf()
	for row in data.rocks:
		var p := Vector3(row[0],row[1],row[2])
		var r := float(row[3])
		var basis := Basis.from_euler(Vector3(.27,p.x,.34)) * Basis.from_scale(Vector3(r*1.38,r*1.34,r))
		# Keep the original random stream, but not the two generic rocks
		# that would poke through the sculpted C01 granite passage.
		var tint := Color.from_hsv(.098,.13,_rng.randf_range(.42,.68))
		if p.x == 132.0 and (p.z == 54.0 or p.z == 60.0):
			continue
		if p.z>297. and p.x> -87.:continue
		if p.x>33.27 and p.x<106.37 and p.z< -14. and p.z> -34.65:
			stones_trimmed+=1
			continue
		if Vector2(p.x,p.z) in INLET.BURIED or _mountain.clear_old_plant(p,true):
			continue
		_record("rock", Transform3D(basis,p),tint)

# Free-form oak and heath fringes close the gaps below exposed crowns.
# Only regraded soil is seeded. Reuse existing MultiMeshes, no new blockers,
# no per-frame raycasts and no writes to the classic random generator.
func _place_foothills() -> void:
	for row in FOOTHILLS.data.copses:
		var p := Vector3(row[0], row[1], row[2])
		var h := float(row[3])
		if _walks.cuts(p,minf(2.3,.31+h*.48)):continue
		var yaw := float(row[4])
		var sun := float(row[5])
		var radial := Vector3(cos(yaw),0,sin(yaw))
		var other := Vector3(-radial.z,0,radial.x)
		var hue := .275 + .026*sin(p.x*.087+p.z*.068)
		if h > 3.0:
			_grow(p,h)
		else:
			var core := p + Vector3.UP*h*.27
			_record("leaves",_pose(core,Vector3(1.94,1.24,1.48)*h,yaw),Color.from_hsv(hue+.029,.52,.31+sun*.071))
			_record("leaves",_pose(core+Vector3.UP*h*.27+radial*h*.38,Vector3(1.39,.84,1.13)*h,yaw+.12),Color.from_hsv(hue-.027,.59,.42+sun*.102))

	# Along the school road, ivy and heath form short, broken shelves.
	# All three lobes overlap at the root, including across a steep bank.
	for row in FOOTHILLS.data.banks:
		var p := Vector3(row[0],row[1],row[2])
		var r := float(row[3])
		var yaw := float(row[4])
		var light := float(row[5])
		var across := Vector3(cos(yaw),0,-sin(yaw))
		var inward := Vector3(sin(yaw),0,cos(yaw))
		var hue := .279+.026*sin(.18*p.x-.11*p.z)
		var core := p + Vector3.UP * (.15*r)
		_record("leaves",_pose(core,Vector3(2.42,1.41,1.56)*r,yaw),Color.from_hsv(hue+.018,.54,.33+light*.088))
		var limb := core + (.49*across-.22*inward+.30*Vector3.UP)*r
		_record("leaves",_pose(limb,Vector3(1.57,.93,1.38)*r,yaw+.41),Color.from_hsv(hue-.033,.57,.40+light*.14))
		limb = core + (-.54*across-.17*inward+.21*Vector3.UP)*r
		_record("leaves",_pose(limb,Vector3(1.32,.76,.99)*r,yaw-.35),Color.from_hsv(hue-.047,.60,.478+light*.119))

func _near_route(p: Vector3, clearance: float) -> bool:
	var q := Vector2(p.x,p.z)
	var cell := Vector2i((q / 12.0).floor())
	for x in range(-1,2):
		for z in range(-1,2):
			for pair in _road_cells.get(cell+Vector2i(x,z),[]):
				if Geometry2D.get_closest_point_to_segment(q,pair[0],pair[1]).distance_squared_to(q) < clearance*clearance:
					return true
	return false

func _flush() -> void:
	for key in _batches:
		var kind: String = key.split("/")[0]
		var batch := MultiMesh.new()
		batch.transform_format = MultiMesh.TRANSFORM_3D
		batch.use_colors = kind in ["grass", "rock"]
		batch.mesh = _mesh[kind]
		batch.instance_count = _batches[key].size()
		for i in range(batch.instance_count):
			batch.set_instance_transform(i, _batches[key][i])
			if batch.use_colors:
				batch.set_instance_color(i, _colors[key][i])
		var node := MultiMeshInstance3D.new()
		node.name = key.replace("/", "_")
		node.multimesh = batch
		if kind == "grass" or kind == "cable" or kind == "leaves":
			node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(node)
	print("PORT4_ROADSIDE_READY batches=%s" % _batches.size())
	print("CANOPY_ROOTS rooted=",planted," span_trimmed=",clipped_back," clearance_reject=",no_room," moved=",moved," retired_berth_rocks=",stones_trimmed)

# Local soil contact mask on the steep civic-road cutting. 50 KiB, once at
# startup. No new geometry, no decals, no extra render passes or ray casts.
func _finish_civic_bank() -> void:
	var soil := get_node_or_null("../../IslandTerrain/IslandGround") as MeshInstance3D
	if soil == null:
		return
	var mask := Image.create(352,112,false,Image.FORMAT_R8)
	for row in preload("res://assets/village/groves.json").data.trees:
		if row[0] < -172. or row[0] > 4. or row[2] < 74. or row[2] > 124.:
			continue
		_brush_foot(mask,row,float(row[3])*.37)
	for row in FOOTHILLS.data.banks:
		if row[2] > 74.:
			_brush_foot(mask,row,float(row[3])*1.78)
	mask.generate_mipmaps()
	var finish := ShaderMaterial.new()
	finish.shader = preload("res://lighting/civic_bank.gdshader")
	finish.set_shader_parameter("root_shade",ImageTexture.create_from_image(mask))
	var litter:=Image.create_from_data(256,256,false,Image.FORMAT_R8,FileAccess.get_file_as_bytes("res://assets/village/cape_litter.dat"))
	litter.generate_mipmaps()
	finish.set_shader_parameter("litter",ImageTexture.create_from_image(litter))
	# One metre texels at island scale. A soft contact from each ACTUAL root,
	# never a shadow left behind after the old tree has been moved.
	var ground:=Image.create(1024,800,false,Image.FORMAT_R8)
	for row in _roots:
		var p:=Vector2(row[0]+823.5,row[2]+387.5)
		var r:=maxf(1.28,float(row[3])*.572)
		for j in range(maxi(0,floori(p.y-r)),mini(800,ceili(p.y+r))):
			for i in range(maxi(0,floori(p.x-r)),mini(1024,ceili(p.x+r))):
				var k:=1.-p.distance_squared_to(Vector2(i,j))/(r*r)
				if k>0 and k>ground.get_pixel(i,j).r:
					ground.set_pixel(i,j,Color(k,0,0))
	ground.generate_mipmaps()
	finish.set_shader_parameter("rootfall",ImageTexture.create_from_image(ground))
	soil.material_override = finish

func _brush_foot(mask: Image,row: Array,r: float) -> void:
	var p := Vector2(float(row[0])+172.,float(row[2])-72.)*2.0-Vector2(.5,.5)
	r *= 2.
	for y in range(maxi(0,floori(p.y-r)),mini(mask.get_height(),ceili(p.y+r)+1)):
		for x in range(maxi(0,floori(p.x-r)),mini(mask.get_width(),ceili(p.x+r)+1)):
			var k := 1.-p.distance_squared_to(Vector2(x,y))/(r*r)
			if k>0 and k>mask.get_pixel(x,y).r:
				mask.set_pixel(x,y,Color(k,0,0))

func _terrace_gardens()->void:
	_garden=true
	var spots:=[Vector2(48.13,-32.04),Vector2(50.13,-34.04),Vector2(52.57,-36.95),
		Vector2(55.19,-37.76),Vector2(59.13,-39.01),Vector2(62.78,-39.57)]
	var n:=0
	for row in preload("res://assets/village/dock_trees.json").data:
		var p:=Vector3(row[0],row[1],row[2])
		if p.x>34. and p.x<110. and p.z> -42. and p.z< -11.:
			var site:Vector2=spots[n]
			n+=1
			var q:=_ground(Vector3(site.x,0.,site.y))
			if not q.is_empty():_grow(q.position,row[3],true)
			continue
		_grow(p,row[3])
	_garden=false

func _accents()->void:
	for row in preload("res://assets/village/cape_sprays.json").data:
		var p:=Vector3(row[0],row[1],row[2])
		var h:=float(row[4])
		var w:=float(row[3])
		var span:=Vector3(2.*w,2.*h,2.*row[5])
		if _walks.cuts(p,maxf(w,float(row[5]))*1.16) and p.y-1.14*h<7.99:continue
		var key:="leaves/%d/%d"%[floori(p.x/32.),floori(p.z/32.)]
		if not _batches.has(key):
			_batches[key]=[]
			_colors[key]=[]
		_batches[key].append(_pose(p,span,p.x*.52+p.z*2.12))
	var groups:=[
		[38.56,-29.04,2.25,2.31,10],[42.51,-33.64,2.45,1.71,16],
		[47.74,-33.94,2.15,1.78,16],[49.73,-35.78,1.75,1.44,12],
		[53.13,-36.13,2.12,1.13,8],[56.45,-38.11,2.32,1.91,18],
		[68.29,-39.71,2.11,1.83,17],[70.81,-39.42,2.37,1.73,13],
		[75.47,-38.89,1.53,1.26,7],[89.14,-39.67,2.81,1.92,16],
		[93.54,-38.01,1.71,1.57,11],[97.24,-39.07,3.15,1.56,12],
		[-98.61,286.95,1.13,1.32,9],[-94.12,290.18,1.85,1.16,8],
		[-99.37,295.58,1.91,1.23,11],[-103.17,291.14,1.48,1.51,9],
		[-106.33,298.76,1.91,1.73,9],[-110.58,295.68,1.75,1.32,8],
		[-57.55,301.01,1.59,1.28,12],[-57.67,305.14,1.68,1.54,12],
		[-62.54,302.11,2.76,2.44,15],[-69.54,300.17,1.95,1.71,14],
		[-61.51,311.08,1.18,1.24,7],[-75.78,313.97,2.4,1.52,10]]
	_seed.seed=714205
	for g in groups:
		for j in int(g[4]):
			var a:=Vector3(g[0]+g[2]*_seed.randf_range(-1.,1.),0.,g[1]+.733*g[2]*_seed.randf_range(-1.,1.))
			var w:float=g[3]*_seed.randf_range(.54,1.22)
			if _walks.cuts(a,w*.63):continue
			var hit:=_ground(a)
			if hit.is_empty() or hit.position.y<.413 or hit.normal.y<.55:continue
			var base:Vector3=hit.position
			if absf(base.y-4.)>4.16:continue
			var h:=w*_seed.randf_range(.54,.953)
			_record("leaves",_pose(base+Vector3.UP*h*.32,Vector3(w,h,.98*w),_seed.randf_range(-PI,PI)))

func _north_banks() -> void:
	var landscaping: Dictionary=preload("res://assets/village/lane_plants.json").data
	for plant in landscaping.trees:
		_plant_tree(Vector3(plant[0],plant[1],plant[2]),plant[3])
	for row in landscaping.shrubs:
		var p:=Vector3(row[0],row[1],row[2])
		var size:float=row[3]
		var hue:=_rng.randf_range(.217,.31)
		var twist:=_rng.randf_range(-PI,PI)
		var tint:=_rng.randf_range(.31,.47)
		for j in 4:
			var dir:=twist+float(j)*2.094
			var r:=Vector3(cos(dir),0.,sin(dir))*.18
			var m:=Vector3(.95,.72,.85)
			var color:=Color.from_hsv(hue+.014*j,.54,tint+.018*j)
			if j==3:
				r=Vector3(0.,.26,0.)
				m*=.79
			var core:=p+(Vector3.UP*.24+r)*size
			_record("leaves",_pose(core,m*size,dir),color)
	for row in landscaping.grass:
		var p:=Vector3(row[0],row[1],row[2])
		var a:=_rng.randf_range(-PI,PI)
		var color:=Color.from_hsv(_rng.randf_range(.181,.285),.56,_rng.randf_range(.31,.52))
		_record("grass",_pose(p,Vector3(1.75,1.18,1.75)*float(row[3]),a),color)
	for row in landscaping.rocks:
		var p:=Vector3(row[0],row[1],row[2])
		var a:=_rng.randf_range(-PI,PI)
		var tint:=Color.from_hsv(.134,.127,_rng.randf_range(.32,.49))
		_record("rock",_pose(p,Vector3(.87,.61,.73)*float(row[3]),a),tint)
