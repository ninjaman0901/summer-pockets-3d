extends "res://tests/verify_round_island_walk.gd"
## The live scene is authoritative. Save actual resolved MM transforms and
## high-detail foliage triangles to a private scratch file for forest_scan.cc.
## Also check retained stone, shore and the three lateral floor tracks in-game.
var space:PhysicsDirectSpaceState3D
var encounter:FileAccess
var serial:FileAccess
var inventory:FileAccess
var routes:=0
var points:=0
var missing:=0
var batches:=0
var trees:=0
var imprecise:=0
var native_fail:=0
var floor_blocked:=0
var problems:={}
var is_base:=false
var recovered:=0
var area:PhysicsShapeQueryParameters3D

func _sample_path(label:String,raw:Array,half_width:float)->void:
	var line:=_positions(raw)
	var lateral:=minf(.82,half_width*.662)
	var pack:=PackedFloat32Array()
	var n:=0
	var miss:=0
	for i in range(1,line.size()):
		var a:=line[i-1]
		var b:=line[i]
		var f:=Vector3(b.x-a.x,0.,b.z-a.z)
		if f.length_squared()<.0001:continue
		var k:=maxi(1,ceili(f.length()/.34))
		var cross:=Vector3(-f.z,0.,f.x).normalized()
		for j in range(0 if i==1 else 1,k+1):
			var centre:=a.lerp(b,float(j)/k)
			for offset in [-1,0,1]:
				var p:Vector3=centre+cross*lateral*float(offset)
				var ray:=PhysicsRayQueryParameters3D.create(p+Vector3.UP*.515,p-Vector3.UP*.594,1,[player.get_rid()])
				var live:=space.intersect_ray(ray)
				if live.is_empty():
					# Preserve this sample during optical testing even where an
					# old hint Y is stale. Physical support is checked separately.
					miss+=1
					if miss<3:print("HINT ",label," ",p)
					var fallback:=space.intersect_ray(PhysicsRayQueryParameters3D.create(p+Vector3.UP*3.88,p-Vector3.UP*3.88,1,[player.get_rid()]))
					if not fallback.is_empty():
						p=fallback.position
						recovered+=1
				else:p=live.position
				pack.append(p.x);pack.append(p.y);pack.append(p.z);pack.append(float(offset))
				n+=1
				area.transform=Transform3D(Basis.IDENTITY,p+Vector3.UP*1.013)
				for contact in space.intersect_shape(area,6):
					var source:=String(contact.collider.get_path())
					if encounter:encounter.store_line("%s\t%s\t%s\t%s"%[source,label,offset,p])
					if source.contains("Canopy") or source.contains("Trunk") or source.contains("Tree") or source.contains("Bark") or source.contains("Woody") or source.contains("BayLeaves") or source.contains("Forest") or source.contains("Masonry"):
						if floor_blocked<10:print("BODY ",source," at ",p," ",label," ",offset)
						floor_blocked+=1
	if serial:
		serial.store_pascal_string(label)
		serial.store_32(n)
		serial.store_buffer(pack.to_byte_array())
	routes+=1
	points+=n
	missing+=miss
	print("FOOTPRINT ",label," n=",n," old_hint_miss=",miss," lateral=",lateral)

func _triangle(name_:String,a:Mesh,t:PackedFloat32Array)->void:
	for i in a.get_surface_count():
		if a is ArrayMesh and a.surface_get_primitive_type(i)!=Mesh.PRIMITIVE_TRIANGLES:continue
		var arrays:=a.surface_get_arrays(i)
		var vertices:PackedVector3Array=arrays[Mesh.ARRAY_VERTEX]
		if not vertices.size():continue
		var indices:=PackedInt32Array()
		if arrays[Mesh.ARRAY_INDEX]!=null:indices=arrays[Mesh.ARRAY_INDEX]
		if indices.size()==0:
			for j in vertices.size():indices.append(j)
		serial.store_pascal_string(name_)
		serial.store_32(vertices.size())
		serial.store_32(indices.size())
		serial.store_32(t.size()/12)
		serial.store_buffer(vertices.to_byte_array())
		serial.store_buffer(indices.to_byte_array())
		serial.store_buffer(t.to_byte_array())
		batches+=1
func _tr(transform_:Transform3D)->PackedFloat32Array:
	var v:=transform_.basis
	return PackedFloat32Array([v.x.x,v.x.y,v.x.z,v.y.x,v.y.y,v.y.z,v.z.x,v.z.y,v.z.z,transform_.origin.x,transform_.origin.y,transform_.origin.z])
func _plant_mesh(key:String)->bool:
	var name_:=key.to_lower()
	if name_.ends_with("street") or name_.contains("gateleaf") or name_.contains("bankcrown") or name_.contains("waitingcanopy") or name_ in ["forestpass","b03wood","crown","crownblock","engawacanopy"]:return false
	if name_ in ["gardens","garden","climbers","windbreak","splitstone","plant","planters","b03green","saltmyrtle","cypress","littoralscrub","shorelaurel","shoredaisies","iris_clumps","reed","reed_clusters","seabindweed","shopivy","summerpetals","thorn","willow","bamboo"]:return true
	for a in ["willowwood","oldfork","brush |","keeperplantings","grove","bark","spray","leaf","timber_tree","bough","cedar","oak","stone_cape","hedge","pine_","woodland","trunk","thicket","frond","branch","canopy","twig","crown","leaves","grass","foliage","stand","bush","ginkgo","forest","shrub","mossstone","trailwood","sedge","grassplot","stone_wharfwest","stone_northbay","stone_culvert","stone_outlook","stone_shopcut","stone_pierout"]:
		if name_.contains(a):return true
	return false
func _all_models(island:Node)->void:
	for it in island.find_children("*","MultiMeshInstance3D",true,false):
		var host:=it as MultiMeshInstance3D
		var mm:=host.multimesh
		if not mm or not mm.mesh or not host.is_visible_in_tree():continue
		var key:=String(host.name)
		if not _plant_mesh(key) and not key.begins_with("Bower_") and not key.begins_with("Seawall_") and not key.begins_with("rock_"):continue
		var buf:=PackedFloat32Array()
		var count:=mm.instance_count if mm.visible_instance_count<0 else mm.visible_instance_count
		for n in count:
			var tr:=host.global_transform*mm.get_instance_transform(n)
			buf.append_array(_tr(tr))
			if key.begins_with("stand"):
				trees+=1
				var ray:=PhysicsRayQueryParameters3D.create(tr.origin+Vector3.UP*.115,tr.origin-Vector3.UP*.115,1,[player.get_rid()])
				var hit:=space.intersect_ray(ray)
				if hit.is_empty() or absf(hit.position.y-tr.origin.y)>.025:
					if imprecise<8:print("FLOAT ",key," ",tr.origin)
					imprecise+=1
		if serial:_triangle(key,mm.mesh,buf)
	for it in island.find_children("*","MeshInstance3D",true,false):
		var mesh:=it as MeshInstance3D
		if not mesh.mesh or not mesh.is_visible_in_tree():continue
		var name_:=String(mesh.name)
		var key:=String(mesh.get_parent().name)+"/"+name_
		if inventory:inventory.store_line(key)
		if serial and _plant_mesh(name_):_triangle(key,mesh.mesh,_tr(mesh.global_transform))
	if serial:serial.store_pascal_string("")
func _marina(legs:Array)->void:
	var toward:=PackedVector3Array()
	for leg in legs:
		if leg.key!="culvert":continue
		var line:=_positions(leg.points)
		for i in range(1,line.size()-1):
			if line[i].x<43. or line[i].x>105. or line[i].z< -38.:continue
			var tangent:=line[i+1]-line[i-1]
			var n:=Vector3(-tangent.z,0.,tangent.x).normalized()
			toward.append(line[i]-n*leg.width*.5)
	var miss:=0
	var n:=0
	var worst:=0.
	for j in 17:
		for offset in [-1.16,-.64,0.,.64,1.16]:
			var xx:float=55.+j*2.52+offset
			var z:float=-27.94-.706*(xx-55.)/2.52+.412 if j<7 else -31.225
			var h:=4.296 if j<7 else 2.782
			var seam:=Vector3.ZERO
			for i in range(1,toward.size()):
				if toward[i-1].x>=xx and toward[i].x<xx:
					seam=toward[i-1].lerp(toward[i],inverse_lerp(toward[i-1].x,toward[i].x,xx))
					break
			if seam==Vector3.ZERO:
				miss+=1
				continue
			seam.y-=.161
			for s in range(1,12):
				var p:=seam.lerp(Vector3(xx,h,z),s/12.)
				var q:=PhysicsRayQueryParameters3D.create(p+Vector3.UP*.39,p-Vector3.UP*.39,1,[player.get_rid()])
				var hit:=space.intersect_ray(q)
				n+=1
				if hit.is_empty() or not String(hit.collider.get_path()).contains("Masonry_Berth"):
					if miss<8:print("MARINA MISS ",j," ",p," ",hit.get("collider"))
					miss+=1
				else:worst=maxf(worst,absf(p.y-hit.position.y))
	_expect(n==935 and miss==0 and worst<.05,"17 wall backs at five transverse offsets / 11 depths; rays=%d missed=%d peak_fit=%.4f"%[n,miss,worst])

func _run()->void:
	if DisplayServer.get_name()=="headless":
		push_error("A real renderer is required to read live MultiMesh transforms.")
		quit(2)
		return
	node_added.connect(func(n:Node):
		if n.name=="Player" and n is CharacterBody3D:n.set("capture_mouse_on_start",false))
	var island:=preload("res://scenes/main_island.tscn").instantiate()
	root.add_child(island)
	await _wait(38)
	player=island.get_node("Player")
	space=player.get_world_3d().direct_space_state
	var scratch:=OS.get_environment("FOREST_SCAN")
	if scratch.is_absolute_path():
		encounter=FileAccess.open(scratch+".contacts",FileAccess.WRITE)
		serial=FileAccess.open(scratch+".mesh",FileAccess.WRITE)
		inventory=FileAccess.open(scratch+".inventory",FileAccess.WRITE)
	is_base=not island.has_node("Landmarks/CapeForest")
	area=PhysicsShapeQueryParameters3D.new()
	area.exclude=[player.get_rid()]
	area.collision_mask=1
	var capsule:=CapsuleShape3D.new()
	capsule.radius=.29
	capsule.height=1.61
	area.shape=capsule
	var roads:Dictionary=preload("res://assets/village/coast_walk.json").data
	var data:Dictionary=preload("res://assets/village/terrain_contract.json").data
	var widths:Dictionary=preload("res://assets/village/footways.json").data
	_sample_path("IslandRingRoad",data.ring_centerline_xyz,1.76)
	_sample_path("HeadlandFootpath",data.lighthouse_spur_xyz,1.355)
	_sample_path("PortRingConnector",data.port_connector_xyz,1.93)
	var lots:Array=preload("res://assets/village/harbor.json").data.lanes
	for j in lots.size():
		var line:Array=[]
		for pos in lots[j]:line.append([pos[0],pos[2],pos[1]])
		_sample_path("port/row"+str(j),line,1.09)
	_sample_path("port/gangway",[[61.,2.,-12.6],[61.,1.5,-16.],[61.,.78,-20.30]],1.)
	_sample_path("port/slips",[[58.08,.78,-20.3],[74.,.78,-20.3],[100.,.78,-21.1],[103.7,.78,-20.3]],1.)
	_sample_path("port/behind",[[61.,2.,-12.6],[46.,2.,-12.6],[36.4,2.,-12.04],[36.4,2.,-4.93],[36.4,2.,5.]],1.18)
	_sample_path("port/east_yard",[[-2.,8.,-6.],[-2.12,8.5,-10.82],[-2.13,8.38,-12.71]],1.16)
	for k in data.trails:
		_sample_path(k,data.trails[k],.5*float(widths.get(k,data.road_widths_m[k])))
	for route in roads.loop+roads.spurs:_sample_path("coast/"+route.key,route.points,route.width*.5)
	for ways in [preload("res://assets/village/lane_walk.json").data,preload("res://assets/village/shop_route.json").data]:
		for k in ways.routes:_sample_path("village/"+k,ways.routes[k],1.32)
	_sample_path("school",preload("res://assets/village/school_grade.json").data.route,1.54)
	_sample_path("mountain",preload("res://assets/village/mountain_route.json").data.centerline,1.66)
	if serial:serial.store_pascal_string("")
	_all_models(island)
	if serial:
		encounter.close()
		serial.close()
		inventory.close()
	if not is_base:
		_marina(roads.loop)
		var cape:=island.get_node("Landmarks/C05_Shrine")
		var intact:=true
		for key in ["BayBark","UpperRail","RolledEdge","WhiteReturn","SeaRetainer","AjiCoping","Foundation"]:
			var part:=cape.find_child(key,true,false) as MeshInstance3D
			if not part or not part.is_visible_in_tree():intact=false
		_expect(intact,"original short turn rail, keeper, lip and tree framework kept")
		_expect(trees>3500 and imprecise==0,"live rooted trees=%d unseated=%d"%[trees,imprecise])
		_expect(missing==recovered,"old hint heights recovered on imported surfaces=%d/%d"%[recovered,missing])
		_expect(floor_blocked==0 and routes>=55,"full-width trunk and revetment physical intrusions=%d"%floor_blocked)
	print("FOREST_FIT ",passes,"/",checks," roads=",routes," probes=",points," legacy_height_misses=",missing," resolved=",recovered," bodies=",floor_blocked," triangle_batches=",batches," old=",is_base)
	quit(0 if checks==passes else 1)
