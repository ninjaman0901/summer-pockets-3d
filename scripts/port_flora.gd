extends RefCounted
## Hand-shaped summer planters. Fifteen rooted rosettes share one material and
## one indexed mesh. Bent lobes, midribs and slender flower stalks are geometry.
var points:=PackedVector3Array()
var normals:=PackedVector3Array()
var tones:=PackedColorArray()
var ix:=PackedInt32Array()
var seedling:=RandomNumberGenerator.new()
func rnd(lo:float,hi:float)->float:return seedling.randf_range(lo,hi)
func vert(p:Vector3,n:Vector3,c:Color)->int:
	points.append(p)
	normals.append(n.normalized())
	tones.append(c)
	return points.size()-1
func patch(a:int,b:int,c:int,d:int)->void:
	ix.append_array(PackedInt32Array([a,b,c,c,b,d]))
func bloom(p:Vector3,a:float,blue:float)->void:
	var ray:=Vector3(cos(a),0.,sin(a))
	var axis:=Vector3(-ray.z,0.,ray.x)
	var center:=p+ray*rnd(.018,.07)+Vector3.UP*rnd(.312,.405)
	var n:=(Vector3.UP*.82+ray*rnd(.21,.83)).normalized()
	var tangent:=n.cross(axis).normalized()
	var r:=rnd(.027,.042)
	for k in 3:
		var turn:=a+2.09439*k
		var v:=Vector3(cos(turn),0.,sin(turn))
		vert(p+v*.004,v,Color("#526b31"))
		vert(center+v*.0027,v,Color("#699047"))
		var next:=turn+2.09439
		v=Vector3(cos(next),0.,sin(next))
		vert(p+v*.004,v,Color("#526b31"))
		var j:=vert(center+v*.0027,v,Color("#699047"))
		patch(j-3,j-2,j-1,j)
	var tint:=Color("#fff8e8").lerp(Color("#b5c8fa"),blue)
	for k in 5:
		var turn:=PI*.4*k+a
		var forward:=(axis*cos(turn)+tangent*sin(turn))*r
		var side:=(tangent*cos(turn)-axis*sin(turn))*.375*r
		var i:=vert(center-.25*side,n,Color("#e2cf9c"))
		vert(center+.25*side,n,Color("#f7dc92"))
		vert(center+.67*forward-side,n-.18*ray,tint)
		vert(center+.67*forward+side,n-.18*ray,tint)
		vert(center+forward-.49*side+n*(r*.175),n,tint.lightened(.15))
		vert(center+forward+.49*side+n*(r*.175),n,tint.lightened(.15))
		patch(i,i+1,i+2,i+3)
		patch(i+2,i+3,i+4,i+5)
func rosette(o:Vector3,shade:float)->void:
	var l:=Vector3(.196,0.,0.)
	var w:=Vector3(0.,0.,.129)
	var soil:=o+Vector3.UP*.0096
	var start:=vert(soil-l-w,Vector3.UP,Color("#524c36"))
	vert(soil+l-w,Vector3.UP,Color("#524c36"))
	vert(soil-l+w,Vector3.UP,Color("#45392d"))
	vert(soil+l+w,Vector3.UP,Color("#45392d"))
	patch(start,start+1,start+2,start+3)
	var rot:=rnd(0.,TAU)
	var plant:=o+Vector3(rnd(-.012,.012),.0,rnd(-.017,.017))
	if o.x>15.99:plant.x-=.064
	var base:=Color("#365d39").lerp(Color("#536c30"),shade)
	var tip:=Color("#79ad59").lerp(Color("#b3ca62"),shade)
	for k in 23:
		var t:=k/22.
		var angle:=rot+k*2.399963+rnd(-.145,.145)
		var dir:=Vector3(cos(angle),0.,sin(angle))
		var along:=Vector3(-dir.z,0.,dir.x)
		var h:=rnd(.18,.235)+.142*t
		var length:=rnd(.138,.208)*(1.-.6*t)
		var half:=rnd(.023,.049)
		var warmth:=rnd(-.11,.12)
		var twist:=rnd(-.45,.45)
		for j in 5:
			var u:=.25*j
			var reach:=length*(.05+.95*pow(u,1.18))
			var center:=plant+dir*reach+Vector3.UP*h*(u-.69*(1.-t)*u*u)+along*(twist*reach*u*.37)
			var width:=half*(.125+.93*sin(PI*pow(u,.9)))*(.28 if j==4 else 1.)
			var light:=base.lerp(tip,clampf(.055+.81*u+.131*t+warmth,0.,1.))
			var normal:=(Vector3.UP*(.6+u)-dir*(1.-u*.98)).normalized()
			for line in [-1,0,1]:
				var v:=center+along*(width*float(line))+Vector3.UP*(width*(.386 if line==0 else twist*u*float(line)))
				if o.x>15.99:v.x=minf(v.x,16.058)
				vert(v,normal+along*(.47*float(line)),light.lightened(.105) if line==0 else light)
			if j:
				var i:=points.size()-6
				patch(i,i+1,i+3,i+4)
				patch(i+1,i+2,i+4,i+5)
	if seedling.randf()<.91:
		bloom(plant,rot,rnd(.18,.82))
		if seedling.randf()<.61:bloom(plant,rot+PI,.08)
func make()->ArrayMesh:
	seedling.seed=569813
	for pos in [Vector2(14.,10.64),Vector2(16.,10.64),Vector2(15.88,12.48)]:
		for k in range(-2,3):
			rosette(Vector3(pos.x,.257,pos.y+k*.32),rnd(.18,.93))
	var data:=[]
	data.resize(Mesh.ARRAY_MAX)
	data[Mesh.ARRAY_VERTEX]=points
	data[Mesh.ARRAY_NORMAL]=normals
	data[Mesh.ARRAY_COLOR]=tones
	data[Mesh.ARRAY_INDEX]=ix
	var mesh:=ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,data)
	var mat:=StandardMaterial3D.new()
	mat.vertex_color_use_as_albedo=true
	mat.vertex_color_is_srgb=true
	mat.roughness=1.
	mat.cull_mode=BaseMaterial3D.CULL_DISABLED
	mesh.surface_set_material(0,mat)
	return mesh
