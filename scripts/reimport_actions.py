"""Reimport the animated GLB in a separate Blender process and inspect its playback."""
from pathlib import Path
import json
import bpy
import numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree

ROOT=Path('/home/ryo/meme-proj/otis')
OUT=ROOT/'output'


def coords(mesh):
    array=np.empty(len(mesh.vertices)*3,dtype=np.float32)
    mesh.vertices.foreach_get('co',array)
    return array.reshape(-1,3)


originals={name:coords(bpy.data.objects[name].data) for name in ('OTIS_Skin','OTIS_Eye_L','OTIS_Eye_R','OTIS_Downturned_Mouth')}
for obj in list(bpy.data.collections['OTIS_MODEL'].objects)+[bpy.data.objects['OTIS_RIG']]:
    bpy.data.objects.remove(obj,do_unlink=True)
for action in list(bpy.data.actions):
    bpy.data.actions.remove(action)
bpy.ops.import_scene.gltf(filepath=str(OUT/'OTIS_actions.glb'),import_pack_images=True)
scene=bpy.context.scene
scene.render.fps=30
imported=[o for o in scene.objects if o.type in ('MESH','ARMATURE') and o.name!='OTIS_Studio_Ground']
animation_owners=[]
for obj in imported:
    if obj.animation_data:
        animation_owners.append(obj)
    if obj.type=='MESH' and obj.data.shape_keys and obj.data.shape_keys.animation_data:
        animation_owners.append(obj.data.shape_keys)


def activate(name,frame):
    found=0
    for owner in animation_owners:
        data=owner.animation_data
        candidates=[strip for track in data.nla_tracks for strip in track.strips
                    if track.name==name or strip.action.name==name]
        data.action=None
        for track in data.nla_tracks:
            track.mute=True
        if candidates:
            strip=candidates[0]
            data.action=strip.action
            data.action_slot=strip.action_slot
            found+=1
    assert found,name
    scene.frame_set(frame)
    bpy.context.view_layer.update()


activate('OTIS_IDLE',1)
errors={}
dg=bpy.context.evaluated_depsgraph_get()
for name,source in originals.items():
    obj=bpy.data.objects[name]
    evaluated=obj.evaluated_get(dg)
    mesh=evaluated.to_mesh()
    matrix=np.array(evaluated.matrix_world)
    positions=coords(mesh) @ matrix[:3,:3].T+matrix[:3,3]
    tree=KDTree(len(source))
    for i,co in enumerate(source):
        tree.insert(co,i)
    tree.balance()
    maximum=max(tree.find(co)[2] for co in positions)
    assert maximum<2e-5,(name,maximum)
    errors[name]=maximum
    evaluated.to_mesh_clear()
activate('OTIS_BLINK',5)
assert bpy.data.objects['OTIS_Eyelids_L'].data.shape_keys.key_blocks['Blink'].value>.99
assert bpy.data.objects['OTIS_Eyelids_R'].data.shape_keys.key_blocks['Blink'].value>.99
activate('OTIS_TONGUE_OUT',24)
assert bpy.data.objects['OTIS_Tongue'].data.shape_keys.key_blocks['Tongue_Out'].value>.99
assert bpy.data.objects['OTIS_Skin'].data.shape_keys.key_blocks['Mouth_Open'].value>.99
scene.camera=bpy.data.objects['OTIS_CAMERA_front']
scene.camera.data.lens=90
scene.render.resolution_percentage=56
scene.cycles.samples=16
for clip,frame,filename in [('OTIS_IDLE',1,'actions-glb-neutral.png'),('OTIS_TONGUE_OUT',24,'actions-glb-tongue.png'),('OTIS_BLINK',5,'actions-glb-blink.png')]:
    activate(clip,frame)
    scene.render.filepath=str(OUT/'renders'/filename)
    bpy.ops.render.render(write_still=True)
result={'neutral_max_vertex_error':errors,'blink_playback':True,'tongue_and_mouth_playback':True,
        'imported_action_names':[a.name for a in bpy.data.actions]}
(OUT/'actions-reimport-validation.json').write_text(json.dumps(result,indent=2)+'\n')
print('OTIS_REIMPORT_VERIFY',json.dumps(result))
