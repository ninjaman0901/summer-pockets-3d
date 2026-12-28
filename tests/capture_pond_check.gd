extends "res://tests/capture_hamlets.gd"
func start()->void:
 node_added.connect(func(n:Node):
  if n.name=="Player" and n is CharacterBody3D:n.set("capture_mouse_on_start",false))
 world=load(ProjectSettings.get_setting("application/run/main_scene")).instantiate()
 root.add_child(world)
 player=world.get_node("Player")
 player.set_process_unhandled_input(false)
 player.photo_mode_changed.emit(true)
 for j in 40: await physics_frame
 Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
 cam=root.get_camera_3d()
 player.set_physics_process(false)
 world.get_node("SchoolAscent").set_physics_process(false)
 world.get_node("SchoolAscent").set_process(false)
 var water:=world.find_child("RainMirror",true,false) as MeshInstance3D
 var org:=water.material_override as ShaderMaterial
 var mat:=StandardMaterial3D.new()
 mat.albedo_color=Color(1.,0.,.2,1.)
 mat.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
 mat.cull_mode=BaseMaterial3D.CULL_DISABLED
 var pos:=Vector3(-544.85,18.26,261.08)
 var target:=Vector3(-546.2,16.79,246.32)
 print("BASE ",water.get_path(),water.global_transform,water.get_aabb(),water.layers," cam mask ",cam.cull_mask)
 await render("ori",pos,target,58.)
 water.extra_cull_margin=2.
 await render("wide",pos,target,58.)
 water.position.y=.0008
 await render("upzero",pos,target,58.)
 water.position.y=.003
 await render("upsmall",pos,target,58.)
 water.position.y=.009
 await render("upcm",pos,target,58.)
 water.position.y=0.
 await render("reset",pos,target,58.)
 water.material_override=null
 water.material_override=org
 await render("reload",pos,target,58.)
 water.material_override=mat
 await render("red",pos,target,58.)
 water.extra_cull_margin=2.
 await render("margin",pos,target,58.)
 water.position.y+=.02
 await render("up",pos,target,58.)
 water.material_override=org
 await render("revised",pos,target,58.)
 var custom:=ShaderMaterial.new()
 custom.shader=Shader.new()
 custom.shader.code="shader_type spatial;render_mode cull_disabled, unshaded; void fragment(){ ALBEDO=vec3(UV.x,UV.y,0.); ALPHA=0.8; }"
 water.material_override=custom
 await render("uv",pos,target,58.)
 var mesh:=PlaneMesh.new()
 mesh.size=Vector2(16.,12.)
 water.mesh=mesh
 await render("newplane",pos,target,58.)
 water.material_override=org
 await render("plane",pos,target,58.)
 quit(0)
