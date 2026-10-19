"""Verify the saved action rig, neutral endpoints, and complete eyelid closure."""
from pathlib import Path
import json
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT=Path('/home/ryo/meme-proj/otis')
exec(compile((ROOT/'scripts/setup_actions.py').read_text(),'setup_actions.py','exec'),globals())
assert {a.name for a in bpy.data.actions}==set(NAMES)
neutral()
assert_neutral()
scene=bpy.context.scene
rig=bpy.data.objects['OTIS_RIG']
baseline={o.name:coords(o.data) for o in bpy.data.collections['OTIS_MODEL'].objects}
report=[]
for name in NAMES:
    play(name)
    action=bpy.data.actions[name]
    end=int(action.frame_range[1])
    for frame in (1,end):
        scene.frame_set(frame)
        bpy.context.view_layer.update()
        assert all(abs(rig[p])<1e-6 for p in PROPS),(name,frame)
        assert_neutral()
        dg=bpy.context.evaluated_depsgraph_get()
        for obj in bpy.data.collections['OTIS_MODEL'].objects:
            evaluated=obj.evaluated_get(dg)
            mesh=evaluated.to_mesh()
            assert np.max(np.abs(coords(mesh)-baseline[obj.name]))<2e-6,(name,frame,obj.name)
            evaluated.to_mesh_clear()
    # Every clip has actual changing channels, not just a name or constant keys.
    bag=action.layers[0].strips[0].channelbag(action.slots[0])
    varying=[fc.data_path for fc in bag.fcurves if np.ptp([k.co.y for k in fc.keyframe_points])>1e-5]
    assert varying,name
    report.append({'name':name,'frames':end,'seconds':(end-1)/30,'changing_channels':len(varying),'neutral_endpoints':True})
play('OTIS_BLINK')
scene.frame_set(5)
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
for label in ('L','R'):
    lid=bpy.data.objects['OTIS_Eyelids_'+label].evaluated_get(dg)
    mesh=lid.to_mesh()
    surface=BVHTree.FromPolygons([v.co for v in mesh.vertices],[p.vertices[:] for p in mesh.polygons])
    eye=coords(bpy.data.objects['OTIS_Eye_'+label].data)
    center=eye.mean(axis=0)
    for dx in (-.12,0,.12):
        for dz in (-.10,0,.10):
            hit=surface.ray_cast(Vector((center[0]+dx,-6,center[2]+dz)),Vector((0,1,0)))[0]
            eye_front=center[1]-.203*np.sqrt(1-(dx/.2074)**2-(dz/.2248)**2)
            assert hit is not None and hit.y<eye_front-.001,(label,dx,dz)
    lid.to_mesh_clear()
neutral()
assert_neutral()
result={'actions':report,'complete_blink_occlusion':True,'neutral_mesh_hashes_match':True,'all_original_polygon_counts_preserved':True}
(OUT/'actions-blend-validation.json').write_text(json.dumps(result,indent=2)+'\n')
print('OTIS_ACTIONS_VERIFY',json.dumps(result))
