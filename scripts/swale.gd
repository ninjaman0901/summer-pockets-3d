extends RefCounted
## Three roof profiles, four local soil aprons. No imported scene fragment
## changes the original school houses, registered lot indices or doors.
const SITES = preload("res://assets/village/swale.json")
static func mount(parent:Node3D)->void:
	var homes:=preload("res://assets/village/SilkEaves.glb").instantiate() as Node3D
	homes.name="SlopeEaves"
	for child in homes.find_children("*","MeshInstance3D",true,false):
		var part:=child as MeshInstance3D
		var key:=String(part.name)
		var finish:=ShaderMaterial.new()
		if key=="SwaleFlowers":
			finish.shader=preload("res://lighting/hill_hamlets.gdshader")
			part.visibility_range_end=87.
			part.visibility_range_end_margin=11.
		else:
			finish.shader=preload("res://lighting/lane_paint.gdshader")
			finish.set_shader_parameter("finish",{"SwaleKawara":1,"SwaleGranite":2,"SwaleMetal":3,"SwalePanes":4}.get(key,0))
			part.add_to_group("NorthPaint")
			if key=="SwaleDaily":
				part.visibility_range_end=108.
				part.visibility_range_end_margin=9.
		part.lod_bias=8.0
		part.material_override=finish
	parent.add_child(homes)

static func cover(p:Vector3,kind:String)->bool:
	if p.x < -139. or p.x > -63. or p.z < -187. or p.z > -143.:return false
	var r:=3.39 if kind=="trunk" else 1.11 if kind in ["leaves","rail","stone"] else .64
	for e in SITES.data.lots:
		var local:=Vector2(p.x-e.x,p.z-e.z).rotated(-float(e.angle))
		var gap:=local.abs()-Vector2(e.w*.5+.34,e.d*.5+.35)
		if gap.x<r and gap.y<r:return true
	return false

static func lawn(dressing)->void:
	# Re-seated in the baked 2 m triangles; no old random calls consumed.
	for leaf in SITES.data.leaves:
		var root:=Vector3(leaf[0],leaf[1],leaf[2])
		var r:float=leaf[3]
		dressing._record("leaves",dressing._pose(root+Vector3.UP*r*.117,Vector3(1.33*r,.89*r,1.15*r),leaf[4]))
		if r<.93:dressing._record("grass",dressing._pose(root,Vector3(.71*r,.44*r,.80*r),leaf[4]),Color("a0af5f"))
