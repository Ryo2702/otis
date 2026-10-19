"""Read-only checks after opening an OTIS milestone in a separate Blender process."""

import json
import math

import bpy
import bmesh

model = bpy.data.collections['OTIS_MODEL']
assert {'OTIS_Skin', 'OTIS_Eye_L', 'OTIS_Eye_R'} <= {o.name for o in model.objects}
assert all(o.type == 'MESH' for o in model.objects)
assert len(bpy.data.collections['OTIS_REFERENCES'].objects) == 5
assert {o.name for o in bpy.data.scenes['Scene'].objects} == {'Cube', 'Camera', 'Light'}
assert not bpy.data.scenes['OTIS_MCP_CONNECTION_TEST'].objects
report = []
for obj in model.objects:
    mesh = obj.data
    assert mesh.vertices and mesh.polygons, obj.name
    assert mesh.materials, obj.name
    assert all(math.isfinite(value) for v in mesh.vertices for value in v.co), obj.name
    bm = bmesh.new()
    bm.from_mesh(mesh)
    boundary = sum(edge.is_boundary for edge in bm.edges)
    nonmanifold = sum(not edge.is_manifold for edge in bm.edges)
    loose = sum(not v.link_edges for v in bm.verts)
    bm.free()
    report.append({'object': obj.name, 'vertices': len(mesh.vertices),
                   'faces': len(mesh.polygons), 'boundary_edges': boundary,
                   'nonmanifold_edges': nonmanifold, 'loose_vertices': loose})
    assert boundary == nonmanifold == loose == 0, report[-1]
print('OTIS_VERIFY', json.dumps({'file': bpy.data.filepath, 'meshes': report,
                                'original_scene_preserved': True,
                                'references': 5}))
