extends RefCounted
## Coarse segment buckets used once during planting. Data includes both the old
## paths and the newer schools/lanes; neither navigation nor movement consults it.
const CELL:=10.
var cells:={}
func add(path:Array,r:float)->void:
	for i in range(1,path.size()):
		var a:=Vector2(path[i-1][0],path[i-1][-1])
		var b:=Vector2(path[i][0],path[i][-1])
		if a.distance_squared_to(b)<.000001:continue
		var lo:=Vector2i(((a.min(b)-Vector2.ONE*(r+7.9))/CELL).floor())
		var hi:=Vector2i(((a.max(b)+Vector2.ONE*(r+7.9))/CELL).floor())
		for x in range(lo.x,hi.x+1):
			for z in range(lo.y,hi.y+1):
				var key:=Vector2i(x,z)
				if not cells.has(key):cells[key]=[]
				cells[key].append([a,b,r,path[i-1][1] if path[i-1].size()==3 else NAN,path[i][1] if path[i].size()==3 else NAN])
func build()->void:
	var terrain:Dictionary=preload("res://assets/village/terrain_contract.json").data
	var widths:Dictionary=preload("res://assets/village/footways.json").data
	add(terrain.ring_centerline_xyz,1.76)
	add(terrain.lighthouse_spur_xyz,1.37)
	add(terrain.port_connector_xyz,1.93)
	add(preload("res://assets/village/school_grade.json").data.route,1.57)
	add(preload("res://assets/village/mountain_route.json").data.centerline,1.78)
	add([[-119.30, 35.54, 136.60], [-110.70, 36.05, 135.90]], 1.85)
	var kc_wp: Array = preload("res://assets/village/kamome_route_waypoints.json").data.walk_waypoints
	add(kc_wp, 2.85)
	add([[-10.2, 6.45, 9.8], [-21.0, 5.45, 15.2], [-21.0, 6.95, -37.5], [-29.0, 7.65, -39.5], [-29.0, 12.15, 13.8], [-37.0, 21.1, 8.0], [-45.6, 25.1, 5.8], [-60.0, 17.5, 16.0], [-86.5, 6.4, 27.2], [-103.5, 4.75, 32.5]], 2.40)
	for key in terrain.trails:
		add(terrain.trails[key],.5*float(widths.get(key,terrain.road_widths_m[key])))
	for data in [preload("res://assets/village/lane_walk.json").data,preload("res://assets/village/shop_route.json").data]:
		for key in data.routes:
			var width:Variant=data.widths.get(key,3.2)
			add(data.routes[key],.5*float(width) if width is float or width is int else 1.65)
	for plot in preload("res://assets/village/settled.json").data:
		if plot.replaced:add(plot.walk,.79)
	# Shore branches have their own body and may enter existing terrain.
	var source:="res://assets/village/coast_walk.json"
	if FileAccess.file_exists(source):
		var coast:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(source))
		for leg in coast.loop+coast.spurs:
			if not leg.old or leg.key in ["cape_wood","shore","jetty","port","wharf","grove","cliff","headland"]:add(leg.points,leg.width*.5)
func cuts(p:Vector3,r:float)->bool:
	var q:=Vector2(p.x,p.z)
	var key:=Vector2i((q/CELL).floor())
	if not cells.has(key):return false
	for seg in cells[key]:
		var gap:float=seg[2]+r
		if q.distance_squared_to(Geometry2D.get_closest_point_to_segment(q,seg[0],seg[1]))<gap*gap:return true
	return false

# Give a high, rooted canopy permission to overhang. At eye level reserve
# the ENTIRE lane, not just the nominal camera centre. Keep the sloping
# route's elevation at the closest point on the segment, never a flat Y.
func headroom(p:Vector3,height:float)->float:
	var q:=Vector2(p.x,p.z)
	var key:=Vector2i((q/CELL).floor())
	var scale:=1.
	for seg in cells.get(key,[]):
		var a:Vector2=seg[0]
		var b:Vector2=seg[1]
		var foot:=Geometry2D.get_closest_point_to_segment(q,a,b)
		var width:float=q.distance_to(foot)-seg[2]
		if width<.23+height*.107:return 0.
		if width>=height*.7+.154:continue
		var t:=a.distance_to(foot)/a.distance_to(b)
		var y:=lerpf(seg[3],seg[4],t)
		var floor_y:=p.y if is_nan(y) else y
		if floor_y-p.y>height*1.24+.18:continue
		var limit:=1.-smoothstep(.216,.438,(floor_y+2.09-p.y)/height)
		var r:=height*lerpf(.711,.193,limit)
		scale=minf(scale,(width-.114)/r)
	return scale
