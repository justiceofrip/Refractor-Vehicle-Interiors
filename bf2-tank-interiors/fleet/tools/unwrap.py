"""Join the parts, make the single texture atlas, save build/interior.blend."""
import sys
sys.path.insert(0, 'G:/BF2AbramsInterior/fleet/tools')
from scene import *  # noqa
clear(); objs = build()
for p, o in objs.items():
    a = o.data.attributes.new('part', 'INT', 'FACE'); a.data.foreach_set('value', [p] * len(o.data.polygons))
for o in objs.values(): o.select_set(True)
bpy.context.view_layer.objects.active = next(iter(objs.values())); bpy.ops.object.join()
o = bpy.context.object; o.name = 'interior'; me = o.data
me.uv_layers.new(name='atlas'); me.uv_layers.active = me.uv_layers['atlas']
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(55), island_margin=.001, area_weight=.3)
bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale()
bm = bmesh.from_edit_mesh(me); uv = bm.loops.layers.uv['atlas']; pl = bm.faces.layers.int['part']
art = MATS.index('art'); eyes = [Vector(e) for e in [model.EYE] + model.EYES]; HULL = model.HULL; done = set(); isl = 0
for f0 in bm.faces:                                    # weight every island by how close and how readable it is
    if f0.index in done: continue
    st, fs = [f0], []; done.add(f0.index)
    while st:
        f = st.pop(); fs.append(f)
        for l in f.loops:
            for g in l.edge.link_faces:
                if g.index in done: continue
                m = next(x for x in g.loops if x.edge == l.edge)
                u = {tuple(round(c, 5) for c in x[uv].uv) for x in (l, l.link_loop_next)}
                if u == {tuple(round(c, 5) for c in x[uv].uv) for x in (m, m.link_loop_next)}: done.add(g.index); st.append(g)
    A = sum(f.calc_area() for f in fs); c = sum((f.calc_center_median() * f.calc_area() for f in fs), Vector()) / max(A, 1e-9)
    d = max(min((c - e).length * (1 if i == 0 else 1.25) for i, e in enumerate(eyes)), .35); w = min(1.15, max(.40, .80 / d ** .8))
    if fs[0].material_index == art:
        w *= 1.2 if A > .2 else 2.3 if fs[0][pl] == HULL else 3.0
    if MATS[fs[0].material_index] in ('black', 'cable'): w *= .35
    if fs[0][pl] == HULL and fs[0].material_index != art: w *= .75
    ls = [l for f in fs for l in f.loops]; m = sum((l[uv].uv for l in ls), Vector((0, 0))) / len(ls)
    for l in ls: l[uv].uv = m + (l[uv].uv - m) * w
    isl += 1
bmesh.update_edit_mesh(me)
bpy.ops.uv.pack_islands(rotate=True, rotate_method='AXIS_ALIGNED', scale=True, margin_method='FRACTION', margin=.0022, shape_method='CONCAVE')
bpy.ops.object.mode_set(mode='OBJECT')
q = np.empty(len(me.loops) * 2, 'f'); me.uv_layers['atlas'].data.foreach_get('uv', q); q = q.reshape(-1, 2)
ar = 0
for f in me.polygons:
    p = q[f.loop_start:f.loop_start + f.loop_total]; x, y = p[:, 0], p[:, 1]; ar += abs((x * np.roll(y, -1) - y * np.roll(x, -1)).sum()) / 2
print('RESULT islands', isl, 'uv range', q.min(0), q.max(0), 'coverage %.2f' % ar)
bpy.ops.wm.save_as_mainfile(filepath=ROOT + '/build/interior.blend')
