extends RefCounted
## A fixed 3D tracery of leafy sprays. No billboard rotation, screen-space
## image overlay, per-frame AI, actor or collision changes. All origins are
## the actual island clump positions, with local thinning for the tile view.
const PUFFS = preload("res://assets/village/lane_bowers.json")
const SHADE = preload("res://lighting/lane_sprays.gdshader")
const INK = "res://assets/village/leaf_ink.dat"

static func _spray(material:Material, dense:bool)->ArrayMesh:
	var v:=PackedVector3Array()
	var st:=PackedVector2Array()
	var n:=PackedVector3Array()
	var uv2:=PackedVector2Array()
	var ids:=PackedInt32Array()
	# Six tilting interior fans in a loose cone, plus tufts that catch light
	# independently around the rim. Facing and parallax are world fixed.
	var sides:=4 if dense else 3
	for i in range(19 if dense else 4):
		var a:=i*2.399963
		var wide:=i<sides
		var high:=i==sides
		if wide:
			a=PI*i/sides+.11
		var dir:=Vector3(cos(a),0.,sin(a))
		var axis:=Vector3(-sin(a),0.,cos(a))
		var p:=Vector3.ZERO
		var w:=.424 if wide else .387
		var h:=.428 if wide else .377
		var upright:=Vector3.UP
		var lean:=.59*sin(a*2.06+.53)
		if high:
			upright=dir
			p=Vector3.UP*.072
			lean=.27
		elif not wide:
			var alt:=sin(3.92*i)*.285+.04
			var m:=sqrt(.45*.45-alt*alt)*(.744+.07*cos(1.83*i))
			p=dir*m+Vector3.UP*alt
			w=.275+.037*cos(a*2.61)
			h=.233+.048*sin(a*1.77)
			lean=.28+.58*sin(a*.57)
			upright=(Vector3.UP-dir*lean).normalized()
		else:
			upright=(Vector3.UP-dir*lean).normalized()
		var x:=axis*w
		var y:=upright*h
		var k:=v.size()
		var corner:=Vector2(i%2,(i/2)%2)
		for t in [Vector2(0,0),Vector2(0,1),Vector2(1,1),Vector2(1,0)]:
			var pos:Vector3=p+x*(t.x*2.-1.)-y*(t.y*2.-1.)
			v.append(pos)
			n.append(axis.cross(upright).normalized())
			st.append((corner+t)*.5)
			uv2.append(Vector2(pos.y+.5,0. if wide else (.49 if high else 1.)))
		ids.append_array(PackedInt32Array([k,k+1,k+2,k,k+2,k+3]))
	var arrays:=[]
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX]=v
	arrays[Mesh.ARRAY_NORMAL]=n
	arrays[Mesh.ARRAY_TEX_UV]=st
	arrays[Mesh.ARRAY_TEX_UV2]=uv2
	arrays[Mesh.ARRAY_INDEX]=ids
	var mesh:=ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
	mesh.surface_set_material(0,material)
	return mesh

static func _held(p:Vector3, lots:Array)->bool:
	for lot in lots:
		if not lot is Dictionary or not lot.has("x") or not lot.has("w"):continue
		var x:float=p.x-lot.x
		var z:float=p.z-lot.z
		var a:float=lot.get("yaw",0.)
		if absf(x*cos(a)-z*sin(a))<lot.w*.5+.22 and absf(z*cos(a)+x*sin(a))<lot.d*.5+.22:
			return true
	return false

static func dress(island:Node3D, planting:Node3D)->void:
	var ink:=FileAccess.get_file_as_bytes(INK)
	if ink.size()!=768*768*2:
		push_error("Leaf stroke table unavailable")
		return
	var tex:=Image.create_from_data(768,768,false,Image.FORMAT_RG8,ink)
	tex.generate_mipmaps()
	var material:=ShaderMaterial.new()
	material.shader=SHADE
	material.set_shader_parameter("strokes",ImageTexture.create_from_image(tex))
	var near_mesh:=_spray(material,true)
	var coast_mesh:=_spray(material,false)
	var lots:Array=[]
	var extra:Array=[]
	for path in ["res://assets/village/lane_settlement.json","res://assets/village/lane_hamlet.json"]:
		if FileAccess.file_exists(path):
			var plan:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(path))
			if plan.has("lots") and lots.is_empty(): lots=plan.lots
			if plan.has("crowns") and not plan.crowns.is_empty(): extra=plan.crowns
	var batches:={}
	var o_turn:=preload("res://scripts/o_arrival.gd").transfer()
	var o_back:=o_turn.affine_inverse()
	for group in ["Upper","Lower","Headland","Hamlet","Shop","School","Detail","Coast","Estuary"]:
		var shop_path := "res://assets/village/shop_flora.json"
		var rows:Array
		if group == "Estuary":
			if not FileAccess.file_exists("res://assets/village/estuary_brush.json"):continue
			rows=JSON.parse_string(FileAccess.get_file_as_string("res://assets/village/estuary_brush.json"))
		elif group == "Coast":
			rows=preload("res://assets/village/shoreside.json").data.sprays
		elif group == "Detail":
			# The new foliage grows from the actual rail edge and the planted
			# wedge in the fork. The old coarse Canopy batch remains hidden.
			rows = preload("res://assets/village/island_sprays.json").data
		elif group == "School":
			rows = preload("res://assets/village/school_green.json").data.duplicate()
			rows.append_array(preload("res://assets/village/campus_canopies.json").data)
		elif group == "Shop":
			if not FileAccess.file_exists(shop_path): continue
			var flora: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(shop_path))
			rows = flora["crowns"]
			rows.append_array(preload("res://assets/village/shop_edge.json").data)
		else:
			rows = extra if group=="Hamlet" else PUFFS.data[group]
		for clump in rows:
			var p:=Vector3(clump[0],clump[1],clump[2])
			var o_move:bool=group in ["Upper","Lower","Headland","Hamlet","Shop","Detail"]
			if o_move:p=o_back*p
			if group not in ["Coast","School","Estuary"] and preload("res://scripts/school_approach.gd").covers(p): continue
			var diam:=2.*Vector3(clump[3],clump[4],clump[5])
			if group=="School":
				if preload("res://scripts/school_trees.gd").at_jetty_tree(p):p+=preload("res://scripts/school_trees.gd").JETTY_SHIFT
				var cut:=preload("res://scripts/school_trees.gd").cut(p)
				p.y-=cut
				diam.y*=1.-.218*smoothstep(.12,2.1,cut)
				# Keep East hillside foliage crowns cleanly outside B03_School's walkable East wing (wx=-332.07).
				if p.x < -330.0 and p.z > -145.5 and p.z < -130.0 and p.y > 25.5 and p.y < 36.0:
					if p.x + diam.x * 0.62 > -332.35:
						diam.x *= 0.72
						p.x = minf(p.x, -332.45 - diam.x * 0.62)
			if group not in ["Hamlet","Shop","Detail","Coast","Estuary"] and p.z< -277.6 and _held(o_turn*p,lots): continue
			# Keep the western village's east exit open at eye level. Tall
			# crowns remain on the existing stand; no road posts are moved.
			if group=="Lower" and p.x> -548.4 and p.x< -543.5 and p.z> -334.1 and p.z< -326.74:
				if p.y<3.46: continue
				p.y+=1.44
				diam*=Vector3(.87,.79,.87)
			if group=="Upper" and p.x> -597. and p.x< -565. and p.z< -276.4 and p.z> -277.6:
				p.y-=.91
				diam*=Vector3(.78,.66,.78)
			if group=="Upper" and p.x> -591. and p.x< -565. and p.z< -277.6 and p.z> -284.:
				diam*=.73
				p.y-=.18
			# The stepped alley curves between a pair of existing hedges.
			# Keep their roots on that step. Pinch the faces along the path
			# normal, leave them irregular lengthwise, and let the high
			# branches arch across it. Distances include the leaf-card tips.
			if p.x >= -564.1 and p.x <= -562.12 and p.z >= -265.82 and p.z <= -260.21 and p.y <26.32 and group in ["Upper","Detail"]:
				# Follow the original sapling and 30 small vine stems on
				# the narrower planting bed, not the old invisible box.
				var k:=.31 if group=="Detail" else .53
				p.x=-563.491+k*(p.x+563.26)
				if group=="Upper" and p.y>24.52:
					p.y+=1.42
					diam*=Vector3(.914,.838,.949)
				else:
					diam.x=minf(.451,diam.x*.52)
					diam.z*=.957
			elif p.x > -566.1 and p.x < -557.9 and p.z > -269. and p.z < -255.:
				var level:=21.60+clampf((p.z+269.)/9.,0.,1.)*2.
				var side:=signf(p.x+562.)
				if absf(p.x+562.) < 1.24+diam.x*.687 and p.y-level-diam.y*.53<2.02:
					if p.y-level>1.78:
						diam*=Vector3(.917,.698,.916)
						p.y=maxf(p.y,level+2.074+diam.y*.537)
					else:
						diam.x*=.677
						p.x=-562.+side*maxf(absf(p.x+562.),1.204+.684*diam.x)
			if group=="Coast":
				# Three pairs of seaward shrubs were planted in a lane
				# outlet on the inland level. Keep the two flanking stands.
				if p.x> -463.84 and p.x< -461.93 and p.z> -338.04 and p.z< -336.16 and p.y>7.15 and p.y<10.28:continue
				if p.x> -466.1 and p.x< -465.5 and p.z> -335.6 and p.z< -334.6:
					p.x-=.349
					diam.x*=.527
					diam.z*=.82
				# Coastal windward hedge on the shoulder by the culvert.
				if p.distance_squared_to(Vector3(87.05,2.627,-95.488))<.027:
					diam*=Vector3(.58,.81,.72)
					p.y-=.124
			# Isolated spreading tip over the southern school entrance.
			if p.distance_squared_to(Vector3(-450.869,8.33,-291.176))<.003:
				diam*=Vector3(.868,.837,.586)
			var pose:=Transform3D(Basis(Vector3.UP,p.z*11.99+p.x*2.72).scaled(diam),p)
			if o_move:
				pose=o_turn*pose
			var key:=Vector3i(floori(pose.origin.x/24.),floori(pose.origin.z/24.),int(group=="Coast"))
			if not batches.has(key): batches[key]=[]
			batches[key].append(pose)
			# Only the isolated lower bank of the retained school cut is
			# mirrored beside OShortcut's copied bark; no campus trees move.
			if group=="School" and p.x< -420.0 and p.z< -244.0:
				# The original School copy is already in its own cell above.
				if preload("res://scripts/o_clearance.gd").retired_copy(clump):continue
				var moved_pose:Transform3D=o_turn*pose
				var moved_key:=Vector3i(floori(moved_pose.origin.x/24.),floori(moved_pose.origin.z/24.),0)
				if not batches.has(moved_key):batches[moved_key]=[]
				batches[moved_key].append(moved_pose)
	var school_material:=material.duplicate() as ShaderMaterial
	school_material.shader=preload("res://lighting/campus_crowns.gdshader")
	school_material.set_shader_parameter("strokes",ImageTexture.create_from_image(tex))
	var school_mesh:=_spray(school_material,true)
	var campus_batches:={}
	var planted:Array=preload("res://assets/village/campus_crowns.json").data.duplicate()
	planted.append_array(preload("res://assets/village/hamlet_gardens.json").data)
	for row in planted:
		var pos:=Vector3(row[0],row[1],row[2])
		var diam:=Vector3(row[3],row[4],row[5])*2.0
		var cut:=preload("res://scripts/school_trees.gd").cut(pos)
		pos.y-=cut
		diam.y*=1.-.218*smoothstep(.12,2.1,cut)
		var chunk:=Vector2i(floori(pos.x/13.),floori(pos.z/13.))
		if not campus_batches.has(chunk):campus_batches[chunk]=[]
		campus_batches[chunk].append(Transform3D(Basis(Vector3.UP,pos.z*11.99+pos.x*2.72).scaled(diam),pos))
	for chunk in campus_batches:
		var mm:=MultiMesh.new()
		mm.transform_format=MultiMesh.TRANSFORM_3D
		mm.mesh=school_mesh
		mm.instance_count=campus_batches[chunk].size()
		for i in mm.instance_count:mm.set_instance_transform(i,campus_batches[chunk][i])
		var planting_cell:=MultiMeshInstance3D.new()
		planting_cell.name="CampusGrove%d_%d"%[chunk.x,chunk.y]
		planting_cell.multimesh=mm
		planting.add_child(planting_cell)
	for mesh in island.get_node("Landmarks").find_children("*","MeshInstance3D",true,false):
		if mesh.name in ["CrownNear","CrownWoodland","Canopy"] and mesh.get_parent().name in ["LaneLower","LaneUpper"]:
			mesh.hide()
		if not extra.is_empty() and mesh.name=="HamGardens":mesh.hide()
	for key in batches:
		var mm:=MultiMesh.new()
		mm.transform_format=MultiMesh.TRANSFORM_3D
		mm.mesh=near_mesh
		mm.instance_count=batches[key].size()
		for i in mm.instance_count: mm.set_instance_transform(i,batches[key][i])
		var b:=MultiMeshInstance3D.new()
		b.name="Bower_%d_%d"%[key.x,key.y]
		if key.z==1:
			b.name="Seawall_%d_%d"%[key.x,key.y]
			# Only these north-bay and school-fringe pine cells use the same
			# persistent range as their matching mesh trunks.
			var bay_cell:bool=(key.x>=-10 and key.x<=-8 and key.y>=-13 and key.y<=-10)
			var fringe_cell:bool=(key.x>=-17 and key.x<=-12 and key.y>=-13 and key.y<=-12)
			# Two trees at the west edge share one of these cells with
			# Pine_shopcut_00. Include just its other three crown cells.
			var shared_cell:bool=(key.x==-19 and (key.y==-14 or key.y==-13)) or (key.x==-18 and key.y==-13)
			if not (bay_cell or fringe_cell or shared_cell):
				b.visibility_range_end=218.
				b.visibility_range_end_margin=19.
		b.multimesh=mm
		planting.add_child(b)
