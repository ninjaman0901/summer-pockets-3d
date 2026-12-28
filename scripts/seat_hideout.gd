extends RefCounted
## Stabilise only the deliberately sloping berm below the existing C07 deck.
## Render and collision share one indexed grid in island coordinates.
const DATA:="res://assets/village/c07_earth.dat"
static func install(parent:Node3D)->void:
	if not parent.has_node("C07_Hideout") or parent.has_node("C07JoinedBerm"):return
	var bytes:=FileAccess.get_file_as_bytes(DATA)
	if bytes.size()<8:
		push_error("Missing hideout bank data")
		return
	var nv:=bytes.decode_u32(0)
	var nt:=bytes.decode_u32(4)
	if nv>25000 or nt>50000 or bytes.size()!=8+nv*24+nt*12:
		push_error("Invalid hideout bank data")
		return
	var xyz:=PackedVector3Array()
	var normal:=PackedVector3Array()
	var tint:=PackedColorArray()
	xyz.resize(nv)
	normal.resize(nv)
	tint.resize(nv)
	for i in nv:
		var at:int=8+i*12
		xyz[i]=Vector3(bytes.decode_float(at),bytes.decode_float(at+4),bytes.decode_float(at+8))
		at+=nv*12
		normal[i]=Vector3(bytes.decode_float(at),bytes.decode_float(at+4),bytes.decode_float(at+8))
		tint[i]=Color(.147,.256,.103)
	var arrs:=[]
	arrs.resize(Mesh.ARRAY_MAX)
	arrs[Mesh.ARRAY_VERTEX]=xyz
	arrs[Mesh.ARRAY_NORMAL]=normal
	arrs[Mesh.ARRAY_COLOR]=tint
	arrs[Mesh.ARRAY_INDEX]=bytes.slice(8+24*nv).to_int32_array()
	var mesh:=ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrs)
	var node:=MeshInstance3D.new()
	node.name="C07JoinedBerm"
	node.mesh=mesh
	node.material_override=preload("res://scripts/summer_sward.gd").paint(2)
	var body:=StaticBody3D.new()
	body.name="Hillside"
	body.set_collision_layer_value(25,true)
	var shell:=CollisionShape3D.new()
	shell.shape=mesh.create_trimesh_shape()
	body.add_child(shell)
	node.add_child(body)
	parent.add_child(node)
	print("HIDEOUT bank faces=",nt)
