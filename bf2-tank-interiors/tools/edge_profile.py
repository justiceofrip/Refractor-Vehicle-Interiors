"""How dark a texture gets towards the hard edges of its mesh: brightness at distance d from an edge / brightness deep inside the plate."""
import sys;sys.path.insert(0,'tools')
import numpy as np,bf2mesh as b
from PIL import Image
DS=[.004,.008,.015,.025,.04,.06,.09]
def profile(mesh,geom,want,dds,n=6000,seed=1):
    m=b.BundledMesh.load(mesh);F=np.frombuffer(bytes(m.verts),'<f4').reshape(m.vnum,-1);po,uo=m.attr(0)[0]//4,m.attr(5)[0]//4
    im=np.asarray(Image.open(dds).convert('RGB'),'f4')@np.array([.3,.59,.11],'f4');H,W=im.shape;T=[]
    for t in m.geoms[geom][0].mats:
        if want in ' '.join(t.maps).lower(): T.append(np.array(m.indices[t.istart:t.istart+t.inum]).reshape(-1,3)+t.vstart)
    T=np.concatenate(T);P=F[:,po:po+3][T].astype('f8');U=F[:,uo:uo+2][T].astype('f8')
    N=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);A=np.linalg.norm(N,axis=1);ok=A>1e-8;P,U,N,A=P[ok],U[ok],N[ok],A[ok];N/=A[:,None]
    E={}
    for f in range(len(P)):
        for i in range(3):
            k=tuple(sorted((tuple(np.round(P[f,i],3)),tuple(np.round(P[f,(i+1)%3],3)))));E.setdefault(k,[]).append((f,i))
    rng=np.random.default_rng(seed);R={d:[] for d in DS};L=[]
    for k,v in E.items():
        if len(v)==2 and N[v[0][0]]@N[v[1][0]]>.9: continue
        for f,i in v: L.append((f,i))
    for j in rng.choice(len(L),min(n,len(L)),replace=False):
        f,i=L[j];a,c,o=P[f,i],P[f,(i+1)%3],P[f,(i+2)%3];e=c-a;l=np.linalg.norm(e);h=2*(A[f]/2)/l
        if l<.08 or h<.14: continue
        iw=np.cross(N[f],e/l);iw*=np.sign((o-a)@iw);B=np.linalg.lstsq(np.c_[e,o-a],np.eye(3),rcond=None)[0]
        def s(t,d):
            q=B@(e*t+iw*d);
            if q.min()<0 or q.sum()>1: return None
            uv=U[f,i]*(1-q.sum())+U[f,(i+1)%3]*q[0]+U[f,(i+2)%3]*q[1];return im[int(uv[1]*H)%H,int(uv[0]*W)%W]
        for t in (.3,.4,.5,.6,.7):
            ref=[x for x in (s(t,.11),s(t,.125),s(t,.10)) if x is not None]
            if len(ref)<2 or np.mean(ref)<12: continue
            for d in DS:
                x=s(t,d)
                if x is not None: R[d].append(x/np.mean(ref))
    return [round(float(np.median(R[d])),2) if len(R[d])>30 else None for d in DS],[round(float(np.mean(np.array(R[d])<.6)),2) if len(R[d])>30 else None for d in DS],len(R[DS[2]])
if __name__=='__main__':
    V='stock/vehicles/';print('distance m',DS)
    for n,a in {'DICE AH-1Z cockpit':(V+'air/ahe_ah1z/meshes/ahe_ah1z.bundledmesh',0,'cockpit_c',V+'air/ahe_ah1z/textures/ahe_ah1z_cockpit_c.dds'),
        'DICE UH-60 cockpit':(V+'air/usthe_uh60/meshes/usthe_uh60.bundledmesh',0,'cockpit_c',V+'air/usthe_uh60/textures/usthe_uh60_cockpit_c.dds'),
        'DICE F-35B cockpit':(V+'air/air_f35b/meshes/air_f35b.bundledmesh',0,'cockpit_c',V+'air/air_f35b/textures/f35b_cockpit_c.dds'),
        'MY Abrams':('build/mod/vehicles/land/ustnk_m1a2/meshes/ustnk_m1a2.bundledmesh',0,'m1a2_interior','textures/m1a2_interior_c.dds')}.items():
        try: m,f,c=profile(*a);print('%-20s median %s\n%20s under60%% %s  n=%d'%(n,m,'',f,c))
        except Exception as e: print(n,repr(e))
