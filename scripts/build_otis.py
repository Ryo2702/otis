"""Reference-based OTIS modeling stages, executed in Blender through MCP."""

import math
from pathlib import Path

import bpy
import bmesh
from mathutils import Vector

ROOT = Path('/home/ryo/meme-proj/otis')


def material(name, color, roughness):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    node = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    node.inputs['Base Color'].default_value = (*color, 1)
    node.inputs['Roughness'].default_value = roughness
    mat.diffuse_color = (*color, 1)
    return mat


def mesh_object(name, vertices, faces, collection, mat=None):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    if mat:
        mesh.materials.append(mat)
    for face in mesh.polygons:
        face.use_smooth = True
    obj['otis_generated'] = True
    return obj


def ellipsoid(name, center, radii, collection, mat, segments=64, rings=40):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segments, v_segments=rings, radius=1)
    for vert in bm.verts:
        for axis in range(3):
            vert.co[axis] = vert.co[axis] * radii[axis] + center[axis]
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    mesh.materials.append(mat)
    for face in mesh.polygons:
        face.use_smooth = True
    obj['otis_generated'] = True
    return obj


def tube(name, points, widths, depths, collection, mat, sides=16):
    """Closed organic tube with elliptical sections; points include tapered ends."""
    vertices = []
    faces = []
    for i, p in enumerate(points):
        p = Vector(p)
        tangent = Vector(points[min(i + 1, len(points) - 1)]) - Vector(points[max(0, i - 1)])
        tangent.normalize()
        normal = tangent.cross(Vector((0, 1, 0)))
        if normal.length < 0.01:
            normal = tangent.cross(Vector((1, 0, 0)))
        normal.normalize()
        binormal = tangent.cross(normal).normalized()
        for j in range(sides):
            a = 2 * math.pi * j / sides
            vertices.append(tuple(p + normal * (widths[i] * math.cos(a)) + binormal * (depths[i] * math.sin(a))))
        if i:
            for j in range(sides):
                a = (i - 1) * sides + j
                b = (i - 1) * sides + (j + 1) % sides
                faces.append((a, b, b + sides, a + sides))
    faces.append(tuple(reversed(range(sides))))
    faces.append(tuple((len(points) - 1) * sides + j for j in range(sides)))
    return mesh_object(name, vertices, faces, collection, mat)


def activate(obj):
    bpy.context.view_layer.update()
    for other in bpy.context.view_layer.objects:
        other.select_set(False)
    obj.hide_set(False)
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj


def union(objects, name, voxel):
    for obj in bpy.context.view_layer.objects:
        obj.select_set(False)
    for obj in objects:
        assert obj.get('otis_generated'), 'Do not join unrelated work'
        obj.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.object.join()
    obj = objects[0]
    obj.name = name
    modifier = obj.modifiers.new('Connected skin volumes', 'REMESH')
    modifier.mode = 'VOXEL'
    modifier.voxel_size = voxel
    modifier.use_smooth_shade = True
    bpy.ops.object.modifier_apply(modifier=modifier.name)
    modifier = obj.modifiers.new('Soften joins', 'SMOOTH')
    modifier.factor = 0.65
    modifier.iterations = 5
    bpy.ops.object.modifier_apply(modifier=modifier.name)
    return obj


def camera(name, position, target, lens, collection):
    data = bpy.data.cameras.new(name)
    data.lens = lens
    obj = bpy.data.objects.new(name, data)
    collection.objects.link(obj)
    obj.location = position
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat('-Z', 'Y').to_euler()
    return obj


def save_milestone(name):
    path = ROOT / 'output/milestones' / name
    assert not path.exists(), f'Keep existing milestone: {path}'
    bpy.ops.wm.save_as_mainfile(filepath=str(path))


def blockout():
    assert bpy.data.scenes.get('OTIS_RECONSTRUCTION') is None
    assert bpy.data.collections.get('OTIS_MODEL') is None
    scene = bpy.data.scenes.new('OTIS_RECONSTRUCTION')
    bpy.context.window.scene = scene
    model = bpy.data.collections.new('OTIS_MODEL')
    refs = bpy.data.collections.new('OTIS_REFERENCES')
    studio = bpy.data.collections.new('OTIS_STUDIO')
    for collection in (model, refs, studio):
        scene.collection.children.link(collection)
    skin = material('OTIS peach skin', (0.56, 0.285, 0.18), 0.48)
    eye = material('OTIS glossy dark eyes', (0.012, 0.006, 0.004), 0.12)
    shader = next(n for n in eye.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    shader.inputs['Coat Weight'].default_value = 0.3
    shader.inputs['Coat Roughness'].default_value = 0.08
    pieces = []
    pieces.append(ellipsoid('Torso volume', (0, 0.2, 1.87), (1.91, 2.03, 1.72), model, skin))
    pieces.append(ellipsoid('Head foundation', (0, -1.33, 1.83), (1.48, 0.98, 1.42), model, skin))
    pieces.append(ellipsoid('Face foundation', (0, -1.96, 1.63), (1.03, 0.46, 1.06), model, skin))
    pieces.append(ellipsoid('Low chest', (0, -1.1, 0.81), (1.28, 0.9, 0.66), model, skin))
    for side in (-1, 1):
        pieces.append(ellipsoid('Fore shoulder', (side * 1.35, -0.83, 1.45), (0.68, 0.86, 1.14), model, skin))
        pieces.append(ellipsoid('Short foreleg', (side * 1.5, -1.19, 0.72), (0.54, 0.64, 0.77), model, skin))
        pieces.append(ellipsoid('Fore paw', (side * 1.52, -1.52, 0.26), (0.51, 0.61, 0.26), model, skin))
        pieces.append(ellipsoid('Heavy haunch', (side * 1.36, 1.1, 1.02), (0.72, 0.87, 0.98), model, skin))
        pieces.append(ellipsoid('Short rear leg', (side * 1.46, 1.38, 0.55), (0.58, 0.64, 0.59), model, skin))
        pieces.append(ellipsoid('Rear paw', (side * 1.49, 1.3, 0.24), (0.51, 0.65, 0.24), model, skin))
    body = union(pieces, 'OTIS_Skin', 0.055)
    body['stage'] = 'coarse blockout'
    for side in (-1, 1):
        ellipsoid('OTIS_Eye_' + ('L' if side < 0 else 'R'), (side * 0.53, -2.29, 1.98), (0.223, 0.203, 0.247), model, eye)
    for index, view in enumerate(('front', 'side', 'three-quarter', 'top', 'back')):
        path = ROOT / 'references' / f'otis-{view}.jpg'
        assert path.is_file()
        image = bpy.data.images.load(str(path), check_existing=True)
        image.pack()
        obj = bpy.data.objects.new('REFERENCE_' + view, None)
        refs.objects.link(obj)
        obj.empty_display_type = 'IMAGE'
        obj.data = image
        obj.empty_display_size = 4
        obj.location = (8 + 5 * index, 0, 2)
        obj.rotation_euler = (math.pi / 2, 0, 0)
        obj.hide_render = True
        obj.hide_set(True)
    refs.hide_render = True
    cameras = {
        'front': ((0, -13.7, 5.0), (0, -0.3, 1.8), 66),
        'side': ((10.9, -3.5, 4.1), (0, 0, 1.65), 57),
        'three-quarter': ((8.5, -11.4, 6.0), (0, -0.1, 1.7), 66),
        'top': ((0, -7.8, 12.7), (0, 0, 1.65), 64),
        'back': ((0, 13.7, 4.9), (0, 0.3, 1.7), 66),
    }
    for view, (position, target, lens) in cameras.items():
        camera('OTIS_CAMERA_' + view, position, target, lens, studio)
    floor = material('Studio gray', (0.47, 0.47, 0.46), 0.82)
    mesh_object('OTIS_Studio_Ground', [(-200, -200, -0.025), (200, -200, -0.025), (200, 200, -0.025), (-200, 200, -0.025)], [(0, 1, 2, 3)], studio, floor)
    for name, location, power, size in (
        ('Key', (-4.5, -6, 8), 1100, 5),
        ('Fill', (4, -4, 5), 700, 4),
        ('Rim', (1, 5, 7), 1300, 4),
    ):
        data = bpy.data.lights.new('OTIS_' + name, 'AREA')
        data.energy = power
        data.shape = 'DISK'
        data.size = size
        obj = bpy.data.objects.new('OTIS_' + name, data)
        studio.objects.link(obj)
        obj.location = location
        obj.rotation_euler = (Vector((0, 0, 1.6)) - obj.location).to_track_quat('-Z', 'Y').to_euler()
    world = bpy.data.worlds.new('OTIS_Studio_World')
    world.use_nodes = True
    background = next(n for n in world.node_tree.nodes if n.type == 'BACKGROUND')
    background.inputs['Color'].default_value = (0.65, 0.65, 0.65, 1)
    background.inputs['Strength'].default_value = 0.45
    scene.world = world
    scene.camera = bpy.data.objects['OTIS_CAMERA_three-quarter']
    scene.render.resolution_x = scene.render.resolution_y = 768
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    try:
        scene.render.engine = 'CYCLES'
        scene.cycles.samples = 32
        scene.cycles.use_denoising = True
    except TypeError as error:
        print(error)
    scene.view_settings.view_transform = 'AgX'
    scene['otis_status'] = 'Coarse blockout; likeness review pending'
    scene['otis_reference_notes'] = 'Top is elevated front perspective; side is slightly oblique. Original Scene is preserved.'
    assert len([o for o in model.objects if o.type == 'MESH']) == 3
    assert len(refs.objects) == 5
    activate(body)
    save_milestone('OTIS_01_blockout.blend')
    print('Blockout:', len(body.data.vertices), 'vertices;', len(body.data.polygons), 'faces; original scene preserved')


def bezier(controls, count=48):
    a, b, c, d = (Vector(p) for p in controls)
    return [tuple((1-t)**3*a + 3*(1-t)**2*t*b + 3*(1-t)*t*t*c + t**3*d)
            for t in (i/(count-1) for i in range(count))]


def details():
    from mathutils.bvhtree import BVHTree
    scene = bpy.context.scene
    assert scene.name == 'OTIS_RECONSTRUCTION'
    model = bpy.data.collections['OTIS_MODEL']
    skin = bpy.data.materials['OTIS peach skin']
    body = bpy.data.objects['OTIS_Skin']
    assert body['stage'] == 'coarse blockout'
    activate(body)
    modifier = body.modifiers.new('Skin sampling', 'SUBSURF')
    modifier.subdivision_type = 'SIMPLE'
    modifier.levels = 1
    bpy.ops.object.modifier_apply(modifier=modifier.name)

    def smooth_weight(value, low, high):
        t = min(1, max(0, (value-low)/(high-low)))
        return t*t*(3-2*t)

    # Broad folds deform the continuous skin; no exposed tube ends or ribs.
    for vert in body.data.vertices:
        x, y, z = vert.co
        radial = Vector((x, 0, z-1.7))
        if radial.length > .1:
            radial.normalize()
            fold_y = y - .13*radial.x**2
            amount = 0
            for center, width, height in ((-2.09,.10,.075), (-1.86,.13,.115), (-1.55,.17,.14), (-1.12,.21,.15), (-.56,.24,.14), (.10,.25,.09)):
                amount += height * math.exp(-((fold_y-center)/width)**2)
                amount -= .045 * math.exp(-((fold_y-center+.15)/(width*.42))**2)
            mask = smooth_weight(z, .65, 1.55)
            vert.co += radial * amount * mask
            rear = sum(.07*math.exp(-((fold_y-center)/.19)**2) - .025*math.exp(-((fold_y-center+.20)/.075)**2) for center in (.67, 1.12, 1.53))
            vert.co += radial * rear * smooth_weight(z, 1.8, 2.7)
        for front in (True, False):
            cx = 1.50 if x > 0 else -1.50
            cy = (-1.25 + .27*z) if front else (1.34 - .12*z)
            dx, dy = x-cx, y-cy
            distance = math.hypot(dx, dy)
            if .18 < distance < .90 and .20 < z < 1.7:
                mask = (1-smooth_weight(distance, .68, .90))*(1-smooth_weight(z, 1.3, 1.7))*smooth_weight(z, .20, .32)
                height = z + .09*abs(dx) + .025*math.cos(3*dy)
                amount = sum(.038*math.exp(-((height-h)/.065)**2)-.018*math.exp(-((height-h+.07)/.035)**2) for h in (.38,.54,.72,.93,1.17,1.43))
                vert.co.x += dx/distance*amount*mask
                vert.co.y += dy/distance*amount*mask
    body.data.update()
    surface = BVHTree.FromPolygons([v.co for v in body.data.vertices], [p.vertices[:] for p in body.data.polygons])
    pieces = [body]

    for side in (-1, 1):
        pieces.append(ellipsoid('Hanging cheek', (side*.78, -2.11, 1.55), (.34, .32, .64), model, skin))
        points = bezier([(side*.27, -2.2, 2.15), (side*.09, -2.2, 2.70), (side*.85, -2.2, 2.68), (side*.91, -2.2, 2.04)])
        for i, p in enumerate(points):
            hit, normal, face, distance = surface.ray_cast(Vector((p[0], -6, p[2])), Vector((0,1,0)))
            assert hit is not None
            taper = max(0, math.sin(math.pi*i/47))**.6
            points[i] = (p[0], hit.y + .075 - .085*taper, p[2])
        widths = [.025 + .145*max(0, math.sin(math.pi*i/47))**.6 for i in range(48)]
        pieces.append(tube('Heavy worried brow', points, widths, [w*1.35 for w in widths], model, skin, 20))

        points = bezier([(side*.075, -2.42, 1.65), (side*.34, -2.48, 1.67), (side*.68, -2.40, 1.30), (side*.72, -2.21, 1.14)])
        widths = [.12 + .14*max(0, math.sin(math.pi*i/47))**.6 for i in range(48)]
        pieces.append(tube('Drooping muzzle', points, widths, [w*1.05 for w in widths], model, skin, 24))

        for level in range(3):
            points, widths, depths = [], [], []
            for i in range(65):
                t = .08 + (math.pi-.16)*i/64
                rx, rz = .27 + level*.046, .25 + level*.075
                points.append((side*(.53 + rx*math.cos(t)), -2.325 + .035*level + .07*abs(math.cos(t)), 1.97-rz*math.sin(t)))
                taper = .15 + .85*max(0, math.sin(math.pi*i/64))**.5
                widths.append((.035 + .004*level)*taper)
                depths.append(.065*taper)
            pieces.append(tube('Lower eye skin fold', points, widths, depths, model, skin))

        for upper in (True, False):
            points, widths, depths = [], [], []
            for i in range(65):
                t = math.pi*i/64
                points.append((side*(.53 + .221*math.cos(t)), -2.365 + .035*abs(math.cos(t)), 1.98 + (1 if upper else -1)*.218*math.sin(t) - .018*math.cos(t)))
                widths.append((.047 if upper else .042) * (.6+.4*math.sin(t)))
                depths.append(.072)
            pieces.append(tube('Upper lid' if upper else 'Lower lid', points, widths, depths, model, skin, 20))

        for front in (True, False):
            center_y = -1.16 if front else 1.25
            center_x = side*(1.50 if front else 1.46)
            for toe, offset in enumerate((-.33, -.11, .11, .32)):
                y = (-1.92 if front else .85) + (.04 if toe in (0,3) else 0)
                x = center_x + offset
                pieces.append(ellipsoid('Rounded toe', (x, y, .18), (.142, .245 if front else .23, .18), model, skin, 40, 24))

    pieces.append(ellipsoid('Small nose bridge', (0, -2.49, 1.69), (.24, .20, .20), model, skin))
    pieces.append(ellipsoid('Heavy lower lip and chin', (0, -2.18, 1.00), (.66, .39, .38), model, skin))
    pieces.append(ellipsoid('Left belly lobe', (-.43, -.90, .50), (.67, .75, .36), model, skin))
    pieces.append(ellipsoid('Right belly lobe', (.43, -.90, .50), (.67, .75, .36), model, skin))

    tail_points = bezier([(0, 2.08, 1.77), (0, 2.38, 1.78), (0, 2.54, 1.80), (0, 2.59, 1.91)], 24)
    for i in range(1, 81):
        t = 5.4*i/80
        radius = .26*(1-.60*i/80)
        tail_points.append((radius*math.sin(t), 2.59 + .075*math.sin(t/2), 2.17-radius*math.cos(t)))
    tail_radii = [.175 - .09*(i/(len(tail_points)-1))**1.5 for i in range(len(tail_points))]
    tail_radii[-1] = .025
    pieces.append(tube('Small curled tail', tail_points, tail_radii, tail_radii, model, skin, 24))

    body = union(pieces, 'OTIS_Skin', .022)
    body['stage'] = 'face and primary folds'
    # Cut nostrils into the nose rather than painting black dots on the surface.
    for side in (-1, 1):
        cutter = ellipsoid('Nostril cutter', (side*.118, -2.685, 1.706), (.047, .089, .061), model, skin, 32, 20)
        activate(body)
        modifier = body.modifiers.new('Small nostril cavity', 'BOOLEAN')
        modifier.operation = 'DIFFERENCE'
        modifier.object = cutter
        bpy.ops.object.modifier_apply(modifier=modifier.name)
        cutter_mesh = cutter.data
        bpy.data.objects.remove(cutter, do_unlink=True)
        if cutter_mesh.users == 0:
            bpy.data.meshes.remove(cutter_mesh)
    crease = material('OTIS natural mouth crease', (.135, .043, .023), .62)
    points = []
    for i in range(97):
        t = -1 + 2*i/96
        points.append((.67*t, -2.54 + .19*abs(t)**1.45, 1.408-.34*abs(t)**1.40))
    widths = [.009+.009*max(0, math.sin(math.pi*i/96))**.5 for i in range(97)]
    tube('OTIS_Downturned_Mouth', points, widths, widths, model, crease, 12)
    scene['otis_status'] = 'Primary folds and face; multi-view review pending'
    activate(body)
    save_milestone('OTIS_03_refined.blend')
    print('Detailed skin:', len(body.data.vertices), 'vertices;', len(body.data.polygons), 'faces')
