"""Leopard: leftover outside turret pieces that float in the gunner's view, from any lean. Saved to before/ff_l2a6m.chips.npy for screen_mesh.py; counts new gaps in the cabin."""
import sys, math; exec(open('G:/BF2AbramsInterior/screen/screen_mesh.py',encoding='utf8').read().split("if __name__")[0])
from mathutils.bvhtree import BVHTree; from mathutils import Vector
v='ff_l2a6m'; rig.OVERRIDE[v]=folder(v); m=b.BundledMesh.load(meshfile(v)); raw=np.frombuffer(bytes(m.verts),'u1').reshape(m.vnum,-1); F=np.frombuffer(bytes(m.verts),'<f4').reshape(m.vnum,-1); io=m.attr(2)[0]; O=rig.parts(v); T=[];K=[];cab=[];C=[];AT=[]
for t in m.geoms[0][0].mats:
    if t.alphamode==1: continue
    I=np.array(m.indices[t.istart:t.istart+t.inum],int).reshape(-1,3)+t.vstart; q=raw[I[:,0],io]; X=F[I,:3].astype(float); N=F[I,3:6].mean(1).astype(float)
    for k in np.unique(q): w=q==k; X[w]=X[w]@O[k][1].T+O[k][0]; N[w]=N[w]@O[k][1].T
    c=np.cross(X[:,1]-X[:,0],X[:,2]-X[:,0]); AT+=[t.istart+3*j for j in range(len(q))]; T.append(X); K+=q.tolist(); cab+=['ockpit' in t.technique]*len(q); C.append(np.where(((c*N).sum(1)<0)[:,None],-c,c))
T=np.concatenate(T);C=np.concatenate(C);K=np.array(K);cab=np.array(cab); chip=~cab&np.isin(K,(1,2)); print('CHIPS',chip.sum(),{int(k):int((~cab&(K==k)).sum()) for k in np.unique(K[~cab])})

e0=O[PART[v]][0]+EYE; heads=[np.array((x,y,z)) for x in (-.3,-.15,0,.15,.3) for y in (-.12,0,.12) for z in (-.3,0,.15)]
wx,wy=np.meshgrid(np.linspace(-.222,.222,60),np.linspace(-.106,.106,28)); W=np.c_[wx.ravel(),wy.ravel(),np.full(wx.size,.4785)]
n=2500;k=np.arange(n)+.5;ph=np.arccos(1-2*k/n);th=np.pi*(1+5**.5)*k; D=np.c_[np.cos(th)*np.sin(ph),np.cos(ph),np.sin(th)*np.sin(ph)]
def tree(w): ix=np.nonzero(w)[0]; return ix,BVHTree.FromPolygons([tuple(p) for p in T[ix].reshape(-1,3)],[(i,i+1,i+2) for i in range(0,len(ix)*3,3)])
def first(ix,tr,e,d):
    x=Vector(e);dv=Vector(d)
    for _ in range(60):
        g,_n,i,_l=tr.ray_cast(x,dv)
        if g is None: return -1
        if C[ix[i]]@d<0: return ix[i]
        x=g+dv*1e-4
    return -1
def inwin(h,d):
    if d[2]<=0: return False
    p=h+d*(.4785-h[2])/d[2]; return abs(p[0])<IX+.03 and abs(p[1])<IY+.03
gone=np.zeros(len(T),bool); base=None
for rnd in range(6):
    ix,tr=tree(~gone); hit=set(); leak=0; inside=0
    for h in heads:
        for j,d in enumerate(np.concatenate([(W-h)/np.linalg.norm(W-h,axis=1)[:,None],D])):
            a=first(ix,tr,e0+h,d)
            if a>=0 and chip[a]: hit.add(a); inside+=not inwin(h,d)
            if a<0 and j>=len(W) and not inwin(h,d): leak+=1
    print('ROUND',rnd,'pieces in view',len(hit),'rays on them outside the picture',inside,'| gaps in the cabin',leak,'of',len(heads)*n,flush=True)
    if not hit: break
    # a floating piece is a whole little plate: take the neighbours that share its corners too, if they are small
    gone[list(hit)]=True
np.save(R+'screen/before/ff_l2a6m.chips.npy',np.array(AT)[gone]); print('CHIPS saved',gone.sum(),'of',chip.sum())
