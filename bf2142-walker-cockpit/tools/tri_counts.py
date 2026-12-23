"""Triangle counts of every material of every mesh in BF2142's client archives (read only) -> build/tri_counts.json {count: [mesh, ...]}"""
import sys,os,json,zipfile,struct,collections,concurrent.futures as F
sys.path.insert(0,'tools');import bf2mesh as b
M=r'G:\BF2142VR\local\multiplayer-lab\Client\mods\bf2142'
def one(zp):
    r=[];bad=0;z=zipfile.ZipFile(zp)
    for n in z.namelist():
        if n.lower().endswith(('.bundledmesh','.skinnedmesh','.staticmesh')):
            try:
                open(t:=os.path.join('build','tmp','m%d.%s'%(os.getpid(),n.rsplit('.',1)[1])),'wb').write(z.read(n));m=b.BundledMesh.load(t)
                for g in m.geoms:
                    for l in g:
                        for q in l.mats: r.append((q.inum//3,n))
            except Exception: bad+=1
    return zp,r,bad
if __name__=='__main__':
    Z=[os.path.join(d,f) for d,_,fs in os.walk(M) for f in fs if f.lower().endswith('.zip') and 'client' in f.lower()]
    D=collections.defaultdict(set);tot=0;B=0
    with F.ProcessPoolExecutor(4) as X:
        for zp,r,bad in X.map(one,Z):
            B+=bad;tot+=len(r)
            for c,n in r: D[c].add(n)
    json.dump({k:sorted(v)[:4] for k,v in D.items()},open('build/tri_counts.json','w'));print('archives',len(Z),'materials',tot,'unread meshes',B)
    print('for 283,293,5921:',[sorted(D.get(k,[]))[:3] for k in (283,293,5921)]);print('free 200-700:',[k for k in range(200,2000) if k not in D][:40])
