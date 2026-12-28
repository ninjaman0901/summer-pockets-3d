extends Node3D
## Torishirojima P1: open bay, two-way island loop and one lighthouse spur.
const DRESSING = preload("res://scripts/roadside_dressing.gd")
const PORT_ORIGIN := Vector3(29.0, 2.0, 5.0)
const PORT_YAW := PI * 0.5
const SPAWN := Vector3(40.0, 2.02, 5.0)
const ARRIVAL_FACING := Vector3.LEFT
const PORT3_ORIGIN := Vector3(18.0, 2.0, 67.0)
# Optional first-person starts. They use the same player, not capture cameras.
const QUAY_STARTS := {
	# Local test-only arrivals. A viewpoint is a survey marker, never the old house.
	"ridgeview":[Vector3(23.,2.02,5.),Vector3(13.,6.35,5.),65.],
	"ridgepass":[Vector3(-45.59,25.75,3.05),Vector3(-45.59,30.40,-6.95),65.],
	"ridgeslot":[Vector3(-45.63,30.65,-7.10),Vector3(-55.63,35.,-7.10),65.],
	"ridgegate":[Vector3(-70.92,43.76,-12.44),Vector3(-80.92,46.07,-12.75),65.],
	"ridgebench":[Vector3(-72.,43.71,-10.68),Vector3(-62.,42.77,-9.2),65.],
	"ridgewest":[Vector3(-174.,50.56,-12.),Vector3(-164.,51.11,-12.25),65.],
	"marinaview": [Vector3(76.21699,2.04,-5.66214),Vector3(69.34647,3.48282,-19.98987),65.],
	"hideout": [Vector3(-115.5,35.68,136.2),Vector3(-108.5,37.3,135.8),62.],
	"hideoutin": [Vector3(-107.2,36.05,135.6),Vector3(-104.5,37.1,135.4),65.],
	"kato": [Vector3(-319.8,4.20,46.2),Vector3(-324.2,5.95,45.8),52.],
	"canteen": [Vector3(-12.5,4.30,52.8),Vector3(-18.5,5.85,48.2),56.],
	"naruseshrine": [Vector3(-102.5,34.05,208.2),Vector3(-105.0,36.2,199.5),54.],
	"shrinesteps": [Vector3(-99.1,30.2,220.0),Vector3(-102.0,35.6,210.0),56.],
	"shrinesanctuary": [Vector3(-104.8,34.86,200.2),Vector3(-105.9,36.1,196.2),64.],
	"katoliving": [Vector3(-329.3,4.66,46.7),Vector3(-331.2,5.65,45.5),65.],
	"katokura": [Vector3(-333.0,4.64,38.8),Vector3(-333.2,5.85,36.2),65.],
	"canteeninside": [Vector3(-18.8,4.29,48.0),Vector3(-22.2,5.65,48.5),65.],
	"towerfoot":[Vector3(-69.32,4.67,320.15),Vector3(-69.32,6.06,323.45),65.],
	"towerlight":[Vector3(-69.33,15.17,324.54),Vector3(-69.3,16.71,337.9),66.],
	"shopdoor":[Vector3(-477.25,3.34,-304.1),Vector3(-477.25,4.65,-300.25),65.],
	"oldhouse":[Vector3(-319.9,4.29,46.72),Vector3(-326.4,5.93,46.31),63.],
	"lighthousein": [Vector3(-62.5,4.58,322.2),Vector3(-65.5,5.9,324.0),65.],
	"littleshopin": [Vector3(-477.2,3.27,-301.8),Vector3(-477.5,4.3,-299.0),65.],
	"piratecove": [Vector3(-278.5,2.35,178.5),Vector3(-283.5,8.5,195.0),64.],
	"piratecabin": [Vector3(-289.2,3.86,191.5),Vector3(-296.0,5.2,191.5),66.],
	"railforest": [Vector3(-205.656,14.35,103.284),Vector3(-211.64,16.97,109.62),65.],
	"railfork": [Vector3(-263.01,20.43,134.65),Vector3(-270.5,23.8,128.6),65.],
	"railmeadow": [Vector3(-223.277,24.61,156.703),Vector3(-220.1,26.2,148.1),65.],
	"raillee": [Vector3(-278.762,23.84,133.712),Vector3(-278.1,25.,127.98),65.],
	"railcamp": [Vector3(-289.508,24.17,114.262),Vector3(-290.9,25.1,118.6),65.],
	"tidelink": [Vector3(98.02,2.74,63.879),Vector3(94.5,4.72,69.1),65.],
	"kamometrail": [Vector3(-250.5,14.71,120.5),Vector3(-248.0,16.5,128.0),62.],
	"kamomecave": [Vector3(-310.5,17.80,140.5),Vector3(-314.0,16.8,148.0),64.],
	"portalleys":[Vector3(-9.,7.48,22.),Vector3(-19.,10.83,22.),65.],
	"hillridge":[Vector3(-36.4,22.12,4.76),Vector3(-26.4,21.12,3.09),65.],
	"gateinside":[Vector3(-325.82,4.232,46.77),Vector3(-315.65,5.69,48.11),65.],
	"sidealley":[Vector3(-263.6,2.39,6.15),Vector3(-262.60,5.24,-3.85),65.],
	"homehill":[Vector3(-300.,2.15,22.5),Vector3(-304.,4.90,32.50),65.],
	"lastbend":[Vector3(-305.12,3.97,41.),Vector3(-312.12,5.62,45.),65.],
	"schoolfoyer": [Vector3(-305.66,26.86,-141.70),Vector3(-305.66,28.10,-135.00),65.],
	"schoolclass": [Vector3(-294.60,26.86,-139.10),Vector3(-288.00,28.10,-139.10),65.],
	"schoollibrary": [Vector3(-311.40,26.86,-139.20),Vector3(-318.00,28.10,-138.40),65.],
	"schoolmusic": [Vector3(-322.00,29.80,-139.20),Vector3(-331.00,31.10,-139.50),65.],
	"reservoir": [Vector3(-201.,6.68,-109.8),Vector3(-196.,7.5,-132.),58.],
	"schoolwood": [Vector3(-274.,26.7,-121.8),Vector3(-272.,29.5,-111.),64.],
	"schoolwoodside": [Vector3(-256.8,26.55,-124.3),Vector3(-247.8,29.1,-120.3),65.],
	"weirwest": [Vector3(-329.,4.43,-78.),Vector3(-323.6,6.7,-82.7),65.],
	"coppice": [Vector3(-95.78,6.363,285.94),Vector3(-104.61,5.76,296.52),65.],
	"strand": [Vector3(-50.,.82,317.9),Vector3(-51.81,4.26,306.17),65.],
	"westwood": [Vector3(-112.80,3.146,298.56),Vector3(-102.60,6.16,294.14),65.],
	"seawallview": [Vector3(-498.22570,2.13033,-213.49418),Vector3(-508.18139,3.28006,-214.42935),65.0],
	"seawall": [Vector3(-585.67939,2.30169,-206.99235),Vector3(-594.7342,3.50454,-202.74911),65.],
	"crate": [Vector3(-305.7800,34.4690,-136.3700),Vector3(-306.2700,35.5300,-140.1500),65.],
	"steps": [Vector3(-287.239,4.483,-218.021),Vector3(-294.683,6.864,-220.803),65.],
	"bayfork": [Vector3(-674.733,4.789,-242.862),Vector3(-669.21,6.978,-256.426),65.],
	"loft": [Vector3(-305.2550,34.4690,-141.0440),Vector3(-305.4020,35.3910,-131.5000),65.0],
	"gymroof": [Vector3(-267.7960,36.0030,-136.1790),Vector3(-293.2300,32.2300,-135.2600),65.0],
	"table": [Vector3(-305.5070,34.4690,-134.2600),Vector3(-306.4760,35.2690,-134.5130),17.7],
	"gateexit": [Vector3(-288.65000,26.44500,-163.65000),Vector3(-286.15000,23.41500,-183.65000),65.0],
	"pooldescent": [Vector3(-285.73503, 24.34096, -175.46806),Vector3(-266.60000, 22.19000, -177.67000),65.000],
	"lowerlane": [Vector3(-253.85000, 18.53150, -187.60000),Vector3(-272.90000, 21.67000, -189.12000),64.000],
	"schoolwalk": [Vector3(-471.60,3.244,-303.50),Vector3(-465.8,4.96,-285.2),65.],
	"schoolgate": [Vector3(-283.80000, 25.73249, -168.57000),Vector3(-279.60000, 15.99000, -240.00000),35.000],
	"campus": [Vector3(-288.65,26.445,-163.65),Vector3(-300.,29.85,-143.5),59.],
	"poolside": [Vector3(-284.7200,26.4450,-163.4000),Vector3(-277.3000,28.4500,-163.7000),65.0],
	"dormer": [Vector3(-300.0360,34.4840,-136.8400),Vector3(-303.0200,35.9650,-136.8400),65.0],
	"attic": [Vector3(-301.8200,35.9220,-140.3300),Vector3(-241.8800,32.8850,-170.4180),65.0],
	"campusview": [Vector3(-288.65,26.445,-163.65),Vector3(-300.,29.85,-143.5),59.],
	# One physical coastal turn and forecourt. All except seaboard are
	# grounded walk starts (optional low view in fourth field); even that optical stop returns to the open quay.
	"shopwalk": [Vector3(-509.85,1.48,-338.76),Vector3(-486.,3.08,-338.4),57.],
	"seaboard": [Vector3(-495.,1.48,-338.81),Vector3(-479.,3.24,-338.),55.],
	"split": [Vector3(-465.05,6.565,-334.67),Vector3(-471.58,4.68,-314.14),39.6,1.645],
	"lower": [Vector3(-471.68,2.82,-327.25),Vector3(-472.2,4.16,-311.5),58.],
	"shoproad": [Vector3(-471.106,3.25,-312.63),Vector3(-475.212,4.595,-302.942),48.,1.65],
	"reverse": [Vector3(-472.27000,3.24400,-304.38000),Vector3(-464.62000,6.45000,-307.10000),34.1,1.27600],
	"shop": [Vector3(-480.54000,3.24100,-308.85000),Vector3(-480.54000,4.31000,-303.00000),22.95,0.99],
	"flag": [Vector3(-480.05000,3.24400,-303.97000),Vector3(-477.76000,5.05000,-312.10000),46.2,1.56],
	"eaves": [Vector3(-478.87000,3.24400,-303.80000),Vector3(-478.54000,5.40000,-310.77000),50.20000,1.76600],
	"lane": [Vector3(-598.,21.625,-274.68),Vector3(-572.,22.9,-274.65),54.],
	"bay": [Vector3(-596.,21.625,-275.35),Vector3(-585.,15.2,-334.),49.],
	"rooftops": [Vector3(-594.,21.625,-275.36),Vector3(-585.4,18.6,-291.8),52.],
	"mirror": [Vector3(-556.3,21.625,-273.94),Vector3(-565.,23.32,-274.23),53.],
	"alley": [Vector3(-562.02,21.625,-271.95),Vector3(-562.,24.55,-259.),56.],
	"straight": [Vector3(-527.1,21.625,-273.48),Vector3(-506.,23.13,-274.3),52.],
	"junction": [Vector3(-537.,21.625,-274.),Vector3(-528.,22.28,-277.74),59.],
	"slope": [Vector3(-532.,21.625,-275.45),Vector3(-533.28,15.3,-296.),57.],
	"uphill": [Vector3(-533.5,15.558,-296.),Vector3(-532.22,20.14,-281.),48.],
	"roof": [Vector3(-533.23,16.96,-292.),Vector3(-519.,14.82,-296.),46.],
	"descent": [Vector3(-533.26,13.407,-302.),Vector3(-532.4,8.49,-325.),56.],
	"green": [Vector3(-532.59,10.78,-309.),Vector3(-524.,11.96,-305.3),48.],
	"bend": [Vector3(-531.43,5.288,-323.),Vector3(-526.8,2.96,-335.),56.],
	"quay": [Vector3(-519.8,1.48,-338.66),Vector3(-526.7,4.14,-332.),58.],
	"water": [Vector3(-516.35,1.48,-338.68),Vector3(-524.2,4.6,-335.),58.],
	"pan": [Vector3(-532.11,8.,-316.),Vector3(-526.8,2.,-334.),57.],
	"low": [Vector3(-533.26,13.407,-302.),Vector3(-532.4,8.49,-325.),56.],
	"shrine": [Vector3(-102.94,34.03,206.71),Vector3(-69.32,31.,323.53),50.5],
	"coastal": [Vector3(-53.81,4.19,211.4),Vector3(-50.2,5.64,225.),56.],
	"light": [Vector3(-51.88,3.29,303.44),Vector3(-58.39136,6.23,322.3504),74.],
	"tower": [Vector3(-65.3,4.53,317.32),Vector3(-69,10,323)],
	"arrival": [SPAWN,Vector3(-34,16,1)],
	"gate": [Vector3(37,2.06,-12.8),Vector3(51,6.3,4.8)],
	"cove": [Vector3(99,2.66,36.6),Vector3(74,3.2,31)],
	"boats": [Vector3(102,.84,-20.7),Vector3(58,2.2,-31),23.],
	"inlet": [Vector3(67.8,2.05,-3.42),Vector3(105,3.9,1.7),24.],
	"return": [Vector3(73,2.05,-2.7),Vector3(32,5.6,.33),28.],
	"across": [Vector3(78,2.05,-10.25),Vector3(109,3.5,15),46.],
	"park": [Vector3(76,2.06,-7),Vector3(44,5,10.7)]
}
const LANDMARKS := [
	["Seawall","res://assets/village/Seawall.glb",Vector3.ZERO],
	["SeawallFinish","res://assets/village/SeawallFinish.glb",Vector3.ZERO],
	["CapeForest","res://assets/village/CapeForest.glb",Vector3.ZERO],
	["CampusPoolWall", "res://assets/village/CampusPoolWall.glb", Vector3(-297.,26.4,-146.)],
	["LowerPoolLane", "res://assets/village/LowerPoolLane.glb", Vector3(-297.,26.4,-146.)],
	["CampusVerge", "res://assets/village/CampusVerge.glb", Vector3(-297.,26.4,-146.)],
	["CampusEntryGround", "res://assets/village/CampusEntryGround.glb", Vector3(-297.,26.4,-146.)],
	["SchoolApproach", "res://assets/village/SchoolApproach.glb",Vector3.ZERO],
	["SchoolBanks", "res://assets/village/SchoolBanks.glb",Vector3.ZERO],
	["ShopGround","res://assets/village/ShopGround.glb",Vector3.ZERO],
	["ShopRoute","res://assets/village/ShopRoute.glb",Vector3.ZERO],
	["LittleShop","res://assets/village/LittleShop.glb",Vector3(-471.,3.2,-303.)],
	["LaneGrade", "res://assets/village/LaneGrade.glb",Vector3.ZERO],
	["LaneUpper", "res://assets/village/LaneUpper.glb",Vector3.ZERO],
	["LaneLower", "res://assets/village/LaneLower.glb",Vector3.ZERO],
	["LaneHamlet", "res://assets/village/LaneHamlet.glb",Vector3.ZERO],
	["LaneWharf","res://assets/village/LaneWharf.glb",Vector3.ZERO],
	["A01_Port", "res://assets/landmarks/berth.glb", PORT_ORIGIN],
	["A02_Kato", "res://assets/village/KatoResidence.glb", Vector3(-329, 4.2, 44)],
	["A04_Lighthouse", "res://assets/village/CapeLight.glb", Vector3(-66, 4.5, 322)],
	["C05_Shrine", "res://assets/village/CapeWorks.glb",Vector3.ZERO],
	["AnimeTerrainDressing", "res://assets/village/AnimeTerrainDressing.glb", Vector3.ZERO],
	["KamomeCove", "res://assets/village/KamomeCove.glb", Vector3.ZERO],
	["PortHillsideAlleys", "res://assets/village/PortHillsideAlleys.glb", Vector3.ZERO]
]

@onready var landmark_root: Node3D = $Landmarks
@onready var roadside: Node3D = $Roadside

func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var capture_path := ""
	var capture_port_only := false
	for arg in args:
		if arg == "--port-only":
			capture_port_only = true
		if arg.begins_with("--capture="):
			capture_path = arg.trim_prefix("--capture=")
	var terrain := _asset("res://assets/village/ground.glb")
	if terrain == null:
		terrain = _asset("res://assets/terrain/island_blockout.glb")
	if terrain != null:
		terrain.name = "IslandTerrain"
		var pond_mat := ShaderMaterial.new()
		pond_mat.shader = preload("res://lighting/inland_water.gdshader")
		for pond in terrain.find_children("Pond*", "MeshInstance3D", true, false):
			pond.material_override = pond_mat
			pond.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		# Road ribbons sit just above continuous terrain; casting their own
		# millimetre-scale shadows would create a dark zipper at the junctions.
		var concrete := ShaderMaterial.new()
		concrete.shader = preload("res://lighting/concrete_walk.gdshader")
		var rural_lane := ShaderMaterial.new()
		rural_lane.shader = preload("res://lighting/rural_island_lane.gdshader")
		var rural_roads := ["CountryRoad", "ValleyRoad", "ValleyNorth", "SchoolRoad", "JettyLane", "CapeRoad", "SchoolLane", "WestRoad", "MarketStreet", "VillageStreet", "BeachRoad", "ForestPass", "ReservoirWalk"]
		var footways: Dictionary = preload("res://assets/village/footways.json").data
		var roads := ["IslandRingRoad", "HeadlandFootpath", "PortRingConnector", "HarborLane0", "HarborLane1", "HarborLane2"]
		roads.append_array(preload("res://assets/village/terrain_contract.json").data.trails.keys())
		for road in roads:
			var ribbon := terrain.find_child(road, true, false) as MeshInstance3D
			if ribbon != null:
				if road in rural_roads:
					ribbon.material_override = rural_lane
				elif footways.has(road):
					ribbon.material_override = concrete
				ribbon.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				ribbon.lod_bias = 256.0
		add_child(terrain)
	else:
		push_warning("P1: missing terrain export.")
	var lighting := _asset("res://lighting/summer_daylight.tscn")
	if lighting != null:
		lighting.name = "SummerDaylight"
		add_child(lighting)
	else:
		_fallback_environment()
	for item in LANDMARKS:
		var node := _asset(item[1])
		if node == null:
			push_warning("P1: missing " + String(item[1]))
			continue
		node.name = item[0]
		node.position = item[2]
		if item[0] in ["A04_Lighthouse","LittleShop"]:
			node.rotation.y = PI
		if item[0] in ["A02_Kato", "AnimeTerrainDressing", "KamomeCove", "PortHillsideAlleys"]:
			preload("res://scripts/anime_landmarks.gd").dress(node)
		if item[0] == "A04_Lighthouse":
			var lh_in := _asset("res://assets/village/LighthouseInterior.glb")
			if lh_in != null:
				for old_k in ["KeeperAnnex","KeeperAnnexAshlar","KeeperAnnexDoor","KeeperAnnexWindows","AnnexEndWindows","LighthouseDoor","LighthousePlinth","TowerAjiMasonry","TowerMortarCore","TowerCornice","LanternDrum","LanternCornice"]:
					var m_old := node.find_child(old_k, true, false) as Node3D
					if m_old:
						m_old.hide()
				for body in node.find_children("*", "StaticBody3D", true, false):
					if body.name in ["KeeperAnnexSolid", "KeeperAnnexSolid-colonly", "KeeperAnnexDoorStep", "KeeperAnnexDoorStep-colonly", "LighthouseTower", "LighthouseTower-colonly", "LighthouseDoorStep", "LighthouseDoorStep-colonly"]:
						body.queue_free()
				lh_in.name = "LighthouseInterior"
				preload("res://scripts/anime_landmarks.gd").dress(lh_in)
				node.add_child(lh_in)
		if item[0] == "A01_Port":
			node.rotation.y = PORT_YAW
			if "--vacant" in args:
				var ferry := node.get_node("BerthedFerry")
				ferry.free()
				_close_boarding_gate()
		if item[0]=="C05_Shrine":
			# Retain the original three sculpted branch structures and their
			# solid trunks, and keep the native beach ramp below the new skin.
			if landmark_root.has_node("CapeForest"):
				for key in ["LanternBeach","RampToe","BayThicket","BayLeaves"]:
					var old_skin:=node.find_child(key,true,false) as MeshInstance3D
					if old_skin:old_skin.hide()
			var concrete := ShaderMaterial.new()
			concrete.shader=preload("res://lighting/sea_wall.gdshader")
			node.find_child("Revetment",true,false).material_override=concrete
			for part in node.find_children("*","MeshInstance3D",true,false):
				part.lod_bias=12.0
			# Upgrade the ONE canonical hilltop shrine Haiden & courtyard with anime karahafu + walkable Inner Sanctuary
			var hall_scene := _asset("res://assets/village/CapeShrineHall.glb")
			if hall_scene != null:
				for old_key in ["Haiden","Pillars","Cap","Lattice","Sill","ShrineRoof","Saisen","Bell","BellRope","Step","Torii","Kasagi","Nuki","Plaque","Shimenawa","Shide","StoneBase"]:
					var old_mesh := node.find_child(old_key, true, false) as Node3D
					if old_mesh:
						old_mesh.hide()
				for body in node.find_children("*", "StaticBody3D", true, false):
					var bn := String(body.name)
					if bn.begins_with("Haiden") or bn.begins_with("Saisen"):
						body.queue_free()
					elif bn.begins_with("@StaticBody3D@"):
						var cs := body.find_child("*", true, false) as CollisionShape3D
						if cs != null and cs.shape is ConcavePolygonShape3D:
							var faces := (cs.shape as ConcavePolygonShape3D).get_faces()
							if faces.size() > 0 and faces[0].y > 30.0:
								body.queue_free()
				hall_scene.name = "CapeShrineHall"
				hall_scene.position = Vector3(-102.0, 34.0, 210.0)
				hall_scene.rotation.y = atan2(0.2766211197136957, 0.9609790612330433)
				preload("res://scripts/anime_landmarks.gd").dress(hall_scene)
				node.add_child(hall_scene)
		if item[0] in ["LaneGrade","LaneUpper","LaneLower","LaneHamlet","LaneWharf"]:
			var planting:=ShaderMaterial.new()
			planting.shader=preload("res://lighting/lane_foliage.gdshader")
			for part in node.find_children("*","MeshInstance3D",true,false):
				part.lod_bias=12.0
				if part.name in ["Canopy","CrownNear","CrownWoodland"]:
					part.material_override=planting
				elif part.name not in ["LaneSoil","LaneConcrete","HamGardens","Climbers","BendGrass"]:
					var paint:=ShaderMaterial.new()
					paint.shader=preload("res://lighting/lane_paint.gdshader")
					var surface:=0
					if part.name in ["TileBays","HamRidges","CeramicRidges","WharfTiles"]:
						surface=1
					elif part.name in ["VillageWalls","StoneGate","HamStones","CourtVein","WharfStone","WharfPath","CastDiamond","InclineGranite"]:
						surface=2
					elif part.name in ["CrashBarrier","WhiteSteelUprights","PressedSteelW"]:
						surface=3
					elif part.name in ["Windows","HamGlass","WharfGlass"]:
						surface=4
					elif part.name in ["SeaParapet","TideCoping","EmbankmentReturn","TerminalRopes","BreakwaterUtility"]:
						surface=5
					if part.name=="StoneGate":
						surface=7
					paint.set_shader_parameter("finish",surface)
					part.material_override=paint
					part.add_to_group("NorthPaint")
					if part.name in ["CourtVein","WharfPath"]:part.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			if item[0]=="LaneGrade":
				var bank:=ShaderMaterial.new()
				bank.shader=preload("res://lighting/lane_banks.gdshader")
				node.find_child("LaneSoil",true,false).material_override=bank
				var pavement:=ShaderMaterial.new()
				pavement.shader=preload("res://lighting/lane_concrete.gdshader")
				var walk:=node.find_child("LaneConcrete",true,false) as MeshInstance3D
				walk.material_override=pavement
				walk.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if item[0]=="LowerPoolLane":
			node.rotation.y=PI
			preload("res://scripts/lower_pool_lane.gd").dress(node)
		if item[0]=="CampusPoolWall":
			node.rotation.y=PI
			preload("res://scripts/school_pool_wall.gd").dress(node)
		if item[0] in ["CampusVerge","CampusEntryGround"]:
			node.rotation.y=PI
			preload("res://scripts/school_approach.gd").dress_campus(node)
		if item[0] in ["SchoolApproach","SchoolBanks"]:
			preload("res://scripts/school_approach.gd").dress(node)
		if item[0] in ["ShopGround","ShopRoute","LittleShop"]:
			preload("res://scripts/shore_shop.gd").dress(node)
			if item[0] == "LittleShop":
				var ls_in := _asset("res://assets/village/LittleShopInterior.glb")
				if ls_in != null:
					ls_in.name = "LittleShopInterior"
					preload("res://scripts/anime_landmarks.gd").dress(ls_in)
					node.add_child(ls_in)
		if item[0] in ["Seawall","SeawallFinish","CapeForest"]:preload("res://scripts/shore_finish.gd").dress(node)
		if item[0] in ["Seawall","A01_Port","C05_Shrine"]:preload("res://scripts/shore_finish.gd").dress_marina(node)
		landmark_root.add_child(node)
	preload("res://scripts/village.gd").place(landmark_root)
	preload("res://scripts/harbor_ridge.gd").install(landmark_root)
	preload("res://scripts/site_repairs.gd").install(landmark_root)
	var verge := landmark_root.get_node("CampusVerge")
	var gate := preload("res://scripts/school_gate.gd").new()
	gate.name="SchoolGate"
	verge.add_child(gate)
	var signs := _asset("res://scenes/wayfinding/island_road_signs.tscn")
	if signs != null:
		signs.name = "IslandRoadSigns"
		add_child(signs)
	var atmosphere := preload("res://scripts/cape_light.gd").new()
	atmosphere.name = "CapeLight"
	add_child(atmosphere)
	var dressing := DRESSING.new()
	dressing.name = "RoadsideDressing"
	roadside.add_child(dressing)
	if capture_path.is_empty():
		var player := _asset("res://scenes/player/player.tscn")
		if player != null:
			player.name = "Player"
			player.position = SPAWN
			player.rotation.y = PORT_YAW
			for option in args:
				if option.begins_with("--harbor="):
					var key := option.trim_prefix("--harbor=")
					if "--old-hill" in args and key in ["ridgepass","ridgeslot","ridgegate","ridgebench","ridgewest"]:
						key = "ridgeview"
					if QUAY_STARTS.has(key):
						var pose: Array = QUAY_STARTS[key]
						player.position = pose[0]
						# Some optional arrival shots are low (waist-height) takes.
						# The capsule never changes height or moves between shots.
						var height:float=pose[3] if pose.size()>3 else 1.65
						player.get_node("LookPivot").position.y=height
						var view: Vector3 = pose[1]-player.position-Vector3.UP*height
						player.rotation.y = atan2(-view.x,-view.z)
						player.get_node("LookPivot").rotation.x = atan2(view.y, Vector2(view.x,view.z).length())
						if pose.size() > 2:
							player.get_node("LookPivot/Camera3D").fov = pose[2]
			# Register the actual spawn as the safe landing point before _ready.
			add_child(player)
			var panorama := preload("res://scripts/island_overview.gd").new()
			panorama.name = "IslandOverview"
			add_child(panorama)
			var gallery := preload("res://scripts/cape_view.gd").new()
			gallery.name="CapeView"
			add_child(gallery)
			var climb:=preload("res://scripts/school_ascent.gd").new()
			climb.name="SchoolAscent"
			add_child(climb)
		else:
			var placeholder := Camera3D.new()
			placeholder.position = SPAWN + Vector3.UP * 1.65
			add_child(placeholder)
			placeholder.look_at(placeholder.position + ARRIVAL_FACING * 35.0)
			placeholder.make_current()
		if DisplayServer.get_name() != "headless":
			_make_hud(player)
	else:
		_capture.call_deferred(capture_path, capture_port_only)

# Preserve the Port3 model and relative walking positions by a single rigid transform.
static func port3_to_port4(point: Vector3) -> Vector3:
	return PORT_ORIGIN + Basis(Vector3.UP, PORT_YAW) * (point - PORT3_ORIGIN)

func _asset(path: String) -> Node3D:
	if not ResourceLoader.exists(path):
		return null
	var packed := load(path) as PackedScene
	return packed.instantiate() as Node3D if packed else null


func _fallback_environment() -> void:
	var world := WorldEnvironment.new()
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.42, 0.70, 0.88)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.7, 0.78, 0.94)
	env.ambient_light_energy = 0.75
	world.environment = env
	add_child(world)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-55, -25, 0)
	sun.light_color = Color(1.0, 0.94, 0.80)
	sun.light_energy = 1.1
	sun.shadow_enabled = true
	add_child(sun)

func _make_hud(player: Node3D) -> void:
	var canvas := CanvasLayer.new()
	canvas.layer = 2
	var atlas := preload("res://scripts/island_atlas.gd").new()
	atlas.name = "IslandAtlas"
	atlas.player = player
	add_child(canvas)
	var chip := PanelContainer.new()
	chip.position = Vector2(20, 18)
	chip.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var panel := StyleBoxFlat.new()
	panel.bg_color = Color(0.08, 0.18, 0.21, 0.74)
	for edge in [SIDE_LEFT, SIDE_TOP, SIDE_RIGHT, SIDE_BOTTOM]:
		panel.set_content_margin(edge, 11)
	panel.set_corner_radius_all(10)
	chip.add_theme_stylebox_override("panel", panel)
	canvas.add_child(chip)
	canvas.add_child(atlas)
	var line := Label.new()
	line.text = _hint(player)
	line.add_theme_font_size_override("font_size", 15)
	line.add_theme_color_override("font_color", Color(0.95, 0.98, 1.0))
	line.mouse_filter = Control.MOUSE_FILTER_IGNORE
	chip.add_child(line)
	if player != null and player.has_signal("photo_mode_changed"):
		player.photo_mode_changed.connect(func(enabled: bool): chip.visible = not enabled)
	if player != null and player.has_signal("fly_mode_changed"):
		player.fly_mode_changed.connect(func(_enabled:bool): line.text = _hint(player))
	var lens := get_node_or_null("CapeView")
	if lens != null:
		lens.view_changed.connect(func(_index:int): line.text = _hint(player))

func _hint(player:Node3D) -> String:
	var lens := get_node_or_null("CapeView")
	if lens and lens.active:
		if lens.index==9:
			return "Esc  Back to marina lawn	T  Light	 M  Map	 H  Photo"
		if lens.index==8:
			return "Esc  Return to the seawall     T  Light     M  Map     H  Photo"
		if lens.index==7:
			return "Esc  Return to school court     T  Light     M  Map     H  Photo"
		if lens.index==6:
			return "Esc  Back to pier     T  Light     M  Map     H  Photo"
		if lens.index>=3:
			return ("J  Next" if lens.index<5 else "J  Back") + "     Esc  Back     T  Light     M  Map     H  Photo"
		return ("L  Gallery" if lens.index == 1 else "L  Back") + "     Esc  Back     T  Light     M  Map     H  Photo"
	if player != null and player.get("is_flying"):
		return "WASD  Fly    Shift  Fast    Space / Ctrl  Up / Down    F  Walk    V  Island    L  Tower    J  Bay    T  Light    M  Map    H  Photo"
	return "WASD  Walk    Shift  Run    F  Fly    V  Island    L  Tower    J  Bay    T  Light    M  Map    H  Photo    Esc  Cursor"

func _capture(path: String, harbor_only: bool) -> void:
	if DisplayServer.get_name() == "headless":
		push_error("Capture requires a rendered Godot display; headless only tests physics.")
		get_tree().quit(2)
		return
	var err := DirAccess.make_dir_recursive_absolute(path)
	if err != OK:
		push_error("Cannot create capture directory: " + path)
		get_tree().quit(2)
		return
	var camera := Camera3D.new()
	camera.fov = 66
	camera.near = 0.08
	camera.far = 1100
	add_child(camera)
	camera.make_current()
	for _i in range(8):
		await get_tree().physics_frame
	var views: Array = [
		["00-port-spawn", SPAWN + Vector3.UP*1.65, SPAWN + Vector3.UP*1.65 + ARRIVAL_FACING*30.0, 65.0],
		["01-port-berth-to-stairs", port3_to_port4(Vector3(18.0, 3.65, 87.4)), port3_to_port4(Vector3(18.0, 6.0, 44.0)), 60.0],
		["02-port-stairs-to-sea", port3_to_port4(Vector3(18.0, 7.80, 38.5)), port3_to_port4(Vector3(19.5, 2.0, 82.0)), 60.0],
		["03-port-ferry-at-quay", port3_to_port4(Vector3(14.8, 3.65, 73.2)), port3_to_port4(Vector3(24.2, 4.1, 88.8)), 68.0],
		["04-port-boarding-gap", port3_to_port4(Vector3(19.9, 3.65, 87.4)), port3_to_port4(Vector3(25.9, 2.55, 87.6)), 60.0]
	]
	if not harbor_only:
		views.append_array([
			["05-kato", Vector3(-311,18,47), Vector3(-337,5,35), 66.0],
			["06-coast-road", Vector3(59,4.6,43), Vector3(32,3.8,38), 66.0],
			["07-lighthouse", Vector3(-52,4.98,306), Vector3(-69.32,9.,323.53), 56.0]
		])
	for entry in views:
		camera.fov = entry[3]
		camera.position = entry[1]
		camera.look_at(entry[2], Vector3.UP)
		for _frame in range(3):
			await RenderingServer.frame_post_draw
		var image := get_viewport().get_texture().get_image()
		if image == null or image.is_empty() or image.save_png(path.path_join(entry[0] + ".png")) != OK:
			push_error("Capture failed: " + entry[0])
			get_tree().quit(2)
			return
		print("CAPTURE ", entry[0], " ", image.get_size())
	get_tree().quit()


func _close_boarding_gate() -> void:
	# Departure state. With the ramp and its colliders gone, close the edge.
	var body := StaticBody3D.new()
	body.name = "ClosedBoardingGate"
	body.position = Vector3(43.7,2.57,5)
	var shape := BoxShape3D.new()
	shape.size = Vector3(.15,1.16,5.95)
	var barrier := CollisionShape3D.new()
	barrier.shape = shape
	body.add_child(barrier)
	for i in range(4):
		var rail := MeshInstance3D.new()
		var mesh := BoxMesh.new()
		mesh.size = Vector3(.11,.08,5.84) if i < 2 else Vector3(.12,1.16,.12)
		rail.mesh = mesh
		rail.position = Vector3(0,.54-.59*i,0) if i < 2 else Vector3(0,0,2.89 if i==2 else -2.89)
		body.add_child(rail)
	add_child(body)
