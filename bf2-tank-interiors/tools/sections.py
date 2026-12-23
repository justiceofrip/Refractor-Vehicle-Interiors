import sys;sys.path.insert(0,'tools');import numpy as np,bf2mesh as b,rig
from PIL import Image,ImageDraw,ImageFont
PX=110
def tris(n,g):
    m=b.BundledMesh.load(rig.folder(n)+'/meshes/%s.bundledmesh'%n);F=np.frombuffer(bytes(m.verts),'<f4').reshape(m.vnum,-1);B=np.frombuffer(bytes(m.verts),'u1').reshape(m.vnum,-1);O=rig.parts(n);out=[]
    for k in m.geoms[g][0].mats:
        if 'cockpit' in k.maps[0].lower(): continue
        I=np.array(m.indices[k.istart:k.istart+k.inum]).reshape(-1,3)+k.vstart;P=F[I,:3].astype(float);q=B[I[:,0],24]
        for x in set(q.tolist()):
            if x in O: P[q==x]=P[q==x]@O[x][1].T+O[x][0]
            else: P[q==x]=np.nan
        out.append((P,q))
    P=np.concatenate([a for a,_ in out]);q=np.concatenate([c for _,c in out]);ok=np.isfinite(P).all((1,2));return P[ok],q[ok]
def cut(P,ax,v):
    s=P[:,:,ax]-v;L=[]
    for i in range(3):
        a,c=s[:,i],s[:,(i+1)%3];L.append(((a>0)!=(c>0),P[:,i]+(P[:,(i+1)%3]-P[:,i])*(a/np.where(a==c,1,a-c))[:,None]))
    M=np.array([x[0] for x in L]);X=np.array([x[1] for x in L]);r=[]
    for j in np.nonzero(M.sum(0)==2)[0]: r.append((*X[M[:,j],j],j))
    return r
COL={0:(40,60,200),1:(200,30,30),2:(200,30,30)}
if __name__=='__main__':
    for n in sys.argv[1:]:
        P,q=tris(n,1);lo,hi=P.min((0,1)),P.max((0,1));C=rig.cams(n);W=int((min(hi[2],3.6)-max(lo[2],-4.4))*PX)+60;rows=[]
        def panel(ax,v,u,w,flip,ttl):
            U0,U1=(max(lo[u],-4.4),min(hi[u],3.6));V0,V1=lo[w],min(hi[w],2.4);im=Image.new('RGB',(int((U1-U0)*PX)+40,int((V1-V0)*PX)+40),'white');d=ImageDraw.Draw(im)
            X=lambda p:(20+(p[u]-U0)*PX,20+(V1-p[w])*PX)
            for g in np.arange(-5,5,.5):
                for h in(0,1):
                    a=np.zeros(3);c=np.zeros(3);a[[u,w][h]]=c[[u,w][h]]=g;a[[w,u][h]],c[[w,u][h]]=-9,9;d.line([X(a),X(c)],fill=(225,225,225) if g%1 else (190,190,190))
            for a,c,j in cut(P,ax,v): d.line([X(a),X(c)],fill=COL.get(q[j],(20,140,40)),width=2)
            for nm,p,pp,_ in C:
                x,y=X(p);d.ellipse([x-4,y-4,x+4,y+4],fill=(230,120,0));d.text((x+5,y-5),nm[-14:],fill=(150,70,0))
            d.text((4,2),'%s %s'%(n,ttl),fill='black');return im
        side=[panel(0,x,2,1,0,'side cut x=%.2f'%x) for x in (0,.45,-.45)]
        O=rig.parts(n);tz=O.get(1,O[0])[0][1];plan=[panel(1,y,2,0,0,'plan cut y=%.2f (up = right side)'%y) for y in sorted({round(tz-.35,2),round(tz+.1,2),round(tz+.35,2)})]
        cr=[panel(2,z,0,1,0,'cross z=%.2f'%z) for z in (O.get(1,O[0])[0][2],1.2,-2)]
        def row(L):
            r=Image.new('RGB',(sum(i.width for i in L),max(i.height for i in L)),'white');x=0
            for i in L: r.paste(i,(x,0));x+=i.width
            return r
        R=[row(side),row(plan),row(cr)];S=Image.new('RGB',(max(i.width for i in R),sum(i.height for i in R)),'white');y=0
        for i in R: S.paste(i,(0,y));y+=i.height
        S.save('build/sec_%s.png'%n);print('==',n,S.size,'bounds',lo.round(2).tolist(),hi.round(2).tolist())
        for k,(p,_,nm,pp) in sorted(O.items()):
            if k<8 : print('   part',k,nm,p.round(3).tolist(),'on',pp)
        for nm,p,pp,pr in C: print('   cam',nm,p.round(3).tolist(),'on part',pp,pr.get('cockpitsubgeom'),pr.get('relativepositionoffset'),pr.get('hasrelativeoffset'))
