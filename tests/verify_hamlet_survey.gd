extends "res://tests/verify_hamlet_gate.gd"
## Film a production walk. Same E gate operation, 65 degree lens, real ground,
## no spawn changes, no clipping, scripted turns only after braking.
var eyes:Dictionary
var album:=OS.get_environment("K_VISIT")
var observations:int=0
func _begin()->void:
    if not album.is_empty():
        DirAccess.make_dir_recursive_absolute(album)
        RenderingServer.render_loop_enabled=false
        eyes=JSON.parse_string(FileAccess.get_file_as_string("res://proof/hamlets/eyepoints.json"))
        root.get_tree().node_added.connect(func(n:Node):
            # Off-screen rendering only: pass keyboard input in the same way as the
            # independent headless run, without taking over the user's pointer.
            # No change to position, controller motion, gravity, flight or collision.
            if n.name=="Player" and n is CharacterBody3D:
                n.set("capture_mouse_on_start",false)
                n.set_deferred("_is_headless",true))
    await super._begin()
    if not album.is_empty():
        player.set_process_unhandled_input(false)
        await _view("open_gate",[2.5,-5.64,-20.])
func _view(tag:String,a:Array)->void:
    var d:=Vector3(a[0],a[1],a[2])
    player.rotation.y=atan2(-d.x,-d.z)
    player.get_node("LookPivot").rotation.x=atan2(d.y,Vector2(d.x,d.z).length())
    await _wait(3)
    var feet:=player.position
    var lens:=player.get_node("LookPivot/Camera3D") as Camera3D
    player.photo_mode_changed.emit(true)
    RenderingServer.render_loop_enabled=true
    for j in range(3):await RenderingServer.frame_post_draw
    var frame:=root.get_texture().get_image()
    var ok:bool=lens==root.get_camera_3d() and player.is_on_floor() and not player.is_flying and absf(lens.fov-65.)<.01 and absf(lens.global_position.y-player.position.y-1.65)<.01 and feet.distance_to(player.position)<.01
    _expect(ok and frame.save_png(album.path_join(tag+".png"))==OK,"player eye "+tag)
    print("EYE ",tag," feet=",feet," eye=",lens.global_position," fov=",lens.fov," ticks=",ticks)
    RenderingServer.render_loop_enabled=false
    player.photo_mode_changed.emit(false)
    observations+=1
func _leg(tag:String,points:Array[Vector3],run:bool=false,ytol:float=.45)->bool:
    var success_:bool=await super._leg(tag,points,run,ytol)
    if success_ and eyes.has(tag):await _view(tag,eyes[tag])
    return success_
func _finish(ok:bool)->void:
    if not album.is_empty():_expect(observations==eyes.size()+1,"every exposure tied to a physical leg")
    super._finish(ok)
