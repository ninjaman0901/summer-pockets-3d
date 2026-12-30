extends RefCounted
## The world-space material and the rail are cut from the same chainage.
## Large strips keep their exact silhouette at all draw distances. Small
## dressing batches retire on the other side of the horizon.
static func dress(node:Node3D)->void:
	var paint:={}
	for child in node.find_children("*","MeshInstance3D",true,false):
		var part:=child as MeshInstance3D
		# The cape's sandy descent already has continuous terrain and collision.
		# Retire only its four cosmetic paving meshes, never the coastal guard.
		if node.name == &"CapeForest" and part.name in [&"SandSlip", &"SandLip_0", &"SandLip_1", &"SandLip_end"]:
			part.hide()
			continue
		var group:=String(part.name).get_slice("_",0)
		var face:int={"Surf":0,"Form":1,"Fill":2,"Shoulder":2,"Pipes":3,"Lines":3,"Pine":3,"Stone":4}.get(group,3)
		if group in ["SandSlip","SandLip"]:face=5
		if not paint.has(face):
			var mat:=ShaderMaterial.new()
			mat.shader=preload("res://lighting/seafront.gdshader")
			mat.set_shader_parameter("face",face)
			paint[face]=mat
		part.material_override=paint[face]
		if group=="Surf":
			var series:int={"shopcut":1,"northbay":2,"culvert":3,"wharfwest":4}.get(String(part.name).get_slice("_",1),0)
			if series!=0:
				var local_mat:=paint[face].duplicate() as ShaderMaterial
				local_mat.set_shader_parameter("shore_series",series)
				if series==4:local_mat.set_shader_parameter("headland_wear",preload("res://scripts/woodland_street.gd").headland())
				part.material_override=local_mat
		part.add_to_group("NorthPaint")
		part.lod_bias=128.
		if group in ["Surf","SandSlip","SandLip"]:part.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if group in ["Pine","Stone","Pipes","Lines","Leaf"]:
			part.visibility_range_end=241. if group!="Lines" else 324.
			part.visibility_range_end_margin=14.
			part.lod_bias=8. if group=="Stone" else 24.
			if part.name in [&"Pine_northbay_00",&"Pine_northbay_01",&"Pine_shopcut_00",&"Pine_shopcut_01",&"Pine_shopcut_02"]:
				# Match the village crown batches; separate AABB-centre tests
				# used to leave one side of the model behind.
				part.visibility_range_end=0.
				part.visibility_range_end_margin=0.
				part.lod_bias=128.
			elif part.name in [&"Stone_northbay_00",&"Stone_northbay_01",&"Stone_shopcut_00",&"Stone_shopcut_01"]:
				# Where the roots are attached to a stone face, keep it
				# visible with its original small alpine brush.
				part.visibility_range_end=0.
				part.visibility_range_end_margin=0.
	if node.name!="SeawallFinish":return
	for pos in preload("res://assets/village/shoreside.json").data.poles:
		var pole:=StaticBody3D.new()
		pole.name="UtilityFoot"
		var body:=CollisionShape3D.new()
		var stem:=CylinderShape3D.new()
		stem.height=7.46
		stem.radius=.13
		body.shape=stem
		pole.add_child(body)
		pole.position=Vector3(pos[0],pos[1]+3.56,pos[2])
		node.add_child(pole,true)

# Match the new sloping buttress to the load-bearing stone, without touching
# the pier, old service buildings or any vessel/sail materials.
static func dress_marina(node:Node3D)->void:
	if node.name==&"A01_Port":preload("res://scripts/port_garden.gd").settle(node,true)
	var layers:={
		"InletShoulder":0,"InletShoulderCap":1,"InletLip":1,"RockGradeLip":1,
		"InletSill":2,"FacingStone":2,"RockGrade":4,"LandwardBank":0,
		"BankCrown":1,"CrownBlock":0,"Masonry_Berth":3,"Masonry_Niche":2,
		"WhiteReturn":1,"SeaRetainer":2,"Foundation":2,"AjiCorner":2,"AjiCoping":1
	}
	var materials:={}
	for child in node.find_children("*","MeshInstance3D",true,false):
		var key:=String(child.name)
		if not layers.has(key):continue
		var i:int=layers[key]
		if not materials.has(i):
			var paint:=ShaderMaterial.new()
			paint.shader=preload("res://lighting/berth_stone.gdshader")
			paint.set_shader_parameter("layer",i)
			materials[i]=paint
		child.material_override=materials[i]
		child.lod_bias=128.
		child.add_to_group("NorthPaint")
