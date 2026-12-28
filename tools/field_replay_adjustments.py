"""Second, explicit comparison of the reviewed station hints against the
measured 3D walking lines. No GLB, collision or map data are written here.
"""
from island_floors import *
replay=read(C/'route-replay.json')
assert [r['id'] for r in replay]==list(range(1,80))
# Last m of ForestPass: reference height profile pre-dates the actual valley
# junction. Derive precise Y from native triangle planes, keep every XZ.
p=np.asarray(replay[31]['points'])
y=sample_field(grid(GLB(A/'ground.glb').read('IslandGround-col')),XS,ZS,p[-11:-1,0],p[-11:-1,2])
print('32 ForestPass 10 y corrections',np.round(y-p[-11:-1,1],3))
p[-11:-1,1]=y
replay[31].update(points=p.round(4).tolist(),adjust='最后一段仅按三角面重取 10 个旧标高；平面不改')
# E opens the school gate in verify_live_tracks.gd. Compare the midpoint
# of cave exit to the actual turn of glade-walk.log, not to an ideal chord.
actual=[-280.0548,2.393198,178.6224]
assert '(-280.0548, 2.393198, 178.6224)' in (C/'glade-walk.log').read_text()
for idx,pos in ((71,-1),(72,0)):
    replay[idx]['points'][pos]=actual
    replay[idx]['adjust']='共用洞湾转接点按步行实测回采；距图示约 0.23 m'
replay[74]['adjust']='实际按 E 开门后再验'
# Official route test in this project follows the lane instead of cutting
# through a corner of a house. Explicitly keep the eastern corner and
# traverse the approach as a polyline, never joining by a chord.
replay[75]['points'].insert(-1,[-146.5,4.63,66.])
replay[75]['adjust']='实走时沿两户间走到底（x=-146.5,z=66）再转；图示直线会擦屋角'
dump(C/'adjusted-replay.json',replay)
