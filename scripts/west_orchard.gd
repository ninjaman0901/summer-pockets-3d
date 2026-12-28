extends RefCounted
## Mount at the identity-transformed Landmarks root, before cape_light.gd.
## The whole dressing, including every collision, is optional. Terrain stays native.
const PATCH = preload("res://assets/village/WestOrchard.glb")
const PAINT = preload("res://lighting/west_orchard.gdshader")
const STEMS = [
	[-381.93,2.782741,140.62,-381.991197,3.809691,140.711305,0.1451],
	[-386.63,2.364057,143.47,-386.514754,3.472207,143.438887,0.1576],
	[-391.32,3.023132,147.57,-391.228977,4.070382,147.635741,0.1482],
	[-398.3,3.908218,153.53,-398.32944,4.833668,153.623576,0.1295],
	[-394.49,4.433573,153.24,-394.512956,5.653373,153.109632,0.1747],
	[-377.61,6.980908,157.19,-377.526028,7.794708,157.176209,0.1123],
	[-379.52,5.98931,153.82,-379.457042,7.12791,153.714429,0.1622],
	[-395.23,7.094888,159.78,-395.24701,8.162438,159.893376,0.1513],
	[-386.86,8.801227,161.32,-386.755669,9.787577,161.306587,0.1388],
	[-382.34,8.593236,162.14,-382.387586,9.660786,162.035698,0.1513],
	[-386.15,9.906294,165.57,-386.05725,10.831744,165.538053,0.1295],
	[-390.23,9.834209,164.48,-390.22027,10.708909,164.571674,0.1217],
	[-370.98,5.303092,151.97,-371.060146,6.340192,152.046939,0.1466],
	[-371.52,6.623724,156.92,-371.483505,7.792774,156.798916,0.1669],
	[-370.28,7.071625,162.25,-370.230374,8.088425,162.153249,0.1435],
	[-405.44,4.866547,157.42,-405.13956,6.920947,157.352755,0.1814],
	[-409.04,4.976624,163.93,-408.71381,7.571824,163.889253,0.2321],
	[-413.4,3.786788,168.63,-413.149361,5.633188,168.506254,0.1618],
	[-408.42,5.51552,174.26,-408.159162,7.81952,174.103078,0.2048],
	[-405.89,5.817577,187.15,-405.646691,7.934377,187.048819,0.1872],
	[-354.16,1.830134,178.61,-354.03417,4.113334,178.404794,0.2028],
	[-352.49,3.134359,187.39,-352.289476,4.876759,187.41803,0.1521]
]
static func mount(parent: Node3D) -> void:
	if "--no-west-orchard" in OS.get_cmdline_user_args() or parent.has_node("WestOrchard"):
		return
	var grove := PATCH.instantiate() as Node3D
	grove.name = "WestOrchard"
	var paints := {}
	for child in grove.find_children("*","MeshInstance3D",true,false):
		var part := child as MeshInstance3D
		var tag := String(part.name)
		var kind := 0
		if tag=="MikanShoots" or tag.ends_with("Needles"):
			kind=1
		elif tag=="MikanFruit":
			kind=2
		elif tag=="TidalGranite":
			kind=3
		elif tag in ["Fronds","SaltGrass"]:
			kind=4
		if not paints.has(kind):
			var mat:=ShaderMaterial.new()
			mat.shader=PAINT
			mat.set_shader_parameter("surface_kind",kind)
			if kind==1 or kind==4:
				var native:=part.get_active_material(0) as BaseMaterial3D
				if native==null or native.albedo_texture==null:
					push_error("WestOrchard: missing embedded shoot atlas on "+tag)
					continue
				mat.set_shader_parameter("orchard_atlas",native.albedo_texture)
			paints[kind]=mat
		part.material_override=paints[kind]
		part.add_to_group("NorthPaint")
		part.lod_bias=64.
		if kind==4 or kind==2:
			part.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		# Do not cull a crown and trunk independently across a ridge.
		if kind==2 or kind==4:
			part.visibility_range_end=108.
			part.visibility_range_end_margin=12.
	# One static body, one compact stem capsule each; never mesh collisions
	# on the cutout foliage, grass, stones, props or the walking terrain.
	var body:=StaticBody3D.new()
	body.name="OrchardStems"
	body.collision_layer=1
	body.collision_mask=1
	for stem in STEMS:
		var a:=Vector3(stem[0],stem[1],stem[2])
		var b:=Vector3(stem[3],stem[4],stem[5])
		var shape:=CapsuleShape3D.new()
		shape.radius=stem[6]
		shape.height=(b-a).length()+2.*shape.radius
		var part:=CollisionShape3D.new()
		part.shape=shape
		part.position=(a+b)*.5
		part.quaternion=Quaternion(Vector3.UP,(b-a).normalized())
		body.add_child(part)
	grove.add_child(body)
	parent.add_child(grove)
