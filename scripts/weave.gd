extends RefCounted
## Seven occupied thresholds; the branch is actual earth, not a hidden floor.
const SITES = preload("res://assets/village/woven.json")
static func paint(parent:Node3D,scene:PackedScene,tag:String)->void:
	var homes:=scene.instantiate() as Node3D
	homes.name=tag
	for child in homes.find_children("*","MeshInstance3D",true,false):
		var part:=child as MeshInstance3D
		var key:=String(part.name)
		var finish:=ShaderMaterial.new()
		if key=="WeaveFlowers":
			finish.shader=preload("res://lighting/hill_hamlets.gdshader")
			part.visibility_range_end=87.
			part.visibility_range_end_margin=11.
		else:
			finish.shader=preload("res://lighting/lane_paint.gdshader")
			finish.set_shader_parameter("finish",{"WeaveKawara":1,"WeaveGranite":2,"WeaveMetal":3,"WeavePanes":4}.get(key,0))
			part.add_to_group("NorthPaint")
			if key=="WeaveDaily":
				part.visibility_range_end=108.
				part.visibility_range_end_margin=9.
		part.lod_bias=8.0
		part.material_override=finish
	parent.add_child(homes)

static func mount(parent:Node3D)->void:
	paint(parent,preload("res://assets/village/WeaveHouses.glb"),"GardenMews")
	paint(parent,preload("res://assets/village/WeaveDetails.glb"),"Drystone")
	var terraces:=preload("res://assets/village/SewnEarth.glb").instantiate() as Node3D
	terraces.name="SewnBanks"
	var ground:=ShaderMaterial.new()
	ground.shader=preload("res://lighting/weave.gdshader")
	ground.set_shader_parameter("brush",preload("res://scripts/summer_sward.gd").paint(2).get_shader_parameter("brush"))
	for part in terraces.find_children("*","MeshInstance3D",true,false):
		part.lod_bias=3.0 if part.name==&"SewnEarth" else 1024.0
		part.material_override=ground
	parent.add_child(terraces)
