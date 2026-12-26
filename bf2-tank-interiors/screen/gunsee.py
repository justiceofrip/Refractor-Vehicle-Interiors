"""Can a VR player see the cut-off back end of the gun (or into it) through the sight? blender -b -P gunsee.py -- VEH...  Heads moved round the seat, several elevations."""
import sys; exec(open('G:/BF2AbramsInterior/screen/screen_mesh.py',encoding='utf8').read().split("if __name__")[0])
from mathutils.bvhtree import BVHTree; from mathutils import Vector
H=[np.array(h) for h in [(x,y,z) for x in (-.25,-.12,0,.12,.25) for y in (-.1,0,.12) for z in (-.25,0,.15)]]
wx,wy=np.meshgrid(np.linspace(-.218,.218,26),np.linspace(-.102,.102,11)); W=np.c_[wx.ravel(),wy.ravel(),np.full(wx.size,.3535)]
def run(v):
    rig.OVERRIDE[v]=folder(v); m=b.BundledMesh.load(meshfile(v)); raw=np.frombuffer(bytes(m.verts),'u1').reshape(m.vnum,-1); F=np.frombuffer(bytes(m.verts),'<f4').reshape(m.vnum,-1); io=m.attr(2)[0]; S=PART[v]; tot={}; per={}; worst=None; n=0
    for el in (-4,3,10,18):
        try: O=rig.pose(v,el,0.)
        except TypeError: O=rig.pose(v,el)
        T=[];K=[];C=[]
        for t in m.geoms[0][0].mats:
            if t.alphamode==1: continue
            I=np.array(m.indices[t.istart:t.istart+t.inum],int).reshape(-1,3)+t.vstart; q=raw[I[:,0],io]; X=F[I,:3].astype(float); N=F[I,3:6].mean(1).astype(float)
            for k in np.unique(q): w=q==k; X[w]=X[w]@O[k][1].T+O[k][0]; N[w]=N[w]@O[k][1].T
            c=np.cross(X[:,1]-X[:,0],X[:,2]-X[:,0]); T.append(X); K+=[int(k) for k in q]; C.append((np.where(((c*N).sum(1)<0)[:,None],-c,c)))
        T=np.concatenate(T); C=np.concatenate(C); K=np.array(K); cab=np.concatenate([np.full(t.inum//3,any(w in t.maps[0].lower() for w in ('interior','sight_c','crew_screen'))) for t in m.geoms[0][0].mats if t.alphamode!=1]); L=np.linalg.norm(C,axis=1)+1e-12; ok=L>1e-9; T,C,K,cab=T[ok],C[ok]/L[ok][:,None],K[ok],cab[ok]
        tr=BVHTree.FromPolygons([tuple(p) for p in T.reshape(-1,3)],[(i,i+1,i+2) for i in range(0,len(T)*3,3)]); P=O[S]; win=W@P[1].T+P[0]; gun=~cab&(K>1)&(K!=S); ax=P[1]@np.array([0,0,1.]); lo={int(k):(T[(K==k)&~cab].reshape(-1,3)@ax).min() for k in np.unique(K[gun])}
        for h in H:
            e=(EYE+h)+P[0]
            for p in win:
                d=p-e; d/=np.linalg.norm(d); x=Vector(e); dv=Vector(d); hollow=None; n+=1
                for _ in range(40):
                    g,_n,i,_l=tr.ray_cast(x,dv)
                    if g is None: break
                    if C[i]@d<0:
                        if gun[i] and C[i]@ax<-.8 and np.array(g)@ax<lo[int(K[i])]+.06: per[(el,*h.tolist())]=per.get((el,*h.tolist()),0)+1; tot[('back end',O[K[i]][2] if len(O[K[i]])>2 else K[i])]=tot.get(('back end',O[K[i]][2] if len(O[K[i]])>2 else K[i]),0)+1; worst=worst or (el,h.tolist())
                        break
                    if gun[i] and hollow is None: hollow=K[i]
                    elif gun[i]: pass
                    x=g+dv*1e-4
                else: g=None
                if hollow is not None: tot[('hollow',int(hollow))]=tot.get(('hollow',int(hollow)),0)+1
    print('SEE %-12s'%v,{'%s %s'%k:'%.2f%%'%(100*c/n) for k,c in tot.items()},'worst heads',sorted(((round(100*c/len(W),1),k) for k,c in per.items()),reverse=True)[:3],'heads hit',len(per),flush=True)
for v in sys.argv[sys.argv.index('--')+1:]: run(v)
