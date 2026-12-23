"""Is the first-person barrel closed all the way round? Rays inward at 72 angles, many stations, on the finished file."""
import sys; sys.path.insert(0,'tools')
import bf2mesh as b, numpy as np, glob
m=b.BundledMesh.load(glob.glob('build/mod/vehicles/land/ustnk_m1a2/meshes/*')[0]); f=np.frombuffer(bytes(m.verts),'<f4').reshape(m.vnum,-1); u=np.frombuffer(bytes(m.verts),'u1').reshape(m.vnum,-1)
t=m.geoms[0][0].mats[0]; ix=np.array(m.indices[t.istart:t.istart+t.inum]).reshape(-1,3)+t.vstart; T=f[ix[u[ix[:,0],24]==5],:3].astype(float); N=f[ix[u[ix[:,0],24]==5],3:6]
fn=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); ok=np.linalg.norm(fn,axis=1)>1e-9; print('barrel tris',len(T),'winding agrees',((fn*N[:,0]).sum(1)>0)[ok].mean().round(3)); bad=0
for z in np.arange(-.78,3.60,.0731):
    row=''
    for k in range(72):
        a=2*np.pi*(k+.37)/72; o=np.array([np.cos(a),np.sin(a),0]); O=o+[0,0,z]; D=-o; e1,e2=T[:,1]-T[:,0],T[:,2]-T[:,0]; h=np.cross(D,e2); q=(e1*h).sum(1)
        with np.errstate(all='ignore'):
            s=O-T[:,0]; U=(s*h).sum(1)/q; c=np.cross(s,e1); V=(c@D)/q; d=(e2*c).sum(1)/q
        row+='#' if ((U>=0)&(V>=0)&(U+V<=1)&(d>0)&(d<1)&(fn@D<0)).any() else '.'
    bad+=row.count('.')
    if '.' in row: print('%5.2f'%z,row)
print('RESULT gaps',bad)
