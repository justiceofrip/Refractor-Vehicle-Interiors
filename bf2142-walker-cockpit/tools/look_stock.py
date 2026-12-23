import bpy,numpy as np,math
from mathutils import Vector
R='G:/BF2142WalkerCockpit/';z=np.load(R+'build/stock.npz');bpy.ops.wm.read_factory_settings(use_empty=True)
P,I,UV,Q=z['g1P'],z['g1I'],z['g1UV'] if 'g1UV' in z else z['g1U'],z['g1Q']
me=bpy.data.meshes.new('m');me.from_pydata(P[:,[0,2,1]].tolist(),[],I[:,::-1].tolist());uv=me.uv_layers.new();w=UV[I[:,::-1].reshape(-1)].copy();w[:,1]=1-w[:,1];uv.data.foreach_set('uv',w.reshape(-1).astype('f'))
mt=bpy.data.materials.new('m');mt.use_nodes=True;nt=mt.node_tree;t=nt.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(R+'build/dice/ref/us_heavy_mech_c.png');b=nt.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=.7;nt.links.new(t.outputs[0],b.inputs[0]);me.materials.append(mt)
o=bpy.data.objects.new('o',me);s=bpy.context.scene;s.collection.objects.link(o)
w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.6,.65,.7,1)
l=bpy.data.lights.new('s','SUN');l.energy=3;lo=bpy.data.objects.new('s',l);lo.rotation_euler=(.7,.3,.5);s.collection.objects.link(lo)
s.render.engine='CYCLES';s.cycles.samples=16;s.view_settings.view_transform='Standard';s.render.threads_mode='FIXED';s.render.threads=6;s.render.resolution_x=900;s.render.resolution_y=800
for n,loc,tgt,f in (('front34',(4.6,7.6,1.2),(0,0,-1.3),45),('nose',(0,6.5,.4),(0,1,-.2),40),('top34',(3.4,4.6,4.2),(0,.6,-.1),45),('side',(8,.5,.3),(0,.4,-.2),42)):
    c=bpy.data.cameras.new(n);c.angle=math.radians(f);co=bpy.data.objects.new(n,c);s.collection.objects.link(co);co.location=loc;co.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler();s.camera=co;s.render.filepath=R+'build/ref/ext_%s.png'%n;bpy.ops.render.render(write_still=True)
