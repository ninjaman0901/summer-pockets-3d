extends RefCounted
## The entire study is a removable layer. The Kato house itself is never
## instantiated here. No map, quest, teleport or environment is redirected.
const LAYER = "res://assets/village/HarborRidgeStudy.glb"
const HILLSHADE = preload("res://lighting/harbor_ridge_study.gdshader")

static func install(parent: Node3D) -> void:
    if "--old-hill" in OS.get_cmdline_user_args():
        print("RIDGE_STUDY inactive")
        return
    var file:=load(LAYER) as PackedScene
    if not file:
        push_error("Missing harbor ridge study mesh.")
        return
    var layer:=file.instantiate() as Node3D
    layer.name="HarborRidgeStudy"
    for mesh: MeshInstance3D in layer.find_children("*","MeshInstance3D",true,false):
        mesh.lod_bias=32768.
        if String(mesh.name).begins_with("RidgeMantle"):
            var paper:=ShaderMaterial.new()
            paper.shader=HILLSHADE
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
    print("RIDGE_STUDY active meshes=",layer.find_children("*","MeshInstance3D",true,false).size()," hulls=",layer.find_children("*","StaticBody3D",true,false).size())

# Called only by the study map, after the original exclusion set is built.
# Preserve the deterministic stream and all the old botanical models. A tall
# tree whose root is far *below* the new ground can have its crown right at
# eye level, hence the 3D clearance checks instead of a root-only radius.
static func protect_study(walks:RefCounted)->void:
    var record:Dictionary=preload("res://assets/village/harbor_ridge_study.json").data
    walks.call("add",record.slit,1.13)
    walks.call("add",record.turn,1.46)
    walks.call("add",record.saddle,1.58)
    var pads:Array=[record.plate_xz]
    pads.append_array(record.empty_reserves)
    for row in pads:
        var y:float=float(row[4]) if row.size()>4 else float(record.site[1])
        var n:=ceili((float(row[3])-float(row[2]))/2.24)
        for i in range(n+1):
            var z:=lerpf(row[2],row[3],i*1./n)
            walks.call("add",[[row[0],y,z],[row[1],y,z]],1.48)
    # The view cone from the candidate entrance to the existing old roofs.
    # This does not cut a corridor to the water or relocate downhill houses.
    walks.call("add",[[-72.,43.60,-10.68],[-64.,41.53,-9.50],[-53.,38.68,-7.88]],2.25)
    # Only spare the new saddle and short cross-section when in this B study.
    # This soft envelope does not erase the meadow between the two slopes.
    for vz in [-15.9,-13.8,-11.7,-9.6,-8.0]:
        walks.call("add",[[-190.,49.2,vz],[-173.,50.4,vz],[-157.,49.0,vz]],1.5)
