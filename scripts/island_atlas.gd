extends Control
## The map looks from -Z toward +Z, matching the port-left reference view.
const DATA = preload("res://assets/village/terrain_contract.json")
const GROVES = preload("res://assets/village/groves.json")
const INK := Color("143e49")
const PAPER := Color("fff9df")
const SCALE := .87
const VILLAGE := preload("res://scripts/village.gd")
const SEA := Color("184e60")
const FOAM := Color("a0ded6")
const LEMON := Color("ffe493")
# Stable place numbers, even while optional scenery is being built.
const INLET = preload("res://scripts/west_inlet.gd")
const MOUNTAIN = preload("res://assets/village/mountain_route.json")
const CLIMB := Color("ffd18a")
const HILL_PINS := {"MountainTrail": Vector2(718,193), "MountainGrove": Vector2(553,236)}
const WALKS := {
	"C01_Headland": [1,"临海草岬","沿港湾路"],
	"B03_School": [2,"山腰学校","池畔攀登"],
	"C02_Dam": [3,"蓄水池堤顶","海岬林径"],
	"C03_Seahouse": [4,"海之家","沿沙滩走"],
	"C04_Breakwater": [5,"南滩小堤","海之家旁"],
	"C06_Fields": [6,"田间小径","村道旁"],
	"NaruseCourt": [7,"鸣濑家外院","西村弯口"],
	"OuterShelf": [8,"岛外缘岩台","堤岸尽头"],
	"MountainTrail": [9,"林道登山口","山腰岔道"],
	"MountainGrove": [10,"神木草地","树根旁转入"],
	"C07_Hideout": [11,"少年团小屋","山林小路"],
	"C05_Shrine": [12,"鸣濑神社","岬山石阶"],
	"KamomeCove": [13,"海贼船秘境","山洞海湾"],
	"WestClinic": [14,"岛内诊所","西村丁字口"],
}
var stops: Dictionary = {}
const PROMENADE := Color("ffd08e")
var _seawall:=PackedVector2Array()
var _woodland_gap:=PackedVector2Array()
var _seaside_branches:Array[PackedVector2Array]=[]
var _seaside_m:=0.
var _spur_m := 0.
const SCHOOL_NORTH := preload("res://assets/village/school_grade.json")
const NORTH_INK := Color("70f1c6")
var _school_m := 0.

func _survey_length(points:Array)->float:
	var total:=0.
	for i in range(1,points.size()):
		var a:Array=points[i-1]
		var b:Array=points[i]
		total+=Vector3(a[0],a[1],a[2]).distance_to(Vector3(b[0],b[1],b[2]))
	return total

var player: Node3D
var font := SystemFont.new()
var pin := Polygon2D.new()
var _station_index := -1
var _was_home:=false
var _last_sample := Vector3.INF

func _ready() -> void:
	var sea:Dictionary=preload("res://assets/village/coast_walk.json").data
	for leg in sea.loop:
		for q in leg.points:
			var point:=xy(q[0],q[2])
			if leg.key=="cape_wood":_woodland_gap.append(point)
			if not _seawall.is_empty():
				var d:=_seawall[-1].distance_to(point)
				if d<.0001:continue
				_seaside_m+=d/SCALE
			_seawall.append(point)
	for leg in sea.spurs:
		var packed:=PackedVector2Array()
		for q in leg.points:packed.append(xy(q[0],q[2]))
		_seaside_branches.append(packed)
	_school_m=_survey_length(SCHOOL_NORTH.data.route)
	var spur:Array = DATA.data.lighthouse_spur_xyz
	for i in range(1,spur.size()):
		var a:Array = spur[i-1]
		var b:Array = spur[i]
		_spur_m += Vector3(a[0],a[1],a[2]).distance_to(Vector3(b[0],b[1],b[2]))
	font.font_names = PackedStringArray(["Noto Sans CJK SC","Source Han Sans CN","Microsoft YaHei","sans-serif"])
	mouse_filter = MOUSE_FILTER_IGNORE
	var places: Array = VILLAGE.SITES.data.duplicate()
	places.append_array(VILLAGE.active_places())
	for site in places:
		if site.id in WALKS:
			stops[site.id] = xy(site.p[0],site.p[2])
	if is_instance_valid(player):
		for key in INLET.SITES:
			if player.get_parent().has_node("Landmarks/" + key):
				var point: Vector2 = INLET.SITES[key]
				stops[key] = xy(point.x,point.y)
		for key in HILL_PINS:
			if player.get_parent().has_node("Landmarks/" + key):
				var point: Array = MOUNTAIN.data.centerline[0 if key == "MountainTrail" else -1]
				stops[key] = xy(point[0],point[2])
		if player.get_parent().has_node("Landmarks/C05_Shrine"):
			stops["C05_Shrine"] = xy(-102.0, 210.0)
		if player.get_parent().has_node("Landmarks/KamomeCove"):
			var cabin:Array=preload("res://assets/village/kamome_route_waypoints.json").data.walk_waypoints[-1]
			stops["KamomeCove"] = xy(cabin[0],cabin[2])
		if player.get_parent().has_node("Landmarks/WestClinic"):
			var entrance:Vector3=preload("res://scripts/west_clinic.gd").ENTRANCE
			stops["WestClinic"]=xy(entrance.x,entrance.z)
	pin.polygon = PackedVector2Array([Vector2(0,-13),Vector2(10,10),Vector2(0,6),Vector2(-10,10)])
	pin.color = Color("ff592b")
	add_child(pin)
	hide()

func _input(event: InputEvent) -> void:
	if event is InputEventKey and event.physical_keycode == KEY_M and event.pressed and not event.echo:
		var climbing:=player.get_parent().get_node_or_null("SchoolAscent") if is_instance_valid(player) else null
		if climbing and climbing.get("active"):
			get_viewport().set_input_as_handled()
			return
		visible = not visible
		if visible:
			_process(0)
			queue_redraw()

func xy(x: float,z: float) -> Vector2:
	return Vector2(512,382)-Vector2(x,z)*SCALE

func _process(_delta: float) -> void:
	if not visible or not is_instance_valid(player):
		return
	pin.position=xy(player.position.x,player.position.z)
	pin.rotation=PI-player.rotation.y
	# V may be several hundred metres beyond the printed map. Do not draw the
	# position marker over the legend (or pretend the view stands at the port).
	var in_frame := Rect2(311,15,957,691).has_point(pin.position)
	if pin.visible != in_frame:
		pin.visible = in_frame
		queue_redraw()
	_update_profile()
	var near_homes:=_orchard_window()
	if _in_lane() or near_homes or _was_home:
		_was_home=near_homes
		queue_redraw()

## Show true longitudinal elevation only while the walker is near the path.
## Samples are from the same route record as the surface authoring tool;
## they never influence the walker's position, speed or collision.
func _update_profile() -> void:
	if not stops.has("MountainTrail"):
		return
	var pos := player.position
	if pos.distance_squared_to(_last_sample) < 0.25:
		return
	_last_sample = pos
	var previous := _station_index
	_station_index = -1
	var route_data: Array = MOUNTAIN.data.centerline
	var best := 100.0
	if preload("res://scripts/mountain_access.gd").zone().has_point(Vector2(pos.x,pos.z)):
		for i in range(0,route_data.size(),3):
			var a: Array = route_data[i]
			var offset := Vector3(a[0],a[1],a[2]) - pos
			var dist := offset.length_squared()
			if dist < best and absf(offset.y) < 4.5:
				best = dist
				_station_index = i
		if pos.distance_to(Vector3(route_data[-1][0],route_data[-1][1],route_data[-1][2])) < 1.0:
			_station_index = route_data.size()-1
	if _station_index != previous:
		queue_redraw()

func _draw_profile() -> void:
	if _station_index < 0:
		return
	var samples: Array = MOUNTAIN.data.centerline
	var stations: Array = MOUNTAIN.data.stations_m
	var distance_m: float = stations[-1]
	var start_y: float = samples[0][1]
	var gain: float = samples[-1][1] - start_y
	var cursor := Vector2.ZERO
	var line := PackedVector2Array()
	var before := PackedVector2Array()
	var shadow := PackedVector2Array()
	for i in range(samples.size()):
		if i % 8 != 0 and i != _station_index and i != samples.size()-1:
			continue
		var p := Vector2(920 + 263 * stations[i] / distance_m,191 - 47 * (samples[i][1]-start_y)/gain)
		line.append(p)
		shadow.append(p)
		if i <= _station_index:
			cursor = p
			before.append(p)
	shadow.append(Vector2(1183,198))
	shadow.append(Vector2(920,198))
	draw_rect(Rect2(897,89,340,132),Color("123e4e"))
	draw_line(Vector2(897,89),Vector2(1237,89),Color("629a96"),1.5)
	label("林间山径",Vector2(918,119),19,PAPER)
	label("水平 %.0f m   ↑%.1f m" % [distance_m,gain],Vector2(1044,119),16,FOAM)
	draw_colored_polygon(shadow,Color("245d64"))
	draw_polyline(line,FOAM,2.0,true)
	if before.size()>=2:
		draw_polyline(before,CLIMB,3.25,true)
	draw_line(cursor,Vector2(cursor.x,198),LEMON,1.0)
	draw_circle(cursor,6.5,INK,true,-1,true)
	draw_circle(cursor,4.7,pin.color,true,-1,true)
	label("%.1f m"%start_y,Vector2(920,167),15,PAPER)
	label("%.0f"%samples[-1][1]+" m",Vector2(1189,149),14,PAPER)

func label(text: String, at: Vector2, pixels: int, color: Color) -> void:
	draw_string(font,at,text,HORIZONTAL_ALIGNMENT_LEFT,-1,pixels,color)

func route(rows: Array, w: float, color: Color) -> void:
	var points := PackedVector2Array()
	for p in rows:
		points.append(xy(p[0],p[2]))
	draw_polyline(points,INK,w+1.65,true)
	draw_polyline(points,color,w,true)

# Match local foot-wear, not the existence of an old width entry. Leave
# the promenade overlay, the northern G guide and all destination IDs untouched.
const PATH_EARTH := Color("e7d5ac")
func _street_segments(key: String, rows: Array, width: float, ink: Color) -> void:
	var cuts: Array = []
	for span in preload("res://assets/village/byway_wear.json").data.parts:
		if span.source==key:
			cuts.append([int(span.first),int(span.last),span.points])
		elif key=="IslandRingRoad" and span.source=="woodlane":
			var last:=int(preload("res://assets/village/woodlane.json").data.d)
			var reverse:Array=span.points.duplicate()
			reverse.reverse()
			cuts.append([last-int(span.last),last-int(span.first),reverse])
	# 09: the pink ferry line used to hide the ordinary paving here.
	# Existing foot-worn spans in ground.glb (blue channel < .35, rounded
	# to the centreline samples). Keep grey junctions and occupied fronts.
	if key=="IslandRingRoad":
		for edge in [[873,969],[979,1019],[1075,1117],[1126,1264]]:
			cuts.append([edge[0],edge[1],rows.slice(edge[0],edge[1]+1)])
	cuts.sort_custom(func(a,b):return a[0]<b[0])
	var cursor:=0
	for part in cuts:
		if part[0]>cursor:route(rows.slice(cursor,part[0]+1),width,ink)
		route(part[2],1.23,PATH_EARTH)
		cursor=part[1]
	if cursor < rows.size()-1:route(rows.slice(cursor),width,ink)

func marker(at: Vector2, n: int) -> void:
	draw_circle(at,12,INK,true,-1,true)
	draw_circle(at,10,LEMON,true,-1,true)
	var numeral := str(n)
	var w := font.get_string_size(numeral,HORIZONTAL_ALIGNMENT_LEFT,-1,15).x
	label(numeral,at+Vector2(-w/2,5.3),15,INK)

# These roof and path footprints come from the very same placed 3D lots.
# The local inset follows road direction; the world view faces the harbor.
func _lane_lots(inset:bool) -> void:
	var data:Dictionary=preload("res://assets/village/lane_settlement.json").data
	for walk in data.walks:
		var path:=PackedVector2Array()
		for pt in walk:
			path.append(_lane_point(pt[0],pt[1]) if inset else xy(pt[0],pt[1]))
		draw_polyline(path,Color("83b4ac") if inset else Color("f1deb1"),1.12 if inset else .89,true)
	for lot in data.lots:
		var p:=_lane_point(lot.x,lot.z) if inset else xy(lot.x,lot.z)
		var tint:=Color("99bbb5") if inset else Color("395f5b")
		if lot.sector in ["shore","service"]:
			tint=Color("c1c7b1") if inset else Color("4d6e63")
		elif lot.sector=="upper":
			tint=Color("9bc3c7") if inset else Color("31575a")
		var size:=Vector2(lot.w,lot.d)*(1.29 if inset else SCALE)*.943
		draw_set_transform(p,-float(lot.yaw)-(2.278451355 if inset else 0.),Vector2.ONE)
		draw_rect(Rect2(-size*.5,size),tint)
		if inset:draw_line(Vector2(-.43*size.x,0.),Vector2(.43*size.x,0.),Color("456d72"),.72,true)
	draw_set_transform(Vector2.ZERO)

func _draw() -> void:
	var data: Dictionary = DATA.data
	draw_rect(Rect2(0,0,1280,720),SEA)
	draw_rect(Rect2(0,0,302,720),Color("123e4e"))
	draw_line(Vector2(302,0),Vector2(302,720),Color("609c9b"),1.25)
	var shore := PackedVector2Array()
	for p in data.shore_curve_xz_y_near_minus_0p82:
		# Tiny crossing-channel edge fragments (under a tenth of a HUD pixel)
		# can collapse together after float32 display scaling. Keep the original
		# coastline for walking; deduplicate only the map fill and outline.
		var pt:=xy(p[0],p[1])
		if shore.is_empty() or pt.distance_squared_to(shore[-1]) > 0.0121:
			shore.append(pt)
	if shore[0].distance_squared_to(shore[-1])<0.0121:
		shore.resize(shore.size()-1)
	draw_polyline(shore,Color("317d89"),18,true)
	draw_polyline(shore,Color("7cc1bc"),7,true)
	# Triangulating nearly collinear subpixel vertices can fail on the HUD.
	# Use half as many points for the fill, beneath the 7 px shore stroke.
	# Keep all physical coastline data and the visible survey line above.
	var shore_fill:=PackedVector2Array()
	for i in range(0,shore.size(),2):
		shore_fill.append(shore[i])
	draw_colored_polygon(shore_fill,Color("98bc88"))
	for tree in GROVES.data.trees:
		draw_circle(xy(tree[0],tree[2]),tree[3]*.58,Color("568b7066"))
	var bank:Dictionary=preload("res://assets/village/school_forest.json").data
	for row in bank.trees:
		draw_circle(xy(row[0],row[2]),row[3]*.40,Color("40795372"))
	var water_body:=PackedVector2Array()
	for v0 in bank.rim:water_body.append(xy(v0[0],v0[1]))
	draw_colored_polygon(water_body,Color("216683"))
	route(bank.approach,1.46,PAPER)
	route(bank.crest,1.46,PAPER)
	route(bank.spillway,1.28,PAPER)
	for pond in GROVES.data.pools.slice(1):
		draw_set_transform(xy(pond[0],pond[1]),pond[4],Vector2(pond[2],pond[3])*SCALE)
		draw_circle(Vector2.ZERO,1,Color("216683"))
	draw_set_transform(Vector2.ZERO)
	_lane_lots(false)
	for fold in preload("res://assets/village/swale.json").data.lots:
		route(fold.path,1.2,Color("f7e4bb"))
		var fold_roof:=PackedVector2Array()
		for pt in fold.polygon:fold_roof.append(xy(pt[0],pt[1]))
		draw_colored_polygon(fold_roof,Color("47665b"))
	_shop_trace(false)
	var o_survey:Dictionary=preload("res://assets/village/o_lanes.json").data
	route(o_survey.shortcut,1.88,Color("ffbe6c"))
	var weave:Dictionary=preload("res://assets/village/woven.json").data
	route(weave.street,1.35,Color("f4d5a9"))
	route(weave.hill,1.19,Color("d9df9d"))
	for house in weave.lots:
		var anchor:=xy(house.x,house.z)
		draw_set_transform(anchor,float(house.angle),Vector2.ONE)
		var extents:=Vector2(house.w,house.d)*SCALE
		draw_rect(Rect2(-extents*.5,extents),Color("40645a"))
	draw_set_transform(Vector2.ZERO)
	route(o_survey.north_join,1.77,PAPER)
	for key in data.trails:
		var width := float(preload("res://assets/village/footways.json").data.get(key, 0.0))
		# ForestPass survives as the blue channel of woodlane.dat; its
		# original display mesh is hidden but the exposed path still exists.
		if key in ["ForestPass","ValleyNorth","ReservoirWalk"]:
			route(data.trails[key],1.15,PATH_EARTH)
		elif key=="HarborRoad":
			_street_segments(key,data.trails[key],maxf(1.25,width*.78),PAPER)
		else:
			route(data.trails[key],maxf(1.25,width*.78),PAPER if width>0 else PATH_EARTH)
	for branch in preload("res://assets/village/lane_walk.json").data.routes.values():
		route(branch,2.25,Color("ffbe6c"))
	for yard in preload("res://assets/village/household_lanes.json").data:
		route(yard,1.18,Color("f1dfba"))
	if stops.has("MountainTrail"):
		route(MOUNTAIN.data.centerline.slice(0,int(MOUNTAIN.data.visible_end)+1),2.35,CLIMB)
		route(MOUNTAIN.data.passage,2.30,PAPER)
	if stops.has("C07_Hideout"):
		route([[-120.44,35.56,136.75],[-115.8,35.68,136.28],[-110.7,36.05,135.90]],1.8,Color("e7d5ac"))
	if stops.has("KamomeCove"):
		var rail:Array=preload("res://assets/village/kamome_route_waypoints.json").data.walk_waypoints
		route(preload("res://assets/village/kamome_route_waypoints.json").data.approach,1.26,Color("e7d5ac"))
		var terrain_rail:Dictionary=preload("res://assets/village/kamome_route_waypoints.json").data
		route(terrain_rail.camp_entry,1.06,Color("d1c69a"))
		# Ochre is the old railway, pale cream the actual walk into the cave.
		route(rail.slice(0,15),1.37,Color("c8b385"))
		route(rail.slice(14,39),1.9,Color("ead8a2"))
		route(terrain_rail.forest_curve,1.87,Color("ead8a2"))
		route(terrain_rail.store_siding,1.47,Color("debf88"))
		route(terrain_rail.siding,1.43,Color("debf88"))
		route(rail.slice(38,42),1.48,Color("fbefc8"))
		for station in range(41,63,2):
			route(rail.slice(station,station+2),1.55,Color("b4a7de"))
		route(rail.slice(63),1.85,Color("fbefc8"))
	if player.get_parent().has_node("Landmarks/HarborRidgeStudy"):
		var high:Dictionary=preload("res://assets/village/harbor_ridge_study.json").data
		for tread in [high.slit,high.turn,high.saddle,high.court,high.back_lane,high.court_join]:route(tread,1.65,Color("fbdf9c"))
		var left_court:Dictionary=high.left_lane
		for site in left_court.homes:
			var footprint:=PackedVector2Array()
			for pt in site:footprint.append(xy(pt[0],pt[1]))
			draw_colored_polygon(footprint,Color("765e50"))
		route(left_court.axis,1.62,Color("fbdf9c"))
		for stoop in left_court.aprons:route(stoop,1.,Color("c1b49c"))
		var terrace:Dictionary=high.terraces
		for site in terrace.homes:
			var shape10:=PackedVector2Array()
			for pt in site:shape10.append(xy(pt[0],pt[1]))
			draw_colored_polygon(shape10,Color("765e50"))
		for tread in [terrace.bend,terrace.axis]:route(tread,1.62,Color("fbdf9c"))
		for stoop in terrace.aprons:route(stoop,1.,Color("c1b49c"))
	if stops.has("NaruseCourt"):
		route([[-399,0,-43],[-391,0,-43]],1.5,Color("e7d5ac"))
	if stops.has("OuterShelf"):
		route([[-252,0,-292],[-247,0,-299.2],[-242.7,0,-305.2],[-241.5,0,-312.3],[-241.7,0,-316],[-246,0,-319]],2.1,Color("e7d5ac"))
	_street_segments("IslandRingRoad",preload("res://scripts/woodland_street.gd").profile(data.ring_centerline_xyz),2.9,PAPER)
	var downhill:Array=[]
	for q in preload("res://assets/village/lower_lane.json").data.side:
		downhill.append([-297.-q[0],26.4+q[1],-146.-q[2]])
	route(downhill,3.7,Color("f6aa7c"))
	var new_lanes:Dictionary=preload("res://assets/village/hillside_paths.json").data
	route(new_lanes.middle,2.31,Color("ffe9bc"))
	for pad in new_lanes.homes:
		var shape:=PackedVector2Array()
		for point in pad:shape.append(xy(point[0],point[1]))
		draw_colored_polygon(shape,Color("765e50"))
	for line in new_lanes.lanes:route(line,1.42,Color("e1cca9"))
	for line in new_lanes.approaches:route(line,1.0,Color("c1b49c"))
	route(new_lanes.east,1.94,Color("ffe9bc"))
	route(new_lanes.branch,1.94,Color("ffe9bc"))
	route(preload("res://assets/village/school_toe.json").data.rise,1.51,Color("f2d199"))
	draw_rect(Rect2(xy(-287.6,-142.1),Vector2(44,8)*SCALE),Color("69564d"))
	draw_rect(Rect2(xy(-262.3,-128.2),Vector2(14.,14.)*SCALE),Color("d9e2da"))
	draw_rect(Rect2(xy(-255.25,-159.),Vector2(25.,10.08)*SCALE),Color("268ca0"))
	_street_segments("HeadlandFootpath",data.lighthouse_spur_xyz,3.6,Color("ffd15c"))
	route(data.port_connector_xyz,2.8,PAPER)
	var ep:Dictionary=preload("res://assets/village/kato_walk.json").data
	for path in ep.alleys:route(path,1.14,PAPER)
	route(ep.rise.slice(0,73),1.83,PAPER)
	route(ep.rise.slice(72),1.22,Color("d1b785"))
	route(ep.final,1.87,PAPER)
	for h in ep.houses+ep.upper:draw_rect(Rect2(xy(h[0]-h[3]*h[6]*.5,h[1]-h[4]*h[6]*.5)-Vector2(2.,2.),Vector2(4.,4.)),INK)
	draw_line(xy(-2,5),xy(42,5),PAPER,2.5)
	draw_rect(Rect2(xy(44,16),Vector2(13,30)*SCALE),PAPER)
	draw_rect(Rect2(xy(78,0),Vector2(34,14)*SCALE),PAPER)
	draw_line(xy(61,-10),xy(61,-22),PAPER,2.0)
	draw_line(xy(61,-22),xy(100,-22),PAPER,2.0)
	draw_rect(Rect2(xy(69,17),Vector2(25,7)*SCALE),PAPER)
	draw_rect(Rect2(xy(74,-4),Vector2(29,8)*SCALE),Color("8abd79"))
	if not "--vacant" in OS.get_cmdline_user_args():
		draw_rect(Rect2(xy(70,9),Vector2(24,8)*SCALE),Color("bf5040"))
	for home in preload("res://assets/village/dock_homes.json").data:
		draw_rect(Rect2(xy(home[0],home[2])-Vector2(2,2),Vector2(4,4)),INK)
	for h in preload("res://assets/village/hamlets.json").data:
		draw_rect(Rect2(xy(h.p[0],h.p[2])-Vector2(2,2),Vector2(4,4)),INK)
	_west_tint()
	# A single, joined trace, drawn over the paths that are physically reused.
	# The three spokes are thinner. Old landing and terminal icons remain.
	for spoke in _seaside_branches:
		draw_polyline(spoke,INK,4.1,true)
		draw_polyline(spoke,PROMENADE,1.8,true)
	draw_polyline(_seawall,INK,5.5,true)
	draw_polyline(_seawall,PROMENADE,3.1,true)
	if _woodland_gap.size()>1:
		draw_polyline(_woodland_gap,INK,4.5,true)
		for i in range(1,_woodland_gap.size(),3):
			draw_line(_woodland_gap[i-1],_woodland_gap[mini(i+1,_woodland_gap.size()-1)],Color("f7e5b3"),2.7,true)
	# Lay over the routes we actually share, below the numbered stops.
	# Only the north walk has school guidance. Ordinary streets keep their own ink.
	route(SCHOOL_NORTH.data.route,2.7,NORTH_INK)
	for item in [
		["果园岬",-387.6,176.35,7,-88],["木屋巷",-256.17,71.88,108,-63],
		["神社",-102,210,59,-38],["灯塔",-69.32,323.53,41,-6],["港口",40,5,-119,8],["镇公所",-40,81,-158,-111],
		["食堂",-20,49,-142,-67],["加藤家",-105,-22,-102,-78],
		["粗点心店",-329,26,146,18],["西村",-372,44,163,-34],
		["蓄水池",bank.pool[0],bank.pool[1],-100,-47],["沙滩",-79,-215,-98,79],
		["堤岸",-252,-292,42,34],["海岬步道",-645,-253,24,-83],
		["山腰村道",56.728958809,163.545972142,-142,31],["海坡",57.744334180,203.894070150,-131,18],
		["沿海步道",75.417200784,241.384199331,-128,-64],["海堤小卖铺",22.861106792,247.747923424,-168,-5],
		["田舍道",-154,23,-25,73]]:
		var point := xy(item[1],item[2])
		var anchor := point+Vector2(item[3],item[4])
		var box := Rect2(anchor-Vector2(7,20),Vector2(item[0].length()*17+14,27))
		draw_line(point,box.get_center(),INK,1.6,true)
		draw_circle(point,4,INK)
		draw_circle(point,2.5,PAPER)
		draw_rect(box,INK)
		label(item[0],anchor,17,PAPER)
	label("TORISHIROJIMA     /     01",Vector2(32,47),15,FOAM)
	label("鸟白岛",Vector2(30,103),42,PAPER)
	label("步行导览",Vector2(170,101),19,FOAM)
	draw_line(Vector2(33,127),Vector2(269,127),Color("54818a"),1)
	var y := 153
	for id in WALKS:
		if not stops.has(id):
			continue
		var rec: Array = WALKS[id]
		var badge: Vector2 = stops[id]
		# Offset labels from all four places where the player can stand.
		# Keep their numbers legible even when the player covers the dot.
		if id=="WestClinic":
			var target:=Vector2(929,410)
			draw_line(badge,target,INK,3.4,true)
			draw_line(badge,target,LEMON,1.3,true)
			draw_circle(badge,4,INK,true,-1,true)
			draw_circle(badge,2.4,LEMON,true,-1,true)
			badge=target
		if id in INLET.SITES or id in HILL_PINS:
			var callout := Vector2(850,457) if id == "NaruseCourt" else Vector2(696,680)
			if id in HILL_PINS:
				callout = HILL_PINS[id]
			draw_line(badge,callout,INK,4.0,true)
			draw_line(badge,callout,LEMON,1.5,true)
			draw_circle(badge,4,INK,true,-1,true)
			draw_circle(badge,2.3,LEMON,true,-1,true)
			badge = callout
		marker(badge,rec[0])
		marker(Vector2(44,y-6),rec[0])
		label(rec[1],Vector2(68,y),17,PAPER)
		label(rec[2],Vector2(192,y),15,FOAM)
		y += 22
	draw_line(Vector2(33,455),Vector2(269,455),Color("54818a"),1)
	y = 478
	for item in [["环岛步行  %.2f km" % (_seaside_m*.001),PROMENADE],["水泥步道",PAPER],["灯塔路   %.0f m" % _spur_m,Color("ffd15c")],["田舍道与小径",Color("e7d5ac")],["林中折返山径",CLIMB],["北岸上学路  %.0f m" % _school_m,NORTH_INK],["池墙下坡到村",Color("f6aa7c")],["你的位置" if pin.visible else "飞览位置在图外",pin.color]]:
		if item[1] == pin.color:
			draw_colored_polygon(PackedVector2Array([Vector2(50,y-16),Vector2(58,y+2),Vector2(50,y-1),Vector2(42,y+2)]),pin.color)
		else:
			draw_line(Vector2(34,y-6),Vector2(66,y-6),item[1],4)
		label(item[0],Vector2(84,y),16,PAPER)
		y += 19
	draw_line(Vector2(33,641),Vector2(269,641),Color("54818a"),1)
	label("G   北岸上学路指引",Vector2(34,697),15,FOAM)
	label("M   收起地图",Vector2(34,666),18,PAPER)
	_draw_profile()
	if _orchard_window():_orchard_plan()
	if _in_lane():
		_lane_inset()
		return
	var bar := Vector2(1129,61)
	label("100 m",bar+Vector2(20,-12),15,FOAM)
	draw_line(bar,bar+Vector2(100*SCALE,0),PAPER,2)
	for edge in [0,100]:
		draw_line(bar+Vector2(edge*SCALE,-4),bar+Vector2(edge*SCALE,4),PAPER,2)

func _shop_trace(inset:bool) -> void:
	var branches:Dictionary=preload("res://assets/village/shop_route.json").data.routes
	for name_id in ["ramp","entry"]:
		var line := PackedVector2Array()
		for p in branches[name_id]:
			line.append(_lane_point(p[0],p[2]) if inset else xy(p[0],p[2]))
		if not inset:
			draw_polyline(line,INK,3.3,true)
		draw_polyline(line, FOAM if name_id=="ramp" else Color("ffca7e"), 2.8 if inset else 2., true)

func _in_lane() -> bool:
	if not is_instance_valid(player):
		return false
	var p:=preload("res://scripts/o_arrival.gd").local_point(player.position)
	return p.x>=-684. and p.x<=-414. and p.z>=-347. and p.z<=-234.

func _lane_point(x:float,z:float) -> Vector2:
	var q:=preload("res://scripts/o_arrival.gd").local_point(Vector3(x,0.,z))
	return Vector2(870.,72.)+Vector2(q.x+684.,q.z+350.)*1.29

func _lane_inset() -> void:
	# A forward-facing guide, independent of the island map's harbor orientation.
	draw_rect(Rect2(839,18,415,235),INK)
	draw_rect(Rect2(839,18,415,235),Color("52858e"),false,1.1)
	label("山腰村道",Vector2(859,49),20,PAPER)
	label("岬口沿街走  →",Vector2(1119,48),15,FOAM)
	draw_line(Vector2(859,60),Vector2(1235,60),Color("54818a"),1.)
	_lane_lots(true)
	_shop_trace(true)
	var schoolink:=PackedVector2Array()
	for row in preload("res://assets/village/o_lanes.json").data.shortcut:
		var pos:=_lane_point(row[0],row[2])
		if pos.x>1237. or pos.y>214.: break
		schoolink.append(pos)
	if schoolink.size()>1:
		draw_polyline(schoolink,Color("ffbe6c"),3.5,true)
	for route_rows in preload("res://assets/village/lane_walk.json").data.routes.values():
		var line:=PackedVector2Array()
		for row in route_rows:
			line.append(_lane_point(row[0],row[2]))
		draw_polyline(line,Color("ffca7e"),3.,true)
	for rec in [["岬口",-674.73,-242.86,-19,-12],["灯塔口",-424.76,-241.36,-4,-12],
			["巷口",-562.,-257.5,-14,21],["海坡",-533.,-304.,-45,6],
			["沿海步道",-575.,-338.8,-76,-5],["小卖铺",-477.,-303.,17,-4]]:
		var node:=Vector2(870.,72.)+Vector2(float(rec[1])+684.,float(rec[2])+350.)*1.29
		if rec[0]=="海坡":draw_line(node+Vector2(0,-2),node+Vector2(-16,-2),FOAM,.93,true)
		draw_circle(node,4.5,INK,true,-1,true)
		draw_circle(node,2.7,PAPER,true,-1,true)
		label(rec[0],node+Vector2(rec[3],rec[4]),15,PAPER)
	var here:=_lane_point(player.position.x,player.position.z)
	draw_set_transform(here,-player.rotation.y-2.278451355,Vector2(.75,.75))
	draw_colored_polygon(pin.polygon,pin.color)
	draw_set_transform(Vector2.ZERO)
	label("镜前右转进巷 · 不进巷则直行，再左转下海坡",Vector2(859,238),15,FOAM)

## I | orient the close-up the same way as the full island. Trace the
## households' actual thresholds, not the centre of each prefab or a grid.
func _west_tint()->void:
	var arrivals:Dictionary=preload("res://assets/village/west_headland_routes.json").data
	var slope:Array=arrivals.routes.orchard_ridge.points
	var shade:=PackedVector2Array()
	for pt in slope.slice(0,227,4):shade.append(xy(pt[0],pt[2]))
	draw_polyline(shade,INK,3.3,true)
	draw_polyline(shade,Color("f1d39a"),1.72,true)
	for plant in preload("res://assets/village/west_fruit_roots.json").data.roots:
		var p:Array=plant.xyz
		draw_circle(xy(p[0],p[2]),plant.shadow_radius_m*.72,Color("407958c6"))
	for k in [31,32,33,34,37,38,39,40]:
		var h:Dictionary=preload("res://assets/village/hamlets.json").data[k]
		var drive:=PackedVector2Array()
		for q in h.approach:drive.append(xy(q[0],q[1]))
		draw_polyline(drive,Color("fae4b3"),1.28,true)
func _orchard_window()->bool:
	if not is_instance_valid(player):return false
	return Rect2(-279.,56.,54.,30.).has_point(Vector2(player.position.x,player.position.z))
func _orchard_at(p:Vector2)->Vector2:
	return Vector2(1080.,188.)-(p-Vector2(-253.,70.24))*7.3
func _orchard_plan()->void:
	draw_rect(Rect2(915,72,331,219),Color("123e4e"))
	draw_line(Vector2(915,72),Vector2(1246,72),Color("80d8bb"),2.)
	label("木屋巷",Vector2(933,98),20,PAPER)
	label("八户  /  两家共用巷口",Vector2(1076,98),15,FOAM)
	var road:=PackedVector2Array()
	for q in preload("res://assets/village/woodlane.json").data.lane:
		if q[0]>=-272.5 and q[0]<=-233.7:road.append(_orchard_at(Vector2(q[0],q[2])))
	draw_polyline(road,Color("7aad98"),15.,true)
	draw_polyline(road,Color("fff1c9"),10.5,true)
	for k in [31,32,33,34,37,38,39,40]:
		var h:Dictionary=preload("res://assets/village/hamlets.json").data[k]
		var lane:=PackedVector2Array()
		for p in h.approach:lane.append(_orchard_at(Vector2(p[0],p[1])))
		draw_polyline(lane,Color("ffca79"),5.,true)
		var corners:=PackedVector2Array()
		var anchor:=Vector2(h.p[0],h.p[2])
		for c in [Vector2(-2.72,-2.37),Vector2(2.72,-2.37),Vector2(2.72,1.91),Vector2(-2.72,1.91)]:
			corners.append(_orchard_at(anchor+c.rotated(-deg_to_rad(h.yaw))))
		draw_colored_polygon(corners,Color("9ddabe") if k in [38,39] else Color("66acac"))
		draw_circle(lane[-1],3.9,LEMON)
	var me:=_orchard_at(Vector2(player.position.x,player.position.z))
	if Rect2(920,115,319,146).has_point(me):
		draw_circle(me,6.8,INK)
		draw_circle(me,4.5,pin.color)
	label("左往林间    /    右往果园与岬地",Vector2(932,279),15,FOAM)
	draw_line(Vector2(1184,272),Vector2(1220.5,272),PAPER,1.8)
	label("5 m",Vector2(1188,266),12,PAPER)
