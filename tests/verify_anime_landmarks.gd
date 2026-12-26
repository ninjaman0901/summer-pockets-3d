extends "res://tests/verify_round_island_walk.gd"
## Comprehensive Physical Walk-In Verification for ALL Upgraded Anime Landmarks & Interiors:
## 1) Kato Residence: RingRoad -> kabukimon -> engawa -> INSIDE Living Room -> INSIDE Kura -> return
## 2) Marin Canteen: RingRoad -> under noren -> INSIDE Dining Hall aisle -> return
## 3) Canonical Hilltop Shrine (C05_Shrine): courtyard -> climb steps -> INSIDE Inner Sanctuary (紫幕) -> return
## 4) Tsumugi's Lighthouse (A04_Lighthouse): door -> INSIDE Tower -> INSIDE Keeper's Room -> return
## 5) LittleShop / Dagashiya: forecourt -> INSIDE Candy Shop -> raised back tatami room -> return
## 6) High-Mountain Secret Base (C07_Hideout at Y=36.05m): MountainTrail Hairpin #1 -> spur -> INSIDE -> return
## 7) Kamome Cave & Pirate Ship Cove: ForestPass -> THROUGH Cave -> Beach -> Gangplank -> Ship -> INSIDE Cabin!

func _walk_test(tag: String, start_pos: Vector3, pts: Array[Vector3], expected_y: float, y_tol: float = 0.55) -> void:
	player.global_position = start_pos + Vector3.UP * 0.22
	player.velocity = Vector3.ZERO
	await _wait(22)
	var ok := await _go(pts, false)
	var pos := player.global_position
	_expect(ok and player.is_on_floor() and absf(pos.y - expected_y) < y_tol, "%s at %s (expect y~%.2f)" % [tag, str(pos), expected_y])

func _run() -> void:
	var island := preload("res://scenes/main_island.tscn").instantiate()
	root.add_child(island)
	await _wait(28)
	player = island.get_node("Player")

	# Ensure duplicate NaruseShrine is GONE!
	_expect(not island.get_node("Landmarks").has_node("NaruseShrine"), "duplicate NaruseShrine removed")

	# 1A. Kato Residence -> Engawa -> INSIDE Living Room -> Hairi Bedroom!
	var kato := island.get_node("Landmarks/A02_Kato") as Node3D
	await _walk_test(
		"Kato House walk-in Living & Bedroom",
		kato.to_global(Vector3(7.5, 0.0, 2.2)),
		[
			kato.to_global(Vector3(5.0, 0.0, 2.4)),
			kato.to_global(Vector3(2.8, 0.0, 2.95)),
			kato.to_global(Vector3(1.15, 0.45, 3.10)),
			kato.to_global(Vector3(-0.30, 0.46, 3.15)),
			kato.to_global(Vector3(-0.75, 0.46, 2.10)),
			kato.to_global(Vector3(-1.10, 0.46, 4.35)),
		],
		4.66, 0.45
	)

	# 1B. Kato Kura Storehouse walk-in!
	await _walk_test(
		"Kato Kura storehouse walk-in",
		kato.to_global(Vector3(-3.8, 0.0, -3.5)),
		[
			kato.to_global(Vector3(-4.0, 0.22, -4.25)),
			kato.to_global(Vector3(-4.0, 0.44, -5.20)),
			kato.to_global(Vector3(-4.0, 0.44, -6.60)),
		],
		4.64, 0.45
	)

	# 2. Marin Canteen walk-in Dining Hall!
	var canteen := island.get_node("Landmarks/B02_Shop") as Node3D
	await _walk_test(
		"Marin Canteen walk-in Dining Hall",
		canteen.to_global(Vector3(-1.0, 0.0, 3.8)),
		[
			canteen.to_global(Vector3(-1.0, 0.0, 2.2)),
			canteen.to_global(Vector3(-1.0, 0.04, 0.8)),
			canteen.to_global(Vector3(-0.95, 0.04, -1.8)),
			canteen.to_global(Vector3(-0.95, 0.04, -3.4)),
		],
		4.29, 0.40
	)

	# 3. Canonical Hilltop Naruse Shrine (C05_Shrine) -> Climb Steps -> Around centered Saisen -> INSIDE Inner Sanctuary!
	var hall := island.get_node("Landmarks/C05_Shrine/CapeShrineHall") as Node3D
	await _walk_test(
		"Canonical C05_Shrine walk-in Inner Sanctuary",
		hall.to_global(Vector3(1.15, 0.0, -6.6)),
		[
			hall.to_global(Vector3(1.15, 0.0, -7.2)),
			hall.to_global(Vector3(1.15, 0.84, -9.2)),
			hall.to_global(Vector3(1.15, 0.86, -10.8)),
			hall.to_global(Vector3(0.85, 0.86, -12.6)),
		],
		34.86, 0.45
	)

	# 4. Tsumugi's Lighthouse -> Walk INSIDE Tower Base & Keeper's Room!
	var lh := island.get_node("Landmarks/A04_Lighthouse") as Node3D
	await _walk_test(
		"Tsumugi Lighthouse walk-in Tower & Keeper Room",
		lh.to_global(Vector3(3.32, 0.0, 1.85)),
		[
			lh.to_global(Vector3(3.32, 0.08, 0.65)),
			lh.to_global(Vector3(3.15, 0.08, -0.55)),
			lh.to_global(Vector3(2.25, 0.08, -1.53)),
			lh.to_global(Vector3(0.20, 0.08, -1.53)),
			lh.to_global(Vector3(-2.60, 0.08, -0.80)),
		],
		4.58, 0.45
	)

	# 5. LittleShop / Dagashiya -> Walk INSIDE Candy Shop & Raised Back Tatami Room!
	var shop := island.get_node("Landmarks/LittleShop") as Node3D
	await _walk_test(
		"LittleShop walk-in Candy Shop & Tatami Room",
		shop.to_global(Vector3(6.25, 0.04, 1.10)),
		[
			shop.to_global(Vector3(6.25, 0.07, -0.35)),
			shop.to_global(Vector3(6.25, 0.07, -1.75)),
			shop.to_global(Vector3(6.25, 0.42, -3.20)),
		],
		3.62, 0.45
	)

	# 6. High-Mountain Secret Base (C07_Hideout at Y=36.05m off MountainTrail Hairpin #1)!
	await _walk_test(
		"High-Mountain Secret Base Hairpin #1 -> interior",
		Vector3(-120.2, 35.42, 136.8),
		[
			Vector3(-118.4, 35.56, 136.5),
			Vector3(-114.5, 35.75, 136.2),
			Vector3(-110.6, 36.05, 135.9),
			Vector3(-108.5, 36.05, 135.8),
			Vector3(-106.2, 36.05, 135.3),
		],
		36.05, 0.45
	)

	# 7. Kamome's FULL 320m EP05/06 Expedition: ForestPass -> 174m S-Curve Forest Railway -> Cave Portal -> 115m Watertight Rock Cavern -> Secret Cove Beach -> 28m Pirate Galleon -> INSIDE Captain's Cabin!
	var kc_raw: Array = preload("res://assets/village/kamome_route_waypoints.json").data.walk_waypoints
	var kc_start := Vector3(kc_raw[0][0], kc_raw[0][1], kc_raw[0][2])
	var kc_wps: Array[Vector3] = []
	for wi in range(1, kc_raw.size()):
		kc_wps.append(Vector3(kc_raw[wi][0], kc_raw[wi][1], kc_raw[wi][2]))
	await _walk_test(
		"Kamome 174m Railway -> 115m Watertight Cavern -> Hidden Cove -> 28m Pirate Ship Cabin",
		kc_start,
		kc_wps,
		3.86, 0.50
	)

	# 8A. B03_School Walk-In: Courtyard -> Front Steps -> 1F 昇降口 Foyer -> West Corridor -> INSIDE 1F Hero Classroom!
	var school := island.get_node("Landmarks/B03_School") as Node3D
	await _walk_test(
		"School 1F Courtyard -> Foyer -> Hero Classroom",
		school.to_global(Vector3(8.66, 0.01, 0.60)),
		[
			school.to_global(Vector3(8.66, 0.46, -1.60)),
			school.to_global(Vector3(8.66, 0.46, -4.50)),
			school.to_global(Vector3(8.66, 0.46, -10.90)),
			school.to_global(Vector3(-2.85, 0.46, -10.90)),
			school.to_global(Vector3(-2.85, 0.46, -7.00)),
			school.to_global(Vector3(-7.05, 0.46, -7.00)),
		],
		26.86, 0.40
	)

	# 8B. B03_School Walk-In: 1F Foyer -> East Corridor -> INSIDE 1F Hero School Library -> UP Central Stairs -> 2F Hall -> INSIDE 2F Music Room!
	await _walk_test(
		"School 1F Library -> Central Staircase -> 2F Music Room",
		school.to_global(Vector3(8.66, 0.46, -10.90)),
		[
			school.to_global(Vector3(13.65, 0.46, -10.90)),
			school.to_global(Vector3(13.65, 0.46, -7.00)),
			school.to_global(Vector3(18.10, 0.46, -6.90)),
			school.to_global(Vector3(13.65, 0.46, -7.00)),
			school.to_global(Vector3(13.65, 0.46, -10.90)),
			school.to_global(Vector3(6.15, 0.46, -10.90)),
			school.to_global(Vector3(6.15, 0.46, -12.80)),
			school.to_global(Vector3(11.15, 1.93, -12.80)),
			school.to_global(Vector3(11.15, 1.93, -14.34)),
			school.to_global(Vector3(6.15, 3.40, -14.34)),
			school.to_global(Vector3(6.15, 3.40, -10.90)),
			school.to_global(Vector3(24.45, 3.40, -10.90)),
			school.to_global(Vector3(24.45, 3.40, -6.90)),
			school.to_global(Vector3(31.20, 3.40, -6.90)),
		],
		29.80, 0.45
	)

	# 9. EP01 Port -> Terraced Hillside Switchback Alleys (dock_homes Tiers 1->4) -> West Ridge Descent -> CountryRoad toward Kato Residence!
	await _walk_test(
		"EP01 Port Hillside Switchback Alleys -> CountryRoad to Kato",
		Vector3(-8.8, 7.48, 22.0),
		[
			Vector3(-11.3, 7.45, 22.0),
			Vector3(-20.8, 9.20, 22.2),
			Vector3(-29.0, 9.20, 22.8),
			Vector3(-29.0, 10.6, 18.2),
			Vector3(-37.0, 13.6, 19.4),
			Vector3(-37.0, 21.0, 13.5),
			Vector3(-45.6, 23.5, 18.0),
			Vector3(-45.6, 25.4, 12.5),
			Vector3(-52.5, 19.0, 14.8),
			Vector3(-60.5, 15.5, 18.2),
			Vector3(-69.5, 11.8, 22.0),
			Vector3(-79.0,  8.8, 25.5),
			Vector3(-89.5,  8.8, 29.0),
			Vector3(-97.0,  6.5, 31.0),
			Vector3(-103.5, 4.75, 32.5),
		],
		4.75, 0.60
	)

	print("ANIME_LANDMARKS ", passes, "/", checks)
	quit(0 if passes == checks else 1)
