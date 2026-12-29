extends "res://tests/verify_hillside.gd"
## Outbound: use only the live 8-direction prompt, with no path targets or
## heading correction between HUD updates. Inside and return: reverse the
## surveyed on-foot itinerary after pressing E and crossing the open gate.
const ARROWS:=["↑","↗","→","↘","↓","↙","←","↖"]
var source_flips:=0
var steer_ticks:=0
var turns:=0
var climb:Node
var expected:=0
var reason:=""

func _tap(code:Key)->void:
    _input_key(code,true)
    await _wait(2)
    _input_key(code,false)
    await _wait(2)

func _follow_hud(running:bool)->bool:
    var timer:=-1.
    var prior:=player.global_position
    var last_advance:=0
    var previous:=INF
    var started:=ticks
    var distance_3d:=0.
    var OK:=false
    _input_key(KEY_SHIFT,running)
    _input_key(KEY_W,true)
    for tick in 18000:
        if climb.marker==11:
            OK=true
            break
        var prompt:String=climb.hint.text
        var action:=ARROWS.find(prompt.left(1))
        if action<0 or not climb.hint.visible:
            reason="Missing school arrow: "+prompt
            break
        var timeout:float=climb.scan_timeout
        if timeout>timer:
            steer_ticks+=1
            if climb._school_source!=expected:source_flips+=1
            if action!=0:
                turns+=1
                player.rotation.y-=action*PI*.25
            if steer_ticks%60==1:
                print("PROMPT ",steer_ticks," ticks=",ticks," at ",player.position," ",prompt)
        timer=timeout
        await physics_frame
        var next:=player.global_position
        distance_3d+=next.distance_to(prior)
        travelled+=_horizontal(next-prior).length()
        prior=next
        if float(climb._school_left)<previous-.21:
            last_advance=tick
            previous=float(climb._school_left)
        if tick-last_advance>200:
            reason="No advance on the HUD for 200 frames"
            break
    _input_key(KEY_W,false)
    _input_key(KEY_SHIFT,false)
    await _wait(12)
    print("GUIDE_SENSOR hint=",climb.hint.text," pos=",player.position," m3d=",distance_3d," ticks=",ticks-started," updates=",steer_ticks," turns=",turns," mismatches=",source_flips," reason=",reason)
    if not OK:
        for i in range(player.get_slide_collision_count()):
            var hit:=player.get_slide_collision(i)
            print("CONTACT ",hit.get_collider().get_path()," at ",hit.get_position()," normal=",hit.get_normal())
    return OK

func _run()->void:
    var opt:=OS.get_cmdline_user_args()
    var northern:bool="--harbor=schoolwalk" in opt
    var running:bool="--sprint" in opt
    expected=0 if northern else 1
    label="SCHOOL_FOLLOW_"+("NORTH" if northern else "FERRY")+("_RUN" if running else "_WALK")
    await _begin()
    var origin:=player.position
    var school:=island.get_node("Landmarks/B03_School") as Node3D
    climb=island.get_node("SchoolAscent")
    var atlas:=island.find_child("IslandAtlas",true,false) as Control
    _expect(climb.guiding==northern,"13 is automatic; ferry opts in with G")
    if DisplayServer.get_name()!="headless":
        _expect(atlas!=null,"desktop contains IslandAtlas")
        if atlas==null:
            _finish(false)
            return
        await _tap(KEY_M)
        _expect(atlas.visible and not climb.hint.visible,"M opens the production atlas, suppressing G")
        await _tap(KEY_M)
        _expect(not atlas.visible,"M closes the production atlas")
    else:
        print("Desktop-only M atlas checked separately in OpenGL.")
    if not northern:await _tap(KEY_G)
    _expect(climb.guiding and climb.hint.visible and climb._school_source==expected,"source selected on foot")
    var ok:=await _follow_hud(running)
    _expect(ok and steer_ticks>210 and source_flips==0,"follow actual G arrow through the merge")
    _expect(climb.marker==11 and climb.gate.can_request(school.to_local(player.position)),"E is actionable at arrival")
    if not ok:
        _finish(false)
        return
    await _tap(KEY_E)
    await _wait(64)
    _expect(climb.gate.open,"real school gate opened")
    var enter:Array[Vector3]=[school.to_global(Vector3(-8.35,0.,19.25)),school.to_global(Vector3(-8.35,0.,16.9))]
    if not await _leg("cross open gate",enter,false,.41):
        _finish(false)
        return
    _expect(not climb.guiding and climb._school_source<0,"outdoor arrow ends after crossing")
    var back:Array[Vector3]=[]
    if northern:
        back=_positions(preload("res://assets/village/school_grade.json").data.route)
    else:
        var walk:Array=JSON.parse_string(FileAccess.get_file_as_string("res://tests/hillside_oshort.json"))
        for part in walk.slice(0,6):
            back.append_array(_positions(part[1]))
    back.reverse()
    if not await _leg("return on the same inhabited path",back,running,.41):
        _finish(false)
        return
    _expect(origin.distance_to(player.position)<.44,"physical round trip to original spawn")
    _finish(true)
