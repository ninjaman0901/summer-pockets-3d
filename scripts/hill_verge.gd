extends RefCounted
## Summer reed and wood fern. Every clump is a single root with tapered
## dimensional blades: neither a cutout nor a camera-facing card.
var v:=PackedVector3Array()
var n:=PackedVector3Array()
var c:=PackedColorArray()
var i:=PackedInt32Array()
var mid:=PackedInt32Array()
var far:=PackedInt32Array()
var rng:=RandomNumberGenerator.new()

func stroke(point:Vector3,tangent:Vector3,normal:Vector3,r:float,k:float)->int:
    var start:=v.size()
    v.append(point-tangent*r)
    v.append(point+tangent*r)
    n.append(normal)
    n.append(normal)
    c.append(Color(k,.0,.0))
    c.append(Color(minf(1.,k+.05),.0,.0))
    return start

func edge(a:int,b:int,stage:int)->void:
    var k:=PackedInt32Array([a,a+1,b,b,a+1,b+1])
    i.append_array(k)
    if stage>=1:mid.append_array(k)
    if stage>=2:far.append_array(k)

func mesh(kind:int)->ArrayMesh:
    rng.seed=57289+kind
    var count:=[16,10,22][kind] as int
    for j in count:
        var th:=j*2.39996+rng.randf_range(-.23,.23)
        var axis:=Vector3(cos(th),0.,sin(th))
        var ortho:=Vector3(sin(th),0.,-cos(th))
        var radial:=Vector3.UP
        var spread:=rng.randf_range(.27,.69)
        var a:=axis*rng.randf_range(.006,.061)
        var stem:float=rng.randf_range(.63,1.08)-.28*(spread-.4)
        var r:float=rng.randf_range(.013,.027) if kind==0 else rng.randf_range(.036,.057)
        var u:Vector3=axis*spread
        if kind==2:
            stem*=.83
            u*=1.41
        if kind==1:
            r*=.59
            u*=1.33
        var stage:=2 if j<5 else 1 if j<9 else 0
        var f:=rng.randf_range(.0,.16)
        var p0:=stroke(a-Vector3.UP*.133,ortho,(ortho*.34+radial*.57-axis).normalized(),r*.60,f)
        var p1:=stroke(a+u*.19+radial*stem*.57,ortho,(radial*.8-axis).normalized(),r,.33+f)
        var p2:=stroke(a+u*.63+radial*stem*.89,(ortho+.29*axis).normalized(),radial,r*.69,.65+f)
        var p3:=stroke(a+u+radial*(stem*(1.-spread*.395)),ortho,(axis*.36+radial).normalized(),.0004,.85+f)
        edge(p0,p1,stage)
        edge(p1,p2,stage)
        edge(p2,p3,stage)
        if kind==1:
            for k in 5:
                var frac:=k/5.
                var q:=v[p1].lerp(v[p2],frac)+ortho*(1.-frac*.28)*r
                for sign_ in [-1.,1.]:
                    var center:Vector3=q+ortho*float(sign_)*(.098-.041*frac)+axis*.097
                    var t0:=stroke(q,axis,radial,.016,.37+frac*.19+f)
                    var t1:=stroke(center,axis,radial,.0002,.71+f)
                    edge(t0,t1,stage if k%2==0 else 0)
    var arr:=[];arr.resize(Mesh.ARRAY_MAX)
    arr[Mesh.ARRAY_VERTEX]=v
    arr[Mesh.ARRAY_NORMAL]=n
    arr[Mesh.ARRAY_COLOR]=c
    arr[Mesh.ARRAY_INDEX]=i
    var obj:=ArrayMesh.new()
    obj.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arr,[],{.042:mid,.113:far})
    var mat:=ShaderMaterial.new()
    mat.shader=preload("res://lighting/hill_verge.gdshader")
    mat.set_shader_parameter("family",kind)
    obj.surface_set_material(0,mat)
    return obj
