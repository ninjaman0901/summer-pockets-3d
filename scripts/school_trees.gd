extends RefCounted
## Keep a notch in the planted windbreak below the far side of the pool.
## The exact same pruning profile applies to wood and leaf centres in world
## metres, regardless of viewpoint or time. No near-camera culling or LOD.
static func cut(p:Vector3)->float:
	if p.x< -253. or p.x> -229. or p.z< -184. or p.z> -159.:return 0.
	var bank:=p.x+240.
	var z:=p.z+173.46+.526*bank
	var amount:=smoothstep(-253.,-248.,p.x)*(1.-smoothstep(-233.,-229.,p.x))
	amount*=1.-smoothstep(5.17,8.7,absf(z))
	return amount*maxf(.0,p.y-(22.995-.187*bank))*.715

static func branches(part:MeshInstance3D,parent:Node3D)->void:
	# LowerPoolLane is placed under an identity landmark root and has its
	# final placement at import staging time. Modify only this visible copy;
	# baked terrain, road, houses, collision, trunks at ground level are intact.
	var to_world:=parent.transform*part.transform
	var source:=part.mesh
	if not source or source.get_surface_count()!=1:return
	var arrays:=source.surface_get_arrays(0)
	var positions:PackedVector3Array=arrays[Mesh.ARRAY_VERTEX]
	var changed:=0
	for i in positions.size():
		var p:=positions[i]
		if p.x< -68.1 or p.x> -43.9 or p.z<12.9 or p.z>38.1:continue
		var loss:=cut(to_world*p)
		if loss>.0:
			p.y-=loss
			positions[i]=p
			changed+=1
	if changed:
		arrays[Mesh.ARRAY_VERTEX]=positions
		var trimmed:=ArrayMesh.new()
		trimmed.add_surface_from_arrays(source.surface_get_primitive_type(0),arrays)
		part.mesh=trimmed
		part.set_meta(&"trimmed_twig_vertices",changed)

# The old school forest extended as far as the JettyLane trailhead. Exactly
# one detached satellite tree had been planted half a metre off its axis.
# The entire trunk, forks and the five original terminal sprays travel together.
# H: the former transplant was in the new eastern court entrance.
const JETTY_SHIFT:=Vector3(8.95916,0.14336,-2.05087)
static func at_jetty_tree(p:Vector3)->bool:
	return p.x> -243.51 and p.x< -240.12 and p.z> -215.96 and p.z< -212.94 and p.y>3.11 and p.y<9.52

static func transplant(part:MeshInstance3D)->void:
	var old:=part.mesh
	if not old or old.get_surface_count()!=1:return
	var arrays:=old.surface_get_arrays(0)
	var points:PackedVector3Array=arrays[Mesh.ARRAY_VERTEX]
	var count:=0
	for i in points.size():
		if at_jetty_tree(points[i]):
			points[i]+=JETTY_SHIFT
			count+=1
	if count:
		arrays[Mesh.ARRAY_VERTEX]=points
		var model:=ArrayMesh.new()
		model.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
		model.surface_set_material(0,old.surface_get_material(0))
		part.mesh=model
		part.set_meta("replanted_jetty_vertices",count)
