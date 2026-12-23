"""Are these triangle counts unused as a material's index count in ANY BF2142 mesh? Raw search for (vstart, istart, inum, vnum) records."""
import sys,os,zipfile,numpy as np,concurrent.futures as F
M=r'G:\BF2142VR\local\multiplayer-lab\Client\mods\bf2142'
C=[int(x) for x in sys.argv[1:]]
def one(zp):
    r=[];n_=0;z=zipfile.ZipFile(zp)
    for n in z.namelist():
        if n.lower().endswith('mesh') and 'collision' not in n.lower():
            d=z.read(n);n_+=1
            for o in range(4):
                a=np.frombuffer(d[o:o+(len(d)-o)//4*4],'<u4')
                for c in C:
                    for i in np.where(a==3*c)[0]:
                        if 1<i<len(a)-1 and 2<a[i+1]<=min(65535,3*c) and a[i-1]<2**26 and a[i-1]%3==0 and a[i-2]<2**24 and (a[i-1]+a[i])*2<len(d) : r.append((c,n,[int(x) for x in a[i-2:i+2]]))
    return r,n_
if __name__=='__main__':
    Z=[os.path.join(d,f) for d,_,fs in os.walk(M) for f in fs if f.lower().endswith('.zip')]
    with F.ProcessPoolExecutor(4) as X: R=list(X.map(one,Z))
    H=[x for r,_ in R for x in r];print('meshes',sum(n for _,n in R));[print(c,'hits',len([h for h in H if h[0]==c]),[h[1:] for h in H if h[0]==c][:3]) for c in C]
