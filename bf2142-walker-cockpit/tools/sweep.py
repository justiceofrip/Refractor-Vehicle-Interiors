"""Every pose x every turret yaw: how close do the walker's first-person parts get to the pod (root space, x right y up z fwd)?"""
import sys,io,contextlib; sys.path.insert(0,'tools')
import numpy as np,glob,os
with contextlib.redirect_stdout(io.StringIO()): import rig
z=np.load('build/stock.npz');T0=np.array([0,1.1445,-.4453])
names=[b[0].lower().replace('__bundle','') for b in rig.B]
import re
con=open('stock/us_heavy_mech/us_heavy_mech.con').read().lower();gp={}
cur=None
for l in con.replace('\r','').split('\n'):
    w=l.split()
    if len(w)>2 and w[0].endswith('.create'):cur=w[2]
    if len(w)>1 and w[0].endswith('.geometrypart'):gp[cur]=int(w[1])
def used(g,parts):
    I=z[g+'I'];Q=z[g+'Q'];P=z[g+'P'];s=I[np.isin(Q[I[:,0]],parts)];t=P[s].mean(1);return np.concatenate([P[np.unique(s)],t])
if __name__=='__main__':
    legs={i:used('g0',[gp[n]])+T0 for i,n in enumerate(names) if i>1}
    tur=used('g0',[22,25]);guns=used('g1',[20,21,23,24])
    r=np.array([float(np.hypot(*(tur[:,[0,2]].T)).min()),float(np.hypot(*(guns[:,[0,2]].T)).min())]);print('gun radius from turret axis (barrels, bodies)',r.round(2))
    box=np.array(eval(sys.argv[1])) if len(sys.argv)>1 else np.array([[-1,-.25,-1],[1,2.2,1.2]])
    def d(p): return np.linalg.norm(np.maximum(np.maximum(box[0]-p,p-box[1]),0),axis=1).min()
    res={}
    for p in sorted(glob.glob('stock/us_heavy_mech/animations/*.baf')):
        nf,R=rig.baf(p);n=os.path.basename(p)[14:-4];a=[9,None];b=[9,None];c=[9,None]
        for k in range(0,nf,2):
            for i,v in legs.items():
                q,t=(R[i][k][:4],R[i][k][4:]) if i in R else (rig.B[i][2],rig.B[i][3]);M=rig.M(q,t);x=d((v-np.array(rig.B[i][3]))@M[:3,:3].T+M[:3,3])
                if x<a[0]: a=[x,names[i][14:]+' f%d'%k]
            M=rig.M(R[1][k][:4],R[1][k][4:])
            for yaw in range(0,360,15):
                e=np.radians(yaw);Y=np.array([[np.cos(e),0,np.sin(e)],[0,1,0],[-np.sin(e),0,np.cos(e)]])
                for g,o in ((tur,b),(guns,c)):
                    x=d((g@Y.T+[0,.4805,-.0429])@M[:3,:3].T+M[:3,3])
                    if x<o[0]:o[:]=[x,'yaw%d f%d'%(yaw,k)]
        print('%-26s legs %.2f %-28s barrels %.2f %-12s gun bodies %.2f %s'%(n,a[0],a[1],b[0],b[1],c[0],c[1]))
