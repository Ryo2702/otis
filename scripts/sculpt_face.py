"""Repair milestone 03 and sculpt asymmetric facial folds from the original photo."""
from pathlib import Path
import math

import bpy
import bmesh
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path('/home/ryo/meme-proj/otis')
ns = {}
exec(compile((ROOT/'scripts/build_otis.py').read_text(), 'build_otis.py', 'exec'), ns)


def smooth(value, low, high):
    t = np.clip((value-low)/(high-low), 0, 1)
    return t*t*(3-2*t)


def coords(mesh):
    result = np.empty(len(mesh.vertices)*3, dtype=np.float32)
    mesh.vertices.foreach_get('co', result)
    return result.reshape(-1, 3)


def put(mesh, values):
    assert np.isfinite(values).all()
    mesh.vertices.foreach_set('co', values.ravel())
    mesh.update()


def surface(obj):
    return BVHTree.FromPolygons([v.co for v in obj.data.vertices], [p.vertices[:] for p in obj.data.polygons])


def ray(px, py):
    camera = bpy.context.scene.camera
    direction = camera.matrix_world.to_3x3() @ Vector(((px/1092-.5)*36/90, (.5-py/1092)*36/90, -1))
    return camera.location, direction.normalized()


def project(values):
    camera = bpy.context.scene.camera
    inverse = np.array(camera.matrix_world.inverted())
    local = values @ inverse[:3, :3].T + inverse[:3, 3]
    return np.column_stack(((.5+local[:, 0]/-local[:, 2]*90/36)*1092,
                            (.5-local[:, 1]/-local[:, 2]*90/36)*1092))


def repair():
    body = bpy.data.objects['OTIS_Skin']
    assert body.get('stage') == 'face and primary folds'
    assert (ROOT/'output/milestones/OTIS_08_before_organic_face.blend').exists()
    ns['activate'](body)
    group = body.vertex_groups.new(name='Repair jagged front skin')
    xyz = coords(body.data)
    weights = smooth(xyz[:, 2], .9, 1.4)*(1-smooth(xyz[:, 1], -1.3, -.2))
    for i in np.flatnonzero(weights > .001):
        group.add([int(i)], float(weights[i]), 'REPLACE')
    modifier = body.modifiers.new('Relax damaged skin', 'SMOOTH')
    modifier.factor = .9
    modifier.iterations = 38
    modifier.vertex_group = group.name
    bpy.ops.object.modifier_apply(modifier=modifier.name)
    group = body.vertex_groups.get('Repair jagged front skin')
    if group is not None:
        body.vertex_groups.remove(group)
    body['stage'] = 'organic surface repaired'


def prepare():
    body = bpy.data.objects['OTIS_Skin']
    assert body.get('stage') == 'organic surface repaired'
    # Bake the small live rotation before camera-space landmark matching.
    for obj in bpy.data.collections['OTIS_MODEL'].objects:
        values = coords(obj.data)
        matrix = np.array(obj.matrix_world)
        put(obj.data, values @ matrix[:3, :3].T + matrix[:3, 3])
        obj.matrix_world.identity()
    camera = bpy.data.objects['OTIS_CAMERA_front']
    camera.location = (.15, -14, 2.8)
    camera.rotation_euler = (Vector((0, -.2, 1.80))-camera.location).to_track_quat('-Z', 'Y').to_euler()
    camera.data.lens = 90
    bpy.context.scene.camera = camera
    bpy.context.view_layer.update()
    skin_surface = surface(body)
    # Source anatomical landmarks and their measured positions in the 1092px reference.
    landmarks = [
        (-.53,1.98,409,494), (.53,1.98,657,494), (0,1.706,536,588),
        (0,1.408,535,635), (-.67,1.068,378,735), (.67,1.068,689,735),
        (0,1.0,537,717), (0,.64,538,776),
        (-.51,2.50,418,410), (.51,2.50,655,410),
        (-.285,2.23,476,457), (.285,2.23,596,452),
        (-.97,1.51,309,639), (.97,1.51,769,639),
    ]
    controls, displacements = [], []
    eye_moves = []
    for index, (x,z,px,py) in enumerate(landmarks):
        hit = skin_surface.ray_cast(Vector((x,-6,z)), Vector((0,1,0)))[0]
        assert hit is not None
        if index < 2:
            hit = Vector((x,-2.29,z))
        origin, direction = ray(px,py)
        target = origin+direction*((hit.y-origin.y)/direction.y)
        delta = target-hit
        controls.append((x,z))
        displacements.append((delta.x,delta.z))
        if index < 2:
            eye_moves.append(delta)
    for x,z in ((-1.6,1.8),(1.6,1.8),(-1.35,.45),(1.35,.45),(0,3.25),(-1,2.95),(1,2.95)):
        controls.append((x,z))
        displacements.append((0,0))
    controls = np.asarray(controls)
    displacements = np.asarray(displacements)
    assert np.max(np.linalg.norm(displacements,axis=1)) < .65
    kernel = np.exp(-np.sum((controls[:,None]-controls[None,:])**2,axis=2)/.58**2)
    coefficients = np.linalg.solve(kernel+np.eye(len(controls))*.025,displacements)
    for name in ('OTIS_Skin','OTIS_Downturned_Mouth'):
        mesh = bpy.data.objects[name].data
        xyz = coords(mesh)
        for start in range(0,len(xyz),20000):
            part = xyz[start:start+20000]
            distance = np.sum((part[:,None,(0,2)]-controls[None,:])**2,axis=2)
            delta = np.exp(-distance/.58**2) @ coefficients
            weight = (1-smooth(part[:,1],-1.85,-1.25))*(1-smooth(np.abs(part[:,0]),1.2,1.6))
            part[:,0] += delta[:,0]*weight
            part[:,2] += delta[:,1]*weight
        put(mesh,xyz)
    for name,delta in zip(('OTIS_Eye_L','OTIS_Eye_R'),eye_moves):
        mesh = bpy.data.objects[name].data
        put(mesh, coords(mesh)+np.array(delta))
    body['stage'] = 'organic face landmarks'
    print('Damaged surface relaxed; facial landmarks aligned')


def folds():
    body = bpy.data.objects['OTIS_Skin']
    assert body.get('stage') == 'organic face landmarks'
    model = bpy.data.collections['OTIS_MODEL']
    skin = body.data.materials[0]
    skin_surface = surface(body)
    pieces = [body]
    # Curves follow visible flesh boundaries; radius changes along each fold.
    paths = [
        # Heavy drooping brows, including the low inner lobes.
        ([(350,495),(357,421),(414,368),(453,405)], .115,.17),
        ([(453,405),(472,424),(472,454),(463,477)], .110,.15),
        ([(725,494),(718,419),(657,374),(621,408)], .120,.17),
        ([(621,408),(604,430),(601,451),(608,479)], .105,.14),
        # The thick low forehead roll has an irregular centre and tapered ends.
        ([(290,531),(292,342),(439,328),(533,347)], .095,.105),
        ([(533,347),(655,328),(762,365),(786,534)], .100,.115),
        # Softer under-eye bags; each side has its own path and thickness.
        ([(367,518),(381,548),(417,548),(448,527)], .035,.055),
        ([(359,546),(377,575),(411,579),(444,553)], .038,.050),
        ([(356,575),(369,600),(394,612),(425,584)], .027,.040),
        ([(624,529),(648,550),(684,553),(703,521)], .040,.055),
        ([(625,558),(651,586),(691,581),(711,547)], .031,.048),
        ([(649,591),(681,610),(705,591),(716,575)], .026,.038),
    ]
    for index,(control,width,depth) in enumerate(paths):
        pixels = ns['bezier']([(x,0,y) for x,y in control],64)
        points,widths,depths = [],[],[]
        for i,(px,_,py) in enumerate(pixels):
            origin,direction = ray(px,py)
            hit,normal,_,_ = skin_surface.ray_cast(origin,direction)
            assert hit is not None, (index,px,py)
            taper = math.sin(math.pi*i/63)**.65
            variation = 1+.13*math.sin(i*.14+index*1.7)
            w = .009+width*taper*variation
            d = .012+depth*taper*variation
            # More than half the fold stays embedded so its ends merge into skin.
            points.append(tuple(hit+Vector((0,d*.46,0))))
            widths.append(w)
            depths.append(d)
        pieces.append(ns['tube']('Reference facial fold',points,widths,depths,model,skin,20))
    body = ns['union'](pieces,'OTIS_Skin',.013)
    body['stage'] = 'organic facial volumes'
    print('Integrated asymmetric brow and under-eye folds',len(body.data.vertices))


def check():
    report = []
    for obj in bpy.data.collections['OTIS_MODEL'].objects:
        assert obj.type == 'MESH' and obj.data.polygons and obj.data.materials
        assert np.isfinite(coords(obj.data)).all()
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bad = sum(not e.is_manifold for e in bm.edges)
        loose = sum(not v.link_edges for v in bm.verts)
        areas = np.asarray([f.calc_area() for f in bm.faces])
        bm.free()
        assert bad == loose == 0, (obj.name,bad,loose)
        assert np.all(areas > 1e-12), obj.name
        report.append((obj.name,len(obj.data.vertices),len(obj.data.polygons)))
    print('Closed mesh checks passed:',report)


def anatomy():
    body = bpy.data.objects['OTIS_Skin']
    assert body.get('stage') == 'organic facial volumes'
    model = bpy.data.collections['OTIS_MODEL']
    skin = body.data.materials[0]
    xyz = coords(body.data)
    pixels = project(xyz)
    u,v = pixels.T
    # Fill the old open V-shaped mouth before cutting the reference's closed lip.
    mask = (1-smooth(((u-535)/167)**2+((v-702)/92)**2,.35,1.2))
    mask *= 1-smooth(xyz[:,1],-2.0,-1.6)
    target = -2.62+.19*((u-535)/150)**2+.11*((v-702)/95)**2
    xyz[:,1] += (np.minimum(xyz[:,1],target)-xyz[:,1])*mask
    # Give the crown the fuller dome visible above the forehead folds.
    xyz[:,2] += .14*smooth(xyz[:,2],2.8,3.8)
    put(body.data,xyz)
    ns['activate'](body)
    group = body.vertex_groups.new(name='Blend facial joins')
    weights = (1-smooth(((u-535)/225)**2+((v-460)/125)**2,.7,1.4))
    weights *= 1-smooth(xyz[:,1],-1.8,-1.4)
    for i in np.flatnonzero(weights>.001):
        group.add([int(i)],float(weights[i]),'REPLACE')
    modifier = body.modifiers.new('Blend eyebrow flesh','SMOOTH')
    modifier.factor = .85
    modifier.iterations = 14
    modifier.vertex_group = group.name
    bpy.ops.object.modifier_apply(modifier=modifier.name)
    body.vertex_groups.remove(body.vertex_groups['Blend facial joins'])
    pieces = [body]
    centers = []
    for name in ('OTIS_Eye_L','OTIS_Eye_R'):
        eye = bpy.data.objects[name]
        values = coords(eye.data)
        center = values.mean(axis=0)
        centers.append(Vector(center))
        values[:,0] = center[0]+(values[:,0]-center[0])*.93
        values[:,2] = center[2]+(values[:,2]-center[2])*.91
        put(eye.data,values)
        pieces.append(ns['ellipsoid']('Integrated orbital flesh',(center[0],-2.20,center[2]),(.315,.34,.315),model,skin))
    body = ns['union'](pieces,'OTIS_Skin',.013)
    for i,center in enumerate(centers):
        cutter = ns['ellipsoid']('Organic eye aperture',(center.x,-2.48,center.z+.007),(.174,.43,.179),model,skin,64,48)
        for vert in cutter.data.vertices:
            t = (vert.co.z-center.z)/.179
            vert.co.x = center.x+(vert.co.x-center.x)*(1-.18*max(0,t))
            vert.co.z += (.012 if i==0 else -.008)*(vert.co.x-center.x)/.174
        ns['activate'](body)
        modifier = body.modifiers.new('Recessed almond eye','BOOLEAN')
        modifier.operation = 'DIFFERENCE'
        modifier.object = cutter
        bpy.ops.object.modifier_apply(modifier=modifier.name)
        data = cutter.data
        bpy.data.objects.remove(cutter,do_unlink=True)
        bpy.data.meshes.remove(data)
    # The lip follows a shallow central plateau and much lower outer corners.
    skin_surface = surface(body)
    controls = [
        [(377,0,738),(425,0,725),(473,0,632),(535,0,635)],
        [(535,0,635),(590,0,630),(640,0,718),(687,0,739)],
    ]
    pixels = ns['bezier'](controls[0],70)+ns['bezier'](controls[1],70)[1:]
    path,inside,radii = [],[],[]
    for i,(px,_,py) in enumerate(pixels):
        origin,direction = ray(px,py)
        hit,normal,_,_ = skin_surface.ray_cast(origin,direction)
        assert hit is not None
        path.append(tuple(hit+normal*.008))
        inside.append(tuple(hit-normal*.010))
        radii.append(.004+.019*math.sin(math.pi*i/(len(pixels)-1))**.5)
    cutter = ns['tube']('Closed lip cutter',path,radii,radii,model,skin,16)
    ns['activate'](body)
    modifier = body.modifiers.new('Drooping closed lip','BOOLEAN')
    modifier.operation = 'DIFFERENCE'
    modifier.object = cutter
    bpy.ops.object.modifier_apply(modifier=modifier.name)
    data = cutter.data
    bpy.data.objects.remove(cutter,do_unlink=True)
    bpy.data.meshes.remove(data)
    mouth = bpy.data.objects['OTIS_Downturned_Mouth']
    data = mouth.data
    crease = data.materials[0]
    bpy.data.objects.remove(mouth,do_unlink=True)
    bpy.data.meshes.remove(data)
    ns['tube']('OTIS_Downturned_Mouth',inside,[r*.2 for r in radii],[r*.2 for r in radii],model,crease,12)
    body['stage'] = 'organic face anatomy'
    print('Recessed eyes and reshaped the closed drooping mouth')


def sculpt_details():
    body = bpy.data.objects['OTIS_Skin']
    assert body.get('stage') == 'organic face anatomy'
    xyz = coords(body.data)
    u,v = project(xyz).T
    # Fill the hollows above the eyes into broad, low, worried brow lobes.
    for cx,cy in ((435,435),(637,436)):
        radius = ((u-cx)/77)**2+((v-cy)/65)**2
        weight = (1-smooth(radius,.45,1.4))*(1-smooth(v,458,482))
        weight *= 1-smooth(xyz[:,1],-1.8,-1.4)
        target = -2.51+.16*((u-cx)/77)**2+.12*((v-cy)/65)**2
        xyz[:,1] += (np.minimum(xyz[:,1],target)-xyz[:,1])*weight
    bridge = np.exp(-((u-535)/48)**2-((v-535)/62)**2)
    xyz[:,1] -= .055*bridge*(1-smooth(xyz[:,1],-1.8,-1.4))
    put(body.data,xyz)
    ns['activate'](body)
    modifier = body.modifiers.new('Round carved socket and lip boundaries','SMOOTH')
    modifier.factor = .65
    modifier.iterations = 7
    bpy.ops.object.modifier_apply(modifier=modifier.name)
    # Sampling density varies with curvature, giving irregular polygon sizes.
    modifier = body.modifiers.new('Adaptive organic sculpt topology','REMESH')
    modifier.mode = 'VOXEL'
    modifier.voxel_size = .010
    modifier.adaptivity = .018
    modifier.use_smooth_shade = True
    bpy.ops.object.modifier_apply(modifier=modifier.name)
    xyz = coords(body.data)
    uv = project(xyz)
    normal = np.empty_like(xyz)
    body.data.vertices.foreach_get('normal',normal.ravel())
    source = bpy.data.images.load(str(ROOT/'references/otis-front.jpg'),check_existing=True)
    width,height = source.size
    rgba = np.empty(width*height*4,dtype=np.float32)
    source.pixels.foreach_get(rgba)
    rgb = rgba.reshape(height,width,4)[:,:,:3]
    luma = rgb @ np.array((.2126,.7152,.0722),dtype=np.float32)
    spectrum = np.fft.rfft2(luma)
    frequency = np.fft.fftfreq(height)[:,None]**2+np.fft.rfftfreq(width)[None,:]**2
    fine = np.fft.irfft2(spectrum*np.exp(-2*math.pi**2*2.0**2*frequency),s=luma.shape)
    low = np.fft.irfft2(spectrum*np.exp(-2*math.pi**2*15**2*frequency),s=luma.shape)
    # Local contrast supplies shallow fold relief, with broad illumination removed.
    relief = np.tanh((fine-low)/.075)
    u,v = uv.T
    px = np.clip(u/1092*(width-1),0,width-1.001)
    py = np.clip((1-v/1092)*(height-1),0,height-1.001)
    ix,iy = px.astype(int),py.astype(int)
    tx,ty = px-ix,py-iy
    sample = ((1-tx)*(1-ty)*relief[iy,ix]+tx*(1-ty)*relief[iy,ix+1]
              +(1-tx)*ty*relief[iy+1,ix]+tx*ty*relief[iy+1,ix+1])
    color = rgb[iy,ix]
    weight = smooth(-normal[:,1],.15,.65)*(1-smooth(xyz[:,1],-1.3,-.5))
    weight *= smooth(v,115,170)*(1-smooth(v,810,920))
    weight *= smooth(color[:,0]-color[:,1],.025,.08)
    weight *= smooth(luma[iy,ix],.13,.25)
    for cx,cy,rx,ry in ((409,494,42,47),(657,494,42,47),(505,585,20,22),(564,585,20,22)):
        weight *= smooth(((u-cx)/rx)**2+((v-cy)/ry)**2,1,1.7)
    # Muzzle and chin remain softer than compressed forehead and orbital skin.
    muzzle = np.exp(-((u-535)/180)**4-((v-654)/125)**4)
    amplitude = .060*(1-.72*muzzle)
    xyz += normal*(sample*amplitude*weight)[:,None]
    put(body.data,xyz)
    body['stage'] = 'asymmetric face with adaptive topology'
    body['sculpt_notes'] = 'Measured front landmarks; variable fold volumes, shallow reference-derived creases, adaptive polygons. Not an exact reconstruction.'
    print('Reference crease relief on adaptive mesh:',len(body.data.vertices),'vertices',len(body.data.polygons),'faces')


def finish():
    body = bpy.data.objects['OTIS_Skin']
    assert body.get('stage') == 'asymmetric face with adaptive topology'
    ns['activate'](body)
    modifier = body.modifiers.new('Soften organic crease edges','SMOOTH')
    modifier.factor = .72
    modifier.iterations = 7
    bpy.ops.object.modifier_apply(modifier=modifier.name)
    model = bpy.data.collections['OTIS_MODEL']
    skin = body.data.materials[0]
    skin_surface = surface(body)
    for px,py,tilt in ((502,585,-.25),(563,585,.25)):
        origin,direction = ray(px,py)
        hit,normal,_,_ = skin_surface.ray_cast(origin,direction)
        assert hit is not None
        cutter = ns['ellipsoid']('Small nostril cavity',tuple(hit+normal*.013),(.033,.081,.048),model,skin,40,28)
        for vert in cutter.data.vertices:
            vert.co.x += tilt*(vert.co.z-hit.z)
        ns['activate'](body)
        modifier = body.modifiers.new('Small inset nostril','BOOLEAN')
        modifier.operation = 'DIFFERENCE'
        modifier.object = cutter
        bpy.ops.object.modifier_apply(modifier=modifier.name)
        data = cutter.data
        bpy.data.objects.remove(cutter,do_unlink=True)
        bpy.data.meshes.remove(data)
    shader = next(n for n in skin.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    shader.inputs['Base Color'].default_value = (.56,.265,.165,1)
    skin.diffuse_color = (.56,.265,.165,1)
    shader.inputs['Roughness'].default_value = .64
    shader.inputs['Specular IOR Level'].default_value = .24
    shader.inputs['Subsurface Weight'].default_value = .055
    shader.inputs['Subsurface Radius'].default_value = (1,.42,.25)
    shader.inputs['Subsurface Scale'].default_value = .035
    noise = skin.node_tree.nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = 185
    noise.inputs['Detail'].default_value = 2
    bump = skin.node_tree.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = .16
    bump.inputs['Distance'].default_value = .005
    skin.node_tree.links.new(noise.outputs['Fac'],bump.inputs['Height'])
    skin.node_tree.links.new(bump.outputs['Normal'],shader.inputs['Normal'])
    eye = bpy.data.materials['OTIS glossy dark eyes']
    shader = next(n for n in eye.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    shader.inputs['Base Color'].default_value = (.009,.0045,.003,1)
    shader.inputs['Roughness'].default_value = .12
    shader.inputs['Coat Weight'].default_value = .25
    scene = bpy.context.scene
    ground = bpy.data.objects['OTIS_Studio_Ground']
    ground.rotation_euler = (0,0,0)
    ground.scale = (1,1,1)
    ground.location = (0,0,0)
    scene.camera = bpy.data.objects['OTIS_CAMERA_front']
    scene.camera.data.lens = 90
    scene.render.resolution_x = scene.render.resolution_y = 900
    scene.cycles.samples = 32
    scene.cycles.use_denoising = True
    scene.render.image_settings.file_format = 'PNG'
    for name,energy in (('OTIS_Key',1050),('OTIS_Fill',650),('OTIS_Rim',650)):
        light = bpy.data.objects[name].data
        light.energy = energy
        light.shape = 'RECTANGLE'
        light.size = 4
        light.size_y = 3
        if hasattr(light,'specular_factor') and name!='OTIS_Key':
            light.specular_factor = .15
    scene['otis_status'] = 'Organic face correction with adaptive polygons; front and three-quarter review'
    body['stage'] = 'organic face sculpt; likeness review pending'
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            area.spaces.active.overlay.show_extras = False
            area.spaces.active.shading.color_type = 'MATERIAL'
            area.spaces.active.region_3d.view_perspective = 'CAMERA'
    ns['activate'](body)
    check()
    print('Ready for rendered comparison')


def forehead_rolls():
    body = bpy.data.objects['OTIS_Skin']
    assert body.get('stage') == 'organic face sculpt; likeness review pending'
    model = bpy.data.collections['OTIS_MODEL']
    skin = body.data.materials[0]
    skin_surface = surface(body)
    pieces = [body]
    rolls = [
        ([(276,618),(260,390),(375,337),(535,347)],[(535,347),(703,329),(793,410),(795,645)],.080,.145),
        ([(230,655),(227,340),(383,275),(535,288)],[(535,288),(711,281),(836,381),(846,650)],.095,.155),
        ([(201,644),(206,287),(392,222),(535,237)],[(535,237),(720,231),(867,341),(878,645)],.100,.140),
        ([(200,560),(231,239),(407,180),(535,190)],[(535,190),(716,184),(849,270),(869,541)],.078,.105),
    ]
    for index,(left,right,width,depth) in enumerate(rolls):
        pixels = ns['bezier']([(x,0,y) for x,y in left],90)+ns['bezier']([(x,0,y) for x,y in right],90)[1:]
        points,widths,depths = [],[],[]
        for i,(px,_,py) in enumerate(pixels):
            origin,direction = ray(px,py)
            hit,normal,_,_ = skin_surface.ray_cast(origin,direction)
            assert hit is not None,(index,px,py)
            t = i/(len(pixels)-1)
            taper = math.sin(math.pi*t)**.45
            variation = 1+.12*math.sin(8*t+index)+.06*math.sin(23*t-index)
            w = .008+width*taper*variation
            d = .012+depth*taper*variation
            points.append(tuple(hit+Vector((0,.58*d,0))))
            widths.append(w)
            depths.append(d)
        values = np.asarray(points)
        kernel = np.exp(-(np.arange(-6,7)/3)**2)
        kernel /= kernel.sum()
        values[:,1] = np.convolve(np.pad(values[:,1],6,mode='edge'),kernel,mode='valid')
        pieces.append(ns['tube']('Irregular forehead skin roll',values,widths,depths,model,skin,24))
    body = ns['union'](pieces,'OTIS_Skin',.011)
    ns['activate'](body)
    modifier = body.modifiers.new('Variable polygon sizes','REMESH')
    modifier.mode = 'VOXEL'
    modifier.voxel_size = .010
    modifier.adaptivity = .018
    modifier.use_smooth_shade = True
    bpy.ops.object.modifier_apply(modifier=modifier.name)
    shader = next(n for n in skin.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    shader.inputs['Base Color'].default_value = (.49,.205,.115,1)
    skin.diffuse_color = (.49,.205,.115,1)
    body['stage'] = 'organic face sculpt; forehead rolls and adaptive topology'
    print('Four continuous asymmetric forehead rolls integrated')
    check()


def presentation():
    scene = bpy.context.scene
    scene.camera = bpy.data.objects['OTIS_CAMERA_front']
    scene.camera.data.lens = 90
    body = bpy.data.objects['OTIS_Skin']
    assert body.get('stage') == 'organic face sculpt; forehead rolls and adaptive topology'
    xyz = coords(body.data)
    u,v = project(xyz).T
    front = 1-smooth(xyz[:,1],-2.0,-1.6)
    # Round the chin's two soft lobes and the lower hanging muzzle.
    lobes = (np.exp(-((u-487)/62)**2-((v-716)/53)**2)
             +np.exp(-((u-583)/65)**2-((v-714)/56)**2))
    xyz[:,1] -= .075*lobes*front
    xyz[:,1] += .018*np.exp(-((u-536)/15)**2-((v-750)/33)**2)*front
    put(body.data,xyz)
    world = scene.world
    background = next(n for n in world.node_tree.nodes if n.type=='BACKGROUND')
    background.inputs['Strength'].default_value = .25
    output = next(n for n in world.node_tree.nodes if n.type=='OUTPUT_WORLD')
    camera_background = world.node_tree.nodes.new('ShaderNodeBackground')
    camera_background.inputs['Color'].default_value = (.29,.29,.285,1)
    light_path = world.node_tree.nodes.new('ShaderNodeLightPath')
    mix = world.node_tree.nodes.new('ShaderNodeMixShader')
    world.node_tree.links.new(light_path.outputs['Is Camera Ray'],mix.inputs[0])
    world.node_tree.links.new(background.outputs[0],mix.inputs[1])
    world.node_tree.links.new(camera_background.outputs[0],mix.inputs[2])
    world.node_tree.links.new(mix.outputs[0],output.inputs['Surface'])
    for name,energy in (('OTIS_Key',850),('OTIS_Fill',400),('OTIS_Rim',400)):
        bpy.data.objects[name].data.energy = energy
    scene.render.resolution_percentage = 100
    scene.cycles.samples = 64
    scene.render.filepath = str(ROOT/'output/renders/organic-face-front.png')
    body['stage'] = 'organic face revision, variable polygon sizes; reviewed front and three-quarter'
    body['likeness_limits'] = 'Cheek and chin contours remain approximate; body and hidden surfaces need a separate likeness pass.'
    ns['activate'](body)
    body.select_set(False)
    check()


def lower_brows_and_eye_folds():
    body = bpy.data.objects['OTIS_Skin']
    assert body.get('stage') == 'organic face revision, variable polygon sizes; reviewed front and three-quarter'
    scene = bpy.context.scene
    scene.camera = bpy.data.objects['OTIS_CAMERA_front']
    scene.camera.data.lens = 90
    bpy.context.view_layer.update()
    assert np.allclose(np.array(body.matrix_world),np.eye(4))
    xyz = coords(body.data)
    before = project(xyz)
    u,v = before.T
    brows = np.maximum(np.exp(-((u-435)/76)**4-((v-430)/60)**4),
                       np.exp(-((u-637)/76)**4-((v-430)/60)**4))
    brows *= 1-smooth(v,450,500)
    lower = np.maximum(np.exp(-((u-406)/64)**4),np.exp(-((u-662)/65)**4))
    lower *= smooth(v,526,558)*(1-smooth(v,588,635))
    shift = (14*brows+16*lower)*(1-smooth(xyz[:,1],-1.85,-1.45))
    # Move along camera-up so the brows and lower folds descend without widening.
    matrix = np.array(scene.camera.matrix_world)
    inverse = np.linalg.inv(matrix)
    local = xyz @ inverse[:3,:3].T+inverse[:3,3]
    local[:,1] -= shift*(-local[:,2])*36/90/1092
    result = local @ matrix[:3,:3].T+matrix[:3,3]
    after = project(result)
    assert np.allclose(after[:,0],before[:,0],atol=.001)
    assert np.allclose(after[:,1]-before[:,1],shift,atol=.001)
    assert 13 < shift.max() < 17
    previous_areas = np.array([p.area for p in body.data.polygons])
    put(body.data,result)
    area_ratio = np.array([p.area for p in body.data.polygons])/previous_areas
    if area_ratio.min() <= .35 or area_ratio.max() >= 2:
        put(body.data,xyz)
        raise AssertionError((area_ratio.min(),area_ratio.max()))
    body['stage'] = 'lowered eyebrows and under-eye wrinkles'
    body['eye_fold_adjustment'] = 'Brows lowered up to 14px; lower wrinkles up to 16px at the 1092px reference scale. Eyeballs and topology retained.'
    scene['otis_status'] = 'Face revision: lowered brows and lower eyelid folds; likeness remains approximate'
    check()
    print('Lowered brows and lower eye folds:',float(shift.max()),'maximum reference pixels')
