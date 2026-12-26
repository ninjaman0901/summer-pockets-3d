extends SceneTree

var ground_space: PhysicsDirectSpaceState3D
var count=0
var failed: Array[String]=[]
var max_path_delta:=0.0
var max_slope:=0.0
var highest_water_bed:=-100.0

func _initialize() -> void:
	run.call_deferred()

func ray(p: Vector3) -> Dictionary:
	return ground_space.intersect_ray(PhysicsRayQueryParameters3D.create(p+Vector3.UP*45.0,p+Vector3.DOWN*12.0))

func test_path(rows: Array, tag: String) -> void:
	for row in rows:
		var p:=Vector3(row[0],row[1],row[2])
		var hit=ray(p)
		count+=1
		if hit.is_empty():
			failed.append("%s missing at %s" % [tag,p])
			continue
		var delta: float=absf(hit.position.y-p.y)
		var grade:=rad_to_deg(Vector3.UP.angle_to(hit.normal))
		max_slope=maxf(max_slope,grade)
		max_path_delta=maxf(max_path_delta,delta)
		if delta>.19 or grade>40 or hit.position.y<1.0:
			failed.append("%s elevation %.3f grade %.2f at %s" % [tag,delta,grade,p])

func run() -> void:
	var base := "res://assets/terrain/" if ResourceLoader.exists("res://assets/terrain/island_blockout.glb") else "res://"
	var terrain_path := base+"island_blockout.glb" if "--p0" in OS.get_cmdline_user_args() else "res://assets/village/ground.glb"
	var scene: PackedScene=load(terrain_path)
	var world:=Node3D.new()
	root.add_child(world)
	world.add_child(scene.instantiate())
	await physics_frame
	await physics_frame
	ground_space=world.get_world_3d().direct_space_state
	var c=JSON.parse_string(FileAccess.get_file_as_string(terrain_path.get_base_dir()+"/terrain_contract.json"))
	for key in ["ring_centerline_xyz","lighthouse_spur_xyz","port_connector_xyz"]:
		test_path(c[key],key)
	count+=3
	var ring=c.ring_centerline_xyz
	var start: Array=ring[0]
	var close: Array=ring[-1]
	if start!=close: failed.append("ring not closed")
	var legacy := "--p0" in OS.get_cmdline_user_args()
	if legacy:
		if c.ring_length_xz_m<350 or c.ring_length_xz_m>470: failed.append("wrong ring length")
		if c.lighthouse_spur_length_xz_m>45: failed.append("spur too long or incorrect")
	else:
		if c.ring_length_xz_m<1100 or c.ring_length_xz_m>1300: failed.append("lowland route length")
		if c.lighthouse_spur_length_xz_m<370 or c.lighthouse_spur_length_xz_m>440: failed.append("cape approach length")
	for x in [44.0,46.,48.,50.,52.,54.,57.15]:
		for z in [-4.9,-4.1,-3.,-2.,-.9,-.1]:
			var h:=ray(Vector3(x,-.7,z))
			count+=1
			if not h.is_empty():
				highest_water_bed=maxf(highest_water_bed,h.position.y)
				if h.position.y>-2.18:
					failed.append("ferry basin raised at %s" % h.position)
	for i in range(112):
		var xx:=20.0-.2*i
		var yy:float=c.stair_axis_x_y[-1][1]
		for j in range(c.stair_axis_x_y.size()-1):
			var a: Array=c.stair_axis_x_y[j]
			var b: Array=c.stair_axis_x_y[j+1]
			if xx>=b[0]:
				yy=lerpf(a[1],b[1],clampf((a[0]-xx)/(a[0]-b[0]),0,1))
				break
		for zz in [3.2,5.,6.8]:
			var h:=ray(Vector3(xx,yy,zz)); count+=1
			if h.is_empty() or absf(h.position.y-yy)>.060:
				failed.append("stair y %.3f at %s %s vs hit %s" % [yy,xx,zz,h])
	for xx in [21.3,23.0,26.,28.0,31.25,32.0]:
		for zz in [8.25,9.5,11.,12.89,13.2]:
			var h:=ray(Vector3(xx,2,zz)); count+=1
			if h.is_empty() or absf(h.position.y-2.)>.045:
				failed.append("dry waiting court damaged at %s %s: %s" % [xx,zz,h])
	for xx in [24,26,28,30,32]:
		for zz in [56,60,64,68,72]:
			var h:=ray(Vector3(xx,2,zz)); count+=1
			if h.is_empty() or h.position.y<.18:
				failed.append("abandoned south interior is still flooded near %s %s" % [xx,zz])
	var pads := [Vector3(-16,7.6,20),Vector3(-21,7.6,19),Vector3(29,16.5,-54),Vector3(34,16.5,-59)] if legacy else [Vector3(-329,4.2,44),Vector3(-334,4.2,43),Vector3(-66,4.5,322),Vector3(-61,4.5,317)]
	for p in pads:
		var h:=ray(p);count+=1
		if h.is_empty() or absf(h.position.y-p.y)>.030: failed.append("old landmark pad changed %s" % p)
	# Previous ferry court returns to terrain, no synthetic geometry remains.
	var rigid_names=[]
	for node in world.find_children("Arrival*", "", true, false): rigid_names.append(node.name)
	count+=1
	if rigid_names.size()>2: failed.append("unexpected duplicate arrival assets %s" % [rigid_names])
	print("Port4 terrain: %d/%d, route max difference %.3fm, max lane grade %.3fdeg, highest accepted hull bed %.3fm" % [count-failed.size(),count,max_path_delta,max_slope,highest_water_bed])
	for s in failed.slice(0,30): print(s)
	quit(1 if not failed.is_empty() else 0)
