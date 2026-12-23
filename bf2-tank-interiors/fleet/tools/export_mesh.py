"""Blender side of the export: triangulated loops -> build/interior.npz (vehicle space, Blender axes)."""
import sys
sys.path.insert(0, 'G:/BF2AbramsInterior/fleet/tools')
from scene import *  # noqa
o = bpy.data.objects['interior']; me = o.data
me.uv_layers.active = me.uv_layers['atlas']
bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces, quad_method='BEAUTY', ngon_method='BEAUTY'); bm.to_mesh(me); bm.free()
me.calc_tangents(uvmap='atlas')
n = len(me.loops)
get = lambda col, a, k, t='f': (lambda q: (col.foreach_get(a, q), q)[1])(np.empty(n * k, t)).reshape(n, k)
vi = get(me.loops, 'vertex_index', 1, 'i')[:, 0]
co = np.empty(len(me.vertices) * 3, 'f'); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
part = np.empty(len(me.polygons), 'i'); me.attributes['part'].data.foreach_get('value', part)
np.savez(ROOT + '/build/interior.npz', pos=co[vi], nrm=get(me.loops, 'normal', 3), tan=get(me.loops, 'tangent', 3), sgn=get(me.loops, 'bitangent_sign', 1)[:, 0],
         uv=get(me.uv_layers['atlas'].data, 'uv', 2), part=np.repeat(part, 3))
print('RESULT tris', len(me.polygons), 'loops', n)
