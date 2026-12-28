extends RefCounted
## J carries the single current residence. Never omit its supporting
## ground, even with an inherited --old-hill launch option.
const LAYER = "res://assets/village/HarborRidgeStudy.glb"

static func install(parent: Node3D) -> void:
    var file:=load(LAYER) as PackedScene
    if not file:
        push_error("Missing harbor ridge study mesh.")
        return
    var layer:=file.instantiate() as Node3D
    layer.name="HarborRidgeStudy"
    for mesh: MeshInstance3D in layer.find_children("*","MeshInstance3D",true,false):
        mesh.lod_bias=32768.
        if String(mesh.name).begins_with("RidgeMantle"):
            var paper:=preload("res://scripts/summer_sward.gd").paint(1)
            mesh.material_override=paper
            for body:StaticBody3D in mesh.find_children("*","StaticBody3D",true,false):
                body.set_collision_layer_value(18,true)
        else:
            var clay:=StandardMaterial3D.new()
            clay.vertex_color_use_as_albedo=true
            clay.cull_mode=BaseMaterial3D.CULL_DISABLED
            clay.roughness=.97
            mesh.material_override=clay
    parent.add_child(layer)
    print("HARBOR_TERRACE active meshes=",layer.find_children("*","MeshInstance3D",true,false).size()," hulls=",layer.find_children("*","StaticBody3D",true,false).size())

# Called only by the study map, after the original exclusion set is built.
# Preserve the deterministic stream and all the old botanical models. A tall
# tree whose root is far *below* the new ground can have its crown right at
# eye level, hence the 3D clearance checks instead of a root-only radius.
static func protect_study(walks:RefCounted)->void:
    var record:Dictionary=preload("res://assets/village/harbor_ridge_study.json").data
    walks.call("add",record.slit,1.13)
    walks.call("add",record.turn,1.46)
    walks.call("add",record.saddle,1.58)
    walks.call("add",record.wood_probe,1.17)
    walks.call("add",record.get("grass_saddle",[]),1.70)
    var pads:Array=[record.plate_xz]
    pads.append_array(record.get("occupied_frontages",record.empty_reserves))
    for row in pads:
        var y:float=float(row[4]) if row.size()>4 else float(record.site[1])
        var n:=ceili((float(row[3])-float(row[2]))/2.24)
        for i in range(n+1):
            var z:=lerpf(row[2],row[3],i*1./n)
            walks.call("add",[[row[0],y,z],[row[1],y,z]],1.48)
    walks.call("add",record.court,1.19)
    # Old marker volumes replaced by the existing A02 exterior and actual
    # neighbouring eave footprints. The open field has no fake rear road.
    for vz in [-14.4,-12.1,-10.0]:
        walks.call("add",[[-183.,19.25,vz],[-174.,19.36,vz],[-165.,19.67,vz]],1.2)
