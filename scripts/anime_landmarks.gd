extends RefCounted
## Applies Torishirojima's S-tier unified anime painted-surface shader, draw-distance
## settings, native painterly leaf-spray foliage (lane_sprays.gdshader + leaf_ink.dat),
## razor-sharp Japanese calligraphy Label3D signage, and cozy sunset/night warm OmniLight3D pools
## to anime-rebuilt/added landmarks and walkable interiors (Kato, Canteen, Hideout, Shrine, Lighthouse, LittleShop, SchoolInterior, KamomeCove).
const SHADER := preload("res://lighting/anime_building.gdshader")
const HILL_GRASS_SHADER := preload("res://lighting/island_hill_grass.gdshader")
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
				grass_mat = ShaderMaterial.new()
				grass_mat.shader = HILL_GRASS_SHADER
			part.material_override = grass_mat
			part.lod_bias = 12.0
			continue
		var mode: int = FINISH_MAP.get(key, 0)
		if not mats.has(mode):
			var mat := ShaderMaterial.new()
			mat.shader = SHADER
			mat.set_shader_parameter("finish", mode)
			mats[mode] = mat
		part.material_override = mats[mode]
		part.lod_bias = 12.0
		part.add_to_group("NorthPaint")
		if key == "LampGlow":
			part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

	match String(node.name):
		"A02_Kato":
			# Crisp Japanese calligraphy 「加藤」 on gate pillar nameplate + warm interior/night lamps
			_add_sign(node, "加\n藤", Vector3(5.284, 1.56, 1.32), PI * 0.5, 0.00148, Color("2b1d15"), 64, -10.0)
			_add_interior_light(node, Vector3(-1.45, 2.40, 1.85), 7.5, Color("ffe8be"), 0.95)
			_add_interior_light(node, Vector3(-3.80, 2.35, 1.85), 6.0, Color("ffe4b4"), 0.80)
			_add_interior_light(node, Vector3(-2.30, 2.40, -1.70), 6.5, Color("ffe8be"), 0.85)
			_add_interior_light(node, Vector3(-2.20, 2.45, 4.92), 6.0, Color("ffe5b8"), 0.85)
			_add_interior_light(node, Vector3(-4.20, 2.95, -6.75), 7.5, Color("ffdf9c"), 1.05)
			_add_night_lamp(node, Vector3(5.32, 2.34, 2.50), 7.2, Color("ffdd9c"))
			_add_night_lamp(node, Vector3(2.35, 1.65, 2.75), 6.0, Color("ffd48c"))
			_add_foliage(node, [
				[4.92, 1.88, 5.05, 1.38, 1.28, 1.38, 0.3],
				[4.96, 2.08, 5.75, 1.56, 1.40, 1.52, 1.1],
				[4.92, 2.02, 6.48, 1.54, 1.36, 1.48, 2.0],
				[4.88, 1.96, 7.22, 1.58, 1.35, 1.52, 2.9],
				[4.22, 1.84, 7.45, 1.42, 1.22, 1.42, 0.7],
				[5.72, 0.42, 5.25, 0.92, 0.80, 0.92, 1.4],
				[5.75, 0.48, 6.05, 1.08, 0.90, 1.08, 2.2],
				[5.72, 0.45, 6.82, 1.04, 0.86, 1.04, 3.1],
				[5.64, 0.52, 7.52, 1.14, 0.92, 1.14, 0.5],
				[4.20, 3.45, 7.00, 2.05, 1.28, 1.92, 0.4],
				[5.02, 2.90, 7.32, 1.72, 1.05, 1.60, 1.7],
				[3.28, 3.30, 6.40, 1.68, 1.10, 1.62, 2.6],
				[4.55, 3.88, 6.85, 1.52, 0.98, 1.45, 3.8],
				[0.45, 0.52, 6.65, 1.34, 1.12, 1.28, 0.9],
				[-0.85, 0.58, 6.85, 1.46, 1.24, 1.38, 1.8],
				[3.05, 0.48, 6.82, 1.25, 1.08, 1.22, 2.7],
				[-5.85, 0.68, 4.50, 1.58, 1.38, 1.52, 0.6],
				[-6.05, 0.65, -4.55, 1.48, 1.32, 1.42, 1.5],
				[5.25, 0.50, -4.95, 1.12, 0.98, 1.12, 2.4],
			])
		"B02_Shop":
			# Crisp legible chalk menu on A-frame board + interior wall menus + warm dining hall lighting
			_add_sign(node, "本日\nチャーハン\n親子丼\nかき氷", Vector3(-3.659, 0.53, 2.511), -0.28, 0.00138, Color("f7f3e4"), 56, 2.0)
			_add_sign(node, "焼\nき\nそ\nば", Vector3(-0.85, 2.24, -4.355), 0.0, 0.0023, Color("1f1812"), 64, -10.0)
			_add_sign(node, "チ\nャ\n｜\nハ\nン", Vector3(-0.51, 2.24, -4.355), 0.0, 0.0021, Color("1f1812"), 62, -12.0)
			_add_sign(node, "親\n子\n丼", Vector3(-0.17, 2.24, -4.355), 0.0, 0.0025, Color("1f1812"), 66, -8.0)
			_add_sign(node, "か\nき\n氷", Vector3(0.17, 2.24, -4.355), 0.0, 0.0025, Color("1f1812"), 66, -8.0)
			_add_sign(node, "定\n食", Vector3(0.51, 2.24, -4.355), 0.0, 0.0027, Color("1f1812"), 68, -6.0)
			_add_sign(node, "ラ\n｜\nメ\nン", Vector3(0.85, 2.24, -4.355), 0.0, 0.0023, Color("1f1812"), 64, -10.0)
			_add_interior_light(node, Vector3(0.65, 2.48, -1.40), 9.0, Color("ffe8c0"), 1.00)
			_add_interior_light(node, Vector3(3.15, 2.48, -1.40), 7.5, Color("ffe8c0"), 0.85)
			_add_interior_light(node, Vector3(-2.60, 2.48, -1.80), 7.5, Color("ffdfb0"), 0.95)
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
			# EP01 Port -> Terraced Hillside Alleys -> CountryRoad -> Kato Residence directional signage & hillside shrubs
			_add_sign(node, "↑ 坂道・加藤家", Vector3(-11.20, 8.88, 20.40), PI * 0.5, 0.0022, Color("261b12"), 56, 0.0)
			_add_sign(node, "加藤家 →", Vector3(-44.01, 27.10, 12.26), PI * 0.35, 0.0022, Color("261b12"), 56, 0.0)
			_add_sign(node, "加藤家 →", Vector3(-101.90, 6.43, 34.40), PI * 0.5, 0.0022, Color("261b12"), 56, 0.0)
			_add_sign(node, "加藤家 →", Vector3(-249.40, 6.10, 4.85), PI * 0.5, 0.0022, Color("261b12"), 56, 0.0)
			_add_sign(node, "← 加藤家", Vector3(-316.41, 5.88, 20.56), PI * 0.35, 0.0022, Color("261b12"), 56, 0.0)
			var pa_sprays := load("res://assets/village/port_alleys_sprays.json")
			if pa_sprays != null and pa_sprays.data is Array:
				_add_foliage(node, pa_sprays.data)
		"KamomeCove":
			# EP05/06 174m Forest Abandoned Railway + 115m Watertight Subterranean Rock Cavern + Grand Captain's Cabin + Cliff Forest!
			var kc_meta: Dictionary = preload("res://assets/village/kamome_route_waypoints.json").data
			var ts: Array = kc_meta.trail_sign
			_add_sign(node, "廃線・洞窟 →", Vector3(ts[0], ts[1], ts[2]), 0.45, 0.0020, Color("2e2016"), 54, 0.0)
			var ps: Array = kc_meta.portal_sign
			_add_sign(node, "立入禁止", Vector3(ps[0], ps[1], ps[2]), ps[3], 0.0022, Color("9a241e"), 58, 0.0)
			for cl: Array in kc_meta.cave_lights:
				_add_interior_light(node, Vector3(cl[0], cl[1], cl[2]), 24.0, Color("ffdfa0"), 4.20)
			var cc: Array = kc_meta.cabin_center
			var cs: Array = kc_meta.cabin_stern
			_add_interior_light(node, Vector3(cc[0], cc[1], cc[2]), 11.5, Color("ffe8b2"), 1.45)
			_add_interior_light(node, Vector3(cs[0], cs[1], cs[2]), 8.5, Color("ffdf9c"), 1.10)
			var kc_sprays := load("res://assets/village/kamome_cove_sprays.json")
			if kc_sprays != null and kc_sprays.data is Array:
				_add_foliage(node, kc_sprays.data)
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
