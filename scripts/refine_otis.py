"""Second sculpt pass: reference-positioned folds and softer facial transitions."""

from pathlib import Path
import math
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ns = {}
exec(compile(Path('/home/ryo/meme-proj/otis/scripts/build_otis.py').read_text(), 'build_otis.py', 'exec'), ns)
body = bpy.data.objects['OTIS_Skin']
assert body['stage'] == 'face and primary folds'
model = bpy.data.collections['OTIS_MODEL']
skin = bpy.data.materials['OTIS peach skin']
scene = bpy.context.scene
camera = bpy.data.objects['OTIS_CAMERA_front']
camera.location = (0,-14,2.8)
camera.rotation_euler = (Vector((0,-.2,1.83))-camera.location).to_track_quat('-Z','Y').to_euler()
camera.data.lens = 86
skin_shader = next(n for n in skin.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
skin_shader.inputs['Base Color'].default_value = (.49,.225,.145,1)
skin.diffuse_color = (.49,.225,.145,1)
for light_name, power in (('OTIS_Key',950),('OTIS_Fill',500),('OTIS_Rim',900)):
    light = bpy.data.objects[light_name].data
    light.energy = power
    light.shape = 'RECTANGLE'
    light.size = 4
    light.size_y = 3
scene.render.resolution_x = scene.render.resolution_y = 640
scene.cycles.samples = 24


def smooth(value, low, high):
    t = min(1, max(0, (value-low)/(high-low)))
    return t*t*(3-2*t)


# Cache normals before moving vertices; Blender otherwise recomputes them for each edit.
normals = [v.normal.copy() for v in body.data.vertices]
# Match the front's layered forehead while keeping the continuous skin surface.
for vert, normal in zip(body.data.vertices, normals):
    x, y, z = vert.co
    rho = math.hypot(x/1.17, (z-1.65)/1.08)
    mask = smooth(-normal.y, .1, .65) * (1-smooth(y, -1.15, -.65)) * smooth(z, .8, 1.4)
    if mask and rho > .78:
        amount = 0
        for level, center in enumerate((.97, 1.13, 1.32, 1.53, 1.76)):
            amount += (.075+.007*level)*math.exp(-((rho-center)/.078)**2)
            amount -= .040*math.exp(-((rho-center+.075)/.029)**2)
        vert.co += normal*amount*mask
    if y < -2.0:
        vert.co.y += .045*math.exp(-(x/.055)**2-((z-2.36)/.25)**4)
        vert.co.y += .025*math.exp(-(x/.032)**2-((z-1.52)/.15)**4)
    # The reference crown is taller and the legs merge into a fuller chest.
    vert.co.z += .23*smooth(z, 2.35, 3.65)
    if y < -.8 and z < .65 and abs(x) < 1.15:
        vert.co.z -= .12*(1-smooth(abs(x), .6, 1.15))*(1-smooth(z, .35, .65))
body.data.update()
surface = BVHTree.FromPolygons([v.co for v in body.data.vertices], [p.vertices[:] for p in body.data.polygons])
pieces = [body]
for side in (-1,1):
    pieces.append(ns['ellipsoid']('Medial brow fold', (side*.285, -2.275, 2.25), (.135,.175,.285), model, skin))
    # End the under-eye rolls inside the skin, not as floating decorative lines.
    for level in range(3):
        points, widths, depths = [], [], []
        for i in range(81):
            t = .04 + (math.pi-.08)*i/80
            x = side*(.53 + (.279+.052*level)*math.cos(t))
            z = 1.98 - (.252+.070*level)*math.sin(t)
            hit, normal, face, distance = surface.ray_cast(Vector((x,-6,z)), Vector((0,1,0)))
            assert hit is not None
            taper = max(0, math.sin(math.pi*i/80))**.45
            points.append((x,hit.y+.07-.055*taper,z))
            widths.append(.008+.025*taper)
            depths.append(.04+.035*taper)
        pieces.append(ns['tube']('Lower orbital skin roll',points,widths,depths,model,skin,16))

    # Subtle diagonal cheek folds and the two lower neck rolls visible in front.
    for level in range(2):
        controls=[(side*(.87+.04*level),0,1.98), (side*(1.03+.05*level),0,1.68), (side*(.94+.05*level),0,1.22), (side*.65,0,.99-.08*level)]
        points=ns['bezier'](controls,64)
        widths=[]
        depths=[]
        for i,p in enumerate(points):
            hit,normal,face,distance=surface.ray_cast(Vector((p[0],-6,p[2])),Vector((0,1,0)))
            assert hit is not None
            taper=max(0,math.sin(math.pi*i/63))**.5
            points[i]=(p[0],hit.y+.05-.035*taper,p[2])
            widths.append(.008+.045*taper)
            depths.append(.025+.06*taper)
        pieces.append(ns['tube']('Soft cheek crease',points,widths,depths,model,skin,16))

for level in range(2):
    points=[]
    widths=[]
    depths=[]
    for i in range(97):
        t=-1+2*i/96
        x=1.07*t
        z=.65+.44*t*t-.13*level
        hit,normal,face,distance=surface.ray_cast(Vector((x,-6,z)),Vector((0,1,0)))
        assert hit is not None
        taper=max(0, math.sin(math.pi*i/96))**.5
        points.append((x,hit.y+.05-.03*taper,z))
        widths.append(.01+.05*taper)
        depths.append(.025+.06*taper)
    pieces.append(ns['tube']('Lower neck roll',points,widths,depths,model,skin,16))

body=ns['union'](pieces,'OTIS_Skin',.018)
body['stage']='refined facial and body folds'

# Recess the mouth line into the lip boundary; avoid a visible painted-on stripe.
surface=BVHTree.FromPolygons([v.co for v in body.data.vertices],[p.vertices[:] for p in body.data.polygons])
mouth=bpy.data.objects['OTIS_Downturned_Mouth']
for vert in mouth.data.vertices:
    hit,normal,face,distance=surface.ray_cast(Vector((vert.co.x,-6,vert.co.z)),Vector((0,1,0)))
    if hit:
        vert.co.y=max(vert.co.y,hit.y-.008)

skin_node=next(n for n in skin.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
skin_node.inputs['Roughness'].default_value=.66
skin_node.inputs['Specular IOR Level'].default_value=.23
noise=skin.node_tree.nodes.new('ShaderNodeTexNoise')
noise.name='Fine skin pores'
noise.inputs['Scale'].default_value=155
noise.inputs['Detail'].default_value=2
bump=skin.node_tree.nodes.new('ShaderNodeBump')
bump.inputs['Strength'].default_value=.23
bump.inputs['Distance'].default_value=.014
skin.node_tree.links.new(noise.outputs['Fac'],bump.inputs['Height'])
skin.node_tree.links.new(bump.outputs['Normal'],skin_node.inputs['Normal'])

scene=bpy.context.scene
scene['otis_status']='Refined reconstruction in progress; five-view review pending'
assert all(math.isfinite(component) for v in body.data.vertices for component in v.co)
ns['save_milestone']('OTIS_04_face_refinement.blend')
scene.camera=bpy.data.objects['OTIS_CAMERA_front']
scene.render.filepath='/home/ryo/meme-proj/otis/output/renders/review-05-front.png'
bpy.ops.render.render(write_still=True)
print('Refined front render saved; skin vertices:',len(body.data.vertices))
