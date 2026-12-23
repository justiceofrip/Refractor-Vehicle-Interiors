"""Pristine Riesig geometry -> build/stock.npz, in TURRET space (x right, y up, z fwd): the space part 10's own vertices are in."""
import sys; sys.path.insert(0,'tools')
import re, numpy as np, bf2mesh as b
con=open('stock/us_heavy_mech/us_heavy_mech.con').read().replace('\r','')
part={};kids={};cur=None;last=None
for l in con.split('\n'):
    w=l.split()
    if len(w)<2: continue
    if w[0]=='ObjectTemplate.create': cur=w[2].lower();part.setdefault(cur,0)
    elif w[0]=='ObjectTemplate.geometryPart': part[cur]=int(w[1])
    elif w[0]=='ObjectTemplate.addTemplate': last=[w[1].lower(),np.zeros(3),np.zeros(3)];kids.setdefault(cur,[]).append(last)
    elif w[0]=='ObjectTemplate.setPosition': last[1]=np.array(list(map(float,w[1].split('/'))))
    elif w[0]=='ObjectTemplate.setRotation': last[2]=np.array(list(map(float,w[1].split('/'))))
def R(r):
    y,p,o=np.radians(r);cy,sy,cp,sp,co,so=np.cos(y),np.sin(y),np.cos(p),np.sin(p),np.cos(o),np.sin(o)
    Ry=np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]]);Rx=np.array([[1,0,0],[0,cp,-sp],[0,sp,cp]]);Rz=np.array([[co,-so,0],[so,co,0],[0,0,1]])
    return Ry@Rx@Rz
X={}
def walk(n,M,t):
    X[part[n]]=(M,t)
    for c,p,r in kids.get(n,[]): walk(c,M@R(r),t+M@p)
walk('us_heavy_mech',np.eye(3),np.zeros(3))
T=X[10][1]; print('turret origin in vehicle',T)
m=b.BundledMesh.load('stock/pristine/us_heavy_mech.bundledmesh'); print(m.version,m.attribs,m.stride,len(m.trailing))
f=np.frombuffer(bytes(m.verts),np.float32).reshape(-1,m.stride//4); u=np.frombuffer(bytes(m.verts),np.uint8).reshape(-1,m.stride)
out={}
for name,g,lo in (('g0',0,0),('g1',1,0)):
    P,N,UV,Q,I,Mt=[],[],[],[],[],[];base=0
    for mi,t in enumerate(m.geoms[g][lo].mats):
        s=slice(t.vstart,t.vstart+t.vnum);idx=np.array(m.indices[t.istart:t.istart+t.inum])
        q=u[s,24].copy();p=f[s,:3].astype(float).copy();n=f[s,3:6].astype(float).copy()
        for k,(M,o) in X.items(): a=q==k; p[a]=p[a]@M.T+o-T; n[a]=n[a]@M.T
        P.append(p);N.append(n);UV.append(f[s,7:9]);Q.append(q);I.append(idx.reshape(-1,3)+base);Mt.append(np.full(len(idx)//3,mi));base+=t.vnum
        print(name,mi,t.technique,t.inum//3,'parts',{int(k):int((q[idx.reshape(-1,3)[:,0]]==k).sum()) for k in np.unique(q)} if g==0 else '')
    P,N,UV,Q,I,Mt=map(np.concatenate,(P,N,UV,Q,I,Mt))
    fn=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]);print(name,'winding>0',((fn*N[I[:,0]]).sum(1)>0).mean())
    out.update({name+k:v for k,v in zip('PNUQIM',(P,N,UV,Q,I,Mt))})
    for k in (9,10,11,12,13,26,20,23): 
        a=Q==k
        if a.any(): print('  part',k,'min',P[a].min(0).round(2),'max',P[a].max(0).round(2))
cam=X[12][1]-T+np.array([0,.106172,-.748092]);print('camera in turret',cam); out['cam']=cam
q=b.BundledMesh.load('stock/pristine/us_heavy_mech.bundledmesh'); open('build/tmp/rt','wb').write(q.dump()); print('roundtrip',open('build/tmp/rt','rb').read()==open('stock/pristine/us_heavy_mech.bundledmesh','rb').read())
np.savez('build/stock.npz',**out)
