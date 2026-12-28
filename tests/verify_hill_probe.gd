extends "res://tests/verify_massif_links.gd"
func _run()->void:
    await _begin()
    var space:=player.get_world_3d().direct_space_state
    for row in JSON.parse_string(FileAccess.get_file_as_string("res://tests/hill_probe.json")):
        var q:=PhysicsRayQueryParameters3D.create(Vector3(row[0],row[1],row[2]),Vector3(row[3],row[4],row[5]),1,[player.get_rid()])
        q.hit_back_faces=true
        var hit:=space.intersect_ray(q)
        if not hit.is_empty():print("P ",row," → ",hit.collider.get_path()," ",hit.position," ",hit.normal)
    quit()
