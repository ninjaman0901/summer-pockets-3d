extends RefCounted
## H: a removable visual overlay only. Mount AFTER anime_landmarks.dress.
## With --no-entry-wash, no instance or render-mesh change is made.
## --keep-entry-v preserves the original angular V-tufts for comparison.
const PART = preload("res://assets/village/EntryWash.glb")
const PAINT = preload("res://lighting/rill_earth.gdshader")
const OLD_ROOTS = [
    Vector3(-249.1223,14.5141,120.0851),
    Vector3(-251.4020,14.5141,121.4346),
    Vector3(-250.2212,14.5141,120.7356),
    Vector3(-248.5270,14.8521,121.2890),
    Vector3(-250.7193,14.8521,122.6790),
    Vector3(-247.8789,15.0871,122.4179),
    Vector3(-249.7942,15.0871,123.8746),
    Vector3(-247.2997,15.2925,123.5986),
    Vector3(-248.8753,15.2925,125.0879),
    Vector3(-246.2156,15.5120,124.2267),
    Vector3(-247.6403,15.5120,125.9363),
    Vector3(-246.8070,15.5120,124.9364),
    Vector3(-245.2388,15.7369,124.9798),
    Vector3(-246.7349,15.7369,127.1113),
    Vector3(-245.8850,15.7369,125.9005),
    Vector3(-244.1641,15.9397,125.5162),
    Vector3(-245.5339,15.9397,127.7590),
    Vector3(-244.7326,15.9397,126.4469),
    Vector3(-243.2937,16.0705,126.1104),
    Vector3(-244.3551,16.0705,128.0242),
    Vector3(-241.7066,16.3091,126.7061),
    Vector3(-242.7172,16.3091,128.9593),
    Vector3(-240.7155,16.4919,127.4808),
    Vector3(-241.4729,16.4919,129.5750),
    Vector3(-239.4726,16.6619,127.6157),
    Vector3(-240.1802,16.6619,130.2577),
    Vector3(-239.7670,16.6619,128.7147),
    Vector3(-238.2170,16.8013,127.7363),
    Vector3(-238.6444,16.8013,130.1230),
    Vector3(-238.4803,16.8013,129.2065),
    Vector3(-237.0733,16.9181,128.4369),
    Vector3(-237.3167,16.9181,130.7422),
    Vector3(-237.1801,16.9181,129.4486),
    Vector3(-235.9705,16.9980,128.1567),
    Vector3(-236.1436,16.9980,130.6295),
    Vector3(-234.2594,17.1257,128.5373),
    Vector3(-234.3351,17.1257,130.8155),
    Vector3(-233.0110,17.2240,128.5812),
    Vector3(-233.0728,17.2240,130.9351),
    Vector3(-231.7135,17.3459,128.5528),
    Vector3(-231.7923,17.3459,130.5565),
    Vector3(-231.7488,17.3459,129.4495),
    Vector3(-230.3623,17.6160,128.1818),
    Vector3(-230.5297,17.6160,130.7723),
    Vector3(-230.4416,17.6160,129.4094),
    Vector3(-229.0484,17.9376,128.6304),
    Vector3(-229.2501,17.9376,130.8704),
    Vector3(-229.1623,17.9376,129.8956),
    Vector3(-227.7223,18.2652,128.9438),
    Vector3(-227.9148,18.2652,130.8090),
    Vector3(-226.5232,18.5486,128.6132),
    Vector3(-226.7870,18.5486,131.1315),
    Vector3(-225.4809,18.8172,129.1691),
    Vector3(-225.6713,18.8172,131.0277),
    Vector3(-225.5757,18.8172,130.0941),
    Vector3(-224.8957,18.9548,128.9819),
    Vector3(-225.1389,18.9548,131.3247),
    Vector3(-223.7522,19.2364,129.1781),
    Vector3(-223.9994,19.2364,131.3969),
    Vector3(-223.9018,19.2364,130.5206),
    Vector3(-221.9865,19.6575,129.1212),
    Vector3(-222.3381,19.6575,131.7560),
    Vector3(-222.1552,19.6575,130.3854),
    Vector3(-220.8328,19.9374,129.3279),
    Vector3(-221.2147,19.9374,131.7867),
    Vector3(-220.2400,20.0956,129.8281),
    Vector3(-220.6057,20.0956,131.9220),
    Vector3(-220.4151,20.0956,130.8305),
    Vector3(-218.7744,20.4481,130.0943),
    Vector3(-219.2948,20.4481,132.3497),
    Vector3(-217.4129,20.7731,130.4704),
    Vector3(-218.0772,20.7731,132.4748),
    Vector3(-216.0887,21.0953,130.9676),
    Vector3(-216.9390,21.0953,132.8108),
    Vector3(-214.6622,21.4368,131.5387),
    Vector3(-215.9811,21.4368,133.6312),
    Vector3(-215.3090,21.4368,132.5649),
    Vector3(-213.2794,21.7707,132.2202),
    Vector3(-215.0641,21.7707,134.3714),
    Vector3(-214.3208,21.7707,133.4754),
    Vector3(-212.3799,22.0988,133.4527),
    Vector3(-213.8907,22.0988,134.8428),
    Vector3(-212.9882,22.0988,134.0124),
    Vector3(-211.3484,22.4169,134.5107),
    Vector3(-213.4473,22.4169,135.9344),
    Vector3(-210.5387,22.7604,135.9037),
    Vector3(-212.7347,22.7604,136.8908),
    Vector3(-210.1998,23.1034,137.4905),
    Vector3(-212.3828,23.1034,137.9835),
    Vector3(-210.1251,23.4197,139.0338),
    Vector3(-212.0770,23.4197,138.9602),
    Vector3(-211.3057,23.4197,138.9893),
    Vector3(-210.2899,23.7031,140.3264),
    Vector3(-212.4769,23.7031,139.8600),
    Vector3(-211.4582,23.7031,140.0773),
    Vector3(-210.4792,23.9755,141.5922),
    Vector3(-212.6027,23.9755,140.8021),
    Vector3(-210.6750,24.1317,142.2872),
    Vector3(-212.9230,24.1317,141.2682),
    Vector3(-211.9133,24.1317,141.7259),
    Vector3(-211.4681,24.4844,143.6837),
    Vector3(-213.7468,24.4844,142.2562),
    Vector3(-212.3102,24.7807,144.7089),
    Vector3(-214.3774,24.7807,143.1115),
    Vector3(-213.1832,25.0582,145.5765),
    Vector3(-214.6597,25.0582,144.2157),
    Vector3(-214.0593,25.0582,144.7690),
    Vector3(-213.3144,25.1682,146.3062),
    Vector3(-215.3301,25.1682,144.2617),
    Vector3(-214.3556,25.3309,147.0153),
    Vector3(-215.8749,25.3309,145.1079),
    Vector3(-215.3210,25.3309,145.8033),
    Vector3(-216.1341,25.5038,148.1746),
    Vector3(-217.3026,25.5038,145.9681),
    Vector3(-216.6634,25.5038,147.1751),
    Vector3(-217.4966,25.5561,148.9522),
    Vector3(-218.3164,25.5561,146.7296),
    Vector3(-218.0819,25.5561,147.3653),
    Vector3(-218.8550,25.5612,149.3650),
    Vector3(-219.4908,25.5612,146.8191),
]

static func _trim(v:MeshInstance3D) -> int:
    if v==null or v.mesh==null or v.mesh.get_surface_count()!=1:
        return 0
    var arr:Array=v.mesh.surface_get_arrays(0)
    var p:PackedVector3Array=arr[Mesh.ARRAY_VERTEX]
    var idx:PackedInt32Array=arr[Mesh.ARRAY_INDEX]
    if idx.size()==0 or idx.size()%3!=0:
        return 0
    var keep:=PackedInt32Array()
    keep.resize(idx.size())
    var count:=PackedInt32Array()
    count.resize(OLD_ROOTS.size())
    var n:=0
    for j in range(0,idx.size(),3):
        var a:=p[idx[j]]
        var b:=p[idx[j+1]]
        var c:=p[idx[j+2]]
        var drop:=false
        if a.x> -254. and a.x< -207. and a.z>117. and a.z<151. and a.y>12.:
            # Cyclic reorder, preserving both windings.
            if a.y>b.y and a.y>c.y:
                var x:=a
                a=b
                b=c
                c=x
            elif b.y>a.y and b.y>c.y:
                var y:=b
                b=a
                a=c
                c=y
            var h:=c.y-a.y
            var w:=a.distance_squared_to(b)
            if absf(a.y-b.y)<.006 and h>.094 and h<.365 and w>.0034 and w<.023:
                var q:=(a+b)*.5
                var lean:=Vector2(q.x-c.x,q.z-c.z).length_squared()
                if lean>.00073 and lean<.031:
                    for i in OLD_ROOTS.size():
                        var r:Vector3=OLD_ROOTS[i]
                        if q.distance_squared_to(r)<.000196:
                            drop=true
                            count[i]+=1
                            break
        if drop:
            continue
        keep[n]=idx[j]
        keep[n+1]=idx[j+1]
        keep[n+2]=idx[j+2]
        n+=3
    if n==0 or idx.size()-n!=OLD_ROOTS.size()*18:
        return 0
    for hits in count:
        if hits!=6:
            return 0
    keep.resize(n)
    arr[Mesh.ARRAY_INDEX]=keep
    var display:=ArrayMesh.new()
    display.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arr)
    display.surface_set_material(0,v.mesh.surface_get_material(0))
    v.mesh=display
    return OLD_ROOTS.size()

static func mount(cove:Node3D) -> void:
    var args:=OS.get_cmdline_user_args()
    if "--no-entry-wash" in args or cove.has_node("EntryWash"):
        return
    var patch:=PART.instantiate() as Node3D
    patch.name="EntryWash"
    for item in patch.find_children("*","MeshInstance3D",true,false):
        var m:=item as MeshInstance3D
        var mat:=ShaderMaterial.new()
        mat.shader=PAINT
        mat.set_shader_parameter("surface_type",1 if m.name=="EntryShale" else 2)
        m.material_override=mat
        m.lod_bias=16.
        m.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
        m.add_to_group("NorthPaint")
    var trimmed:=0
    if "--keep-entry-v" not in args:
        trimmed=_trim(cove.find_child("GrassTerrain",true,false) as MeshInstance3D)
    cove.add_child(patch)
    print("ENTRY_WASH K0..K14 private visual tuft swap=",trimmed,"/120; collision unchanged")
