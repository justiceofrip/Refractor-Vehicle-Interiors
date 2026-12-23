"""Leak check on the finished file. From every seat and gun angle, cast a dense grid of rays the way BF2 draws (back faces invisible).
Reports rays that reach the outside, or DICE's outer hull, anywhere except through the sight window and the cupola's vision blocks.
blender -b --factory-startup -P tools/holes.py"""
import sys; sys.path.insert(0,'G:/BF2AbramsInterior/tools')
from scene import *
import bf2mesh
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from collections import Counter
m=bf2mesh.BundledMesh.load(ROOT+'/build/mod/vehicles/land/ustnk_m1a2/meshes/ustnk_m1a2.bundledmesh')
f=np.frombuffer(bytes(m.verts),'<f4').reshape(m.vnum,-1); u=np.frombuffer(bytes(m.verts),'u1').reshape(m.vnum,-1); G=np.array([.0740,1.3175,2.1560])
eye=np.array([model.EYE[0],model.EYE[2],model.EYE[1]]); off=np.array([-.0857,.0208,-.0054]); H=model.HATCH
E0=model.EYE+model.CAM_BACK; vv=lambda *a: tuple(float(x) for x in a)
seats={'gunner':vv(*E0),'gunner in sight':vv(*(model.EYE+model.V(0,.12,0))),'gunner left':vv(*(E0+model.V(-.15,-.05,0))),'gunner right':vv(*(E0+model.V(.12,-.05,0))),'gunner low':vv(*(E0+model.V(0,-.2,-.25))),'gunner high':vv(*(E0+model.V(0,-.1,.15)))}
seats.update({k:tuple(VIEWS[k][0]) for k in ('commander','loader','breech','rack','driver')})
mats=m.geoms[0][0].mats; tot=0
D=[]; n=60000
for i in range(n):
    z=1-2*(i+.5)/n; p=math.pi*(1+5**.5)*i; r=math.sqrt(1-z*z); D.append(Vector((math.cos(p)*r,math.sin(p)*r,z)))
for elev in (0,20,-5):
    a=math.radians(elev); RX=np.array([[1,0,0],[0,math.cos(a),math.sin(a)],[0,-math.sin(a),math.cos(a)]]); V_,T_,own=[],[],[]; base=0
    for mi,t in enumerate(mats):
        P=f[t.vstart:t.vstart+t.vnum,:3].astype(float).copy(); q=u[t.vstart:t.vstart+t.vnum,24]
        for k in range(6):
            s=q==k
            if k==1: P[s]+=[0,.8270,.1737]
            elif k==3: P[s]=P[s]@RX.T+eye
            elif k==4: P[s]=P[s]@RX.T+G
            elif k==5: P[s]=(P[s]+off)@RX.T+G
        I=np.array(m.indices[t.istart:t.istart+t.inum]).reshape(-1,3)[:,::-1]; V_+=[Vector(p) for p in P[:,[0,2,1]]]; T_+=(I+base).tolist(); own+=[mi]*len(I); base+=len(P)
    bvh=BVHTree.FromPolygons(V_,T_)
    for name,o0 in seats.items():
        if elev and name in ('driver','rack'): continue
        o0=Vector(o0); C=Counter()
        for d in D:
            o=o0.copy(); hit=None
            for _ in range(20):
                loc,nr,ix,_d=bvh.ray_cast(o,d)
                if loc is None: hit=('outside',None); break
                if nr.dot(d)<0: hit=('hull',loc) if own[ix]==0 else None; break
                o=loc+d*2e-4
            if not hit: continue
            # legitimate: through the sight's aperture, or out of a vision block
            ok=False; rel=o0-Vector(vv(*model.EYE))
            if d.y>.05:
                t_=(model.EYE[1]+.40-o0.y)/d.y; p=o0+d*t_
                ok=abs(p.x-model.EYE[0])<.262 and -.21<p.z-model.EYE[2]<.32
            if d.z>-.05 and not ok:
                hx,hy=H[0],H[1]; b_=(o0.x-hx)*d.x+(o0.y-hy)*d.y; a_=d.x**2+d.y**2; c_=(o0.x-hx)**2+(o0.y-hy)**2-.33**2; q_=b_*b_-a_*c_
                if a_>1e-9 and q_>0:
                    t_=(-b_+math.sqrt(q_))/a_; z=o0.z+d.z*t_; ok=1.74<z<1.85
            if ok: continue
            # where does the ray leave the crew space? walls at |x| 1.13, ring z .85, front 1.5, back
            t_=min([x for x in ((1.10-o0.x)/d.x if d.x>0 else (-1.10-o0.x)/d.x if d.x<0 else 9,(.85-o0.z)/d.z if d.z<0 and o0.z>.9 else (.80-o0.z)/d.z if d.z>0 and o0.z<.8 else (1.69-o0.z)/d.z if d.z>0 else 9) if x>0])
            if '--trace' in sys.argv and not elev or elev==20 and '--trace' in sys.argv and name=='breech':
                L_=[]; o=o0.copy()
                for _ in range(20):
                    loc,nr,ix,_d=bvh.ray_cast(o,d)
                    if loc is None or nr.dot(d)<0: break
                    L_.append([round(x,3) for x in loc]+['r%.3f'%math.hypot(loc.x-H[0],loc.y-H[1])]); o=loc+d*2e-4
                at=[(zz,'r%.3f'%math.hypot(o0.x+d.x*(zz-o0.z)/d.z-H[0],o0.y+d.y*(zz-o0.z)/d.z-H[1])) for zz in (1.69,1.72,1.755,1.835,1.875)] if d.z>.02 else ''
                print('TRACE',name,[round(x,2) for x in d],'crosses back faces',L_,at)
            p=o0+d*t_; C[(hit[0],round(p.x,1),round(p.y,1),round(p.z,2))]+=1
        c=sum(C.values()); tot+=c
        if c: print('HOLE elev %d %s: %d of %d'%(elev,name,c,n),C.most_common(9))
print('RESULT holes',tot)
