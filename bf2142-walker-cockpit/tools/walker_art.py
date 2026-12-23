# DICE's own walker as a flat green silhouette with inner edges, the way their Titan monitors show the guns
import bpy,numpy as np,math
from mathutils import Vector
R='G:/BF2142WalkerCockpit/';z=np.load(R+'build/stock.npz');bpy.ops.wm.read_factory_settings(use_empty=True)
P,I,Q=z['g1P'],z['g1I'],z['g1Q'];me=bpy.data.meshes.new('m');me.from_pydata(P[:,[0,2,1]].tolist(),[],I[:,::-1].tolist())
o=bpy.data.objects.new('o',me);s=bpy.context.scene;s.collection.objects.link(o)
m=bpy.data.materials.new('m');m.use_nodes=True;n=m.node_tree;n.nodes.clear();g=n.nodes.new('ShaderNodeNewGeometry');d=n.nodes.new('ShaderNodeVectorMath');d.operation='DOT_PRODUCT';d.inputs[1].default_value=(.25,.35,.9);n.links.new(g.outputs['True Normal'],d.inputs[0])
r=n.nodes.new('ShaderNodeMapRange');r.inputs[1].default_value=-1;r.inputs[2].default_value=1;r.inputs[3].default_value=.22;r.inputs[4].default_value=1;n.links.new(d.outputs['Value'],r.inputs[0]);e=n.nodes.new('ShaderNodeEmission');n.links.new(r.outputs[0],e.inputs[1]);n.links.new(e.outputs[0],n.nodes.new('ShaderNodeOutputMaterial').inputs[0]);me.materials.append(m)
s.render.engine='CYCLES';s.cycles.samples=8;s.cycles.max_bounces=0;s.view_settings.view_transform='Raw';s.render.film_transparent=True;s.render.threads_mode='FIXED';s.render.threads=6;s.render.resolution_x=s.render.resolution_y=640
for n_,loc,t in (('front',(0,30,-1.1),(0,0,-1.1)),('side',(30,.3,-1.1),(0,.3,-1.1)),('top',(0,.3,30),(0,.3,0))):
    c=bpy.data.cameras.new(n_);c.type='ORTHO';c.ortho_scale=6.6;q=bpy.data.objects.new(n_,c);s.collection.objects.link(q);q.location=loc;q.rotation_euler=(0,0,0) if n_=='top' else (Vector(t)-Vector(loc)).to_track_quat('-Z','Y').to_euler();s.camera=q;s.render.filepath=R+'build/ref/sil_%s.png'%n_;bpy.ops.render.render(write_still=True)
