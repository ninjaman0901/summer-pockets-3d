extends "res://tests/verify_massif_links.gd"
## One continuous character walk: 5 different traverses + the keeper's court,
## returning on the original spur. No flight, jumping or scene changes.
func _run()->void:
    await _begin()
    label="CAPE_WOODLAND"
    var pitch:Dictionary=preload("res://assets/village/cape_woods.json").data.qa_walks
    var spur:=_positions(map_data.lighthouse_spur_xyz)
    var start:=344
    var sprint:bool="--sprint" in OS.get_cmdline_user_args()
    _expect(player.is_on_floor() and player.position.distance_to(spur[start])<.14,"inland mouth on the retained lighthouse spur")
    for entry in [["woodland",false],["orchard",true],["grove",true],["west",false],["hollow",true]]:
        var rec:Dictionary=pitch[entry[0]]
        var ends:Array=rec.ends.duplicate()
        var steps:=_positions(rec.xyz)
        if entry[1]:
            steps.reverse()
            ends.reverse()
        if start!=int(ends[0]):
            if not await _leg("old path to "+entry[0],_track(spur,spur[start],spur[ends[0]]),sprint,.35):
                _finish(false)
                return
        if not await _leg("among trees "+entry[0],steps,sprint,.35):
            _finish(false)
            return
        start=ends[1]
    if not await _leg("shore and tower from outer trees",spur.slice(start),sprint,.38):
        _finish(false)
        return
    var back:=spur.slice(344)
    back.reverse()
    if not await _leg("original spur retained",back,sprint,.38):
        _finish(false)
        return
    _expect(player.position.distance_to(spur[344])<.52,"full return to wood gate")
    _finish(true)

