"""Exact test against the pod's own outer shape. hull(margin) -> planes (n,o) in root space, x right y up z fwd; inside = all (p-o).n < 0"""
import sys;sys.path.insert(0,'G:/BF2142WalkerCockpit/tools');import numpy as np,model as M
def planes(margin=.0,skin=.14):
    out=[];c=np.array([0,0,1.0]);N=M.N
    for i in range(N):
        j=(i+1)%N
        for q in ((M.F_[i],M.F_[j],M.S_[j]),(M.S_[i],M.S_[j],M.H_[j]),(M.H_[i],M.H_[j],M.U_[j])):
            n=np.cross(q[1]-q[0],q[2]-q[0]);n/=np.linalg.norm(n);n=n if n@(q[0]-c)>0 else -n;out.append((n,q[0]+n*(skin+margin)))
    out+=[(np.array([0,0,1.]),np.array([0,0,M.TOP+.12+margin])),(np.array([0,0,-1.]),np.array([0,0,M.FL-.02-margin]))]
    n=np.array([p[0] for p in out])[:,[0,2,1]];o=np.array([p[1] for p in out])[:,[0,2,1]];return n,(n*o).sum(1)
def depth(P,pl):
    """>0: metres inside the shell"""
    n,k=pl;return -(P@n.T-k).max(-1)
