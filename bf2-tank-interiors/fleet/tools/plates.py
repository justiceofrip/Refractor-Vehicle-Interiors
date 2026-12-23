"""What DICE's own first-person hull puts inside the crew space of each vehicle (BF2 axes): up/down facing triangles per part, by height."""
import sys;sys.path[:0]=['G:/BF2AbramsInterior/tools','G:/BF2AbramsInterior/fleet/tools'];import numpy as np,bf2mesh as b,rig,ports
for v in sys.argv[1:]:
    m=b.BundledMesh.load(rig._f(v)+'/meshes/%s.bundledmesh'%v);F=np.frombuffer(bytes(m.verts),'<f4').reshape(m.vnum,-1);B=np.frombuffer(bytes(m.verts),'u1').reshape(m.vnum,-1);O=rig.parts(v);H=ports.HUD.get(v,(0,()))[1];print('==',v)
    for t in m.geoms[0][0].mats:
        I=np.array(m.indices[t.istart:t.istart+t.inum]).reshape(-1,3)[:,::-1]+t.vstart;q=B[I[:,0],m.attr(2)[0]];P=F[I,:3].astype(float)
        for k in sorted(set(q.tolist())):
            if k in H: continue
            s=q==k;X=P[s]@O[k][1].T+O[k][0] if k in O else P[s];n=np.cross(X[:,1]-X[:,0],X[:,2]-X[:,0]);A=np.linalg.norm(n,axis=1)/2;u=-n[:,1]/np.maximum(2*A,1e-9)
            print('  %-28s part %d %5d tris  lo %s hi %s'%(t.maps[0].split('/')[-1],k,s.sum(),X.min((0,1)).round(2),X.max((0,1)).round(2)))
            big=np.argsort(-A)[:6];print('     biggest:',[('%.2fm2'%A[i],'n%+.1f'%u[i],X[i].mean(0).round(2).tolist()) for i in big if A[i]>.12])
