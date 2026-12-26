extends RefCounted
## A tree is a single rooted model. Five silhouettes use the same fork and
## crown positions across their index-only LODs. No camera-facing impostors.
var vs:=PackedVector3Array()
var ns:=PackedVector3Array()
var uv:=PackedVector2Array()
var local_light:=PackedVector2Array()
var close:=PackedInt32Array()
var middle:=PackedInt32Array()
var distant:=PackedInt32Array()
var rng:=RandomNumberGenerator.new()

func tri(a:int,b:int,c:int,lod:int)->void:
	close.append(a);close.append(b);close.append(c)
	if lod>=1:
		middle.append(a);middle.append(b);middle.append(c)
	if lod>=2:
		distant.append(a);distant.append(b);distant.append(c)

func axis(ang:float)->Vector3:
	return Vector3(cos(ang),0.,sin(ang))

func branch(points:Array,radii:Array,count:int,lod:int,flute:=false)->void:
	var first:=vs.size()
	var previous:=Vector3.RIGHT
	var travel:=0.
	var roll:=rng.randf_range(-PI,PI)
	for j in points.size():
		var p:Vector3=points[j]
		var a:Vector3=points[maxi(0,j-1)]
		var b:Vector3=points[mini(j+1,points.size()-1)]
		travel+=p.distance_to(a)
		var tangent:Vector3=(b-a).normalized()
		if absf(previous.dot(tangent))>.927:previous=Vector3.BACK
		var w:=previous.cross(tangent).normalized()
		var v:=tangent.cross(w).normalized()
		previous=v
		for i in count:
			var t:=float(i)/count
			var phi:=roll+TAU*t
			var n:=v*cos(phi)+w*sin(phi)
			var taper:float=radii[j]
			if flute:taper*=1.+.097*sin(3.*phi+1.07)+.055*sin(4.*phi+travel*3.)
			vs.append(p+n*taper)
			ns.append(n)
			uv.append(Vector2(-2.-t,travel))
			local_light.append(Vector2(.19+.59*p.y+.048*sin(4.5*phi),-1.))
			if j==0:continue
			var k:=first+(j-1)*count
			var s:=k+i
			var e:=k+(i+1)%count
			tri(s,s+count,e,lod)
			tri(e,s+count,e+count,lod)

func leaves(p:Vector3,x:Vector3,y:Vector3,light:float,level:int,fringe:float)->void:
	var corner:=Vector2(rng.randi_range(0,1),rng.randi_range(0,1))
	var n:=y.cross(x).normalized()
	var start:=vs.size()
	for t in [Vector2(0,0),Vector2(0,1),Vector2(1,1),Vector2(1,0)]:
		var pos:Vector3=p+x*(2.*t.x-1.)+y*(1.-2.*t.y)
		vs.append(pos)
		ns.append(n)
		uv.append((corner+t)*.5)
		local_light.append(Vector2(light+(pos.y-.715)*.59,fringe))
	tri(start,start+1,start+2,level)
	tri(start,start+2,start+3,level)

func pad(p:Vector3,r:float,h:float,phase:float,light:float,small:bool)->void:
	# Tilting, intersecting sprays hide the interior; the individual tips on
	# the perimeter receive the sun. Keep every main tip at grazing angles.
	for i in 4:
		var a:=phase+i*PI/3.
		var radial:=axis(a)
		var across:=axis(a+PI*.5)
		var up:Vector3
		if i==3:
			up=(radial+Vector3.UP*.19).normalized()*r*.93
		else:
			up=(Vector3.UP+radial*(.32*cos(a*2.82))).normalized()*h
		var pos:=p+Vector3.UP*(.065*float(i-1)*h)
		var half:=r*(.97+.09*sin(a*1.49))
		leaves(pos,across*half,up,light-.052,2 if not small or i<2 else 1,.06)
	for i in (4 if small else 9):
		var a:=phase+i*2.39996
		var radial:=axis(a)
		var across:=axis(a+PI*.5)
		var alt:=rng.randf_range(-.515,.82)
		var pos:=p+radial*r*sqrt(1.-alt*alt)*rng.randf_range(.557,.763)+Vector3.UP*h*alt
		var across_w:=across*(r*rng.randf_range(.382,.67))
		var tips:=(Vector3.UP*(1.-alt*.53)-radial*(.21+alt*.68)).normalized()*h*rng.randf_range(.478,.784)
		leaves(pos,across_w,tips,light+.067+alt*.076,1 if i<3 else 0,.68)
		if i%2==0 and not small:
			# The little light-catching leaflet must hinge into its parent,
			# not hover parallel to it when seen edge-on from the shrine.
			var fleck:=pos+radial*.051*r+Vector3.UP*h*rng.randf_range(.024,.151)
			var base:=(across*.74+radial*.671).normalized()*across_w.length()*.512
			leaves(fleck,base,tips*.56-across*.067*h,light+.096,0,1.)

func model(profile:int,material:ShaderMaterial)->ArrayMesh:
	rng.seed=191389+profile*3371
	var wind:=axis(.73*profile+.36)
	var lean:=wind*rng.randf_range(.023,.082)
	var drift:=axis(.73*profile+1.94)*rng.randf_range(.028,.049)
	var size:float=[1.03,.93,1.19,.91,1.07][profile]
	var height:float=[.98,1.09,.94,1.01,.935][profile]
	var up:=Vector3.UP*height
	var trunk:=[-up*.092,up*.018,up*.13+drift*.21,up*.284+drift*.37+lean*.14,up*.44+lean*.45-drift*.31,up*.58+lean*.6+drift*.08,up*.706+lean*.83+drift,up*.835+lean]
	var thick:float=[1.04,.927,1.147,.908,.992][profile]
	var gauges:=[.051,.036,.028,.023,.019,.013,.009,.0036]
	for i in gauges.size():gauges[i]*=thick
	branch(trunk,gauges,9,2,true)
	for i in 5:
		var root:=axis(i*TAU/5.+.19)
		var offset:=root*rng.randf_range(.057,.126)
		branch([up*.105,offset*.321+up*.026,offset-up*.048],[.017,.015,.003],5,0)
	var count:int=[8,8,9,10,8][profile]
	for i in count:
		var t:=float(i)/float(count-1)
		var a:=i*2.399963+rng.randf_range(-.205,.20)+profile*.14
		var grow:=axis(a)
		var split:=axis(a+PI*.5)
		var radius:=((.264+.041*sin(a*1.31))*(1.-pow(t,2.1)*.54))*size
		var top:=.541+.299*t+rng.randf_range(-.048,.049)
		if profile==3:top+=.068*sin(i*.47+.34)
		if profile==1:top+=.039
		var knot:Vector3=trunk[3+int(t*2.7)]
		var tip:=up*top+grow*radius+lean*(.63+top*.51)
		var elbow:=knot.lerp(tip,.49)+split*rng.randf_range(-.076,.044)-up*rng.randf_range(.011,.029)
		var knuckle:=elbow.lerp(tip,.56)+grow*.022
		branch([knot,elbow,knuckle,tip],[.0145-.004*t,.0108,.0064,.003],5,1)
		var spread:=rng.randf_range(.191,.257)*size
		var depth:=spread*rng.randf_range(.58,.86)
		var light:=rng.randf_range(-.068,.042)
		pad(tip,spread,depth,a,light,false)
		for j in 2:
			var side:=1. if j==0 else -1.
			var arm:=axis(a+side*rng.randf_range(.66,1.51))
			var twig:=knuckle+arm*spread*rng.randf_range(.61,.89)+up*rng.randf_range(.008,.094)
			var joint:=knuckle.lerp(twig,.54)+grow*.014
			branch([knuckle,joint,twig],[.006,.004,.0016],4,0)
			if j==0:
				pad(twig,spread*.61,depth*.69,a+.32,light+.059,true)
			else:
				var ends:=(Vector3.UP+arm*.35).normalized()
				leaves(twig,split*spread*.52,ends*depth*.65,light+.072,1,.64)
				leaves(twig,grow*spread*.49,up*depth*.72,light+.064,0,.72)
	pad(trunk[-1]+up*.092,.211*size,.153,.31,.043,false)
	var arrays:=[]
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX]=vs
	arrays[Mesh.ARRAY_NORMAL]=ns
	arrays[Mesh.ARRAY_TEX_UV]=uv
	arrays[Mesh.ARRAY_TEX_UV2]=local_light
	arrays[Mesh.ARRAY_INDEX]=close
	var mesh:=ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays,[],{.0049:middle,.017:distant})
	mesh.surface_set_material(0,material)
	return mesh
