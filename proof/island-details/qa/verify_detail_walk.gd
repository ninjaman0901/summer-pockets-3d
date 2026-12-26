extends "res://tests/verify_lane_walk.gd"
## Follow only the actual W route from #11 and stop to look around.
## Never assign position, change lens, warp, fly or use a different camera.
var out:String
func look(name_id:String,target:Vector3):
    var piv:Node3D=player.get_node("LookPivot")
    var cam:Camera3D=piv.get_node("Camera3D")
    var d:=target-cam.global_position
    player.rotation.y=atan2(-d.x,-d.z)
    piv.rotation.x=atan2(d.y,Vector2(d.x,d.z).length())
    await _wait(10)
    var ok:=cam==root.get_camera_3d() and is_equal_approx(cam.fov,65.) and absf(piv.position.y-1.65)<.01 and player.is_on_floor() and not bool(player.get("is_flying"))
    if DisplayServer.get_name()!="headless":
        for i in 2:
            await process_frame
            RenderingServer.force_draw(false,1./60.)
        var im=root.get_texture().get_image()
        ok=ok and im.save_png(out.path_join(name_id+".png"))==OK
    _expect(ok,"normal eye "+name_id+" "+str(cam.global_position)+" FOV "+str(cam.fov))
func _run()->void:
    out=OS.get_cmdline_user_args()[0]
    var world:Node=load(String(ProjectSettings.get_setting("application/run/main_scene"))).instantiate()
    root.add_child(world)
    await _wait(28)
    player=world.get_node("Player")
    _expect(player.position.distance_to(world.QUAY_STARTS.shopwalk[0])<.16 and player.is_on_floor(),"real launch 11")
    player.set_process_unhandled_input(false)
    player.photo_mode_changed.emit(true)
    Input.mouse_mode=Input.MOUSE_MODE_VISIBLE
    # Offscreen diagnostic only: use the regular headless handling of real W input
    # so the background render never takes mouse control from the desktop.
    player.set("_is_headless",true)
    prior=player.global_position
    sampling=true
    physics_frame.connect(_sample)
    var lines:Dictionary=preload("res://assets/village/shop_route.json").data.routes
    var coast:=_positions(lines.entry)
    if not await _leg("old seawall to split",coast.slice(0,10)):return
    await look("S02-ramp",Vector3(-471.1,4.4,-303.8))
    for idx in [10,11,12,13,14]:
        if not await _leg("approach "+str(idx),[coast[idx]]):return
        await look("S03-"+str(idx),Vector3(-475.9,4.51,-303.1))
    if not await _leg("to side of ice box",[Vector3(-473.29,3.24,-307.26),Vector3(-474.10,3.24,-306.15),Vector3(-475.14,3.24,-305.58)]):return
    await look("S03-post",Vector3(-477.1,4.13,-303.3))
    if not await _leg("under repaired post",[Vector3(-477.15,3.24,-304.11)]):return
    await look("S04-post",Vector3(-474.2,4.6,-305.51))
    await look("S05-joint",Vector3(-481.2,4.38,-303.75))
    await look("S07-court",Vector3(-478.5,5.09,-310.25))
    _finish()
