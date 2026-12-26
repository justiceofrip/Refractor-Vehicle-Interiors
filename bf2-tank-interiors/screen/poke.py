"""Does the gun or the hull deck show anywhere in the cabin except through the picture? blender -b -P poke.py -- VEH   compares with the 0.3.3 pieces by looking from the seat, all elevations and turns."""
import sys; exec(open('G:/BF2AbramsInterior/screen/screen_mesh.py',encoding='utf8').read().split("if __name__")[0])
from mathutils.bvhtree import BVHTree; from mathutils import Vector
v=sys.argv[sys.argv.index('--')+1]; rig.OVERRIDE[v]=folder(v); n=6000;k=np.arange(n)+.5;ph=np.arccos(1-2*k/n);th=np.pi*(1+5**.5)*k; D=np.c_[np.cos(th)*np.sin(ph),np.cos(ph),np.sin(th)*np.sin(ph)]
def load(path):
    m=b.BundledMesh.load(path); raw=np.frombuffer(bytes(m.verts),'u1').reshape(m.vnum,-1); F=np.frombuffer(bytes(m.verts),'<f4').reshape(m.vnum,-1); io=m.attr(2)[0]; X=[];N=[];K=[];c=[]
    for t in m.geoms[0][0].mats:
        if t.alphamode==1: continue
        I=np.array(m.indices[t.istart:t.istart+t.inum],int).reshape(-1,3)+t.vstart; X.append(F[I,:3].astype(float)); N.append(F[I,3:6].mean(1).astype(float)); K+=raw[I[:,0],io].tolist(); c+=[any(w in t.maps[0].lower() for w in ('interior','sight_c','crew_screen'))]*len(I)
    return np.concatenate(X),np.concatenate(N),np.array(K),np.array(c)
res={}
for name,p in (('old',R+'screen/before/%s.bundledmesh'%v),('new',meshfile(v))):
    X0,N0,K,cab=load(p); tot=0; w={}
    for el in (-4,0,9,18):
        for tn in (0,45,90,180,270):
            O=rig.pose(v,el,float(tn)); X=X0.copy();N=N0.copy()
            for q in np.unique(K): s=K==q; X[s]=X[s]@O[q][1].T+O[q][0]; N[s]=N[s]@O[q][1].T
            c=np.cross(X[:,1]-X[:,0],X[:,2]-X[:,0]); C=np.where(((c*N).sum(1)<0)[:,None],-c,c); tr=BVHTree.FromPolygons([tuple(a) for a in X.reshape(-1,3)],[(i,i+1,i+2) for i in range(0,len(X)*3,3)]); S=O[PART[v]]
            for h in ((0,0,0),(.2,.1,-.1),(-.2,.1,-.2)):
                for d in D:
                    if d[2]>0:
                        a=np.array(h)+EYE; q=a+d*(.3535-a[2])/d[2]
                        if abs(q[0])<IX+.03 and abs(q[1])<IY+.03: continue
                    dw=S[1]@d; x=Vector(S[1]@(EYE+np.array(h))+S[0]); dv=Vector(dw)
                    for _ in range(40):
                        g,_n,i,_l=tr.ray_cast(x,dv)
                        if g is None: break
                        if C[i]@dw<0:
                            if not cab[i] and K[i] in (0,3): tot+=1; w[(el,tn,int(K[i]))]=w.get((el,tn,int(K[i])),0)+1
                            break
                        x=g+dv*1e-4
    res[name]=tot; print('POKE',v,name,tot,'of',n*60,sorted(w.items(),key=lambda k:-k[1])[:4],flush=True)
