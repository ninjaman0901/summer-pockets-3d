extends RefCounted
## One-time index of the actual flat inland water triangles. A rectangle/ellipse
## alone would incorrectly reject dry banks, roads and the top of the dam.
## No extra scene bodies, physics layers or per-frame floor rays.
const CELL := 4.0
var _cells: Dictionary = {}

func _init(terrain: Node) -> void:
	if terrain == null:
		return
	for child in terrain.find_children("Pond*", "MeshInstance3D", true, false):
		var pond:=child as MeshInstance3D
		if not pond.is_visible_in_tree() or not pond.mesh:
			continue
		var vertices:=pond.global_transform * pond.mesh.get_faces()
		for i in range(0, vertices.size(), 3):
			var a:=vertices[i]
			var b:=vertices[i+1]
			var c:=vertices[i+2]
			var triangle:=[a.y, PackedVector2Array([Vector2(a.x,a.z),Vector2(b.x,b.z),Vector2(c.x,c.z)])]
			var low:=a.min(b).min(c)/CELL
			var high:=a.max(b).max(c)/CELL
			for x in range(floori(low.x),floori(high.x)+1):
				for z in range(floori(low.z),floori(high.z)+1):
					var key:=Vector2i(x,z)
					if not _cells.has(key):
						_cells[key]=[]
					_cells[key].append(triangle)

func submerged(feet: Vector3) -> bool:
	var key:=Vector2i(floori(feet.x/CELL),floori(feet.z/CELL))
	if not _cells.has(key):
		return false
	var point:=Vector2(feet.x,feet.z)
	for triangle in _cells[key]:
		if feet.y < triangle[0] - 0.005 and Geometry2D.is_point_in_polygon(point,triangle[1]):
			return true
	return false
