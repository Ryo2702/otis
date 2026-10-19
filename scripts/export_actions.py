"""Export only the OTIS mascot with its ten armature and driven-morph clips."""
from pathlib import Path
import bpy

ROOT=Path('/home/ryo/meme-proj/otis')
exec(compile((ROOT/'scripts/setup_actions.py').read_text(),'setup_actions.py','exec'),globals())
play('OTIS_IDLE')
assert_neutral()
body=bpy.data.objects['OTIS_Skin']
original=body.data.materials[0]
image=bpy.data.images['OTIS baked skin pores']
export_material=original.copy()
export_material.name='OTIS skin — baked GLB pores'
shader=next(n for n in export_material.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
for link in list(shader.inputs['Normal'].links):
    export_material.node_tree.links.remove(link)
texture=export_material.node_tree.nodes.new('ShaderNodeTexImage')
texture.image=image
normal=export_material.node_tree.nodes.new('ShaderNodeNormalMap')
normal.inputs['Strength'].default_value=1
export_material.node_tree.links.new(texture.outputs['Color'],normal.inputs['Color'])
export_material.node_tree.links.new(normal.outputs['Normal'],shader.inputs['Normal'])
for obj in bpy.context.view_layer.objects:
    obj.select_set(False)
for obj in bpy.data.collections['OTIS_MODEL'].objects:
    obj.select_set(True)
rig=bpy.data.objects['OTIS_RIG']
rig.select_set(True)
bpy.context.view_layer.objects.active=rig
body.data.materials[0]=export_material
try:
    bpy.ops.export_scene.gltf(
        filepath=str(OUT/'OTIS_actions.glb'),export_format='GLB',use_selection=True,
        use_active_scene=True,export_cameras=False,export_lights=False,
        export_animations=True,export_animation_mode='ACTIONS',export_merge_animation='ACTION',
        export_force_sampling=True,export_frame_range=False,export_anim_slide_to_zero=True,
        export_anim_single_armature=False,export_skins=True,export_def_bones=True,
        export_rest_position_armature=True,export_influence_nb=4,
        export_morph=True,export_morph_normal=True,export_morph_animation=True,
        export_try_sparse_sk=True,export_try_omit_sparse_sk=True,
        export_extras=True,export_tangents=True,export_apply=False)
finally:
    body.data.materials[0]=original
    bpy.data.materials.remove(export_material)
    play('OTIS_IDLE')
print('OTIS animated GLB exported:',OUT/'OTIS_actions.glb')
