"""Render the FINISHED mod file the way BF2 draws it: reads the exported bundledmesh back,
back faces culled, colour map x (ambient + sun), stock hull and barrel outside.
blender -b --factory-startup -P tools/preview.py -- OUTDIR SCALE view view ..."""
import sys
sys.path.insert(0, 'G:/BF2AbramsInterior/tools')
from scene import *  # noqa
import bf2mesh
out, scale, want = sys.argv[sys.argv.index('--') + 1], float(sys.argv[sys.argv.index('--') + 2]), sys.argv[sys.argv.index('--') + 3:]
clear()
m = bf2mesh.BundledMesh.load(ROOT + '/build/mod/vehicles/land/ustnk_m1a2/meshes/ustnk_m1a2.bundledmesh')
f = np.frombuffer(bytes(m.verts), '<f4').reshape(m.vnum, -1); u = np.frombuffer(bytes(m.verts), 'u1').reshape(m.vnum, -1)
G = np.array([.0740, 1.3175, 2.1560])                      # BF2 axes
eye = np.array([model.EYE[0], model.EYE[2], model.EYE[1]])
org = {0: np.zeros(3), 1: np.array([0, .8270, .1737]), 3: eye, 4: G, 5: G + [-.0857, .0208, -.0054]}
elev = float(next((w[5:] for w in want if w.startswith('elev=')), 0)); want = [w for w in want if not w.startswith('elev=')]
a = math.radians(elev); RX = np.array([[1, 0, 0], [0, math.cos(a), math.sin(a)], [0, -math.sin(a), math.cos(a)]])


def add(t, tex, sun):
    P = f[t.vstart:t.vstart + t.vnum, :3].astype(float).copy(); q = u[t.vstart:t.vstart + t.vnum, 24]
    for k, o in org.items():
        s = q == k
        if k == 3: P[s] = P[s] @ RX.T + o
        elif k == 4: P[s] = P[s] @ RX.T + o
        elif k == 5: P[s] = (P[s] + [-.0857, .0208, -.0054]) @ RX.T + G
        else: P[s] += o
    I = np.array(m.indices[t.istart:t.istart + t.inum]).reshape(-1, 3)[:, ::-1]
    me = bpy.data.meshes.new('x'); me.from_pydata(P[:, [0, 2, 1]].tolist(), [], I.tolist())
    uv = me.uv_layers.new(name='u'); w = f[t.vstart:t.vstart + t.vnum, 7:9][I.reshape(-1)] + (f[t.vstart:t.vstart + t.vnum, 9:11][I.reshape(-1)] if t.technique != 'Cockpit' else 0); w = w.copy(); w[:, 1] = 1 - w[:, 1]; uv.data.foreach_set('uv', w.reshape(-1).astype('f'))
    mat = bpy.data.materials.new('m'); nt = nodes(mat); N, L = nt.nodes, nt.links
    ti = N.new('ShaderNodeTexImage'); ti.image = bpy.data.images.load(tex); ti.image.alpha_mode = 'CHANNEL_PACKED'; em = N.new('ShaderNodeEmission'); tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader'); g = N.new('ShaderNodeNewGeometry')
    d = N.new('ShaderNodeVectorMath'); d.operation = 'DOT_PRODUCT'; L.new(g.outputs['Normal'], d.inputs[0]); d.inputs[1].default_value = sun[0]
    c = N.new('ShaderNodeMath'); c.operation = 'MULTIPLY_ADD'; c.inputs[1].default_value = sun[1]; c.inputs[2].default_value = sun[2]
    cl = N.new('ShaderNodeMath'); cl.operation = 'MAXIMUM'; cl.inputs[1].default_value = 0; L.new(d.outputs['Value'], cl.inputs[0]); L.new(cl.outputs[0], c.inputs[0])
    L.new(ti.outputs[0], em.inputs[0]); L.new(c.outputs[0], em.inputs[1]); L.new(g.outputs['Backfacing'], mx.inputs[0]); L.new(em.outputs[0], mx.inputs[1]); L.new(tr.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], N.new('ShaderNodeOutputMaterial').inputs[0]); me.materials.append(mat)
    o = bpy.data.objects.new('x', me); bpy.context.scene.collection.objects.link(o)


ts = m.geoms[0][0].mats
add(ts[0], ROOT + '/stock/vehicles/land/ustnk_m1a2/textures/ustnk_m1a2_c.dds', ((.3, -.4, .86), .85, .5))
add(ts[1], ROOT + '/build/mod/vehicles/land/ustnk_m1a2/textures/m1a2_interior_c.dds', ((0, 0, 1), .25, .88))
# plain desert and sky, only so the openings show something
bpy.ops.mesh.primitive_plane_add(size=3000, location=(0, 0, -.87)); g = bpy.context.object; mat = bpy.data.materials.new('g'); nt = nodes(mat)
e = nt.nodes.new('ShaderNodeEmission'); n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = .35; n.inputs['Detail'].default_value = 8
tc = nt.nodes.new('ShaderNodeNewGeometry'); r = nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = (.36, .27, .16, 1); r.color_ramp.elements[1].color = (.60, .48, .31, 1)
nt.links.new(tc.outputs['Position'], n.inputs['Vector']); nt.links.new(n.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], e.inputs[0]); nt.links.new(e.outputs[0], nt.nodes.new('ShaderNodeOutputMaterial').inputs[0]); g.data.materials.append(mat)
s = bpy.context.scene; w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.50, .64, .80, 1)
s.render.engine = 'CYCLES'; s.cycles.samples = 24; s.cycles.max_bounces = 0; s.cycles.transparent_max_bounces = 32; s.cycles.use_denoising = False
s.render.threads_mode = 'FIXED'; s.render.threads = 6; s.view_settings.view_transform = 'Standard'
s.render.resolution_x, s.render.resolution_y = int(1600 * scale), int(1000 * scale)
VIEWS['game'] = (tuple(model.EYE + model.CAM_BACK), 0, 0, 92)
VIEWS['lean'] = (tuple(model.EYE + model.V(0, .20, 0)), 0, 0, 92)
VIEWS['down'] = (tuple(model.EYE + model.CAM_BACK), 0, -38, 92)
VIEWS['barrel_r'] = ((1.6, 2.6, 1.10), -50, 8, 70)
VIEWS['barrel_under'] = ((.55, 2.6, .75), -20, 24, 80)
VIEWS['high'] = ((-.75, -.55, 1.60), 42, -24, 105)
LEAK = 1
for mt in bpy.data.materials:
    for n_ in mt.node_tree.nodes:
        if n_.type == 'EMISSION' and (mt.name == 'g' or mt.name == 'm'):
            for l_ in list(n_.inputs[0].links): mt.node_tree.links.remove(l_)
            n_.inputs[0].default_value = (1, 0, 1, 1)
            for l_ in list(n_.inputs[1].links): mt.node_tree.links.remove(l_)
            n_.inputs[1].default_value = 1
w.node_tree.nodes['Background'].inputs[0].default_value = (1, 0, 1, 1)
s.cycles.samples = 4
for v in want:
    loc, yaw, pitch, fov = VIEWS[v]
    s.camera = camera(v, loc, None, yaw, pitch + (elev if v == 'game' else 0), fov)
    s.render.filepath = '%s/%s%s.png' % (out, v, '_%+d' % elev if elev else ''); bpy.ops.render.render(write_still=True)
