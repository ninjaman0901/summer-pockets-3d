extends "res://tests/verify_terrace_walk.gd"
## Local step-shape exercise with the real A02 asset and the terrace mesh;
## separate from the all-scene, uninterrupted walk test.
func _run()->void:
    var rig:=Node3D.new()
    root.add_child(rig)
    var home:=load("res://assets/village/KatoResidence.glb").instantiate() as Node3D
    home.name="A02_Kato"
    home.position=Vector3(-105.,18.75,-22.)
    rig.add_child(home)
    preload("res://scripts/harbor_ridge.gd").install(rig)
    preload("res://scripts/site_repairs.gd")._kura_side(rig)
    player=load("res://scenes/player/player.tscn").instantiate()
    rig.add_child(player)
    inside=true
    for pending in [false,true]:
        for z:float in [0.,.02,-.02,.048,-.045,-.06,-.035,.075,.035,.09]:
            var p:=global_path(home,[[-3.673,0,-1.96],[-3.471,0,-3.155],[-2.41,0,-4.135],[-2.15,0,-4.18],[-1.905,0.025,-4.387+z],[-1.7,0.065,-4.533+z],[-1.22,0.2,-4.56+z],[-0.33,0.258,-4.56+z],[-0.33,0.44,-5.7],[-0.33,0.44,-7.1]])
            player.position=p[0]+Vector3.UP*.10
            player.velocity=Vector3.ZERO
            await _wait(20)
            longest_air=0
            air=0
            var up:=await _go(p,pending)
            p.reverse()
            var down:=await _go(p,pending)
            _expect(up and down and longest_air==0,"yard to kura & back, fast=%s offset=%s air=%d" % [pending,z,longest_air])
    print("KURA STEP ",passes,"/",checks)
    quit(0 if passes==checks else 1)
