extends RefCounted
## A new finish over the existing JettyLane. Preserve terrain, road network,
## all original collision, and exact vertices where the low shelf begins.
const SCENE = preload("res://assets/village/FishingTrack.glb")
const FINISH = preload("res://lighting/headland_finish.gdshader")
const PATH = preload("res://lighting/shell_track.gdshader")

static func apply_to(parent: Node3D) -> void:
	if parent.has_node("FishingTrack"):
		return
	var ground := parent.get_parent().get_node_or_null("IslandTerrain")
	if not ground:
		return
	var strip := ground.find_child("JettyLane", true, false) as MeshInstance3D
	if not strip:
		return
	var trail := SCENE.instantiate() as Node3D
	trail.name = "FishingTrack"
	trail.position = Vector3(-251, 0, -248)
	for child in trail.find_children("*", "MeshInstance3D", true, false):
		var part := child as MeshInstance3D
		part.visibility_range_end = 181.0
		part.visibility_range_end_margin = 9.0
		match String(part.name):
			"Windbreak", "SplitStone":
				if part.name==&"Windbreak" and FileAccess.file_exists("res://assets/village/estuary_brush.json"):
					# Replaced at the original centres, one rooted clump at a time.
					# WillowWood, Fieldwalls, trellis and blossom sprays remain.
					part.hide()
					continue
				if part.name==&"SplitStone":trim_blades(part,true)
				var mat := ShaderMaterial.new()
				mat.shader = FINISH
				mat.set_shader_parameter("face_type", 0 if part.name == &"Windbreak" else 1)
				part.material_override = mat
				part.lod_bias = 2.4
			"ShellTrack":
				# Keep the ribbon at all distances, like JettyLane. Simplification
				# can make it disappear under the ground at a change of grade.
				part.visibility_range_end = 0
				part.visibility_range_end_margin = 0
				var surface := ShaderMaterial.new()
				surface.shader = PATH
				part.material_override = surface
				part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				part.lod_bias = 256.0
			"RainGrille", "Sedges":
				if part.name==&"Sedges":trim_blades(part)
				part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				part.visibility_range_end = 114.0
				part.lod_bias = 128.0 if part.name == &"RainGrille" else 1.0
			"WillowWood":
				# The estuary's existing clumps have no distance cutoff.
				# Keep their own slender forks at exactly the same distances.
				part.visibility_range_end = 0
				part.visibility_range_end_margin = 0
				part.lod_bias = 128.0
			"EnamelTrellis":
				part.lod_bias = 5.0
	parent.add_child(trail)
	strip.visible = false

# The old tufts were modelled before the shell-shelf link became a through
# crossing. Trim whole blades in that opening, not the surrounding windbreak.
# This mesh never had collision. Remove faces, not a visibility trick.
static func trim_blades(part:MeshInstance3D,pebbles:=false)->void:
	var source:=part.mesh
	if not source or source.get_surface_count()!=1:return
	var a:=source.surface_get_arrays(0)
	var points:PackedVector3Array=a[Mesh.ARRAY_VERTEX]
	var old:PackedInt32Array=a[Mesh.ARRAY_INDEX]
	if not old.size():return
	var keep:=PackedInt32Array()
	var blocked:={}
	# Sparse blade-tip contacts at shin height from both offset lines.
	var reed_sides:=[Vector2(-245.93,-230.68),Vector2(-259.14,-267.62),
		Vector2(-259.03,-269.75),Vector2(-243.33,-215.07),Vector2(-251.27,-241.76),
		Vector2(-259.24,-259.75),Vector2(-260.1,-273.4)]
	var east_access:=PackedVector2Array([Vector2(-236.3900,-219.5500),Vector2(-236.7300,-217.9000),Vector2(-237.4400,-216.2800),Vector2(-237.9100,-214.2600),Vector2(-238.4800,-212.9500),Vector2(-239.7200,-212.0200),Vector2(-241.7300,-211.8900)])
	var west_access:=PackedVector2Array([Vector2(-265.2000,-230.0700),Vector2(-262.3100,-229.7800),Vector2(-260.3300,-229.1800),Vector2(-257.0100,-227.8700),Vector2(-252.7000,-226.9400),Vector2(-249.1300,-226.5900),Vector2(-245.6800,-226.6400)])
	var p:=Vector2(-252.,-292.)-1.18*Vector2(.3705,-.9288)
	for i in points.size():
		var v:=points[i]
		if pebbles and v.z> -37.81:continue
		var q:=Vector2(v.x-251.,v.z-248.)
		# Locally clear the four bank breaches recorded by the full-width
		# path scan. Leave the other reed beds rooted at their old height.
		var bank:=q.distance_squared_to(Vector2(-257.1,-253.93))<2.08
		bank=bank or q.distance_squared_to(Vector2(-252.81,-249.27))<1.88
		bank=bank or q.distance_squared_to(Vector2(-245.25,-221.75))<1.69
		bank=bank or q.distance_squared_to(Vector2(-240.41,-210.76))<1.44
		# Whole low blades in the two new court entrances. High willow
		# highlights and untouched stone courses remain as authored.
		if not pebbles and not bank and v.y<5.52 and q.x> -257. and q.x< -235. and q.y> -230. and q.y< -210.:
			var trail:PackedVector2Array=east_access if q.y> -221. else west_access
			for edge_index in range(1,trail.size()):
				if q.distance_squared_to(Geometry2D.get_closest_point_to_segment(q,trail[edge_index-1],trail[edge_index]))<.5184:
					bank=true
					break
		if not pebbles and not bank and v.z> -27.:
			for tip:Vector2 in reed_sides:
				if q.distance_squared_to(tip)<.445:
					bank=true
					break
		var u:=(q-p).dot(Vector2(.9288,.3705))
		var side:=(q-p).dot(Vector2(.3705,-.9288))
		# The branch curves slightly seaward in both directions. All of
		# these loose endpoint stones are decorative (no fieldwall body).
		if bank or (absf(u)<6.12 and side> -1.79 and side<1.86+maxf(0.,absf(u)-3.)*.42):
			blocked[v]=true
	# Shared blade-centre points may be split at the normals and UVs.
	var possible:=PackedInt32Array()
	for i in range(0,old.size(),3):
		if not pebbles or points[old[i]].z< -37.21:possible.append(i)
	for pass_index in (9 if pebbles else 2):
		var before:=blocked.size()
		for i in possible:
			var u:=points[old[i]]
			var v:=points[old[i+1]]
			var w:=points[old[i+2]]
			if blocked.has(u) or blocked.has(v) or blocked.has(w):
				blocked[u]=true
				blocked[v]=true
				blocked[w]=true
		if blocked.size()==before:break
	for i in range(0,old.size(),3):
		if blocked.has(points[old[i]]) or blocked.has(points[old[i+1]]) or blocked.has(points[old[i+2]]):continue
		keep.append(old[i]);keep.append(old[i+1]);keep.append(old[i+2])
	if keep.size()>0 and keep.size()<old.size():
		a[Mesh.ARRAY_INDEX]=keep
		var clean:=ArrayMesh.new()
		clean.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a)
		clean.surface_set_material(0,source.surface_get_material(0))
		part.mesh=clean
		part.set_meta("pruned_sedge_triangles",(old.size()-keep.size())/3)
