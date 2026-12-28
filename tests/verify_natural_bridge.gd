extends "res://tests/verify_massif_links.gd"
## Test actual alternate shoreline link before OR after retiring any duplicate.
func _run()->void:
	await _begin()
	label="TIDE_APPROACH"
	var p:=_positions(map_data.trails.HarborRoad).slice(162,293)
	var b:=_positions(map_data.lighthouse_spur_xyz).slice(60,171)
	p.append_array(b)
	_expect(player.is_on_floor() and player.position.distance_to(p[0])<.25,"standing on L09 entrance")
	for i in 2:
		if not await _leg("existing harbor shore ↔ lighthouse approach",p,false,.4):
			_finish(false)
			return
		p.reverse()
	_expect(player.position.distance_to(p[0])<.4 and travelled>408.,"both dry approaches reached")
	_finish(true)
