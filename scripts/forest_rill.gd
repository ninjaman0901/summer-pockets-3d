extends RefCounted
## Independent H study. Call once AFTER anime_landmarks.dress(cove).
## The off-axis spring is an authored placement. Its parent and all walking
## geometry are unchanged. --no-rill leaves the original two brushes in place.
const PATCH = preload("res://assets/village/ForestRill.glb")
const WATER = preload("res://lighting/rill_water.gdshader")
const EARTH = preload("res://lighting/rill_earth.gdshader")
const BRUSHES = [[508,[-302.68,22.07,114.14],[-300.17,22.59645,110.91]],[509,[-303.46,21.79,113.59],[-304.56,21.69572,111.3]]]

static func mount(cove:Node3D) -> void:
	if "--no-rill" in OS.get_cmdline_user_args() or cove.has_node("ForestRill"):
		return
	var stream := PATCH.instantiate() as Node3D
	stream.name = "ForestRill"
	for child in stream.find_children("*","MeshInstance3D",true,false):
		var mesh := child as MeshInstance3D
		var tag := String(mesh.name)
		var mat := ShaderMaterial.new()
		if tag=="RillWater":
			mat.shader = WATER
			mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		else:
			mat.shader = EARTH
			mat.set_shader_parameter("surface_type",1 if tag=="RillStone" else (2 if tag=="RillSedge" else 0))
			if tag=="RillGravel":
				mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mesh.material_override = mat
		mesh.lod_bias = 64.0
		mesh.add_to_group("NorthPaint")
	cove.add_child(stream)
	# Move two low brush instances from the flooded bed to the opposite bank.
	# Check identities by position as well as index. No changes to global scatter data.
	var old := cove.get_node_or_null("AnimeFoliageSprays") as MultiMeshInstance3D
	if old==null or old.multimesh==null:
		return
	for item in BRUSHES:
		var id := int(item[0])
		if id<0 or id>=old.multimesh.instance_count:
			continue
		var transform := old.multimesh.get_instance_transform(id)
		var p := Vector3(item[1][0],item[1][1],item[1][2])
		if transform.origin.distance_to(p)<.065:
			transform.origin = Vector3(item[2][0],item[2][1],item[2][2])
			old.multimesh.set_instance_transform(id,transform)
