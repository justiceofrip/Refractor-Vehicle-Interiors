"""Render the FINISHED mod file the way 2142 draws it: mesh read back, back faces culled, legs and torso posed from DICE's animation.
blender -b --factory-startup -P tools/preview.py -- OUTDIR SCALE [yaw=N] [anim=name:frame] [tag=x] view ..."""
import sys;sys.path.insert(0,'G:/BF2142WalkerCockpit/tools');import os;os.chdir('G:/BF2142WalkerCockpit')
from scene import *  # noqa
import bf2mesh,pose
A=sys.argv[sys.argv.index('--')+1:];out,scale=os.path.abspath(A[0]).replace('\\','/'),float(A[1]);opt=dict(a.split('=') for a in A[2:] if '=' in a);want=[a for a in A[2:] if '=' not in a]
clear();m=bf2mesh.BundledMesh.load('build/mod/vehicles/us_heavy_mech/meshes/us_heavy_mech.bundledmesh')
f=np.frombuffer(bytes(m.verts),'<f4').reshape(m.vnum,-1);u=np.frombuffer(bytes(m.verts),'u1').reshape(m.vnum,-1)
an,fr=(opt.get('anim','')+':0').split(':')[:2];X=pose.parts(an or None,int(fr or 0),float(opt.get('yaw',0)))
def add(t,tex,sun,kind='opaque'):
    P=f[t.vstart:t.vstart+t.vnum,:3].astype(float).copy();q=u[t.vstart:t.vstart+t.vnum,24]
    for k in np.unique(q): s=q==k;M=X.get(int(k),np.eye(4));P[s]=P[s]@M[:3,:3].T+M[:3,3]
    I=np.array(m.indices[t.istart:t.istart+t.inum]).reshape(-1,3)[:,::-1];I=I[(I[:,0]!=I[:,1])&(I[:,1]!=I[:,2])&(I[:,0]!=I[:,2])]
    me=bpy.data.meshes.new('x');me.from_pydata(P[:,[0,2,1]].tolist(),[],I.tolist())
    uv=me.uv_layers.new(name='u');w=f[t.vstart:t.vstart+t.vnum,7:9][I.reshape(-1)].copy();w[:,1]=1-w[:,1];uv.data.foreach_set('uv',w.reshape(-1).astype('f'))
    mat=bpy.data.materials.new('m');nt=nodes(mat);N,L=nt.nodes,nt.links;ti=N.new('ShaderNodeTexImage');ti.image=bpy.data.images.load(tex);ti.image.alpha_mode='CHANNEL_PACKED'
    em=N.new('ShaderNodeEmission');tr=N.new('ShaderNodeBsdfTransparent');mx=N.new('ShaderNodeMixShader');g=N.new('ShaderNodeNewGeometry')
    d=N.new('ShaderNodeVectorMath');d.operation='DOT_PRODUCT';L.new(g.outputs['Normal'],d.inputs[0]);d.inputs[1].default_value=sun[0]
    cl=N.new('ShaderNodeMath');cl.operation='MAXIMUM';cl.inputs[1].default_value=0;L.new(d.outputs['Value'],cl.inputs[0]);c=N.new('ShaderNodeMath');c.operation='MULTIPLY_ADD';c.inputs[1].default_value=sun[1];c.inputs[2].default_value=sun[2];L.new(cl.outputs[0],c.inputs[0])
    L.new(ti.outputs[0],em.inputs[0]);L.new(c.outputs[0],em.inputs[1])
    if kind=='glass': # seen from both sides, mostly clear, darker along the hexagon lines
        k=N.new('ShaderNodeMath');k.operation='MULTIPLY';k.inputs[1].default_value=1.;L.new(ti.outputs['Alpha'],k.inputs[0]);L.new(k.outputs[0],mx.inputs[0]);L.new(tr.outputs[0],mx.inputs[1]);L.new(em.outputs[0],mx.inputs[2])
    else: L.new(g.outputs['Backfacing'],mx.inputs[0]);L.new(em.outputs[0],mx.inputs[1]);L.new(tr.outputs[0],mx.inputs[2])
    L.new(mx.outputs[0],N.new('ShaderNodeOutputMaterial').inputs[0]);me.materials.append(mat);o=bpy.data.objects.new('x',me);bpy.context.scene.collection.objects.link(o)
ts=m.geoms[0][0].mats
add(ts[0],ROOT+'/build/dice/ref/us_heavy_mech_c.png',((.3,-.4,.86),.75,.50));add(ts[1],ROOT+'/build/mod/vehicles/us_heavy_mech/textures/riesig_pod_c.dds',((0,0,1),.25,.88));[add(t,ROOT+'/textures/'+t.maps[0].split('/')[-1],((0,0,1),.25,.88),'glass') for t in ts[2:]]
# snow field and overcast, only so the windows show something
bpy.ops.mesh.primitive_plane_add(size=3000,location=(0,0,-3.38));g=bpy.context.object;mat=bpy.data.materials.new('g');nt=nodes(mat);e=nt.nodes.new('ShaderNodeEmission');n=nt.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=.22;n.inputs['Detail'].default_value=9
tc=nt.nodes.new('ShaderNodeNewGeometry');r=nt.nodes.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.38;r.color_ramp.elements[1].position=.62;r.color_ramp.elements[0].color=(.17,.17,.165,1);r.color_ramp.elements[1].color=(.50,.55,.60,1)
nt.links.new(tc.outputs['Position'],n.inputs['Vector']);nt.links.new(n.outputs[0],r.inputs[0]);nt.links.new(r.outputs[0],e.inputs[0]);nt.links.new(e.outputs[0],nt.nodes.new('ShaderNodeOutputMaterial').inputs[0]);g.data.materials.append(mat)
s=bpy.context.scene;w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;nt=w.node_tree;bg=nt.nodes['Background'];tx=nt.nodes.new('ShaderNodeTexCoord');sp=nt.nodes.new('ShaderNodeSeparateXYZ');cr=nt.nodes.new('ShaderNodeValToRGB')
cr.color_ramp.elements[0].color=(.62,.68,.73,1);cr.color_ramp.elements[1].color=(.27,.38,.50,1);nt.links.new(tx.outputs['Generated'],sp.inputs[0]);nt.links.new(sp.outputs[2],cr.inputs[0]);nt.links.new(cr.outputs[0],bg.inputs[0])
s.render.engine='CYCLES';s.cycles.samples=16;s.cycles.max_bounces=0;s.cycles.transparent_max_bounces=32;s.cycles.use_denoising=False;s.render.threads_mode='FIXED';s.render.threads=5;s.view_settings.view_transform='Standard';s.render.resolution_x,s.render.resolution_y=int(1600*scale),int(1000*scale)
VIEWS['ls']=((0,0,1.25),-62,-4,95);VIEWS['ext']=((4.4,5.2,1.9),220,-10,60);VIEWS['extside']=((5.6,.2,1.4),-88,-4,60);VIEWS['extfront']=((0,6.2,1.0),180,-2,60)
for v in want:
    loc,yaw,pitch,fov=VIEWS[v];s.camera=camera(v,loc,None,yaw,pitch,fov);s.render.filepath='%s/%s%s.png'%(out,v,opt.get('tag',''));bpy.ops.render.render(write_still=True)
