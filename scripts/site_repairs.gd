extends RefCounted
## Site-specific geometry only; no alternate floors under existing roads.
static func install(parent: Node3D)->void:
	var surface:=load("res://assets/village/SettlementSupport.glb") as PackedScene
	var node:=surface.instantiate() as Node3D
	node.name="SettlementSupport"
	for part:MeshInstance3D in node.find_children("*","MeshInstance3D",true,false):
		if String(part.name).begins_with("YardTreads"):
			var earth:=ShaderMaterial.new()
			earth.shader=preload("res://lighting/home_paths.gdshader")
			part.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			part.material_override=earth
	parent.add_child(node)
	_kura_side(parent)
	preload("res://scripts/seat_hideout.gd").install(parent)
	print("SUPPORT settlement repairs live ",node.find_children("*","StaticBody3D",true,false).size())

## The original kura step rises 0.22 m on its side. Its front ramp extended
## into the opposite foundation; a real player arriving along the courtyard
## lane could not reach that ramp. Add one low, dressed side stone. The
## wedge terminates inside the existing threshold, never below the route.
static func _kura_side(parent:Node3D)->void:
	var yard:=parent.get_node_or_null("A02_Kato") as Node3D
	if yard==null or yard.has_node("WestKuraStep"):return
	var root:=StaticBody3D.new()
	root.name="WestKuraStep"
	# A02 · 05: keep the west turning stone at the translated doorway.
	root.position=Vector3(3.67,0.,-.5)
	var stone:=BoxMesh.new()
	stone.size=Vector3(.683,.148,.759)
	var ashlar:=MeshInstance3D.new()
	ashlar.mesh=stone
	ashlar.name="LaidStone"
	ashlar.position=Vector3(-5.276,.042,-4.218)
	var paint:=StandardMaterial3D.new()
	paint.albedo_color=Color("979283")
	paint.roughness=.97
	ashlar.material_override=paint
	root.add_child(ashlar)
	# The original door slab has its own ramp facing the house. Its
	# return side was a steep slope immediately against the opposite plinth.
	# A level turning stone meets that ramp half-way up. The west bevel
	# descends into the court, below the dressed stone, without a lip.
	var hull:=ConvexPolygonShape3D.new()
	var shape:=CollisionShape3D.new()
	var pts:=PackedVector3Array()
	# Keep the west turn continuous; do not leave a vertical stop on its front.
	for xx:float in [-6.125,-4.963,-3.237]:
		for zz:float in [-3.53,-4.424]:
			pts.append(Vector3(xx,-.003 if xx<-6. else .289,zz))
			pts.append(Vector3(xx,-.087,zz))
		pts.append(Vector3(xx,-.003,-2.931))
		pts.append(Vector3(xx,-.087,-2.931))
	hull.points=pts
	shape.shape=hull
	root.add_child(shape)
	yard.add_child(root)
