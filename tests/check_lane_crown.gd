extends SceneTree
func _initialize()->void:
 check.call_deferred()

func check()->void:
 var scene = load(ProjectSettings.get_setting('application/run/main_scene')).instantiate()
 root.add_child(scene)
 for n in 30:await physics_frame
 var origin=Vector3(-565.03,25.10489,-260.59)
 var table=[]
 for inst in scene.find_children("*","GeometryInstance3D",true,false):
  if not inst.is_visible_in_tree():continue
  var bounds=inst.global_transform * inst.get_aabb()
  if not bounds.grow(0.4).has_point(origin): continue
  if inst is MultiMeshInstance3D:
   var mm=inst.multimesh
   var ab=mm.mesh.get_aabb()
   for j in mm.instance_count:
    var t=inst.global_transform*mm.get_instance_transform(j)
    var bx=t*ab
    if bx.grow(.48).has_point(origin):
     print('HIT ', inst.get_path(),' ',j,' ', t.origin,' ', t.basis.get_scale(),' ',bx)
  elif inst is MeshInstance3D:
   var m=inst.mesh
   for j in m.get_surface_count():
    var a=m.surface_get_arrays(j)
    var v=a[Mesh.ARRAY_VERTEX]; var id=a[Mesh.ARRAY_INDEX]; var xf=inst.global_transform
    var local=xf.affine_inverse()*origin
    var u=a[Mesh.ARRAY_INDEX] if id!=null else range(v.size())
    var nn=0
    for k in range(0,u.size()-2,3):
     if local.distance_to(v[u[k]])>10:continue
     var gap=Geometry3D.get_closest_point_to_segment(local,v[u[k]],v[u[k+1]]).distance_to(local)
     if gap<.67:
      if nn<2:print('FACE ',inst.get_path(),' ',j,' ',k,' ',gap)
      nn+=1 
    if nn>0: print('TOTAL ',inst.get_path(),' ',nn)
 quit()
