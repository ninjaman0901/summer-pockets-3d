extends RefCounted
## Load once after the N terrain is attached. "at" is the water plane in
## the parent's coordinate system. No collider is installed on the water.
const POOL := preload("res://assets/village/RainPool.glb")
const MIRROR := preload("res://lighting/pond_mirror.gdshader")
const BANK := preload("res://lighting/pond_detail.gdshader")
const KINDS := {"BankGranite":0, "SubmergedFlakes":1, "MayBrush":2, "LowSedge":2, "PoolRootwood":3, "PoolCrown":4}

static func apply_to(parent: Node3D, at: Vector3 = Vector3(-546.0,16.4,253.0), phase: int = 0) -> Node3D:
    if parent.has_node("RainPool"):
        return parent.get_node("RainPool") as Node3D
    var unit := POOL.instantiate() as Node3D
    unit.name = "RainPool"
    unit.position = at
    var water := ShaderMaterial.new()
    water.shader = MIRROR
    water.set_shader_parameter("cape_time",phase)
    var ink: Array[ShaderMaterial] = []
    for k in range(5):
        var pigment := ShaderMaterial.new()
        pigment.shader = BANK
        pigment.set_shader_parameter("finish",k)
        ink.append(pigment)
    for child in unit.find_children("*","MeshInstance3D",true,false):
        var part := child as MeshInstance3D
        var label := String(part.name)
        if label=="RainMirror":
            # The glTF mirror has a perfectly planar AABB. At y=16.4 a 1e-6
            # transformed thickness can collapse to one float and get culled
            # in Compatibility mode. Expand only the *visibility* bounds, not
            # the pond, water level, submerged contact points, or collision.
            part.extra_cull_margin=84.0
            part.material_override=water
            part.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
            part.lod_bias=32768.0
        elif KINDS.has(label):
            part.material_override=ink[int(KINDS[label])]
            part.lod_bias=3.25
            if label in ["SubmergedFlakes","LowSedge"]:
                part.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
                part.visibility_range_end=42.0
                part.visibility_range_end_margin=5.0
            elif label=="BankGranite":
                part.lod_bias=16.0
            elif label=="MayBrush":
                part.visibility_range_end=84.0
                part.visibility_range_end_margin=8.0
    parent.add_child(unit)
    return unit
