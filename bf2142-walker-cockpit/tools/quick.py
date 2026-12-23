"""Fast look at the raw model (no bake): blender -b -P tools/quick.py -- view..."""
import sys;sys.path.insert(0,'G:/BF2142WalkerCockpit/tools')
from scene import *
clear();o=build()[0];C=dict(paint=(.62,.63,.62),paintd=(.30,.31,.315),dark=(.10,.10,.105),leather=(.20,.165,.11),steel=(.35,.36,.37),mesh=(.28,.29,.30),floor=(.25,.255,.26),rubber=(.05,.05,.05),black=(.02,.02,.02),cable=(.05,.05,.05),lamp=(1,1,1),armor=(.3,.31,.3))
for n in MATS:
    nt=nodes(bpy.data.materials[n]);b=nt.nodes.new('ShaderNodeBsdfDiffuse');tr=nt.nodes.new('ShaderNodeBsdfTransparent');mx=nt.nodes.new('ShaderNodeMixShader');g=nt.nodes.new('ShaderNodeNewGeometry')
    if n=='art': t=nt.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(ROOT+'/build/art.png',check_existing=True);nt.links.new(t.outputs[0],b.inputs[0])
    else: b.inputs[0].default_value=(*C[n],1)
    if n=='hex': mx.inputs[0].default_value=.7
    else: nt.links.new(g.outputs['Backfacing'],mx.inputs[0])
    nt.links.new(b.outputs[0],mx.inputs[1]);nt.links.new(tr.outputs[0],mx.inputs[2]);nt.links.new(mx.outputs[0],nt.nodes.new('ShaderNodeOutputMaterial').inputs[0])
s=bpy.context.scene;w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.80,.87,.95,1)
l=bpy.data.lights.new('l','POINT');l.energy=9;l.shadow_soft_size=.15;q=bpy.data.objects.new('l',l);q.location=(0,-.1,1.75);s.collection.objects.link(q)
s.render.engine='CYCLES';s.cycles.samples=20;s.cycles.max_bounces=3;s.cycles.transparent_max_bounces=16;s.view_settings.view_transform='Standard';s.render.threads_mode='FIXED';s.render.threads=5;s.render.resolution_x=1000;s.render.resolution_y=640
for v in sys.argv[sys.argv.index('--')+1:]:
    loc,yaw,pitch,fov=VIEWS[v];s.camera=camera(v,loc,None,yaw,pitch,fov);s.render.filepath=ROOT+'/build/q/%s.png'%v;bpy.ops.render.render(write_still=True)
print('RESULT polys',len(model.polys))
