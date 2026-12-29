extends Node3D
## Batch 07. The game chooses this west lot. The frames establish neither
## its address nor a teleport to it. One world and one continuous floor.
const ORIGIN:=Vector3(-411.,4.72,55.)
const ENTRANCE:=Vector3(-409.126,4.72,60.70)
const BLOCK:=preload("res://assets/village/WestClinic.glb")
const FINISH:=preload("res://lighting/clinic_bay.gdshader")
const HELPERS:=preload("res://scripts/anime_landmarks.gd")
const KINDS:={"Boards":1,"OpaqueGlass":2,"Fishscale":3,"Cotton":4,"OiledOak":5,"TiledFloor":6,"Hedges":8,"Enamel":9,"Fluorescent":10}
var entry_open:=0.
var ward_open:=0.
var visitor:CharacterBody3D
var doors:Array[AnimatableBody3D]=[]
var _ignore_planting:Array[StaticBody3D]=[]
var _ticks:=0
var _entry_delay:=0.
var _ward_delay:=0.

func _ready()->void:
	position=ORIGIN
	var building:Node3D=BLOCK.instantiate()
	building.name="SeasidePractice"
	add_child(building)
	var materials:={}
	for part:MeshInstance3D in building.find_children("*","MeshInstance3D",true,false):
		var key:=String(part.name)
		part.lod_bias=24.
		if key=="Dune":
			var verge:=ShaderMaterial.new()
			verge.shader=preload("res://lighting/clinic_verge.gdshader")
			part.material_override=verge
			continue
		if key=="ClearLight":
			var glass:=StandardMaterial3D.new()
			glass.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA
			glass.albedo_color=Color(.77,.913,.997,.044)
			glass.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
			glass.cull_mode=BaseMaterial3D.CULL_DISABLED
			glass.depth_draw_mode=BaseMaterial3D.DEPTH_DRAW_DISABLED
			part.material_override=glass
			part.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			continue
		var k:=int(KINDS.get(key,0))
		if not materials.has(k):
			var m:=ShaderMaterial.new()
			m.shader=FINISH
			m.set_shader_parameter("surface_kind",k)
			materials[k]=m
		part.material_override=materials[k]
		part.add_to_group("NorthPaint")
		if k==10:part.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	# Collider and visible leaf share a transform. Never hide a blocked doorway.
	for j in 4:
		var side:float=1. if j%2 else -1.
		var pivot:=Vector3(1.874,0.,5.70+side*.76) if j<2 else Vector3(-4.85+side*.436,0.,4.529)
		var n:String=["FrontNorth","FrontSouth","WardWest","WardEast"][j]
		var part:=building.get_node(n) as MeshInstance3D
		var body:=AnimatableBody3D.new()
		body.name=n+"Hinge" if j<2 else n+"Slide"
		body.sync_to_physics=false
		body.position=pivot
		add_child(body)
		part.reparent(body,true)
		body.collision_mask=2
		var shape:=CollisionShape3D.new()
		var box:=BoxShape3D.new()
		box.size=Vector3(.081,2.109,.752) if j<2 else Vector3(.868,2.219,.078)
		shape.position=Vector3(0.,1.063,-side*.38) if j<2 else Vector3(0.,1.117,0.)
		shape.shape=box
		body.add_child(shape)
		doors.append(body)
	for slab:StaticBody3D in find_children("*","StaticBody3D",true,false):
		# Keep the existing terrain probes, RNG stream and actual standing trees.
		# All starting points are outside this private apron.
		slab.collision_layer=0
		_ignore_planting.append(slab)
	HELPERS._add_sign(self,"関\n係\n者\n以\n外",Vector3(4.269,.221,12.99),PI*.5,.00187,Color("263138"),57,-20.)
	HELPERS._add_sign(self,"立\n入\n禁\n止",Vector3(4.269,.166,13.131),PI*.5,.00187,Color("263138"),57,-20.)
	HELPERS._add_interior_light(self,Vector3(-3.48,2.48,2.28),3.95,Color("fff4ec"),.46)
	HELPERS._add_interior_light(self,Vector3(-4.66,2.36,5.96),4.7,Color("fff7e8"),.41)
	HELPERS._add_interior_light(self,Vector3(.126,2.49,5.74),3.55,Color("fff8ee"),.33)
	HELPERS._add_night_lamp(self,Vector3(1.51,2.22,5.72),3.7,Color("ffd69e"))

func _physics_process(delta:float)->void:
	if _ticks<6:
		_ticks+=1
		if _ticks==6:
			for slab in _ignore_planting:slab.collision_layer=1
			_ignore_planting.clear()
			visitor=get_node_or_null("../../Player") as CharacterBody3D
		else:return
	if not is_instance_valid(visitor):return
	var q:=visitor.global_position-global_position
	if q.length_squared()>1250. and entry_open==0. and ward_open==0.:return
	var grounded:bool=q.y>-.8 and q.y<1.93
	if grounded and absf(q.x-1.874)<2.81 and absf(q.z-5.7)<1.43:
		_entry_delay=.57
	else:_entry_delay=maxf(.0,_entry_delay-delta)
	if grounded and absf(q.x+4.85)<1.95 and absf(q.z-4.529)<2.07:
		_ward_delay=.53
	else:_ward_delay=maxf(.0,_ward_delay-delta)
	var open_a:=move_toward(entry_open,1. if _entry_delay>0. else .0,delta*(3.89 if _entry_delay>0. else 1.65))
	var open_b:=move_toward(ward_open,1. if _ward_delay>0. else .0,delta*(3.67 if _ward_delay>0. else 1.87))
	if entry_open!=open_a:
		entry_open=open_a
		var angle:float=PI*.50*smoothstep(0.,1.,open_a)
		doors[0].rotation.y=-angle
		doors[1].rotation.y=angle
	if ward_open!=open_b:
		ward_open=open_b
		var dx:float=.872*smoothstep(0.,1.,open_b)
		doors[2].position.x=-4.85-.436-dx
		doors[3].position.x=-4.85+.436+dx
