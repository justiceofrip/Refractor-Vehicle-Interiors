"""Fast geometry check: front faces shaded, back faces magenta (BF2 would not draw them)."""
import sys
sys.path.insert(0, 'G:/BF2AbramsInterior/tools')
from scene import *  # noqa

clear()
objs = build()
COL = dict(art=(.5, .5, .5), black=(.01, .01, .01), brass=(.5, .36, .12), bright=(.5, .5, .5), cable=(.03, .03, .03), dark=(.05, .05, .05),
           glass=(.05, .2, .2), gunwhite=(.55, .55, .5), lamp=(1, 1, .8), mesh=(.2, .2, .18), olive=(.12, .14, .07), pad=(.05, .04, .03),
           paint=(.62, .62, .55), paintd=(.33, .34, .3), red=(.5, .03, .02), rubber=(.02, .02, .02), steel=(.25, .25, .24), vinyl=(.1, .11, .06), white=(.7, .69, .62))
img = bpy.data.images.load(ROOT + '/build/art.png')
for n in MATS:
    nt = nodes(bpy.data.materials[n]); N = nt.nodes
    out = N.new('ShaderNodeOutputMaterial'); mix = N.new('ShaderNodeMixShader'); geo = N.new('ShaderNodeNewGeometry')
    d = N.new('ShaderNodeBsdfDiffuse'); e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = (1, 0, 1, 1); e.inputs[1].default_value = 2
    if n == 'art':
        t = N.new('ShaderNodeTexImage'); t.image = img; u = N.new('ShaderNodeUVMap'); u.uv_map = 'art'
        nt.links.new(u.outputs[0], t.inputs[0]); nt.links.new(t.outputs[0], d.inputs[0])
    else:
        d.inputs[0].default_value = (*COL[n], 1)
    nt.links.new(geo.outputs['Backfacing'], mix.inputs[0]); nt.links.new(d.outputs[0], mix.inputs[1]); nt.links.new(e.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])
s = bpy.context.scene
w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (.35, .55, .9, 1)
for i, (p, e) in enumerate((((-.5, .3, 1.6), 10), ((.4, -.4, 1.6), 10), ((.6, .5, 1.1), 3), ((0, 1.6, .7), 5), ((-.4, -.8, .3), 4), ((0, 2.6, .7), 3))):
    l = bpy.data.lights.new('l%d' % i, 'POINT'); l.energy = e; l.shadow_soft_size = .1; l.use_shadow = False
    o = bpy.data.objects.new('l%d' % i, l); o.location = p; s.collection.objects.link(o)
s.render.engine = 'CYCLES'; s.cycles.samples = 12; s.cycles.use_denoising = True
s.cycles.max_bounces = 2; s.render.threads_mode = 'FIXED'; s.render.threads = 8
s.render.resolution_x, s.render.resolution_y = 960, 600
s.view_settings.view_transform = 'Standard'
want = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else list(VIEWS)
for v in want:
    loc, yaw, pitch, fov = VIEWS[v]
    s.camera = camera(v, loc, None, yaw, pitch, fov)
    s.render.filepath = ROOT + '/build/check_%s.png' % v
    bpy.ops.render.render(write_still=True)
