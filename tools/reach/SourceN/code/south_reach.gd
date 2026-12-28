extends RefCounted
## N: one terrestrial patch, one world-space assembly; no teleports or
## alternate level. The cave, rill, lamps and ship are the other branch.
const TENTS := preload("res://assets/village/CampGrounded.glb")
const BOAR := preload("res://assets/village/YoungBoar.glb")
const BOWL := preload("res://scripts/pond_setup.gd")
const SWARD := preload("res://scripts/summer_sward.gd")
const DIRT := "res://lighting/south_reach.dat"
static var _axis:ImageTexture

static func brush() -> ImageTexture:
	if _axis==null:
		var bytes:=FileAccess.get_file_as_bytes(DIRT)
		assert(bytes.size()==1400*800*2)
		var bitmap:=Image.create_from_data(1400,800,false,Image.FORMAT_RG8,bytes)
		bitmap.generate_mipmaps()
		_axis=ImageTexture.create_from_image(bitmap)
	return _axis

static func mount(unit:Node3D) -> void:
	var material:=SWARD.paint(2)
	material.set_shader_parameter("south_earth",brush())
	for label in ["GrassTerrain","EarthRock","BasinEarth"]:
		var land:=unit.find_child(label,true,false) as MeshInstance3D
		if land!=null:
			land.material_override=material
			land.lod_bias=1024.0
	# Extra contact meshes are independent of the two instanced, textured
	# kit meshes. None replace the original cove's floor or the pond water.
	var camp:=TENTS.instantiate() as Node3D
	camp.name="PairedCamp"
	camp.position=Vector3(-535.5,18.425,273.6)
	unit.add_child(camp)
	# A low ember, not a standing torch or a broad orange halo.
	var glow:=OmniLight3D.new()
	glow.name="Embers"
	glow.position=Vector3(-1.44,.2636154,1.98)
	glow.omni_range=1.78
	glow.omni_attenuation=1.5
	glow.light_color=Color("ff9c60")
	glow.light_energy=.28
	glow.shadow_enabled=false
	camp.add_child(glow)
	var pond:=BOWL.apply_to(unit)
	var mirror:=pond.find_child("RainMirror",true,false) as MeshInstance3D
	if mirror!=null:
		mirror.add_to_group("NorthPaint")
	var boar:=BOAR.instantiate() as Node3D
	boar.name="YoungBoar"
	boar.position=Vector3(.865,0.,-6.775)
	boar.rotation.y=-.802851456
	pond.add_child(boar)
	var contact:=StaticBody3D.new()
	contact.name="Drinking"
	boar.add_child(contact)
	for pair in [[Vector3(0.,.298,-.062),Vector3(.262,.47,.55)],[Vector3(0.,.204,.31),Vector3(.167,.307,.266)]]:
		var piece:=CollisionShape3D.new()
		var box:=BoxShape3D.new()
		box.size=pair[1]
		piece.position=pair[0]
		piece.shape=box
		contact.add_child(piece)
	for sample in [camp,boar]:
		for child in sample.find_children("*","MeshInstance3D",true,false):
			var part:=child as MeshInstance3D
			part.lod_bias=12.
			part.visibility_range_end=104. if sample==camp else 51.
			part.visibility_range_end_margin=5.

