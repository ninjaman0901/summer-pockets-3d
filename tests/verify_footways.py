"""Check physical width on exported walk meshes, independent of draw distance or camera."""
from pathlib import Path
import sys, json
import numpy as np
root = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'tools'))
from ground_sampler import GLB, grid, sample_field, XS, ZS
new=GLB(root/'assets/village/ground.glb')
original=GLB(root/'source_blender/harbor/IslandTerrain.glb')
foot=json.loads((root/'assets/village/footways.json').read_text())
pregrade=GLB(root/'source_blender/cape/ground.glb')
assert set(original.meshes)==set(new.meshes)==set(pregrade.meshes)
assert set(foot) <= set(new.meshes) and len(foot)==16
terrain=new.read('IslandGround-col')
field=grid(terrain)
# Check the handoff before grading, then isolate the two allowed overlays.
# No lateral motion or topology changes, even where elevation may change.
for key in new.meshes:
    assert new.meshes[key]==pregrade.meshes[key]==original.meshes[key],key
    assert np.array_equal(new.read(key,'indices'),pregrade.read(key,'indices')),key
    for attr in new.meshes[key]['attributes']:
        before=pregrade.read(key,attr)
        after=new.read(key,attr)
        assert np.isfinite(after).all(),(key,attr)
        if key=='IslandGround-col' and attr in ('POSITION','NORMAL','COLOR_0'):
            assert np.array_equal(before,original.read(key,attr)),attr
            zone=(terrain[:,0]>-145)&(terrain[:,2]>174)
            if attr=='POSITION':
                # The north village has one second, strictly isolated overcut.
                path=np.array(json.loads((root/'assets/village/terrain_contract.json').read_text())['trails']['CapeRoad'])[::-1]
                tx,ty,tz=terrain.T
                north=(tx>-704)&(tx<-404)&(np.interp(tx,path[:,0],path[:,2])-tz>4.95)
                assert np.all(ty[north]<=before[north,1])
                assert np.any(ty[north]<before[north,1]-1.)
                assert np.any(abs(ty[zone]-before[zone,1])>1.)
                old=grid(before)
                cx,cy,cz=new.read('CapeRoad').T
                np.testing.assert_array_equal(sample_field(old,XS,ZS,cx,cz),sample_field(field,XS,ZS,cx,cz))
                zone |= north
            assert np.array_equal(before[~zone],after[~zone]),attr
            if attr=='POSITION':
                assert np.array_equal(before[:,::2],after[:,::2])
                assert np.any(abs(before[:,1]-after[:,1])>1), 'missing cape grading'
        elif key=='HeadlandFootpath' and attr=='POSITION':
            assert np.array_equal(before[:,::2],after[:,::2])
            zone=after[:,2]>175
            assert np.array_equal(before[~zone],after[~zone])
            x,y,z=after[zone].T
            surface=sample_field(field,XS,ZS,x,z)
            np.testing.assert_allclose(y,surface+.059,atol=.0001,rtol=0)
            center=after.reshape(-1,33,3)[:,16]
            delta=np.diff(center[center[:,2]>175],axis=0)
            assert np.all(abs(delta[:,1])<=.35*np.linalg.norm(delta[:,::2],axis=1))
            np.testing.assert_allclose(center[-1],[-63,4.559,317],atol=.001,rtol=0)
            print('Cape footpath:',len(y),'vertices seating checked, slope <= 35%')
        else:
            assert np.array_equal(before,after),(key,attr)
for key in new.meshes:
    assert np.array_equal(new.read(key,'indices'),original.read(key,'indices'))
    if key not in foot:
        for attr in new.meshes[key]['attributes']:
            assert np.array_equal(pregrade.read(key,attr),original.read(key,attr)),(key,attr)
        continue
    pos=new.read(key).reshape(-1,33,3)
    old=original.read(key).reshape(-1,33,3)
    assert np.allclose(pregrade.read(key).reshape(-1,33,3)[:,16],old[:,16],atol=.0001)
    distance=np.linalg.norm(pos[:,0,::2]-pos[:,-1,::2],axis=1)
    assert np.max(distance)<=foot[key]+.001 and 2.4<foot[key]<4
    colors=new.read(key,'COLOR_0').reshape(-1,33,3)
    assert np.ptp(colors[:,1:-1],axis=(0,1)).max()<.0001
    print(key,round(float(distance.min()),2),round(float(distance.max()),2))
print('Verified',len(foot),'concrete paths, no painted stripes; outside the two isolated grade patches unchanged; CapeRoad support exact')
