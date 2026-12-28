extends SceneTree
var main
func _initialize() -> void:
 _run.call_deferred()
func _run() -> void:
 main=load(ProjectSettings.get_setting("application/run/main_scene")).instantiate()
 root.add_child(main)
 for t in 32:await physics_frame
 var water:=main.find_child("RainMirror",true,false) as MeshInstance3D
 var arr:=water.mesh.surface_get_arrays(0)
 var u:PackedVector2Array=arr[Mesh.ARRAY_TEX_UV]
 var lo=INF
 var hi=-INF
 for v in u:
  lo=minf(lo,v.x)
  hi=maxf(hi,v.x)
 var a:ShaderMaterial=water.get_active_material(0)
 print("WATER UV: ",u.size()," min=",lo," max=",hi," visible=",water.is_visible_in_tree()," at=",water.global_position, " bounds=",water.get_aabb(), " shader=",a.shader.resource_path)
 print("WATER daylight: ",a.get_shader_parameter("cape_time"))
 assert(hi>.9 and water.is_visible_in_tree() and water.extra_cull_margin>=1.)
 quit(0)
