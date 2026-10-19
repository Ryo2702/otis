"""Add reversible OTIS controls and ten clips to the approved milestone 12."""
from pathlib import Path
import hashlib
import json
import math

import bpy
import numpy as np
from mathutils import Vector
from bpy_extras.anim_utils import action_ensure_channelbag_for_slot

ROOT = Path('/home/ryo/meme-proj/otis')
OUT = ROOT/'output'
NAMES = ('OTIS_IDLE','OTIS_TONGUE_OUT','OTIS_BLINK','OTIS_BODY_JIGGLE',
         'OTIS_SAD','OTIS_RAGE','OTIS_LOOK_LEFT','OTIS_LOOK_RIGHT',
         'OTIS_SMALL_BOUNCE','OTIS_TAIL_WIGGLE')
PROPS = ('blink','mouth_open','sad','rage','tongue_out','tongue_curl')
ORIGINALS = ('OTIS_Skin','OTIS_Eye_L','OTIS_Eye_R','OTIS_Downturned_Mouth')
ns = {}
exec(compile((ROOT/'scripts/build_otis.py').read_text(),'build_otis.py','exec'),ns)


def coords(mesh):
    result = np.empty(len(mesh.vertices)*3,dtype=np.float32)
    mesh.vertices.foreach_get('co',result)
    return result.reshape(-1,3)


def smooth(value,low,high):
    t = np.clip((value-low)/(high-low),0,1)
    return t*t*(3-2*t)


def shape(obj,name,values,control):
    assert np.isfinite(values).all()
    if obj.data.shape_keys is None:
        obj.shape_key_add(name='Basis')
    key = obj.shape_key_add(name=name)
    key.data.foreach_set('co',np.asarray(values,dtype=np.float32).ravel())
    key.value = 0
    if control=='tongue_curl':
        key.slider_min = -1
    driver = key.driver_add('value').driver
    driver.type = 'AVERAGE'
    variable = driver.variables.new()
    variable.name = control
    variable.type = 'SINGLE_PROP'
    variable.targets[0].id = bpy.data.objects['OTIS_RIG']
    variable.targets[0].data_path = f'["{control}"]'
    return key


def bind(obj,weights):
    assert all(len(w)==len(obj.data.vertices) for w in weights.values())
    assert np.allclose(sum(weights.values()),1,atol=.0001)
    for name,values in weights.items():
        group = obj.vertex_groups.new(name=name)
        quantized = np.rint(values*1000).astype(int)
        for value in np.unique(quantized):
            if value:
                group.add(np.flatnonzero(quantized==value).tolist(),float(value)/1000,'REPLACE')
    obj.parent = bpy.data.objects['OTIS_RIG']
    modifier = obj.modifiers.new('OTIS soft action rig','ARMATURE')
    modifier.object = obj.parent
    modifier.use_deform_preserve_volume = False


def clean_eyelids():
    neutral()
    body = bpy.data.objects['OTIS_Skin']
    model = bpy.data.collections['OTIS_MODEL']
    for label in ('L','R'):
        assert bpy.data.objects.get('OTIS_Eyelids_'+label) is None
        center = coords(bpy.data.objects['OTIS_Eye_'+label].data).mean(axis=0)
        states = [[],[],[]]
        faces = []
        segments,rings = 64,18
        for upper in (True,False):
            offset = len(states[0])
            for state,blend in enumerate((0,.5,1)):
                end = (.58+(1.85-.58)*blend) if upper else (2.80+(1.85-2.80)*blend)
                pole = 0 if upper else math.pi
                states[state].append(tuple(center+np.array((0,0,.232*math.cos(pole)))))
                for i in range(1,rings+1):
                    theta = pole+(end-pole)*i/rings
                    for j in range(segments):
                        phi = 2*math.pi*j/segments
                        states[state].append(tuple(center+np.array((.214*math.sin(theta)*math.cos(phi),
                                                                   .213*math.sin(theta)*math.sin(phi),
                                                                   .232*math.cos(theta)))))
            part = []
            for j in range(segments):
                part.append((offset,offset+1+j,offset+1+(j+1)%segments))
            for i in range(rings-1):
                for j in range(segments):
                    a = offset+1+i*segments+j
                    b = offset+1+i*segments+(j+1)%segments
                    part.append((a,a+segments,b+segments,b))
            part.append(tuple(reversed([offset+1+(rings-1)*segments+j for j in range(segments)])))
            faces.extend(part if upper else [tuple(reversed(f)) for f in part])
        obj = ns['mesh_object']('OTIS_Eyelids_'+label,states[0],faces,model,body.data.materials[0])
        basis,mid,closed = (np.asarray(s,dtype=np.float32) for s in states)
        shape(obj,'Blink',closed,'blink')
        corrective = shape(obj,'Blink_Arc',basis+mid-(basis+closed)*.5,'blink')
        driver = corrective.driver_add('value').driver
        driver.type = 'SCRIPTED'
        driver.expression = '4*blink*(1-blink)'
        bind(obj,{'HEAD':np.ones(len(obj.data.vertices))})
    print('Spherical eyelids added; original brow geometry stays fixed during blink')


def setup():
    assert bpy.data.objects.get('OTIS_RIG') is None
    body = bpy.data.objects['OTIS_Skin']
    assert body.get('stage')=='lowered eyebrows and under-eye wrinkles'
    assert all(bpy.data.objects[n].data.shape_keys is None for n in ORIGINALS)
    assert not any(n in bpy.data.actions for n in NAMES)
    baseline = {}
    for name in ORIGINALS:
        obj = bpy.data.objects[name]
        assert np.allclose(np.array(obj.matrix_world),np.eye(4))
        baseline[name] = {'sha256':hashlib.sha256(coords(obj.data).tobytes()).hexdigest(),
                          'vertices':len(obj.data.vertices),'polygons':len(obj.data.polygons),
                          'materials':[m.name for m in obj.data.materials]}
    (OUT/'actions-neutral-baseline.json').write_text(json.dumps(baseline,indent=2)+'\n')
    model = bpy.data.collections['OTIS_MODEL']
    controls = bpy.data.collections.new('OTIS_CONTROLS')
    bpy.context.scene.collection.children.link(controls)
    armature = bpy.data.armatures.new('OTIS action skeleton')
    rig = bpy.data.objects.new('OTIS_RIG',armature)
    controls.objects.link(rig)
    rig.show_in_front = True
    rig['character'] = 'OTIS'
    rig['ticker'] = '$OTIS'
    rig['tagline'] = 'The One Who Was Left Behind.'
    rig['approved_source'] = 'OTIS_12_lower_brows.blend'
    for prop in PROPS:
        rig[prop] = 0.0
        rig.id_properties_ui(prop).update(min=-1.0 if prop=='tongue_curl' else 0.0,max=1.0,
                                         description='OTIS '+prop.replace('_',' ')+' control; 0 is neutral')
    centers = {n:coords(bpy.data.objects[n].data).mean(axis=0) for n in ('OTIS_Eye_L','OTIS_Eye_R')}
    bones = [('ROOT',(0,0,.05),None),('BODY',(0,.15,1.4),'ROOT'),
             ('HEAD',(0,-1.2,1.95),'BODY'),('EYE_L',centers['OTIS_Eye_L'],'HEAD'),
             ('EYE_R',centers['OTIS_Eye_R'],'HEAD'),('TAIL',(0,2.13,1.9),'BODY'),
             ('TAIL_TIP',(0,2.6,2.1),'TAIL')]
    ns['activate'](rig)
    bpy.ops.object.mode_set(mode='EDIT')
    for name,head,parent in bones:
        bone = armature.edit_bones.new(name)
        bone.head = head
        bone.tail = Vector(head)+Vector((0,.25,0))
        if parent:
            bone.parent = armature.edit_bones[parent]
        bone.use_connect = False
    bpy.ops.object.mode_set(mode='OBJECT')
    for bone in rig.pose.bones:
        bone.rotation_mode = 'XYZ'
    xyz = coords(body.data)
    x,y,z = xyz.T
    tail = smooth(y,2.1,2.4)*(1-smooth(np.abs(x),.32,.65))*smooth(z,1.6,1.85)
    tip = smooth(y,2.5,2.72)*tail
    head = (1-smooth(y,-1.65,-.75))*smooth(z,.75,1.45)*(1-smooth(np.abs(x),1.05,1.65))*(1-tail)
    torso = smooth(z,.25,.85)*(1-head-tail)
    root = 1-head-torso-tail
    bind(body,{'ROOT':root,'BODY':torso,'HEAD':head,'TAIL':tail-tip,'TAIL_TIP':tip})
    for name,bone in (('OTIS_Eye_L','EYE_L'),('OTIS_Eye_R','EYE_R'),('OTIS_Downturned_Mouth','HEAD')):
        obj = bpy.data.objects[name]
        bind(obj,{bone:np.ones(len(obj.data.vertices))})
    mouth = bpy.data.objects['OTIS_Downturned_Mouth']
    rings = coords(mouth.data).reshape(-1,12,3).mean(axis=1)
    order = np.argsort(rings[:,0])
    rings = rings[order]
    for obj in (body,mouth):
        base = coords(obj.data)
        xx,yy,zz = base.T
        front = 1-smooth(yy,-1.95,-1.55)
        mouth_z = np.interp(xx,rings[:,0],rings[:,2])
        distance = zz-mouth_z
        width = 1-smooth(np.abs(xx+.03),.20,.55)
        opened = base.copy()
        opened[:,2] -= .115*width*(1-smooth(distance,-.01,.07))*(1-smooth(-distance,.13,.4))*front
        opened[:,2] += .018*width*smooth(distance,-.02,.05)*(1-smooth(distance,.1,.25))*front
        opened[:,1] += .26*np.exp(-(distance/.065)**4)*width*front
        shape(obj,'Mouth_Open',opened,'mouth_open')
        for name,sign in (('Sad',1),('Rage',-1)):
            result = base.copy()
            for cx in (-.28,.23):
                inner = np.exp(-((xx-cx)/.18)**2-((zz-2.43)/.22)**2)*front
                result[:,2] += (.032 if sign==1 else -.045)*inner
                result[:,1] -= (.008 if sign==1 else .022)*inner
            for cx in (-.76,.70):
                outer = np.exp(-((xx-cx)/.20)**2-((zz-2.43)/.23)**2)*front
                result[:,2] -= sign*.016*outer
            corners = np.exp(-((np.abs(xx+.03)-.56)/.16)**2-((zz-1.28)/.16)**2)*front
            result[:,2] -= (.024 if sign==1 else .008)*corners
            shape(obj,name,result,'sad' if sign==1 else 'rage')
    pink = ns['material']('OTIS tongue',(.40,.075,.105),.43)
    tongue = ns['ellipsoid']('OTIS_Tongue',(-.03,-2.76,1.50),(.15,.34,.052),model,pink,64,32)
    extended = coords(tongue.data)
    amount = smooth(-extended[:,1],2.55,3.10)
    extended[:,2] -= .10*amount
    top = smooth(extended[:,2],1.45,1.50)
    extended[:,2] -= .005*np.exp(-((extended[:,0]+.03)/.024)**2)*top
    retracted = extended.copy()
    retracted[:,1] = -2.05+(extended[:,1]+2.42)*.20
    retracted[:,2] = 1.52+(extended[:,2]-1.50)*.35
    tongue.data.vertices.foreach_set('co',retracted.ravel())
    tongue.data.update()
    shape(tongue,'Tongue_Out',extended,'tongue_out')
    curled = retracted.copy()
    curled[:,2] += .065*amount
    curled[:,0] += .012*amount
    shape(tongue,'Tongue_Curl',curled,'tongue_curl')
    bind(tongue,{'HEAD':np.ones(len(tongue.data.vertices))})
    dark = ns['material']('OTIS mouth interior',(.045,.009,.014),.83)
    cavity = ns['ellipsoid']('OTIS_Mouth_Interior',(-.03,-2.15,1.53),(.025,.02,.01),model,dark,48,24)
    tiny = coords(cavity.data)
    opened = (tiny-np.array((-.03,-2.15,1.53)))*np.array((11,3.5,8.5))+np.array((-.03,-2.48,1.53))
    shape(cavity,'Mouth_Open',opened,'mouth_open')
    bind(cavity,{'HEAD':np.ones(len(cavity.data.vertices))})
    clean_eyelids()
    scene = bpy.context.scene
    scene.render.fps = 30
    scene.frame_start = 1
    scene.frame_end = 181
    scene['otis_actions_source'] = str(ROOT/'output/milestones/OTIS_12_lower_brows.blend')
    scene['otis_action_setup'] = 'Neutral mesh unchanged; rig properties drive exportable facial shape keys'
    neutral()
    assert_neutral()
    print('OTIS rig and facial controls created; neutral geometry preserved')


def neutral():
    rig = bpy.data.objects['OTIS_RIG']
    if rig.animation_data:
        rig.animation_data.action = None
        for track in rig.animation_data.nla_tracks:
            track.mute = True
    for prop in PROPS:
        rig[prop] = 0.0
    for bone in rig.pose.bones:
        bone.location = (0,0,0)
        bone.rotation_euler = (0,0,0)
        bone.scale = (1,1,1)
    rig.update_tag()
    bpy.context.scene.frame_set(1)
    bpy.context.view_layer.update()


def assert_neutral():
    baseline = json.loads((OUT/'actions-neutral-baseline.json').read_text())
    dg = bpy.context.evaluated_depsgraph_get()
    for name,record in baseline.items():
        obj = bpy.data.objects[name]
        raw = coords(obj.data)
        assert hashlib.sha256(raw.tobytes()).hexdigest()==record['sha256'],name
        assert len(obj.data.polygons)==record['polygons'],name
        evaluated = obj.evaluated_get(dg).to_mesh()
        delta = np.max(np.abs(coords(evaluated)-raw))
        obj.evaluated_get(dg).to_mesh_clear()
        assert delta < 2e-6,(name,float(delta))
    print('Neutral coordinate hashes and evaluated rest pose match all four original meshes')


def play(name):
    assert name in NAMES,name
    neutral()
    rig = bpy.data.objects['OTIS_RIG']
    action = bpy.data.actions[name]
    rig.animation_data_create()
    rig.animation_data.action = action
    rig.animation_data.action_slot = action.slots[0]
    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = int(action.frame_range[1])
    scene.frame_set(1)
    bpy.context.view_layer.update()
    return rig


def make_actions():
    rig = bpy.data.objects['OTIS_RIG']
    assert not any(n in bpy.data.actions for n in NAMES)
    durations = (181,61,13,40,73,61,55,55,40,49)
    for name,end in zip(NAMES,durations):
        neutral()
        action = bpy.data.actions.new(name)
        action.use_fake_user = True
        slot = action.slots.new(id_type='OBJECT',name='OTIS_RIG')
        bag = action_ensure_channelbag_for_slot(action,slot)
        channels = {}
        for prop in PROPS:
            channels[(f'["{prop}"]',0)] = [(1,0),(end,0)]
        for bone in rig.pose.bones:
            for attr,default in (('location',0),('rotation_euler',0),('scale',1)):
                for axis in range(3):
                    channels[(f'pose.bones["{bone.name}"].{attr}',axis)] = [(1,default),(end,default)]

        def control(prop,points):
            channels[(f'["{prop}"]',0)] = points

        def bone(b,attr,axis,points):
            channels[(f'pose.bones["{b}"].{attr}',axis)] = points

        if name=='OTIS_IDLE':
            control('blink',[(1,0),(53,0),(56,1),(58,1),(62,0),(143,0),(146,1),(148,1),(152,0),(181,0)])
            for axis,amount in ((0,.003),(1,.005),(2,.007)):
                bone('BODY','scale',axis,[(1,1),(31,1+amount),(61,1),(91,1+amount),(121,1),(151,1+amount),(181,1)])
            bone('HEAD','rotation_euler',2,[(1,0),(46,.004),(91,0),(136,-.004),(181,0)])
        elif name=='OTIS_TONGUE_OUT':
            control('mouth_open',[(1,0),(5,0),(10,1),(39,1),(50,0),(61,0)])
            control('tongue_out',[(1,0),(10,0),(16,1),(34,1),(43,0),(61,0)])
            control('tongue_curl',[(1,0),(16,0),(23,.65),(29,-.25),(34,.3),(43,0),(61,0)])
            control('blink',[(1,0),(9,.18),(17,0),(61,0)])
        elif name=='OTIS_BLINK':
            control('blink',[(1,0),(4,1),(6,1),(11,0),(13,0)])
        elif name=='OTIS_BODY_JIGGLE':
            bone('BODY','rotation_euler',1,[(1,0),(5,.021),(10,-.018),(16,.012),(23,-.007),(31,.003),(40,0)])
            bone('BODY','location',0,[(1,0),(6,.025),(12,-.018),(19,.011),(27,-.004),(40,0)])
            bone('HEAD','rotation_euler',1,[(1,0),(7,-.012),(13,.010),(20,-.005),(29,.002),(40,0)])
        elif name=='OTIS_SAD':
            control('sad',[(1,0),(14,1),(48,1),(68,0),(73,0)])
            bone('HEAD','rotation_euler',0,[(1,0),(17,.018),(47,.018),(68,0),(73,0)])
        elif name=='OTIS_RAGE':
            control('rage',[(1,0),(9,1),(38,1),(55,0),(61,0)])
            control('blink',[(1,0),(9,.16),(38,.16),(55,0),(61,0)])
            bone('HEAD','rotation_euler',2,[(1,0),(13,.009),(19,-.009),(25,.006),(31,-.004),(40,0),(61,0)])
        elif name in ('OTIS_LOOK_LEFT','OTIS_LOOK_RIGHT'):
            sign = 1 if name.endswith('LEFT') else -1
            bone('HEAD','rotation_euler',2,[(1,0),(14,sign*.035),(33,sign*.035),(50,0),(55,0)])
            for eye in ('EYE_L','EYE_R'):
                bone(eye,'rotation_euler',2,[(1,0),(10,sign*.16),(35,sign*.16),(49,0),(55,0)])
                bone(eye,'location',0,[(1,0),(10,sign*.018),(35,sign*.018),(49,0),(55,0)])
        elif name=='OTIS_SMALL_BOUNCE':
            bone('ROOT','location',2,[(1,0),(6,0),(12,.14),(18,0),(22,.023),(27,0),(40,0)])
            bone('BODY','scale',2,[(1,1),(6,.986),(12,1.009),(19,.981),(25,1.006),(33,1),(40,1)])
            bone('BODY','scale',0,[(1,1),(6,1.006),(12,.997),(19,1.008),(25,.997),(33,1),(40,1)])
            bone('HEAD','rotation_euler',0,[(1,0),(8,-.008),(15,.009),(21,.015),(29,-.004),(40,0)])
        elif name=='OTIS_TAIL_WIGGLE':
            bone('TAIL','rotation_euler',2,[(1,0),(9,.12),(18,-.12),(27,.09),(36,-.05),(49,0)])
            bone('TAIL_TIP','rotation_euler',2,[(1,0),(12,.14),(21,-.14),(30,.10),(39,-.04),(49,0)])
        for (path,index),points in channels.items():
            curve = bag.fcurves.new(data_path=path,index=index)
            curve.keyframe_points.add(len(points))
            for key,(frame,value) in zip(curve.keyframe_points,points):
                key.co = (frame,value)
                key.interpolation = 'BEZIER'
                key.handle_left_type = key.handle_right_type = 'AUTO_CLAMPED'
            curve.update()
        action.asset_mark()
        action.asset_data.description = f'{name}: {(end-1)/30:.2f}s; neutral start/end; OTIS action rig and facial controls.'
        action.asset_data.tags.new('OTIS')
        rig.animation_data_create()
        track = rig.animation_data.nla_tracks.new()
        track.name = name
        strip = track.strips.new(name,1,action)
        strip.action_slot = slot
        strip.extrapolation = 'NOTHING'
        track.mute = True
        action['duration_seconds'] = (end-1)/30
        action['loop'] = name=='OTIS_IDLE'
    play('OTIS_IDLE')
    assert_neutral()
    print('Created exactly ten named OTIS actions')


def save():
    play('OTIS_IDLE')
    assert_neutral()
    bpy.context.scene.camera = bpy.data.objects['OTIS_CAMERA_front']
    bpy.context.scene.camera.data.lens = 90
    ns['activate'](bpy.data.objects['OTIS_RIG'])
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'OTIS_actions.blend'))
