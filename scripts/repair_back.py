"""Restore the recessed upper-right back from the intact left surface, retaining the rig."""
import bpy
import bmesh
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree


def repair_back():
    body = bpy.data.objects['OTIS_Skin']
    assert not body.get('back_repaired'), 'Back already repaired'
    mesh = body.data
    original = np.empty((len(mesh.vertices), 3), dtype=np.float32)
    mesh.vertices.foreach_get('co', original.ravel())
    keys = body.data.shape_keys.key_blocks
    basis = np.empty_like(original)
    keys[0].data.foreach_get('co', basis.ravel())
    assert np.array_equal(original, basis), 'Repair requires the neutral basis'
    surface = BVHTree.FromPolygons(original.tolist(), [p.vertices[:] for p in mesh.polygons])

    def smooth(values, low, high):
        t = np.clip((values-low)/(high-low), 0, 1)
        return t*t*(3-2*t)

    x, y, z = original.T
    weight = (smooth(x, -.30, -.15) * (1-smooth(x, 1.45, 1.8))
              * smooth(y, -.55, -.25) * (1-smooth(y, 1.85, 2.2))
              * smooth(z, 2.05, 2.5))
    selected = np.flatnonzero(weight > 0)
    assert 1000 < len(selected) < len(original)//3
    repaired = original.copy()
    edges = np.empty((len(mesh.edges), 2), dtype=np.int32)
    mesh.edges.foreach_get('vertices', edges.ravel())
    source = edges.ravel()
    neighbor = edges[:, ::-1].ravel()
    counts = np.bincount(source, minlength=len(original))
    assert np.all(counts > 0)
    # Redistribute the cliff's vertices before projecting so its faces do not collapse.
    for _ in range(600):
        for axis in (0, 1):
            average = np.bincount(source, weights=repaired[neighbor, axis], minlength=len(original))/counts
            repaired[:, axis] += .5*weight*(average-repaired[:, axis])
    for index in selected:
        x, y, z = repaired[index]
        # The centerline itself contains the cliff; sample beyond its narrow damaged rim.
        sample_x = max(abs(float(x)), .15)
        hit = surface.ray_cast(Vector((-sample_x, float(y), 8)), Vector((0, 0, -1)))[0]
        assert hit is not None, int(index)
        repaired[index, 2] += weight[index]*(hit.z-z)
    for _ in range(40):
        for axis in range(3):
            average = np.bincount(source, weights=repaired[neighbor, axis], minlength=len(original))/counts
            repaired[:, axis] += .3*weight*(average-repaired[:, axis])
    delta = repaired-original
    assert np.isfinite(repaired).all()
    assert .15 < np.linalg.norm(delta, axis=1).max() < .4
    assert np.array_equal(repaired[weight == 0], original[weight == 0])
    # Apply the same displacement to every expression, preserving its relative motion.
    for key in keys:
        values = np.empty_like(original)
        key.data.foreach_get('co', values.ravel())
        key.data.foreach_set('co', (values+delta).ravel())
    mesh.vertices.foreach_set('co', repaired.ravel())
    mesh.update()
    bm = bmesh.new()
    bm.from_mesh(mesh)
    assert all(e.is_manifold for e in bm.edges), 'Repair must remain watertight'
    assert all(v.link_edges for v in bm.verts)
    bm.free()
    result = BVHTree.FromPolygons(repaired.tolist(), [p.vertices[:] for p in mesh.polygons])
    for x in (.1, .3, .7, 1):
        for y in (.4, .8, 1.2):
            a = result.ray_cast(Vector((x, y, 8)), Vector((0, 0, -1)))[0]
            b = result.ray_cast(Vector((-x, y, 8)), Vector((0, 0, -1)))[0]
            assert a and b and abs(a.z-b.z) < .015, (x, y, a, b)
    body['back_repaired'] = 'Restored recessed upper-right back; topology and expression deltas retained'
    print('BACK_REPAIRED', len(selected), 'vertices; maximum displacement', float(np.linalg.norm(delta, axis=1).max()), flush=True)
