"""the outside and wreck models of the built tanks against DZB2's own, in the hull's axes; and the highest part number (the game holds 0..25)"""
import sys,numpy as np,os
os.chdir('G:/BF2AbramsInterior');sys.path[:0]=['fleet/tools','tools'];import bf2mesh as b,rig
for v,n in(('bf3_abrams','Abrams_TUSK'),('bf4_ztz99','BF4_ZTZ99'),('bf3_t90','BF3_T90'),('ff_l2a6m','FF_L2A6M')):
    rig.load.cache_clear();O=rig.parts(v);f=[x for x in os.listdir(f'dzb2/mod/{v}/meshes') if x.lower()==n.lower()+'.bundledmesh'][0]
    a=b.BundledMesh.load(f'stock/vehicles/land/{v}/meshes/{v}.bundledmesh');c=b.BundledMesh.load(f'dzb2/mod/{v}/meshes/{f}')
    def tri(m,g):
        F=np.frombuffer(bytes(m.verts),'<f4').reshape(m.vnum,-1);B=np.frombuffer(bytes(m.verts),'u1').reshape(m.vnum,-1);io=m.attr(2)[0];o=[];hi=0
        for t in m.geoms[g][0].mats:
            i=np.array(m.indices[t.istart:t.istart+t.inum])+t.vstart;x=F[i].copy();p=B[i,io];hi=max(hi,int(p.max()))
            for k in np.unique(p):
                if k in O:
                    w=p==k;Q=O[k][1];x[w,:3]=x[w,:3]@Q.T+O[k][0]
                    for s in(3,11): x[w,s:s+3]=x[w,s:s+3]@Q.T
            o.append(np.delete(x,io//4,1))
        return o,hi
    for g in(0,1,2):
        y,my=tri(c,g)
        if g: x,_=tri(a,g);assert len(x)==len(y);print(v,'geom',g,'largest outside difference %.6f'%max(float(np.nanmax(abs(p-q))) for p,q in zip(x,y)),'highest part',my)
        else: print(v,'inside: highest part',my)
        assert my<=25
