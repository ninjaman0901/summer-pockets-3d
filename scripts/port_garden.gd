extends RefCounted
## Narrow both protruding terracotta groups around their own centres. The
## house facade, steps, posts, balconies and bodies stay in their old places.
## At the wharf move one complete planted trough beside the row behind the
## bench. Do not move the seating, boarding ramp, kerbs, canopy or vessels.
static func settle(root:Node3D, harbour:bool)->void:
	var group:=["Plant","PlantBed"] if harbour else ["Planters","Plinth"]
	for key in group:
		var part:=root.find_child(key,true,false) as MeshInstance3D
		if not part or not part.mesh:continue
		if harbour and key=="Plant":
			part.mesh=preload("res://scripts/port_flora.gd").new().make()
			continue
		var old:=part.mesh
		var out:=ArrayMesh.new()
		var n:=0
		for j in old.get_surface_count():
			var data:=old.surface_get_arrays(j)
			var pts:PackedVector3Array=data[Mesh.ARRAY_VERTEX]
			var normals:PackedVector3Array=data[Mesh.ARRAY_NORMAL]
			for k in pts.size():
				var v:=pts[k]
				if harbour:
					if v.x<17.55:continue
					# A01 rotates +90 degrees about Y. This gives a 24 cm
					# margin to its western neighbour, 50 cm to the bench.
					v+=Vector3(-2.12,0.,1.84)
				else:
					if v.x<.2:continue
					var pivot:=2.435 if key=="Plinth" else 2.51
					v.x=.62+(v.x-.62)*.77
					v.z=2.411+(v.z-pivot)*.77
					if normals.size()==pts.size():
						normals[k]=(normals[k]*Vector3(1.,.77,1.)).normalized()
				n+=1
				pts[k]=v
			data[Mesh.ARRAY_VERTEX]=pts
			data[Mesh.ARRAY_NORMAL]=normals
			out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,data)
			out.surface_set_material(j,old.surface_get_material(j))
		if n>0:
			part.mesh=out
			part.set_meta("frontage_vertices",n)
