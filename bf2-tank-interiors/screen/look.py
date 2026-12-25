"""Draw a vehicle's first-person model the way BF2 does (posed rig, back faces culled) from any of its cameras.
blender -b --factory-startup -P look.py -- MESH|stock VEH OUTDIR SCALE cam|x,y,z,yaw,pitch,fov[,name] ...   (BF2 axes; yaw clockwise)"""
import sys,os,math,zipfile
R='G:/BF2AbramsInterior';sys.path[:0]=[R+'/fleet/tools',R+'/tools'];os.chdir(R)
import bpy,numpy as np,bf2mesh,rig
from mathutils import Matrix
a=sys.argv[sys.argv.index('--')+1:];mesh,veh,out,scale,want=a[0],a[1],a[2],float(a[3]),a[4:]
elev=0.;turn=0.
for w in list(want):
    if w.startswith('elev='): elev=float(w[5:]);want.remove(w)
    if w.startswith('turn='): turn=float(w[5:]);want.remove(w)
OV={}
if mesh!='stock':
    c=os.path.dirname(os.path.dirname(mesh));rig.OVERRIDE[veh]=c
else: mesh=rig.folder(veh)+'/meshes/%s.bundledmesh'%veh
bpy.ops.wm.read_factory_settings(use_empty=True)
m=bf2mesh.BundledMesh.load(mesh);F=np.frombuffer(bytes(m.verts),'<f4').reshape(m.vnum,-1);B=np.frombuffer(bytes(m.verts),'u1').reshape(m.vnum,-1);io=m.attr(2)[0];uo=m.attr(5)[0]//4;u2=m.attr(261);u2=u2[0]//4 if u2 else None
O=rig.pose(veh,elev,turn);Z={}
def tex(p):
    q=p.replace('\\','/').lower().lstrip('/');d=R+'/fleet/tex/'+q.replace('/','__')
    
    if 'crew_screen' in q: return R+'/screen/out/'+q.split('/')[-1]
    loc=mesh.replace('\\','/').rsplit('/meshes/',1)[0]+'/textures/'+q.split('/')[-1]
    if os.path.exists(loc) and 'stock' not in loc: return loc
    if not os.path.exists(d):
        for mod in ('bf2','xpack'):
            for arc,pre in (('Objects_client.zip','objects/'),('Common_client.zip','common/'),('Booster_client.zip','objects/')):
                f='G:/Battlefield 2/mods/%s/%s'%(mod,arc)
                if not os.path.exists(f): continue
                if f not in Z: z=zipfile.ZipFile(f);Z[f]=(z,{n.lower():n for n in z.namelist()})
                z,n=Z[f];k=q[len(pre):] if q.startswith(pre) else q
                if k in n: open(d,'wb').write(z.read(n[k]));return d
        import glob
        h=glob.glob(R+'/fleet/tex/*__'+q.split('/')[-1])
        if h: return h[0]
        print('NO TEXTURE',p);return None
    return d
for ti,t in enumerate(m.geoms[0][0].mats):
    v=slice(t.vstart,t.vstart+t.vnum);P=F[v,:3].astype(float).copy();q=B[v,io]
    for k in set(q.tolist()):
        s=q==k;P[s]=P[s]@O[k][1].T+O[k][0] if k in O else P[s]
    I=np.array(m.indices[t.istart:t.istart+t.inum]).reshape(-1,3)[:,::-1]
    me=bpy.data.meshes.new('t%d'%ti);me.from_pydata(P[:,[0,2,1]].tolist(),[],I.tolist());uv=me.uv_layers.new(name='u');w=F[v,uo:uo+2][I.reshape(-1)].copy()
    mp=[x for x in t.maps];cock='ockpit' in t.technique
    if 'AnimatedUV' in t.technique and u2: w=w+F[v,u2:u2+2][I.reshape(-1)]
    w[:,1]=1-w[:,1];uv.data.foreach_set('uv',w.reshape(-1).astype('f'))
    mat=bpy.data.materials.new('m');mat.use_nodes=True;nt=mat.node_tree;nt.nodes.clear();N,L=nt.nodes,nt.links;g=N.new('ShaderNodeNewGeometry');em=N.new('ShaderNodeEmission');tr=N.new('ShaderNodeBsdfTransparent');mx=N.new('ShaderNodeMixShader')
    f=tex(mp[0])
    print('mat',ti,t.technique,'a%d'%t.alphamode,mp,'tris',t.inum//3)
    if f:
        x=N.new('ShaderNodeTexImage');x.image=bpy.data.images.load(f);x.image.colorspace_settings.name='Non-Color';x.image.alpha_mode='CHANNEL_PACKED';L.new(x.outputs[0],em.inputs[0])
    d=N.new('ShaderNodeVectorMath');d.operation='DOT_PRODUCT';L.new(g.outputs['Normal'],d.inputs[0]);d.inputs[1].default_value=(0,0,1) if cock or 'NoHemi' in t.technique else (.3,-.4,.86)
    cl=N.new('ShaderNodeMath');cl.operation='MAXIMUM';cl.inputs[1].default_value=0;L.new(d.outputs['Value'],cl.inputs[0]);c=N.new('ShaderNodeMath');c.operation='MULTIPLY_ADD';c.inputs[1].default_value,c.inputs[2].default_value=(.25,.88) if cock or 'NoHemi' in t.technique else (.85,.5);L.new(cl.outputs[0],c.inputs[0]);L.new(c.outputs[0],em.inputs[1])
    fac=N.new('ShaderNodeMath');fac.operation='MAXIMUM';L.new(g.outputs['Backfacing'],fac.inputs[0]);fac.inputs[1].default_value=0
    if t.alphamode and f:
        iv=N.new('ShaderNodeMath');iv.operation='SUBTRACT';iv.inputs[0].default_value=1;L.new(x.outputs[1],iv.inputs[1]);L.new(iv.outputs[0],fac.inputs[1])
    L.new(fac.outputs[0],mx.inputs[0]);L.new(em.outputs[0],mx.inputs[1]);L.new(tr.outputs[0],mx.inputs[2]);L.new(mx.outputs[0],N.new('ShaderNodeOutputMaterial').inputs[0]);me.materials.append(mat);o=bpy.data.objects.new('t%d'%ti,me);bpy.context.scene.collection.objects.link(o)
lo=min(rig_p[0][1] for rig_p in O.values());bpy.ops.mesh.primitive_plane_add(size=3000,location=(0,0,-1.25));g=bpy.context.object;mat=bpy.data.materials.new('g');mat.use_nodes=True;nt=mat.node_tree;nt.nodes.clear();e=nt.nodes.new('ShaderNodeEmission');n=nt.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=.35;n.inputs['Detail'].default_value=8
tc=nt.nodes.new('ShaderNodeNewGeometry');r=nt.nodes.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=(.55,.47,.36,1);r.color_ramp.elements[1].color=(.70,.62,.50,1);nt.links.new(tc.outputs['Position'],n.inputs['Vector']);nt.links.new(n.outputs[0],r.inputs[0]);nt.links.new(r.outputs[0],e.inputs[0]);nt.links.new(e.outputs[0],nt.nodes.new('ShaderNodeOutputMaterial').inputs[0]);g.data.materials.append(mat)

if os.environ.get('SCENE'):
    import math as _m
    D_=300;W_=2*D_*_m.tan(_m.radians(43));me=bpy.data.meshes.new('b');hh=W_*.62;me.from_pydata([(-W_/2,D_,-hh*.42),(W_/2,D_,-hh*.42),(W_/2,D_,hh*.58),(-W_/2,D_,hh*.58)],[],[(0,1,2,3)]);uv=me.uv_layers.new();uv.data.foreach_set('uv',[0,0,1,0,1,1,0,1]);mt=bpy.data.materials.new('b');mt.use_nodes=True;nt=mt.node_tree;nt.nodes.clear();x=nt.nodes.new('ShaderNodeTexImage');x.image=bpy.data.images.load(os.environ['SCENE']);x.image.colorspace_settings.name='Non-Color';e=nt.nodes.new('ShaderNodeEmission');nt.links.new(x.outputs[0],e.inputs[0]);nt.links.new(e.outputs[0],nt.nodes.new('ShaderNodeOutputMaterial').inputs[0]);me.materials.append(mt);o=bpy.data.objects.new('b',me);bpy.context.scene.collection.objects.link(o);bpy.data.objects.remove(g)
s=bpy.context.scene;w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.70,.79,.88,1)
s.render.engine='CYCLES';s.cycles.samples=20;s.cycles.max_bounces=0;s.cycles.transparent_max_bounces=32;s.cycles.use_denoising=False;s.render.threads_mode='FIXED';s.render.threads=4;s.view_settings.view_transform='Raw';s.render.resolution_x,s.render.resolution_y=int(1600*scale),int(1000*scale)
C={c[0].lower():c for c in rig.campose(veh,elev,turn)};os.makedirs(out,exist_ok=True)
for v in want:
    cam=bpy.data.cameras.new('c');o=bpy.data.objects.new('c',cam);s.collection.objects.link(o);cam.clip_start=.02
    if ',' in v:
        z=v.split(',');p=np.array([float(x) for x in z[:3]]);yw,pt,fv=map(float,z[3:6]);nm=z[6] if len(z)>6 else 'free';M=rig.euler(yw,-pt,0)
    else: nm=v;_,p,M=C[v.lower()];fv=92
    f_,u_,r_=M@[0,0,1],M@[0,1,0],M@[1,0,0];sw=lambda a:(a[0],a[2],a[1])
    o.matrix_world=Matrix((( sw(r_)[0],sw(u_)[0],-sw(f_)[0],p[0]),(sw(r_)[1],sw(u_)[1],-sw(f_)[1],p[2]),(sw(r_)[2],sw(u_)[2],-sw(f_)[2],p[1]),(0,0,0,1)))
    cam.angle=math.radians(fv);s.camera=o;s.render.filepath='%s/%s.png'%(os.path.abspath(out).replace('\\','/'),nm);bpy.ops.render.render(write_still=True)
