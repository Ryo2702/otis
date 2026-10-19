"""Recess the eyes and shape a closed drooping mouth using the original front view."""
from pathlib import Path
import math
import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT=Path('/home/ryo/meme-proj/otis')
target=ROOT/'output/milestones/OTIS_07_face_match.blend'
assert not target.exists()
ns={}
exec(compile((ROOT/'scripts/build_otis.py').read_text(),'build_otis.py','exec'),ns)
scene=bpy.context.scene
body=bpy.data.objects['OTIS_Skin']
assert body['stage']=='front landmarks matched; review pending'
model=bpy.data.collections['OTIS_MODEL']
skin=bpy.data.materials['OTIS peach skin']
pieces=[body]
centers=[]
for name in ('OTIS_Eye_L','OTIS_Eye_R'):
    eye=bpy.data.objects[name]
    center=sum((v.co for v in eye.data.vertices),Vector())/len(eye.data.vertices)
    centers.append(center)
    for vert in eye.data.vertices:
        vert.co.y+=.075
    eye.data.update()
    pieces.append(ns['ellipsoid']('Integrated eyelid',(center.x,-2.21,center.z),(.325,.29,.315),model,skin))
body=ns['union'](pieces,'OTIS_Skin',.016)
for center in centers:
    cutter=ns['ellipsoid']('Tapered eyelid opening',(center.x,-2.48,center.z+.008),(.184,.42,.174),model,skin,64,40)
    for vert in cutter.data.vertices:
        t=(vert.co.z-center.z-.008)/.174
        vert.co.x=center.x+(vert.co.x-center.x)*(1-.17*max(0,t))
    ns['activate'](body)
    modifier=body.modifiers.new('Eye opening','BOOLEAN')
    modifier.operation='DIFFERENCE'
    modifier.object=cutter
    bpy.ops.object.modifier_apply(modifier=modifier.name)
    mesh=cutter.data
    bpy.data.objects.remove(cutter,do_unlink=True)
    if mesh.users==0: bpy.data.meshes.remove(mesh)

camera=bpy.data.objects['OTIS_CAMERA_front']
scene.camera=camera
bpy.context.view_layer.update()
surface=BVHTree.FromPolygons([v.co for v in body.data.vertices],[p.vertices[:] for p in body.data.polygons])
mouth_pixels=[]
for controls in (
    [(377,0,738),(425,0,713),(480,0,633),(535,0,635)],
    [(535,0,635),(590,0,633),(643,0,715),(687,0,740)],
):
    points=ns['bezier'](controls,65)
    mouth_pixels.extend(points if not mouth_pixels else points[1:])
path=[]
inside=[]
for px,_,py in mouth_pixels:
    direction=camera.matrix_world.to_3x3() @ Vector(((px/1092-.5)*36/90,(.5-py/1092)*36/90,-1))
    hit,normal,face,distance=surface.ray_cast(camera.location,direction.normalized())
    assert hit is not None
    path.append(tuple(hit+normal*.007))
    inside.append(tuple(hit-normal*.008))
radius=[.005+.018*max(0,math.sin(math.pi*i/(len(path)-1)))**.4 for i in range(len(path))]
cutter=ns['tube']('Mouth crease cutter',path,radius,radius,model,skin,16)
ns['activate'](body)
modifier=body.modifiers.new('Closed drooping mouth crease','BOOLEAN')
modifier.operation='DIFFERENCE'
modifier.object=cutter
bpy.ops.object.modifier_apply(modifier=modifier.name)
mesh=cutter.data
bpy.data.objects.remove(cutter,do_unlink=True)
if mesh.users==0: bpy.data.meshes.remove(mesh)
old=bpy.data.objects['OTIS_Downturned_Mouth']
mesh=old.data
crease=old.data.materials[0]
bpy.data.objects.remove(old,do_unlink=True)
if mesh.users==0: bpy.data.meshes.remove(mesh)
radius=[r*.30 for r in radius]
mouth=ns['tube']('OTIS_Downturned_Mouth',inside,radius,radius,model,crease,12)
ns['activate'](body)
modifier=body.modifiers.new('Soft eyelid and lip edges','BEVEL')
modifier.width=.012
modifier.segments=3
modifier.limit_method='ANGLE'
modifier.angle_limit=.6
bpy.ops.object.modifier_apply(modifier=modifier.name)
skin_shader=next(n for n in skin.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
skin_shader.inputs['Base Color'].default_value=(.478,.169,.092,1)
skin.diffuse_color=(.478,.169,.092,1)
body['stage']='face landmarks, recessed eyelids and closed mouth; review pending'
scene['otis_status']='Face correction saved; body and multi-view likeness remain in progress'
scene.render.resolution_x=scene.render.resolution_y=768
scene.cycles.samples=40
for obj in model.objects:
    assert obj.type=='MESH' and len(obj.data.polygons)>0 and obj.data.materials
    bm=bmesh.new()
    bm.from_mesh(obj.data)
    bad=sum(not e.is_manifold for e in bm.edges)
    bm.free()
    assert bad==0,(obj.name,bad)
print('Closed mesh checks passed',flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(target))
scene.render.filepath=str(ROOT/'output/renders/face-front.png')
bpy.ops.render.render(write_still=True)
print('Front face preview saved',flush=True)
scene.camera=bpy.data.objects['OTIS_CAMERA_three-quarter']
scene.camera.data.lens=76
scene.render.filepath=str(ROOT/'output/renders/face-three-quarter.png')
bpy.ops.render.render(write_still=True)
print('Three-quarter face preview saved',flush=True)
