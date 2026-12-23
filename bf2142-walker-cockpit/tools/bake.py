"""Bake one pass: blender -b build/interior.blend -P tools/bake.py -- albedo|light"""
import sys
sys.path.insert(0, 'G:/BF2142WalkerCockpit/tools')
from scene import *  # noqa
what = sys.argv[-1]
s = bpy.context.scene; o = bpy.data.objects['interior']
C = lambda c: (c, (.05, .045, .04), (.3, .3, .3), .5, .1)
S = {k: C(v) for k, v in dict(paint=(.42, .43, .42), paintd=(.12, .125, .128), steel=(.17, .175, .18), dark=(.04, .041, .043), black=(.01, .01, .01), rubber=(.02, .02, .021), cable=(.025, .025, .026),
    leather=(.10, .078, .050), mesh=(.10, .105, .11), floor=(.09, .092, .095), lamp=(.8, .82, .85), armor=(.10, .105, .10)).items()}
art = bpy.data.images.load(ROOT + '/build/art.png'); emi = bpy.data.images.load(ROOT + '/build/art_emit.png')
for n in MATS:
    nt = nodes(bpy.data.materials[n]); N, L = nt.nodes, nt.links
    def mk(t, **k):
        x = N.new(t)
        for a, b in k.items(): setattr(x, a, b)
        return x
    def mixc(fac, a, b, mode='MIX'):
        m = mk('ShaderNodeMix', data_type='RGBA', blend_type=mode)
        for i, v in ((0, fac), (6, a), (7, b)):
            if hasattr(v, 'links'): L.new(v, m.inputs[i])
            else: m.inputs[i].default_value = (*v, 1) if isinstance(v, tuple) else v
        return m.outputs[2]
    def math_(op, a, b=0.0, clamp=True):
        m = mk('ShaderNodeMath', operation=op, use_clamp=clamp)
        for i, v in ((0, a), (1, b)):
            if hasattr(v, 'links'): L.new(v, m.inputs[i])
            else: m.inputs[i].default_value = v
        return m.outputs[0]
    def noise(scale, detail=5):
        t = mk('ShaderNodeTexNoise'); g = mk('ShaderNodeNewGeometry'); L.new(g.outputs['Position'], t.inputs['Vector'])
        t.inputs['Scale'].default_value = scale; t.inputs['Detail'].default_value = detail; return t.outputs[0]
    base, dirt, wear, wa, mot = S.get(n, S['dark'])
    if n == 'art':
        t = mk('ShaderNodeTexImage'); t.image = art; u = mk('ShaderNodeUVMap', uv_map='art'); L.new(u.outputs[0], t.inputs[0]); col = t.outputs[0]
        dirt, wa, mot = (.05, .045, .035), 0, .10
    else:
        rgb = mk('ShaderNodeRGB'); rgb.outputs[0].default_value = (*base, 1); col = rgb.outputs[0]
    if what == 'albedo':
        big = math_('MULTIPLY', math_('SUBTRACT', noise(3.1), .42), 2.2); fine = math_('MULTIPLY', math_('SUBTRACT', noise(38), .40), 2.4)
        col = mixc(math_('MULTIPLY', big, mot * 2.2), col, dirt); col = mixc(math_('MULTIPLY', fine, mot), col, dirt)
        ao = mk('ShaderNodeAmbientOcclusion', samples=6); ao.inputs['Distance'].default_value = .10
        g = math_('MULTIPLY', math_('SUBTRACT', 1.0, ao.outputs['AO']), math_('ADD', .35, big))
        col = mixc(math_('MULTIPLY', g, .75 if n != 'art' else .25), col, dirt)
        if wa:
            bv = mk('ShaderNodeBevel', samples=8); bv.inputs['Radius'].default_value = .006; ge = mk('ShaderNodeNewGeometry')
            dt = mk('ShaderNodeVectorMath', operation='DOT_PRODUCT'); L.new(bv.outputs[0], dt.inputs[0]); L.new(ge.outputs['Normal'], dt.inputs[1])
            e = math_('MULTIPLY', math_('SUBTRACT', 1.0, dt.outputs['Value']), 5.0)
            e = math_('MULTIPLY', e, math_('MULTIPLY', math_('SUBTRACT', noise(17), .36), 4.0)); col = mixc(math_('MULTIPLY', e, wa), col, wear)
        sh = mk('ShaderNodeEmission'); L.new(col, sh.inputs[0])
    elif what == 'ao':
        ao = mk('ShaderNodeAmbientOcclusion', samples=8); ao.inputs['Distance'].default_value = .16; sh = mk('ShaderNodeEmission'); L.new(ao.outputs['AO'], sh.inputs[0])
    elif what == 'emit':
        sh = mk('ShaderNodeEmission')
        if n == 'art': t.image = emi; L.new(t.outputs[0], sh.inputs[0])
        else: sh.inputs[0].default_value = (.93, .97, 1, 1) if n == 'lamp' else (0, 0, 0, 1)
    else:
        sh = mk('ShaderNodeBsdfDiffuse'); L.new(col, sh.inputs[0])
    L.new(sh.outputs[0], mk('ShaderNodeOutputMaterial').inputs[0])
size = 2048
img = bpy.data.images.new('bake', size, size, float_buffer=True); img.colorspace_settings.name = 'Non-Color'
for m in o.data.materials:
    t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = img; u = m.node_tree.nodes.new('ShaderNodeUVMap'); u.uv_map = 'atlas'
    m.node_tree.links.new(u.outputs[0], t.inputs[0]); m.node_tree.nodes.active = t
s.render.engine = 'CYCLES'; c = s.cycles; c.device = 'CPU'; s.render.threads_mode = 'FIXED'; s.render.threads = 6
c.samples = {'albedo': 10, 'ao': 8, 'light': 72, 'emit': 3}[what]; c.sample_clamp_indirect = 1.2; c.sample_clamp_direct = 12; c.max_bounces = 4; c.diffuse_bounces = 4
w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']
bg.inputs[0].default_value = (.75, .88, 1, 1); bg.inputs[1].default_value = .8
if what == 'light':
    W, Gr, B_ = (.92, .97, 1), (.25, 1, .35), (.35, .45, 1)
    Sc = (.72, .86, 1)                                                    # mostly the screens' own cold light, with two weak strips overhead
    for i, (p, e, r, k) in enumerate((((.385, .06, 1.80), 1.15, .04, W), ((-.385, .06, 1.80), 1.15, .04, W), ((.385, -.20, 1.80), 1.15, .04, W), ((-.385, -.20, 1.80), 1.15, .04, W), ((0, -.62, 1.66), 1.3, .08, W), ((0, .70, .32), .55, .08, W), ((0, -.62, .35), .5, .1, W),
            ((-.22, .70, 1.10), 1.5, .20, Sc), ((.22, .70, 1.10), 1.5, .20, Sc), ((.60, .40, 1.18), .9, .16, Sc), ((-.60, .40, 1.18), .9, .16, Sc),
            ((0, .60, 1.56), .06, .06, Gr), ((-.62, -.08, 1.18), .10, .08, Gr), ((.62, -.08, 1.18), .08, .08, Gr), ((-.42, .30, .84), .05, .05, B_), ((.42, .30, .84), .05, .05, B_))):
        l = bpy.data.lights.new('l%d' % i, 'POINT'); l.energy = e; l.shadow_soft_size = r; l.color = k
        q = bpy.data.objects.new('l%d' % i, l); q.location = p; s.collection.objects.link(q)
bpy.context.view_layer.objects.active = o; o.select_set(True); o.data.uv_layers.active = o.data.uv_layers['atlas']
b = s.render.bake; b.margin = 8; b.margin_type = 'EXTEND'
if what != 'light': bpy.ops.object.bake(type='EMIT')
else: bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'})
a = np.empty(size * size * 4, 'f'); img.pixels.foreach_get(a); np.save(ROOT + '/build/bake_%s.npy' % what, a.reshape(size, size, 4)[::-1, :, :3].astype('f2'))
print('RESULT baked', what, a.mean())
