extends RefCounted
## Applies Torishirojima's S-tier unified anime painted-surface shader, draw-distance
## settings, native painterly leaf-spray foliage (lane_sprays.gdshader + leaf_ink.dat),
## razor-sharp Japanese calligraphy Label3D signage, and cozy sunset/night warm OmniLight3D pools
## to anime-rebuilt/added landmarks and walkable interiors (Kato, Canteen, Hideout, Shrine, Lighthouse, LittleShop, SchoolInterior, KamomeCove).
const SHADER := preload("res://lighting/anime_building.gdshader")
const SPRAYS_SHADER := preload("res://lighting/lane_sprays.gdshader")
const BOWERS := preload("res://scripts/lane_bowers.gd")
const FINISH_MAP := {
	"TimberWood": 0,
	"WoodPlaster": 0,
	"KawaraRoof": 1,
	"Stonework": 2,
	"MetalTrim": 3,
	"WindowGlass": 4,
	"LampGlow": 5,
	"PlasterWall": 6,
	"PaintedCloth": 7,
	"EarthRock": 8,
}

static var _spray_mesh: ArrayMesh = null
static var _jp_font: SystemFont = null

static func _get_font() -> SystemFont:
	if _jp_font == null:
		_jp_font = SystemFont.new()
		_jp_font.font_names = PackedStringArray(["Noto Serif CJK JP", "Noto Sans CJK JP", "Noto Sans CJK SC", "Source Han Sans CN", "sans-serif"])
	return _jp_font

static func _get_spray_mesh() -> ArrayMesh:
	if _spray_mesh != null:
		return _spray_mesh
	var bytes := FileAccess.get_file_as_bytes("res://assets/village/leaf_ink.dat")
	var img := Image.create_from_data(768, 768, false, Image.FORMAT_RG8, bytes)
	img.generate_mipmaps()
	var tex := ImageTexture.create_from_image(img)
	var mat := ShaderMaterial.new()
	mat.shader = SPRAYS_SHADER
	mat.set_shader_parameter("strokes", tex)
	_spray_mesh = BOWERS._spray(mat, true)
	return _spray_mesh

static func _add_foliage(parent: Node3D, clumps: Array) -> void:
	if clumps.is_empty():
		return
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = _get_spray_mesh()
	mm.instance_count = clumps.size()
	for i in clumps.size():
		var c: Array = clumps[i]
		var pos := Vector3(c[0], c[1], c[2])
		var sc := Vector3(c[3], c[4], c[5])
		var yaw: float = float(c[6]) if c.size() > 6 else float(i) * 1.13
		mm.set_instance_transform(i, Transform3D(Basis(Vector3.UP, yaw) * Basis.from_scale(sc), pos))
	var inst := MultiMeshInstance3D.new()
	inst.name = "AnimeFoliageSprays"
	inst.multimesh = mm
	inst.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	inst.lod_bias = 12.0
	parent.add_child(inst)

static func _add_sign(parent: Node3D, text_val: String, pos: Vector3, rot_y: float, px_size: float, color: Color, font_px: int = 64, line_sp: float = 0.0) -> void:
	var lbl := Label3D.new()
	lbl.text = text_val
	lbl.font = _get_font()
	lbl.font_size = font_px
	lbl.pixel_size = px_size
	lbl.line_spacing = line_sp
	lbl.modulate = color
	lbl.outline_size = 0
	lbl.shaded = false
	lbl.double_sided = false
	lbl.render_priority = 4
	lbl.alpha_cut = Label3D.ALPHA_CUT_DISCARD
	lbl.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	lbl.position = pos
	lbl.rotation.y = rot_y
	parent.add_child(lbl)

static func _add_night_lamp(parent: Node3D, pos: Vector3, light_range: float, tint_col: Color) -> void:
	var lamp := OmniLight3D.new()
	lamp.position = pos
	lamp.omni_range = light_range
	lamp.omni_attenuation = 1.35
	lamp.light_color = tint_col
	lamp.light_energy = 0.0
	lamp.shadow_enabled = false
	lamp.visible = false
	lamp.add_to_group("AnimeNightLamp")
	parent.add_child(lamp)

static func _add_interior_light(parent: Node3D, pos: Vector3, light_range: float, tint_col: Color, energy: float = 0.85) -> void:
	var lamp := OmniLight3D.new()
	lamp.position = pos
	lamp.omni_range = light_range
	lamp.omni_attenuation = 1.25
	lamp.light_color = tint_col
	lamp.light_energy = energy
	lamp.shadow_enabled = false
	parent.add_child(lamp)

static func dress(node: Node3D) -> void:
	var mats := {}
	var grass_mat: ShaderMaterial = null
	for child in node.find_children("*", "MeshInstance3D", true, false):
		var part := child as MeshInstance3D
		var key := String(part.name)
		if key == "GrassTerrain":
			if grass_mat == null:
				grass_mat = preload("res://scripts/summer_sward.gd").paint(2)
			part.material_override = grass_mat
			part.lod_bias = 12.0
			continue
		var mode: int = FINISH_MAP.get(key, 0)
		if node.name=="PortHillsideAlleys":
			if key=="StreetCast":
				mode=8
				part.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			elif key=="SplitStone":
				mode=9
		if not mats.has(mode):
			var mat := ShaderMaterial.new()
			mat.shader = preload("res://lighting/kato_lane.gdshader") if node.name=="PortHillsideAlleys" else SHADER
			mat.set_shader_parameter("finish", mode)
			if node.name=="KamomeCove" and mode==8:
				mat.set_shader_parameter("is_old_cove",true)
				mat.set_shader_parameter("old_rail_field",preload("res://scripts/woodland_street.gd").rail())
			mats[mode] = mat
		part.material_override = mats[mode]
		part.lod_bias = 256. if node.name=="PortHillsideAlleys" and key=="StreetCast" else 12.
		if node.name == &"PortHillsideAlleys":
			if key == "KawaraRoof":
				part.lod_bias = 3.5
			if key == "Stonework":
				part.lod_bias = 3.5
		part.add_to_group("NorthPaint")
		if key == "LampGlow":
			part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

	match String(node.name):
		"A02_Kato":
			# Crisp Japanese calligraphy 「加藤」 on gate pillar nameplate + warm interior/night lamps
			_add_sign(node, "加\n藤", Vector3(5.284, 1.56, 1.32), PI * 0.5, 0.00148, Color("2b1d15"), 64, -10.0)
			_add_interior_light(node, Vector3(-4.915, 2.10, 6.32), 5.2, Color("ffe9ce"), 0.63)
			_add_interior_light(node, Vector3(-6.805, 2.20, 6.33), 4.62, Color("ffe8c5"), 0.46)
			_add_interior_light(node, Vector3(-5.325, 2.25, 2.83), 4.6, Color("fff2db"), 0.67)
			_add_interior_light(node, Vector3(-5.255, 2.28, 9.41), 4.9, Color("ffe8c8"), 0.61)
			_add_interior_light(node, Vector3(-0.45, 2.91, -7.38), 4.12, Color("ffe7c9"), 0.34)
			_add_interior_light(node, Vector3(-0.395, 2.46, 1.99), 4.85, Color("ffebce"), 0.76)
			_add_night_lamp(node, Vector3(5.32, 2.34, 2.50), 7.2, Color("ffdd9c"))
			_add_night_lamp(node, Vector3(-0.775, 1.65, 7.23), 6.0, Color("ffd48c"))
			_add_foliage(node, [
				[4.86, 1.73, 5.15, 1.20, 0.93, 1.16, 0.3],
				[4.89, 1.96, 5.77, 1.32, 0.94, 1.27, 1.1],
				[4.92, 2.02, 6.48, 1.54, 1.36, 1.48, 2.0],
				[4.88, 1.96, 7.22, 1.58, 1.35, 1.52, 2.9],
				[4.22, 1.84, 7.45, 1.42, 1.22, 1.42, 0.7],
				[5.72, 0.42, 5.25, 0.92, 0.80, 0.92, 1.4],
				[5.75, 0.48, 6.05, 1.08, 0.90, 1.08, 2.2],
				[5.72, 0.45, 6.82, 1.04, 0.86, 1.04, 3.1],
				[5.64, 0.52, 7.52, 1.14, 0.92, 1.14, 0.5],
				[4.19, 3.55, 6.91, 2.11, 0.85, 1.68, 0.4],
				[5.02, 2.90, 7.32, 1.72, 1.05, 1.60, 1.7],
				[3.28, 3.30, 6.40, 1.68, 1.10, 1.62, 2.6],
				[4.41, 3.83, 6.93, 1.56, 0.64, 1.39, 3.8],
				[3.74, 0.31, 4.95, 0.72, 0.55, 0.57, 0.9],
				[4.42, 0.34, 4.11, 0.67, 0.63, 0.53, 1.8],
				[3.84, 0.52, 6.69, 0.86, 1.02, 0.79, 2.7],
				[2.345, 0.106, 7.233, 0.55, 0.314, 0.43, 1.2],
				[1.685, 0.106, 10.077, 0.55, 0.314, 0.43, 1.2],
				[3.5726, 1.078, 4.4336, 0.6702, 0.3468, 0.497, 0.193],
				[4.3873, 1.3554, 3.9723, 0.637, 0.4152, 0.5241, 1.123],
				[3.4986, 1.6646, 4.7875, 0.6401, 0.3853, 0.5248, 2.053],
				[3.4683, 1.8669, 4.1073, 0.6702, 0.3391, 0.5331, 2.983],
				[4.3833, 1.9854, 4.2096, 0.6574, 0.4046, 0.5376, 3.913],
				[3.7526, 2.364, 4.3227, 0.7312, 0.3844, 0.6152, 4.843],
				[4.1993, 2.4045, 4.936, 0.4676, 0.3757, 0.4126, 5.773],
				[3.8584, 2.8293, 4.5928, 0.8426, 0.5163, 0.6272, 6.703],
				[4.233, 0.294, 4.28, 0.58, 0.68, 0.49, 0.231],
				[3.747, 0.294, 4.626, 0.58, 0.68, 0.49, 0.231],
				[-6.2212, 1.7177, -7.8549, 1.3679, 0.5526, 1.0144, 0.193],
				[-6.0654, 2.1597, -9.7596, 1.3003, 0.6616, 1.0698, 1.123],
				[-5.7086, 2.6525, -7.3241, 1.3064, 0.614, 1.0713, 2.053],
				[-6.8916, 2.9748, -8.0531, 1.3679, 0.5403, 1.0882, 2.983],
				[-5.6693, 3.1636, -9.4806, 1.3418, 0.6447, 1.0974, 3.913],
				[-6.2019, 3.7669, -8.286, 1.4924, 0.6125, 1.2557, 4.843],
				[-4.654, 3.8314, -8.3367, 0.9545, 0.5987, 0.8423, 5.773],
				[-5.6244, 4.5083, -8.1549, 1.7199, 0.8228, 1.2803, 6.703],
				[-5.406, 0.294, -8.683, 0.58, 0.68, 0.49, -0.743],
				[-5.892, 0.294, -8.337, 0.58, 0.68, 0.49, -0.743],
				[1.4786, 1.0865, 11.3411, 0.6524, 0.3496, 0.4838, 0.193],
				[1.9909, 1.3662, 12.0949, 0.6201, 0.4185, 0.5102, 1.123],
				[1.1294, 1.6779, 11.2975, 0.623, 0.3884, 0.5109, 2.053],
				[1.7868, 1.8818, 11.214, 0.6524, 0.3418, 0.519, 2.983],
				[1.7603, 2.0012, 12.1099, 0.6399, 0.4078, 0.5234, 3.913],
				[1.6004, 2.3828, 11.507, 0.7117, 0.3874, 0.5989, 4.843],
				[1.041, 2.4236, 11.9892, 0.4552, 0.3787, 0.4017, 5.773],
				[1.3468, 2.8518, 11.6312, 0.8202, 0.5205, 0.6106, 6.703],
				[1.712, 0.294, 11.528, 0.58, 0.68, 0.49, 1.72],
				[1.226, 0.294, 11.874, 0.58, 0.68, 0.49, 1.72],
				[1.814, 0.1424, 8.063, 0.6139, 0.5183, 0.5007, 9.877],
				[1.671, 0.1787, 8.757, 0.77, 0.6501, 0.628, 10.428],
				[1.874, 0.1646, 9.48, 0.7091, 0.5987, 0.5783, 11.354],
				[1.792, 0.1698, 11.236, 0.7316, 0.6177, 0.5967, 13.028],
				[3.34, 0.1492, 6.225, 0.643, 0.5429, 0.5244, 9.565],
				[3.58, 0.1885, 7.13, 0.8123, 0.6858, 0.6625, 10.71],
				[-4.54, 0.2517, -9.51, 1.0849, 0.9159, 0.8848, -14.05],
				[-7.352, 0.2315, -8.31, 0.9975, 0.8422, 0.8136, -15.662],
				[-6.74, 0.2137, -9.378, 0.9208, 0.7774, 0.751, -16.118],
				[-7.412, 0.191, -5.861, 0.8229, 0.6948, 0.6711, -13.273],
				[-7.658, 0.175, -6.832, 0.7541, 0.6367, 0.615, -14.49],
				[-5.092, 0.2278, -9.611, 0.9817, 0.8288, 0.8006, -14.703],
				[4.343, 0.1827, -7.84, 0.7872, 0.6646, 0.642, -3.497],
				[-7.6755, 1.398, -3.6233, 0.9042, 0.4498, 0.6706, 0.193],
				[-6.5539, 1.7578, -4.2046, 0.8595, 0.5385, 0.7071, 1.123],
				[-7.7929, 2.1588, -3.1498, 0.8636, 0.4997, 0.7082, 2.053],
				[-7.7998, 2.4212, -4.0683, 0.9042, 0.4398, 0.7193, 2.983],
				[-6.5712, 2.5749, -3.8848, 0.887, 0.5247, 0.7254, 3.913],
				[-7.4273, 3.0659, -3.7637, 0.9865, 0.4985, 0.8301, 4.843],
				[-6.8555, 3.1183, -2.9145, 0.6309, 0.4872, 0.5568, 5.773],
				[-7.298, 3.6693, -3.3942, 1.1369, 0.6696, 0.8463, 6.703],
				[-6.877, 0.294, -3.737, 0.58, 0.68, 0.49, 0.268],
				[-7.363, 0.294, -3.391, 0.58, 0.68, 0.49, 0.268],
				[-8.617, 0.186, -3.72, 0.8135, 0.7033, 0.6233, -10.1828],
				[-7.791, 0.1681, -3.767, 0.7353, 0.6356, 0.5633, -9.6103],
				[-8.733, 0.193, -1.694, 0.8443, 0.7298, 0.6468, -8.2438],
				[-8.739, 0.2281, -2.292, 0.9978, 0.8626, 0.7644, -8.8463],
				[-6.377, 0.172, -3.971, 0.7521, 0.6502, 0.5762, -8.7538],
				[-8.872, 0.2071, -2.989, 0.9056, 0.7829, 0.6938, -9.643],
				[-8.491, 0.1871, -3.182, 0.8182, 0.7073, 0.6268, -9.5503],
				[5.25, 0.50, -4.95, 1.12, 0.98, 1.12, 2.4],
			])
		"B02_Shop":
			var access := preload("res://scripts/marin_access.gd").new()
			access.mount(node)
			_add_sign(node, "本日\nチャーハン\n親子丼\nかき氷", Vector3(-3.659, 0.53, 2.511), -0.28, 0.00138, Color("f7f3e4"), 56, 2.0)
			_add_sign(node, "焼\nき\nそ\nば", Vector3(-0.85, 2.24, -4.355), 0.0, 0.0023, Color("1f1812"), 64, -10.0)
			_add_sign(node, "チ\nャ\n｜\nハ\nン", Vector3(-0.51, 2.24, -4.355), 0.0, 0.0021, Color("1f1812"), 62, -12.0)
			_add_sign(node, "親\n子\n丼", Vector3(-0.17, 2.24, -4.355), 0.0, 0.0025, Color("1f1812"), 66, -8.0)
			_add_sign(node, "か\nき\n氷", Vector3(0.17, 2.24, -4.355), 0.0, 0.0025, Color("1f1812"), 66, -8.0)
			_add_sign(node, "定\n食", Vector3(0.51, 2.24, -4.355), 0.0, 0.0027, Color("1f1812"), 68, -6.0)
			_add_sign(node, "ラ\n｜\nメ\nン", Vector3(0.85, 2.24, -4.355), 0.0, 0.0023, Color("1f1812"), 64, -10.0)
			_add_interior_light(node, Vector3(0.10, 2.54, -1.81), 7.1, Color("fff3e1"), 0.68)
			_add_interior_light(node, Vector3(2.76, 2.54, -0.19), 7.2, Color("fff0d8"), 0.70)
			_add_interior_light(node, Vector3(-3.27, 2.54, -1.40), 6.9, Color("fff2e7"), 0.62)
			_add_night_lamp(node, Vector3(-1.00, 1.85, 2.85), 8.5, Color("ffdc96"))
			_add_night_lamp(node, Vector3(2.65, 1.75, 2.85), 7.5, Color("ffd78a"))
			_add_foliage(node, [
				[-2.92, 0.66, 2.22, 0.62, 0.80, 0.62, 0.4],
				[-2.48, 0.42, 2.24, 0.36, 0.46, 0.36, 1.5],
				[-4.38, 1.42, 2.48, 1.35, 1.28, 1.35, 0.9],
				[-4.38, 1.82, 2.48, 1.05, 0.98, 1.05, 2.1],
				[5.55, 0.88, 0.35, 1.82, 1.72, 1.72, 0.5],
				[6.55, 0.98, 0.55, 1.92, 1.82, 1.82, 1.7],
				[5.85, 1.08, -0.75, 2.02, 1.92, 1.92, 2.8],
				[6.75, 0.85, -0.45, 1.72, 1.62, 1.65, 3.6],
			])
		"C07_Hideout":
			# High-mountain Secret Base nestled organically into mountain hillside woods
			_add_sign(node, "秘密基地 →", Vector3(0.89, 1.72, -16.75), -PI * 0.5, 0.0020, Color("2e2016"), 54, 0.0)
			_add_interior_light(node, Vector3(0.25, 3.40, -5.05), 8.2, Color("ffdb90"), 0.85)
			_add_night_lamp(node, Vector3(0.25, 3.40, -5.05), 9.0, Color("ffdb90"))
			var hd_sprays := load("res://assets/village/hideout_sprays.json")
			if hd_sprays != null and hd_sprays.data is Array:
				_add_foliage(node, hd_sprays.data)
		"AnimeTerrainDressing":
			var spray_res := load("res://assets/village/anime_terrain_sprays.json")
			if spray_res != null and spray_res.data is Array:
				_add_foliage(node, spray_res.data)
		"PortHillsideAlleys":
			var lane: Dictionary = preload("res://assets/village/kato_walk.json").data
			for place in lane.signs:
				_add_sign(node,place[0],Vector3(place[1],place[2],place[3]),place[4],.00199,Color("35281c"),55)
			var pa_sprays := load("res://assets/village/port_alleys_sprays.json")
			if pa_sprays != null and pa_sprays.data is Array:
				_add_foliage(node, pa_sprays.data)
		"KamomeCove":
			# H: walk up from forest on foot; steel begins at K14. Only the cave has a warning sign.
			var kc_meta: Dictionary = preload("res://assets/village/kamome_cove_local.json").data
			var ps: Array = kc_meta.portal_sign
			_add_sign(node, "立入禁止", Vector3(ps[0], ps[1], ps[2]), ps[3], 0.0022, Color("9a241e"), 58, 0.0)
			for cl: Array in kc_meta.cave_lights:
				_add_interior_light(node, Vector3(cl[0], cl[1], cl[2]), 24.0, Color("ffdfa0"), 4.20)
			var cc: Array = kc_meta.cabin_center
			var cs: Array = kc_meta.cabin_stern
			_add_interior_light(node, Vector3(cc[0], cc[1], cc[2]), 2.0, Color("b7d3ee"), 3.40)
			_add_interior_light(node, Vector3(cs[0], cs[1], cs[2]), 0.65, Color("f0ddbf"), 2.30)
			var kc_sprays := load("res://assets/village/kamome_cove_sprays.json")
			if kc_sprays != null and kc_sprays.data is Array:
				_add_foliage(node, kc_sprays.data)
			preload("res://scripts/cove_patina.gd").apply(node)
		"LighthouseInterior":
			# Tsumugi's Lighthouse Keeper's Room + Spiral Stair Tower warm fluorescent & lantern lighting
			_add_interior_light(node, Vector3(-3.65, 2.75, -0.55), 8.5, Color("f6f9ff"), 1.05)
			_add_interior_light(node, Vector3(-0.65, 2.75, -0.55), 8.0, Color("f6f9ff"), 0.95)
			_add_interior_light(node, Vector3(3.32, 2.40, -1.53), 7.5, Color("ffebb8"), 0.95)
			_add_interior_light(node, Vector3(3.32, 6.20, -1.53), 7.5, Color("ffebb8"), 0.85)
			_add_interior_light(node, Vector3(3.32, 11.40, -1.53), 9.0, Color("fff0be"), 1.25)
		"LittleShopInterior":
			# Dagashiya candy shop ★BEER cooler sign & cozy warm interior lighting
			_add_sign(node, "★BEER", Vector3(8.332, 1.83, -1.68), -PI * 0.5, 0.0022, Color("fff8e8"), 64, 0.0)
			_add_interior_light(node, Vector3(6.24, 2.38, -1.50), 7.5, Color("ffe8be"), 1.05)
			_add_interior_light(node, Vector3(6.24, 2.45, -4.20), 7.0, Color("ffe4b4"), 0.95)
		"CapeShrineHall":
			# Canonical hilltop Naruse Shrine (鳴瀬神社) UNCLIPPED Torii calligraphy + Festival Banners + Sacred Cedar Forest!
			_add_sign(node, "鳴\n瀬\n神\n社", Vector3(0.0, 4.91, 0.268), 0.0, 0.00242, Color("241c15"), 68, -14.0)
			_add_sign(node, "奉\n納\n鳴\n瀬\n神\n社", Vector3(-3.61, 2.75, -1.62), 0.0, 0.0029, Color("1f1a16"), 58, -10.0)
			_add_sign(node, "奉\n納\n鳴\n瀬\n神\n社", Vector3(3.61, 2.75, -1.62), 0.0, 0.0029, Color("1f1a16"), 58, -10.0)
			_add_sign(node, "賽", Vector3(0.0, 1.28, -9.272), 0.0, 0.0052, Color("241b14"), 72, 0.0)
			_add_sign(node, "お\nみ\nく\nじ", Vector3(-2.25, 1.26, -9.440), 0.0, 0.0021, Color("242220"), 56, -10.0)
			_add_sign(node, "献", Vector3(-3.65, 0.60, -5.850), 0.0, 0.0042, Color("484239"), 64, 0.0)
			_add_sign(node, "奉", Vector3(3.65, 0.60, -5.850), 0.0, 0.0042, Color("484239"), 64, 0.0)
			_add_sign(node, "奉", Vector3(-1.12, 3.28, -10.972), 0.0, 0.0056, Color("f5f2e8"), 76, 0.0)
			_add_sign(node, "納", Vector3(1.12, 3.28, -10.972), 0.0, 0.0056, Color("f5f2e8"), 76, 0.0)
			_add_interior_light(node, Vector3(0.0, 3.05, -12.65), 8.5, Color("ffe5b4"), 1.05)
			_add_interior_light(node, Vector3(0.0, 2.55, -14.20), 6.0, Color("ffdda0"), 0.85)
			_add_night_lamp(node, Vector3(0.0, 3.10, -8.85), 9.5, Color("ffd990"))
			_add_night_lamp(node, Vector3(4.78, 4.10, -1.15), 9.0, Color("ffdf9c"))
			var sh_sprays := load("res://assets/village/cape_shrine_sprays.json")
			if sh_sprays != null and sh_sprays.data is Array:
				_add_foliage(node, sh_sprays.data)
		"SchoolInterior":
			# Torishirojima Elementary School (鳥白島小学校) calligraphy signage, chalkboards & warm daylight-balanced lighting
			_add_sign(node, "鳥白島小学校", Vector3(8.66, 2.92, -6.305), 0.0, 0.0024, Color("2a1d14"), 64, 0.0)
			# Corridor hanging room-name plaques (both faces legible walking West or East)
			for plaque in [
				[-7.0, 2.86, "１・２年教室"],
				[2.8,  2.86, "職員室"],
				[14.6, 2.86, "図書室"],
				[25.4, 2.86, "５・６年教室"],
				[33.7, 2.86, "図工室"],
				[-7.0, 5.80, "理科室"],
				[2.8,  5.80, "３・４年教室"],
				[14.6, 5.80, "郷土資料室"],
				[25.4, 5.80, "音楽室"],
			]:
				_add_sign(node, plaque[2], Vector3(plaque[0] - 0.024, plaque[1], -10.04), -PI * 0.5, 0.00145, Color("261b12"), 48, 0.0)
				_add_sign(node, plaque[2], Vector3(plaque[0] + 0.024, plaque[1], -10.04),  PI * 0.5, 0.00145, Color("261b12"), 48, 0.0)
			# Chalk calligraphy on Hero Classroom & East Classroom blackboards
			_add_sign(node, "夏休み\n日直　鳴瀬", Vector3(-9.018, 2.18, -6.92), PI * 0.5, 0.0032, Color("f0eee2"), 62, 10.0)
			_add_sign(node, "鳥白島小学校\n夏鳥の儀", Vector3(30.86, 2.18, -6.92), -PI * 0.5, 0.0030, Color("f0eee2"), 58, 10.0)
			# 1F warm bright interior lighting pools (Foyer, Corridors, Classrooms, Staff, Library, Craft)
			for p1 in [
				[8.66, 2.90, -5.20, 10.5, 1.05],
				[8.66, 2.90, -10.80, 9.5, 0.95],
				[8.66, 4.65, -13.60, 10.5, 1.05],
				[-5.40, 2.90, -6.90, 11.5, 1.15],
				[-5.40, 2.90, -10.95, 9.0, 0.85],
				[1.80, 2.90, -6.90, 10.5, 1.00],
				[1.80, 2.90, -10.95, 9.0, 0.85],
				[16.20, 2.90, -6.90, 11.5, 1.15],
				[20.20, 2.90, -6.90, 11.5, 1.10],
				[17.60, 2.90, -10.95, 10.0, 0.90],
				[27.00, 2.90, -6.90, 11.0, 1.05],
				[27.00, 2.90, -10.95, 9.5, 0.85],
				[33.00, 2.90, -6.90, 9.0, 1.00],
			]:
				_add_interior_light(node, Vector3(p1[0], p1[1], p1[2]), p1[3], Color("fff0d4"), p1[4])
			# 2F warm bright interior lighting pools (Hall, Science, 3-4 Classroom, Folklore Archive, Music Room)
			for p2 in [
				[8.66, 5.84, -6.60, 10.5, 1.05],
				[-5.40, 5.84, -6.90, 11.5, 1.10],
				[-5.40, 5.84, -10.95, 9.0, 0.85],
				[1.80, 5.84, -6.90, 10.5, 1.05],
				[17.60, 5.84, -6.90, 12.0, 1.10],
				[17.60, 5.84, -10.95, 10.0, 0.85],
				[28.80, 5.84, -6.90, 12.5, 1.15],
				[33.00, 5.84, -6.20, 9.5, 1.05],
			]:
				_add_interior_light(node, Vector3(p2[0], p2[1], p2[2]), p2[3], Color("fff0d4"), p2[4])
