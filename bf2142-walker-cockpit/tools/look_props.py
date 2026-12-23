import bpy,sys,math,numpy as np
sys.path.insert(0,'G:/BF2142WalkerCockpit/tools');import bf2mesh as b
from mathutils import Vector
R='G:/BF2142WalkerCockpit/'
for f,tx in (('eu_controlstation_v2_aa','eu_controlstation_c'),('eu_console3','eu_console3_c'),('eu_controlstation_v2_g','eu_controlstation_c'),('uav_control','uav_control_c'),('eu_monitor1','titan_vb_signs'),('us_ag','us_ag_cockpit_c')):
    import os
    if not os.path.exists(R+'stock/props/%s.bundledmesh'%f): continue
    bpy.ops.wm.read_factory_settings(use_empty=True);m=b.BundledMesh.load(R+'stock/props/%s.bundledmesh'%f);t=m.geoms[0 if f in ('us_ag','eu_monitor1') else 1][0].mats[0]
    v=np.frombuffer(bytes(m.verts),'<f4').reshape(m.vnum,-1)[t.vstart:t.vstart+t.vnum];I=np.array(m.indices[t.istart:t.istart+t.inum]).reshape(-1,3)[:,::-1]
    me=bpy.data.meshes.new('m');me.from_pydata(v[:,[0,2,1]].tolist(),[],I.tolist());w=v[I.reshape(-1),7:9].copy();w[:,1]=1-w[:,1];uv=me.uv_layers.new();uv.data.foreach_set('uv',w.reshape(-1))
    mt=bpy.data.materials.new('m');mt.use_nodes=True;nt=mt.node_tree;im=nt.nodes.new('ShaderNodeTexImage');im.image=bpy.data.images.load(R+'build/dice/ref/%s.png'%tx);nt.links.new(im.outputs[0],nt.nodes['Principled BSDF'].inputs[0]);nt.nodes['Principled BSDF'].inputs['Roughness'].default_value=.8;me.materials.append(mt)
    o=bpy.data.objects.new('o',me);s=bpy.context.scene;s.collection.objects.link(o);lo,hi=v[:,:3].min(0),v[:,:3].max(0);print('RESULT',f,lo.round(2),hi.round(2),len(I))
    c0=Vector(((lo+hi)/2)[[0,2,1]]);r=float(np.linalg.norm(hi-lo))
    wd=bpy.data.worlds.new('w');s.world=wd;wd.use_nodes=True;wd.node_tree.nodes['Background'].inputs[0].default_value=(.8,.85,.9,1)
    s.render.engine='CYCLES';s.cycles.samples=16;s.view_settings.view_transform='Standard';s.render.threads_mode='FIXED';s.render.threads=6;s.render.resolution_x=800;s.render.resolution_y=640
    for i,a in enumerate((35,145,215,325)):
        cd=bpy.data.cameras.new('c');cd.angle=.8;co=bpy.data.objects.new('c',cd);s.collection.objects.link(co);co.location=c0+Vector((math.sin(math.radians(a)),math.cos(math.radians(a)),.55))*r*1.15;co.rotation_euler=(c0-co.location).to_track_quat('-Z','Y').to_euler();s.camera=co;s.render.filepath=R+'build/ref/prop_%s_%d.png'%(f,i);bpy.ops.render.render(write_still=True)
