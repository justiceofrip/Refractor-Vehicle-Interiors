"""Cabin pieces that can only be seen through the glass (backs of the gun cover and the like): found by rays, saved to before/VEH.trim.npy for screen_mesh.py."""
import sys,numpy as np; V_=sys.argv[1:]; sys.argv=sys.argv[:1]; exec(open('G:/BF2AbramsInterior/screen/screen_mesh.py',encoding='utf8').read().split("if __name__")[0])
def first(o,D,T):
    """index of the first triangle each ray meets (front faces only: clockwise as the game culls), -1 none"""
    e1,e2=T[:,1]-T[:,0],T[:,2]-T[:,0]; N=np.cross(e1,e2); s=o-T[:,0]; q=np.cross(s,e1); tn=(e2*q).sum(1); out=np.full(len(D),-1)
    for i in range(0,len(D),64):
        d=D[i:i+64]; det=-(d@N.T); ok=det>1e-10; p=np.cross(d[:,None],e2[None]); u=(p*s[None]).sum(2)/np.where(ok,det,1); w=(d@q.T)/np.where(ok,det,1); t=tn[None]/np.where(ok,det,1); h=ok&(u>=0)&(w>=0)&(u+w<=1)&(t>.01); t=np.where(h,t,9e9); j=t.argmin(1); out[i:i+64]=np.where(t[np.arange(len(d)),j]<9e8,j,-1)
    return out
for v in V_ or PART:
    rig.OVERRIDE[v]=folder(v); rig.load.cache_clear(); m=b.BundledMesh.load(meshfile(v)); F=np.frombuffer(bytes(m.verts),'<f4').reshape(m.vnum,-1); B=np.frombuffer(bytes(m.verts),'u1').reshape(m.vnum,-1); io=m.attr(2)[0]; k=PART[v]; O=rig.parts(v); T=[];C=[];S=[];ID=[]
    for t in m.geoms[0][0].mats:
        if t.alphamode==1: continue
        I=np.array(m.indices[t.istart:t.istart+t.inum]).reshape(-1,3)+t.vstart; q=B[I[:,0],io]; X=F[I][:,:,:3].astype(float)
        for j in np.unique(q):
            w=q==j
            if j in O: X[w]=(X[w]@O[j][1].T+O[j][0]-O[k][0])@O[k][1]
        T.append(X); C.append(np.full(len(I),t.technique=='Cockpit')); S.append(q==k); ID.append(t.istart+3*np.arange(len(I)))
    T,C,S,ID=map(np.concatenate,(T,C,S,ID)); near=np.linalg.norm(T.mean(1),axis=1)<8; T,C,S,ID=T[near],C[near],S[near],ID[near]
    pr=[q for q in rig.resolve(v) if q[3]==k][0][7]; lim=[pr.get(x,['?'])[-1] for x in ('setminrotation','setmaxrotation')]; up,dn=(-float(lim[0].split('/')[1]),-float(lim[1].split('/')[1])) if '?' not in lim else (20,-10); up,dn=max(up,dn),min(up,dn)
    gx,gy=np.meshgrid(np.linspace(-IX+.003,IX-.003,28),np.linspace(-IY+.003,IY-.003,14)); G=np.stack([gx.ravel(),gy.ravel(),np.full(gx.size,ZG)],1)
    thru=np.zeros(len(T),int); cab=np.zeros(len(T),bool)
    for el in np.linspace(dn,up,5):
        a=np.radians(el); c,s=np.cos(a),np.sin(a); M=np.array([[1,0,0],[0,c,s],[0,-s,c]]); L_=T.copy(); L_[~S]=L_[~S]@M      # everything in the sight's axes
        r=L_-EYE; z=r[:,:,2]; g=(z.max(1)>.3)&(z.min(1)>-5); dz=ZG-EYE[2]; q=np.ones(len(T),bool)
        for ax,h in ((0,IX),(1,IY)):
            for sg in (1,-1): q&=((sg*r[:,:,ax]-sg*(-EYE[ax])*z/dz-h*z/dz)<0).any(1)      # not wholly outside this side of the cone
        n_=np.nonzero(g&q)[0]; f=first(EYE,G-EYE,L_[n_]); np.add.at(thru,n_[f[f>=0]],1)
    bad0=np.nonzero(C&~S&(thru>0))[0]; rng=np.random.default_rng(1); el=(up+dn)/2
    for h in (EYE,EYE+[0,0,-.25],EYE+[.15,.05,-.15],EYE+[-.15,-.1,-.15],EYE+[0,.1,-.5]):
        w=rng.dirichlet((1,1,1),(len(bad0),10)); P=np.einsum('nsk,nkc->nsc',w,T[bad0]).reshape(-1,3); d=P-h; own=np.repeat(bad0,10); z=(ZG-h[2])/np.where(d[:,2]>1e-6,d[:,2],1e-6); p=h+d*z[:,None]; out=~((d[:,2]>0)&(abs(p[:,0])<IX+.01)&(abs(p[:,1])<IY+.08))
        if out.any(): f=first(h,d[out],T); hit=own[out]==f; cab[own[out][hit]]=True
    bad=C&~S&(thru>0); go=bad&~cab&(np.hypot(T[:,:,1],T[:,:,2]).min(1)>.399)&(T[:,:,2].min(1)>.25); tot=5*len(G); print('%-12s cabin in picture %.1f%%, only seen there %.1f%% (%d of %d pieces), centres %s'%(v,100*thru[bad].sum()/tot,100*thru[go].sum()/tot,go.sum(),bad.sum(),T[bad].mean(1).round(2)[np.argsort(-thru[bad])][:4].tolist())); np.save(R+'screen/before/%s.trim.npy'%v,ID[go])
