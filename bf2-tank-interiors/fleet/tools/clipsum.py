import re,sys
for v in sys.argv[1:]:
    L=open('G:/BF2AbramsInterior/build/tmp/cl_%s.txt'%v).read().splitlines();out=[]
    for l in L:
        k=re.match(r"CLIP (\w+) \[(.*?)\] x (\w+) \[(.*?)\] deep ([\d.]+)",l)
        if not k: continue
        a,b=[[float(x) for x in re.sub(r'np\.float\d+\(|\)','',k[i]).split(',')] for i in (2,4)];sz=lambda q:sorted((q[3]-q[0],q[4]-q[1],q[5]-q[2]))
        if max(sz(a)[2],sz(b)[2])>1.0 or float(k[5])<.03: continue
        out.append((float(k[5]),k[1],a,k[3],b))
    print('==',v,L[-1] if L else 'NOTHING','| between props:',len(out))
    for d,m,a,n,b in sorted(out,key=lambda x:-x[0])[:16]: print('  %.3f %-8s %s  x  %-8s %s'%(d,m,a,n,b))
