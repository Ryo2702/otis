"""Run this embedded text once to show the OTIS sidebar; no external files needed."""
import bpy

ACTIONS = ('OTIS_IDLE','OTIS_TONGUE_OUT','OTIS_BLINK','OTIS_BODY_JIGGLE','OTIS_SAD',
           'OTIS_RAGE','OTIS_LOOK_LEFT','OTIS_LOOK_RIGHT','OTIS_SMALL_BOUNCE','OTIS_TAIL_WIGGLE')
CONTROLS = ('blink','mouth_open','sad','rage','tongue_out','tongue_curl')


def play_action(name):
    """Load a clip at its neutral first frame; press Space to play the timeline."""
    if name not in ACTIONS:
        raise ValueError(name)
    rig = bpy.data.objects['OTIS_RIG']
    if bpy.context.screen and bpy.context.screen.is_animation_playing:
        bpy.ops.screen.animation_cancel(restore_frame=False)
    rig.animation_data_create()
    rig.animation_data.action = None
    for track in rig.animation_data.nla_tracks:
        track.mute = True
    for control in CONTROLS:
        rig[control] = 0.0
    for bone in rig.pose.bones:
        bone.matrix_basis.identity()
    action = bpy.data.actions[name]
    rig.animation_data.action = action
    rig.animation_data.action_slot = action.slots[0]
    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = int(action.frame_range[1])
    scene.frame_set(1)
    bpy.context.view_layer.update()


class OTIS_OT_LoadAction(bpy.types.Operator):
    bl_idname = 'otis.load_action'
    bl_label = 'Load OTIS action'
    bl_description = 'Load the clip and rewind to neutral; press Space to preview'
    action_name: bpy.props.StringProperty()

    def execute(self,context):
        play_action(self.action_name)
        return {'FINISHED'}


class OTIS_PT_Actions(bpy.types.Panel):
    bl_label = 'OTIS Actions'
    bl_idname = 'OTIS_PT_actions'
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'OTIS'

    def draw(self,context):
        layout = self.layout
        layout.label(text='Load a clip, then press Space')
        for name in ACTIONS:
            operator = layout.operator('otis.load_action',text=name.removeprefix('OTIS_').replace('_',' ').title())
            operator.action_name = name
        rig = bpy.data.objects.get('OTIS_RIG')
        if rig:
            layout.separator()
            layout.label(text='Facial controls (keyframeable)')
            for control in CONTROLS:
                layout.prop(rig,f'["{control}"]',text=control.replace('_',' ').title(),slider=True)


def register():
    for cls,base,identifier in ((OTIS_OT_LoadAction,bpy.types.Operator,'OTIS_OT_load_action'),
                                (OTIS_PT_Actions,bpy.types.Panel,'OTIS_PT_actions')):
        old = base.bl_rna_get_subclass_py(identifier)
        if old:
            bpy.utils.unregister_class(old)
        bpy.utils.register_class(cls)


if __name__=='__main__':
    register()
