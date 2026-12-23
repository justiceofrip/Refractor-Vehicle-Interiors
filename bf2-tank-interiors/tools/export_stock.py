"""Stock Abrams geometry -> build/stock.npz in vehicle space (BF2 axes: x right, y up, z forward)."""
import sys; sys.path.insert(0,'tools')
import numpy as np, bf2mesh as b
m=b.BundledMesh.load('stock/vehicles/land/ustnk_m1a2/meshes/ustnk_m1a2.bundledmesh')
T=np.array([0,.8270,.1737]); G=T+[.0740,.4905,1.9823]; B=G+[-.0857,.0208,-.0054]
C=T+[.4842,.9875,-.4380]; C7=C+[-.0015,-.05,0]; C8=C7+[-.0203,.5067,.8460]
org={0:np.zeros(3),1:T,4:G,5:B,6:C,7:C7,8:C8}
f=np.frombuffer(bytes(m.verts),np.float32).reshape(-1,m.stride//4); u=np.frombuffer(bytes(m.verts),np.uint8).reshape(-1,m.stride)
out={}
for name,lod in (('g0',m.geoms[0][0]),('g1',m.geoms[1][0])):
    P,N,UV,Q,I=[],[],[],[],[];base=0
    for t in lod.mats:
        s=slice(t.vstart,t.vstart+t.vnum); idx=np.array(m.indices[t.istart:t.istart+t.inum]); assert idx.max()<t.vnum
        part=u[s,24].copy(); p=f[s,:3].astype(float).copy()
        for k,o in org.items(): p[part==k]+=o
        P.append(p);N.append(f[s,3:6]);UV.append(f[s,7:9]);Q.append(part);I.append(idx.reshape(-1,3)+base);base+=t.vnum
    P,N,UV,Q,I=map(np.concatenate,(P,N,UV,Q,I))
    fn=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]); d=(fn*N[I[:,0]]).sum(1)
    print(name,'tris',len(I),'winding: cross(e1,e2).n >0 share',(d>0).mean())
    out.update({name+k:v for k,v in zip('PNUQI',(P,N,UV,Q,I))})
np.savez('build/stock.npz',**out)
P,Q,I=out['g1P'],out['g1Q'],out['g1I']
def section(part,axis,val):
    seg=[]
    for t in I[Q[I[:,0]]==part]:
        p=P[t];d=p[:,axis]-val;pts=[]
        for a in range(3):
            c=(a+1)%3
            if d[a]*d[c]<0: pts.append(p[a]+(p[c]-p[a])*d[a]/(d[a]-d[c]))
        if len(pts)==2: seg.append(pts)
    return np.array(seg)
from PIL import Image,ImageDraw
im=Image.new('RGB',(1800,1500),'white');dr=ImageDraw.Draw(im)
def draw(seg,a,b,ox,oy,s,col):
    for p,q in seg: dr.line([ox+p[a]*s,oy-p[b]*s,ox+q[a]*s,oy-q[b]*s],fill=col,width=2)
def grid(ox,oy,s,x0,x1,y0,y1):
    k=x0
    while k<=x1+1e-6: dr.line([ox+k*s,oy-y0*s,ox+k*s,oy-y1*s],fill='#ddd' if abs(k*2%2)>.01 else '#999'); dr.text((ox+k*s,oy-y0*s),'%.1f'%k,fill='black'); k+=.5
    k=y0
    while k<=y1+1e-6: dr.line([ox+x0*s,oy-k*s,ox+x1*s,oy-k*s],fill='#ddd' if abs(k*2%2)>.01 else '#999'); dr.text((ox+x0*s-25,oy-k*s),'%.1f'%k,fill='black'); k+=.5
cols={0:'#0a0',1:'#d00',4:'#00d',5:'#00d',7:'#a0a',8:'#a0a'}
grid(950,450,220,-4,4,-1,2.5)
for part,c in cols.items():
    for x in (0.0,0.5): draw(section(part,0,x+.003),2,1,950,450,220,c)
grid(500,1150,220,-2,2,-1,2.5)
for part,c in cols.items(): draw(section(part,2,.3),0,1,500,1150,220,c)
grid(1350,1150,220,-2,2,-1.5,2.5)
for part in (1,7): draw(section(part,1,1.45),0,2,1350,1150,220,cols[part])
draw(section(1,1,1.7),0,2,1350,1150,220,'#f90'); draw(section(1,1,1.1),0,2,1350,1150,220,'#0aa')
im.save('build/ref/sections.png')
