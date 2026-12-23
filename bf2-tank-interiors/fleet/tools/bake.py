"""Bake one pass: blender -b build/interior.blend -P tools/bake.py -- albedo|light"""
import sys
sys.path.insert(0, 'G:/BF2AbramsInterior/fleet/tools')
from scene import *  # noqa
what = sys.argv[-1]
s = bpy.context.scene; o = bpy.data.objects['interior']
S = dict(   # base colour, dirt colour, wear colour, wear amount, mottling
    paint=((.56, .57, .50), (.20, .17, .12), (.30, .29, .26), .55, .10), paintd=((.25, .26, .23), (.10, .085, .06), (.40, .39, .36), .7, .18),
    white=((.62, .61, .54), (.22, .18, .12), (.33, .31, .28), .6, .09), gunwhite=((.50, .50, .45), (.12, .10, .08), (.42, .41, .39), .8, .12),
    steel=((.17, .17, .165), (.05, .045, .035), (.42, .41, .39), .8, .22), bright=((.46, .455, .44), (.13, .11, .09), (.62, .61, .58), .6, .2),
    dark=((.040, .041, .040), (.022, .020, .016), (.20, .20, .19), .75, .18), olive=((.085, .098, .050), (.035, .032, .020), (.21, .21, .17), .7, .16),
    black=((.010, .010, .010), (.008, .007, .006), (.03, .03, .03), .3, .1), rubber=((.018, .018, .018), (.012, .011, .009), (.05, .05, .048), .5, .15),
    cable=((.022, .022, .022), (.012, .011, .010), (.06, .06, .055), .4, .1), brass=((.36, .26, .10), (.10, .07, .03), (.60, .48, .24), .6, .15),
    red=((.33, .022, .014), (.09, .012, .008), (.45, .38, .34), .5, .12), vinyl=((.070, .075, .040), (.026, .024, .015), (.17, .16, .10), .75, .2),
    pad=((.045, .036, .026), (.02, .016, .012), (.10, .085, .07), .5, .2), glass=((.03, .10, .11), (.02, .05, .05), (.2, .3, .3), .3, .05),
    lamp=((.80, .78, .66), (.5, .46, .36), (.8, .8, .7), .1, .03), mesh=((.13, .13, .12), (.05, .045, .035), (.33, .32, .30), .7, .15))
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
        else: sh.inputs[0].default_value = (1, .93, .74, 1) if n == 'lamp' else (0, 0, 0, 1)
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
if what in ('light', 'ao'):                                # the big pass goes to the graphics card when there is one
    try:
        pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'HIP'; pr.get_devices(); gpu = [d for d in pr.devices if d.type == 'HIP' and 'RX' in d.name]
        for d in pr.devices: d.use = d in gpu
        if gpu: c.device = 'GPU'; print('RESULT', what, 'on', gpu[0].name)
    except Exception as e: print('RESULT', what, 'on CPU', e)
w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']
bg.inputs[0].default_value = (.75, .88, 1, 1); bg.inputs[1].default_value = 2.0
if what == 'light':
    for i, (p, e, r) in enumerate(model.LIGHTS):
        l = bpy.data.lights.new('l%d' % i, 'POINT'); l.energy = e; l.shadow_soft_size = r; l.color = (1, .94, .82)
        q = bpy.data.objects.new('l%d' % i, l); q.location = p; s.collection.objects.link(q)
bpy.context.view_layer.objects.active = o; o.select_set(True); o.data.uv_layers.active = o.data.uv_layers['atlas']
b = s.render.bake; b.margin = 8; b.margin_type = 'EXTEND'
if what != 'light': bpy.ops.object.bake(type='EMIT')
else: bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'})
a = np.empty(size * size * 4, 'f'); img.pixels.foreach_get(a); np.save(ROOT + '/build/bake_%s.npy' % what, a.reshape(size, size, 4)[::-1, :, :3].astype('f2'))
print('RESULT baked', what, a.mean())
