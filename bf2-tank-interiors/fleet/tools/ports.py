"""Size of the clear opening in each of DICE's sight frames, looking straight through (BF2 axes, relative to the pitching part)."""
import sys;sys.path[:0]=['G:/BF2AbramsInterior/tools'];import numpy as np,bf2mesh as b,rig,json
HUD=dict(rutnk_t90=(4,(4,5)),tnk_type98=(2,(2,3)),usapc_lav25=(6,(6,7)),apc_btr90=(6,(6,7)),aav_tunguska=(9,(9,10,11)),aav_type95=(10,(10,)),usaav_m6=(7,(7,8)),xpak_bmp3=(3,(3,)))
def hud(v):
    """[(material, verts Nx14 floats, raw bytes, tri idx)] of DICE's sight frame, posed relative to its pitching part"""
    sp,ps=HUD[v];O=rig.parts(v);m=b.BundledMesh.load(rig._f(v)+'/meshes/%s.bundledmesh'%v);F=np.frombuffer(bytes(m.verts),'<f4').reshape(m.vnum,-1);B=np.frombuffer(bytes(m.verts),'u1').reshape(m.vnum,-1);io=m.attr(2)[0];out=[]
    for t in m.geoms[0][0].mats:
        if not any(x in t.maps[0].lower() for x in ('blur_cockpit','hud_c','cockpit_c')): continue
        I=np.array(m.indices[t.istart:t.istart+t.inum]).reshape(-1,3)+t.vstart;I=I[np.isin(B[I[:,0],io],ps)]
        if not len(I): continue
        u,inv=np.unique(I,return_inverse=True);f=F[u].copy();by=B[u].copy()
        for q in ps:
            s=by[:,io]==q;f[s,:3]=f[s,:3]+(O[q][0]-O[sp][0])
        out.append((t,f,by,inv.reshape(-1,3)))
    return out
def opening(H):
    P=np.concatenate([f[I][:,:,:3] for t,f,_,I in H if t.alphamode==0]).astype(float);A=P[:,:,:2];n=np.abs((A[:,1,0]-A[:,0,0])*(A[:,2,1]-A[:,0,1])-(A[:,1,1]-A[:,0,1])*(A[:,2,0]-A[:,0,0]));A=A[n>1e-9]
    xs=np.arange(A[:,:,0].min(),A[:,:,0].max(),.004);ys=np.arange(A[:,:,1].min(),A[:,:,1].max(),.004);X,Y=np.meshgrid(xs,ys);free=np.ones(X.shape,bool)
    for a,c,d in A:
        s=lambda p,q:(q[0]-p[0])*(Y-p[1])-(q[1]-p[1])*(X-p[0]);u,v,w=s(a,c),s(c,d),s(d,a);free&=~(((u>=0)&(v>=0)&(w>=0))|((u<=0)&(v<=0)&(w<=0)))
    L=np.zeros(X.shape,int);best=(0,None)                      # biggest connected hole
    from collections import deque
    k=0
    for i0,j0 in zip(*np.nonzero(free)):
        if L[i0,j0]: continue
        k+=1;q=deque([(i0,j0)]);L[i0,j0]=k;n=0
        while q:
            i,j=q.popleft();n+=1
            for a,c in((i+1,j),(i-1,j),(i,j+1),(i,j-1)):
                if 0<=a<free.shape[0] and 0<=c<free.shape[1] and free[a,c] and not L[a,c]: L[a,c]=k;q.append((a,c))
        if n>best[0]: best=(n,k)
    i,j=np.nonzero(L==best[1]);return xs[j.min()],xs[j.max()],ys[i.min()],ys[i.max()],P.min((0,1)),P.max((0,1))
if __name__=='__main__':
    for v in HUD:
        H=hud(v);x0,x1,y0,y1,lo,hi=opening(H);print('%-13s opening x %.3f..%.3f y %.3f..%.3f  %.2f:1 | frame %s %s | %s'%(v,x0,x1,y0,y1,(x1-x0)/(y1-y0),lo.round(3),hi.round(3),[(t.technique,t.alphamode,t.maps[0].split('/')[-1],len(I)) for t,f,_,I in H]),'cam',(rig.cams(v)[0][1]-rig.parts(v)[HUD[v][0]][0]).round(3))
