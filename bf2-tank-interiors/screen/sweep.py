"""Does the screen run into anything as the gun pitches? Distance-free test: screen edges against the fixed cabin's triangles, and the other way round, at several elevations."""
import sys,numpy as np; sys.argv=sys.argv[:1]; exec(open('G:/BF2AbramsInterior/screen/screen_mesh.py',encoding='utf8').read().split("if __name__")[0])
def cut(A,B,T):                                            # segments A-B through triangles T (n,3,3): which triangles are hit
    e1,e2=T[:,1]-T[:,0],T[:,2]-T[:,0]; hit=np.zeros(len(T),bool); wh=[]
    for a,c in zip(A,B):
        d=c-a; p=np.cross(d,e2); det=(e1*p).sum(1); ok=abs(det)>1e-12; inv=np.where(ok,1/np.where(ok,det,1),0); s=a-T[:,0]; u=(s*p).sum(1)*inv; q=np.cross(s,e1); w=(q@d)*inv; t=(e2*q).sum(1)*inv; h=ok&(u>0)&(w>0)&(u+w<1)&(t>0)&(t<1); hit|=h
        if h.any(): wh.append(a+d*t[h][0])
    return hit,wh
for v in PART:
    rig.OVERRIDE[v]=folder(v); rig.load.cache_clear(); m=b.BundledMesh.load(meshfile(v)); F=np.frombuffer(bytes(m.verts),'<f4').reshape(m.vnum,-1); B=np.frombuffer(bytes(m.verts),'u1').reshape(m.vnum,-1); io=m.attr(2)[0]; k=PART[v]; c=[q for q in rig.resolve(v) if q[3]==k][0]; pr=c[7]; TI=[]; lim=[pr.get(x,['?'])[-1] for x in ('setminrotation','setmaxrotation')]
    up,dn=(-float(lim[0].split('/')[1]),-float(lim[1].split('/')[1])) if '?' not in lim else (20,-10)
    if up<dn: up,dn=dn,up
    O=rig.parts(v); S=np.concatenate([np.array([q[0][list(t)] for t in tris(q)]) for q in Q]); E0=np.concatenate([S,]); T=[]
    for t in m.geoms[0][0].mats:
        if 'crew_screen' in t.maps[0]: continue
        I=np.array(m.indices[t.istart:t.istart+t.inum]).reshape(-1,3)+t.vstart; q=B[I[:,0],io]; I=I[q!=k]; q=q[q!=k]
        for j in np.unique(q):
            if j in O: TI.append((t.technique,t.maps[0].split("/")[-1],int(j),int((q==j).sum()))); T.append((F[I[q==j]][:,:,:3]@O[j][1].T+O[j][0]-O[k][0])@O[k][1])
    G=np.concatenate([np.full(len(x),i) for i,x in enumerate(T)]); T=np.concatenate(T); K=np.linalg.norm(T.mean(1),axis=1)<2.5; G=G[K]; T=T[(np.linalg.norm(T.mean(1),axis=1)<2.5)]; bad={}
    for el in np.linspace(dn,up,9):
        a=np.radians(el); C,s=np.cos(a),np.sin(a); M=np.array([[1,0,0],[0,C,s],[0,-s,C]]); W=S@M.T; lo,hi=W.min((0,1)),W.max((0,1)); nm=((T.max(1)>lo)&(T.min(1)<hi)).all(1); near=T[nm]; gn=G[nm]
        if not len(near): continue
        h1=cut(W.reshape(-1,3),np.roll(W,-1,1).reshape(-1,3),near); h2=cut(near.reshape(-1,3),np.roll(near,-1,1).reshape(-1,3),W); w=h1[1]+h2[1]
        if w: bad[round(el)]=(len(w),np.min(w,0).round(3).tolist(),np.max(w,0).round(3).tolist(),[TI[i][:3] for i in set(gn[h1[0]])])
    print('%-12s pitch %.0f..%.0f'%(v,dn,up),'clear' if not bad else bad)
