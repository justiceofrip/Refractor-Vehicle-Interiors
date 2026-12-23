"""Leak check on the finished file: from several head positions, every ray must end on the pod's front faces unless it goes into one of the three screens.
blender -b --factory-startup -P tools/holes.py"""
import sys;sys.path.insert(0,'G:/BF2142WalkerCockpit/tools');import os;os.chdir('G:/BF2142WalkerCockpit')
from scene import *
import bf2mesh
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from collections import Counter
m=bf2mesh.BundledMesh.load('build/mod/vehicles/us_heavy_mech/meshes/us_heavy_mech.bundledmesh');f=np.frombuffer(bytes(m.verts),'<f4').reshape(m.vnum,-1);t=m.geoms[0][0].mats[1]
P=f[t.vstart:t.vstart+t.vnum,:3][:,[0,2,1]].astype(float);I=np.array(m.indices[t.istart:t.istart+t.inum]).reshape(-1,3)[:,::-1];bvh=BVHTree.FromPolygons([Vector(p) for p in P],I.tolist())
M=model;gv=[];gf=[]                                                        # the only ways out: the three screens
for _,vs,_,_ in M.glass: gf.append(list(range(len(gv),len(gv)+len(vs))));gv+=[Vector(p) for p in vs]
rt=BVHTree.FromPolygons(gv,gf)
seats=dict(eye=(0,0,1.25),left=(-.28,.05,1.25),right=(.28,.05,1.25),forward=(0,.35,1.28),low=(0,.15,1.0),high=(0,.05,1.60),back=(.10,-.10,1.45),backl=(-.42,-.45,1.4),backr=(.42,-.45,1.4));n=40000;tot=0;D=[]
for i in range(n):
    z=1-2*(i+.5)/n;p=math.pi*(1+5**.5)*i;r=math.sqrt(1-z*z);D.append(Vector((math.cos(p)*r,math.sin(p)*r,z)))
for name,o0 in seats.items():
    C=Counter();o0=Vector(o0);win=0;bad=0
    for d in D:
        o=o0.copy();ok=False
        for _ in range(30):
            loc,nr,ix,_d=bvh.ray_cast(o,d)
            if loc is None: break
            if nr.dot(d)<0: ok=True;break
            o=loc+d*2e-4
        if ok: continue
        if rt.ray_cast(o0,d)[0] is not None: win+=1;continue
        bad+=1;p=o0+d*.8;C[tuple(round(x,1) for x in p)]+=1
    tot+=bad;print('from %s: %.0f%% of the view is screen, %d leaks'%(name,100*win/n,bad),C.most_common(8))
print('RESULT leaks',tot,'of',n*len(seats))
