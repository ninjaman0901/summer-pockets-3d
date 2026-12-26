extends RefCounted
## A separate, removable prop assembly inside B03. Distances in metres.
## Front faces the aisle, with a clear path between the two working dormers.
const AT := Vector3(9.550,8.779,-11.49)
const FINISH := {
	"SchoolDesk":0, "EnamelFrame":1, "DiaryLeather":2, "DecklePages":3,
	"WalnutStaves":4, "LinenKnot":5, "BurnishedBrass":6, "ChestWalnut":7,
	"ForgedChain":8, "ShieldLocks":9,
}

static func _block(parent:StaticBody3D,at:Vector3,size:Vector3,yaw:float=0.)->void:
	var hit:=CollisionShape3D.new()
	var box:=BoxShape3D.new()
	box.size=size
	hit.shape=box
	hit.position=at
	hit.rotation.y=yaw
	parent.add_child(hit)

static func place(school:Node3D)->void:
	var table:=preload("res://assets/village/AtticDesk.glb").instantiate() as Node3D
	table.name="AtticDesk"
	table.position=AT
	table.rotation.y=-PI*.5
	school.add_child(table)
	for part in table.find_children("*","MeshInstance3D",true,false):
		var mesh:=part as MeshInstance3D
		var mat:=ShaderMaterial.new()
		mat.shader=preload("res://lighting/attic_table.gdshader")
		mat.set_shader_parameter("finish",FINISH[String(mesh.name)])
		mesh.material_override=mat
		mesh.add_to_group("NorthPaint")
		# Detail stays inside the loft. No extra shadow passes for tiny links.
		mesh.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mesh.visibility_range_end=11.0
		mesh.lod_bias=4.
	# Soft, desk-local contacts on the existing floorboards (no floor changes).
	var shadow:=MeshInstance3D.new()
	var pad:=PlaneMesh.new()
	pad.size=Vector2(1.275,.81)
	shadow.mesh=pad
	shadow.name="DeskContact"
	shadow.position.y=-.7468
	var paint:=ShaderMaterial.new()
	paint.shader=preload("res://lighting/attic_footprint.gdshader")
	shadow.material_override=paint
	shadow.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	shadow.visibility_range_end=11.
	table.add_child(shadow)
	var body:=StaticBody3D.new()
	body.name="DeskBody"
	body.set_meta(&"no_landing",true)
	table.add_child(body)
	_block(body,Vector3(0,-.019,0),Vector3(.936,.038,.562))
	_block(body,Vector3(0,-.105,-.006),Vector3(.821,.139,.45))
	_block(body,Vector3(.139,.110,.101),Vector3(.222,.220,.169))
	_block(body,Vector3(-.241,.010,.098),Vector3(.108,.020,.175),-.335)
	_block(body,Vector3(-.120,.020,.033),Vector3(.052,.040,.308),.380)
	for x in [-.416,.416]:
		for z in [-.213,.213]:
			_block(body,Vector3(x,-.396,z),Vector3(.030,.704,.048))
