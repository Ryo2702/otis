"""Apply OTIS's warm dark skin and studio rim light without changing the sculpt or rig."""
import bpy


def darken_skin():
    material = bpy.data.objects['OTIS_Skin'].data.materials[0]
    shader = next(n for n in material.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    color = (.25, .095, .045, 1)
    shader.inputs['Base Color'].default_value = color
    material.diffuse_color = color
    shader.inputs['Roughness'].default_value = .50
    shader.inputs['Specular IOR Level'].default_value = .30
    shader.inputs['Coat Weight'].default_value = .16
    shader.inputs['Coat Roughness'].default_value = .32
    for label in ('L', 'R'):
        assert bpy.data.objects['OTIS_Eyelids_'+label].data.materials[0] == material
    for name, power in (('OTIS_Key', 950), ('OTIS_Fill', 160), ('OTIS_Rim', 700)):
        bpy.data.objects[name].data.energy = power
    bpy.data.objects['OTIS_Rim'].data.color = (1, .68, .38)
    world = bpy.context.scene.world
    for node in world.node_tree.nodes:
        if node.type == 'BACKGROUND' and node.inputs['Strength'].default_value < 1:
            node.inputs['Strength'].default_value = .12
    assert all(abs(a-b) < 1e-6 for a,b in zip(shader.inputs['Base Color'].default_value, color))
    bpy.context.scene['otis_finish'] = 'Warm dark skin, deeper shadows and subtle amber rim glow'
