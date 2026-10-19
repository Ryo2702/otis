"""Match front facial landmarks and recover shallow crease relief from the reference."""

from pathlib import Path
import math
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view

ROOT = Path('/home/ryo/meme-proj/otis')
scene = bpy.context.scene
body = bpy.data.objects['OTIS_Skin']
assert body['stage'] == 'refined facial and body folds'
output = ROOT/'output/milestones/OTIS_06_face_match.blend'
assert not output.exists(), str(output)
camera = bpy.data.objects['OTIS_CAMERA_front']
camera.location = (.25,-14,2.8)
camera.rotation_euler = (Vector((0,-.2,1.80))-camera.location).to_track_quat('-Z','Y').to_euler()
camera.data.lens = 90
scene.camera = camera
bpy.context.view_layer.update()

ns = {}
exec(compile((ROOT/'scripts/build_otis.py').read_text(),'build_otis.py','exec'),ns)
ns['activate'](body)
group = body.vertex_groups.new(name='Soften lower eye ridges')
for v in body.data.vertices:
    x,y,z = v.co
    weight = math.exp(-((abs(x)-.56)/.34)**4-((z-1.71)/.19)**4)
    if y < -2.1 and weight > .02:
        group.add([v.index],float(weight),'REPLACE')
modifier = body.modifiers.new('Blend orbital folds','SMOOTH')
modifier.factor = .7
modifier.iterations = 12
modifier.vertex_group = group.name
bpy.ops.object.modifier_apply(modifier=modifier.name)
group = body.vertex_groups.get('Soften lower eye ridges')
if group is not None:
    body.vertex_groups.remove(group)
surface = BVHTree.FromPolygons([v.co for v in body.data.vertices],[p.vertices[:] for p in body.data.polygons])

# Coordinates are read from the original 1092-pixel front reference, not generated imagery.
landmarks = [
    ('left eye',-.53,1.98,409,494), ('right eye',.53,1.98,657,494),
    ('nose',0,1.706,536,590), ('mouth peak',0,1.408,535,635),
    ('left mouth corner',-.67,1.068,378,735), ('right mouth corner',.67,1.068,689,735),
    ('chin',0,1.0,537,717), ('chin base',0,.64,538,776),
    ('left brow',-.51,2.50,418,400), ('right brow',.51,2.50,655,400),
    ('left medial brow',-.285,2.23,477,452), ('right medial brow',.285,2.23,596,452),
    ('left cheek',-.97,1.51,309,639), ('right cheek',.97,1.51,769,639),
]
controls=[]
displacements=[]
eye_moves={}
camera_matrix=camera.matrix_world.copy()
for name,x,z,px,py in landmarks:
    hit,normal,face,distance=surface.ray_cast(Vector((x,-6,z)),Vector((0,1,0)))
    assert hit is not None, name
    if 'eye' in name:
        hit=Vector((x,-2.29,z))
    direction=camera_matrix.to_3x3() @ Vector(((px/1092-.5)*36/90,(.5-py/1092)*36/90,-1))
    target=camera.location+direction*((hit.y-camera.location.y)/direction.y)
    delta=target-hit
    controls.append((x,z))
    displacements.append((delta.x,delta.z))
    if 'eye' in name:
        eye_moves['OTIS_Eye_L' if x<0 else 'OTIS_Eye_R']=delta
    print(name,'shift',tuple(round(v,3) for v in delta),flush=True)
for x,z in ((-1.6,1.8),(1.6,1.8),(-1.35,.45),(1.35,.45),(0,3.25),(-1.0,2.95),(1.0,2.95)):
    controls.append((x,z))
    displacements.append((0,0))
controls=np.asarray(controls,dtype=np.float64)
displacements=np.asarray(displacements,dtype=np.float64)
assert np.max(np.linalg.norm(displacements,axis=1)) < .65
kernel=np.exp(-np.sum((controls[:,None]-controls[None,:])**2,axis=2)/(.58**2))
coefficients=np.linalg.solve(kernel+np.eye(len(controls))*.025,displacements)

def smooth(values,low,high):
    t=np.clip((values-low)/(high-low),0,1)
    return t*t*(3-2*t)

def warp(mesh):
    coords=np.empty(len(mesh.vertices)*3,dtype=np.float32)
    mesh.vertices.foreach_get('co',coords)
    coords=coords.reshape(-1,3)
    for start in range(0,len(coords),20000):
        xyz=coords[start:start+20000]
        distance=np.sum((xyz[:,None,(0,2)]-controls[None,:])**2,axis=2)
        delta=np.exp(-distance/(.58**2)) @ coefficients
        weight=(1-smooth(xyz[:,1],-1.85,-1.25))*(1-smooth(np.abs(xyz[:,0]),1.2,1.6))
        xyz[:,0]+=delta[:,0]*weight
        xyz[:,2]+=delta[:,1]*weight
    assert np.isfinite(coords).all()
    mesh.vertices.foreach_set('co',coords.ravel())
    mesh.update()

warp(body.data)
warp(bpy.data.objects['OTIS_Downturned_Mouth'].data)
for name,delta in eye_moves.items():
    eye=bpy.data.objects[name]
    for vert in eye.data.vertices:
        vert.co += delta
    eye.data.update()

model=bpy.data.collections['OTIS_MODEL']
skin=bpy.data.materials['OTIS peach skin']
pieces=[body]
centers=[]
for name in ('OTIS_Eye_L','OTIS_Eye_R'):
    eye=bpy.data.objects[name]
    center=sum((v.co for v in eye.data.vertices),Vector())/len(eye.data.vertices)
    centers.append(center)
    pieces.append(ns['ellipsoid']('Fleshy eye socket',(center.x,-2.21,center.z),(.325,.265,.315),model,skin))
body=ns['union'](pieces,'OTIS_Skin',.016)
for center in centers:
    cutter=ns['ellipsoid']('Eyelid aperture',(center.x,-2.48,center.z+.008),(.198,.40,.19),model,skin,64,40)
    for vert in cutter.data.vertices:
        relative=(vert.co.z-center.z-.008)/.19
        vert.co.x=center.x+(vert.co.x-center.x)*(1-.16*max(0,relative))
    ns['activate'](body)
    modifier=body.modifiers.new('Recessed eye socket','BOOLEAN')
    modifier.operation='DIFFERENCE'
    modifier.object=cutter
    bpy.ops.object.modifier_apply(modifier=modifier.name)
    cutter_mesh=cutter.data
    bpy.data.objects.remove(cutter,do_unlink=True)
    if cutter_mesh.users==0:
        bpy.data.meshes.remove(cutter_mesh)

# Recover only shallow, local skin relief; low-frequency lighting and dark eye pixels are excluded.
source=bpy.data.images.load(str(ROOT/'references/otis-front.jpg'),check_existing=True)
width,height=source.size
pixels=np.empty(width*height*4,dtype=np.float32)
source.pixels.foreach_get(pixels)
rgb=pixels.reshape(height,width,4)[:,:,:3]
luma=rgb @ np.array((.2126,.7152,.0722),dtype=np.float32)
fy=np.fft.fftfreq(height)[:,None]
fx=np.fft.rfftfreq(width)[None,:]
spectrum=np.fft.rfft2(luma)
low=np.fft.irfft2(spectrum*np.exp(-2*math.pi**2*8**2*(fx*fx+fy*fy)),s=luma.shape)
fine=np.fft.irfft2(spectrum*np.exp(-2*math.pi**2*2**2*(fx*fx+fy*fy)),s=luma.shape)
relief=np.clip((fine-low)/.055,-1,1)
coords=np.empty(len(body.data.vertices)*3,dtype=np.float32)
normals=np.empty_like(coords)
body.data.vertices.foreach_get('co',coords)
body.data.vertices.foreach_get('normal',normals)
coords=coords.reshape(-1,3)
normals=normals.reshape(-1,3)
inverse=np.array(camera.matrix_world.inverted(),dtype=np.float64)
camera_xyz=coords @ inverse[:3,:3].T + inverse[:3,3]
u=.5+camera_xyz[:,0]/(-camera_xyz[:,2])*90/36
v=.5+camera_xyz[:,1]/(-camera_xyz[:,2])*90/36
ix=np.clip((u*(width-1)).astype(int),0,width-1)
iy=np.clip((v*(height-1)).astype(int),0,height-1)
color=rgb[iy,ix]
weight=smooth(-normals[:,1],.25,.8)*(1-smooth(coords[:,1],-1.8,-.8))
weight*=smooth(coords[:,2],.75,1.2)*(1-smooth(np.abs(coords[:,0]),1.15,1.55))
weight*=((color[:,0]>color[:,1]*1.12)&(color[:,1]>color[:,2]*1.05)&(luma[iy,ix]>.20))
for px,py,rx,ry in ((409,494,48,50),(657,494,48,50),(510,588,16,20),(565,588,16,20)):
    radial=((u*width-px)/rx)**2+((height-v*height-py)/ry)**2
    weight*=smooth(radial,.8,1.3)
coords+=normals*(relief[iy,ix]*.003*weight)[:,None]
assert np.isfinite(coords).all()
body.data.vertices.foreach_set('co',coords.ravel())
body.data.update()
body['stage']='front landmarks matched; review pending'
body['reference_relief']='Shallow front-reference luminance high-pass relief; no photo planes or replacement model'

# Match the distant floor and camera background to remove the studio horizon line.
world=scene.world
background=next(n for n in world.node_tree.nodes if n.type=='BACKGROUND')
output_node=next(n for n in world.node_tree.nodes if n.type=='OUTPUT_WORLD')
camera_background=world.node_tree.nodes.new('ShaderNodeBackground')
camera_background.inputs['Color'].default_value=(.135,.135,.132,1)
light_path=world.node_tree.nodes.new('ShaderNodeLightPath')
mix=world.node_tree.nodes.new('ShaderNodeMixShader')
world.node_tree.links.new(light_path.outputs['Is Camera Ray'],mix.inputs[0])
world.node_tree.links.new(background.outputs[0],mix.inputs[1])
world.node_tree.links.new(camera_background.outputs[0],mix.inputs[2])
world.node_tree.links.new(mix.outputs[0],output_node.inputs['Surface'])
eye_material=bpy.data.materials['OTIS glossy dark eyes']
eye_shader=next(n for n in eye_material.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
eye_shader.inputs['Roughness'].default_value=.18
eye_shader.inputs['Coat Weight'].default_value=.15
eye_shader.inputs['Specular IOR Level'].default_value=.35
dark_reflection=world.node_tree.nodes.new('ShaderNodeBackground')
dark_reflection.inputs['Color'].default_value=(.018,.018,.018,1)
glossy_mix=world.node_tree.nodes.new('ShaderNodeMixShader')
world.node_tree.links.new(light_path.outputs['Is Glossy Ray'],glossy_mix.inputs[0])
world.node_tree.links.new(background.outputs[0],glossy_mix.inputs[1])
world.node_tree.links.new(dark_reflection.outputs[0],glossy_mix.inputs[2])
world.node_tree.links.new(glossy_mix.outputs[0],mix.inputs[1])
for name in ('OTIS_Fill','OTIS_Rim'):
    light=bpy.data.objects[name].data
    if hasattr(light,'specular_factor'):
        light.specular_factor=.15
scene['otis_status']='Front-face correction; multi-view likeness review still required'
scene.render.resolution_x=scene.render.resolution_y=768
scene.cycles.samples=32
bpy.ops.wm.save_as_mainfile(filepath=str(output))
scene.render.filepath=str(ROOT/'output/renders/review-07-front.png')
bpy.ops.render.render(write_still=True)
print('Face correction saved:',output,flush=True)
