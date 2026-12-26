extends Node3D
## Three in-world lighting states; no image overlay, separate level or baked scene.
## The daytime reference remains the default. Sky, sea, haze and the horizon
## share one sun direction, with a glint that follows the observer, not the HUD.
enum TimeOfDay { DAY, SUNSET, NIGHT }
const PALETTES := ["day","sunset","night"]
const SUN_DIRECTION := Vector3(0.993,0.116,0.061)
const SKY_COLORS := [Color("bedff3"), Color("f8d5a9"), Color("1d4267")]
const SUN_COLORS := [Color(1,0.941,0.818), Color("ffda98"), Color("7394d0")]
const AMBIENT := [Color(0.73,0.82,0.93), Color("e5c59f"), Color("6e8ab7")]
var time_of_day := TimeOfDay.DAY
var _world: WorldEnvironment
var _base: Environment
var _sun: DirectionalLight3D
var _sea: ShaderMaterial
var _sky: ShaderMaterial
var _islands: ShaderMaterial

func _ready() -> void:
	var day := get_parent().get_node_or_null("SummerDaylight")
	if day==null:
		return
	_world = day.get_node("PaintedSkyAndAir")
	_sun = day.get_node("SummerSun")
	# Do not clone the Sky: a spare unrendered sky allocates two unused
	# radiance buffers on Godot 4.4 GLES3. Presets share one live sky.
	_base = _world.environment
	_sky = _base.sky.sky_material as ShaderMaterial
	var surface: MeshInstance3D = day.get_node("SetoInlandSea")
	_sea = surface.mesh.surface_get_material(0) as ShaderMaterial
	var tide:=FileAccess.get_file_as_bytes("res://assets/village/tide_distance.dat")
	if tide.size()==1040*820:
		var distances:=Image.create_from_data(1040,820,false,Image.FORMAT_R8,tide)
		distances.generate_mipmaps()
		_sea.set_shader_parameter("wall_shadow",ImageTexture.create_from_image(distances))
	_islands = ShaderMaterial.new()
	_islands.shader = preload("res://lighting/cape_horizon.gdshader")
	for material in [_sky, _sea, _islands]:
		material.set_shader_parameter("cape_sun",SUN_DIRECTION.normalized())
	_add_horizon()
	var start := 0
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--time="):
			start = maxi(0,PALETTES.find(arg.trim_prefix("--time=")))
	set_time(start)

func set_time(index:int) -> void:
	if not is_instance_valid(_world):
		return
	time_of_day = posmod(index,3) as TimeOfDay
	var mode := int(time_of_day)
	_sun.light_color = SUN_COLORS[mode]
	_sun.light_energy = [0.66,0.76,0.185][mode]
	_sun.shadow_opacity = [0.8,0.63,0.50][mode]
	if mode==TimeOfDay.SUNSET:
		_sun.look_at(_sun.global_position-SUN_DIRECTION,Vector3.UP)
	else:
		_sun.rotation=Vector3(-0.855211,0.750492,0.0)
	for materials in [_sky, _sea, _islands]:
		materials.set_shader_parameter("cape_time",mode)
	for painted in get_tree().get_nodes_in_group("NorthPaint"):
		painted.material_override.set_shader_parameter("cape_time",mode)
	for lamp in get_tree().get_nodes_in_group("AnimeNightLamp"):
		lamp.visible = (mode != TimeOfDay.DAY)
		if lamp is Light3D:
			lamp.light_energy = [0.0, 0.85, 2.35][mode]
	for env in [_base,_world.environment]:
		env.ambient_light_color=AMBIENT[mode]
		env.ambient_light_energy=[0.84,0.81,0.39][mode]
		env.fog_light_color=SKY_COLORS[mode]
		env.fog_light_energy=[1.0,1.0,0.83][mode]

func _input(event:InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo and event.physical_keycode==KEY_T:
		var atlas := get_parent().find_child("IslandAtlas",true,false) as Control
		if atlas != null and atlas.visible:
			return
		set_time(int(time_of_day)+1)
		get_viewport().set_input_as_handled()

func _add_horizon() -> void:
	# Distant scenery only, below the scale of the walking map. The gaps leave
	# open sea between the ridges and the sky, especially behind the shrine.
	# An elongated axial crest gives each islet a different outline in profile.
	var ridges := [
		[440.,-129.,121.,28.,61.,1.45],
		[580.,131.,112.,29.,53.,1.28],
		[702.,-322.,164.,42.,51.,1.74],
		[850.,315.,180.,34.,50.,1.24],
		[360.,-66.,65.,20.,39.,1.28],
		[567.,-655.,213.,47.,69.,0.79],
		[293.,-558.,107.,38.,66.,-0.22],
		[723.,65.,295.,57.,63.,1.52],
		[202.,641.,94.,20.,43.,-0.39],
		[-331.,767.,148.,24.,55.,0.71],
		[302.,276.,53.,13.,30.,1.93],
		[221.,375.,74.,23.,45.,0.96],
		[480.,471.,170.,43.,100.,1.87],
		# Northern bay. A gap in the silhouettes keeps the sea horizon open.
		[-771.,-589.,142.,33.,68.,-.37],
		[-406.,-575.,151.,38.,69.,.44],
		[-320.,-430.,148.,31.,64.,1.06],
		[-661.,-803.,101.,26.,60.,.26],
		# Four wooded offshore folds for the high school overlook. Their
		# elevations are illustrative; none are landable, navigable or a pier.
		[-132.,-764.,153.,57.,61.,-.126],
		[118.,-819.,146.,79.,76.,-.555],
		[370.,-808.,196.,65.,71.,-.755],
		[416.,-418.,165.,66.,56.,-1.075],
	]
	# One indexed mesh, one material and no recurring CPU work.
	var vertices := PackedVector3Array()
	var indices := PackedInt32Array()
	var tints := PackedColorArray()
	for i in ridges.size():
		var row:Array = ridges[i]
		var anchor := Vector3(row[0],-2.,row[1])
		var basis := Basis(Vector3.UP,row[5])
		var phase := 2.739*i+0.08
		var offset := vertices.size()
		const SEGMENTS := 88
		const ROWS := 12
		for a in range(SEGMENTS+1):
			var x := a*2.0/SEGMENTS-1.
			var bulge := pow(maxf(0.,1.-x*x),0.69)
			var profile := 0.69+0.21*sin(6.8*x+phase)+0.109*sin(13.8*x-0.77*phase)+0.061*cos(27.8*x+phase)
			profile += 0.03*cos(56.7*x-phase)+0.032*sin(91.*x+phase)
			if (row[0] < -300. and row[1] < -395.) or i>=17:
				# Low wooded capes: broad, rounded folds, not alpine spikes.
				profile=.818+.127*sin(5.45*x+phase)+.054*sin(11.2*x-phase)+.029*cos(29.1*x+phase)+.017*cos(74.5*x+phase)
			var wave := 0.14*sin(4.8*x+phase)
			for b in range(ROWS+1):
				var z := b*2.0/ROWS-1.
				var ridge := pow(maxf(0.,1.-z*z),0.82)
				var y := bulge * ridge * profile * (1.+0.09*sin(11.*x+8.*z+phase)+0.03*cos(23.*x-14.*z))
				var p := Vector3(row[2]*x,row[3]*y,row[4]*(z*bulge+wave))
				vertices.append(anchor+basis*p)
				tints.append(Color(y,0.47+0.29*z+0.123*sin(29.*x+phase),0.38+0.26*sin(phase),0.0 if i>=17 else 1.0))
				if a>0 and b>0:
					var j := offset+a*(ROWS+1)+b
					indices.append_array(PackedInt32Array([j-ROWS-2,j-1,j,j-ROWS-2,j,j-ROWS-1]))
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX]=vertices
	arrays[Mesh.ARRAY_COLOR]=tints
	arrays[Mesh.ARRAY_INDEX]=indices
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
	var hills := MeshInstance3D.new()
	hills.name="DistantRidges"
	hills.mesh=mesh
	hills.material_override=_islands
	hills.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(hills)
