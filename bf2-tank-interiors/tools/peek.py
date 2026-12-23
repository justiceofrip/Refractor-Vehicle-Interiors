import sys,struct
sys.path.insert(0,'tools')
import bf2mesh as b
r=b.Reader(open(sys.argv[1],'rb').read())
h=r.get('5I');u=r.get('B');g=[r.get('I') for _ in range(r.get('I'))]
a=[r.get('4H') for _ in range(r.get('I'))];f,s,v=r.get('3I');print(h,u,g,a,f,s,v)
r.raw(s*v);i=r.get('I');r.raw(2*i);print('idx',i,'at',r.o,'of',len(r.d),'u2',r.get('I'))
x=r.d[r.o:r.o+700]
for k in range(0,700,16):
    c=x[k:k+16];print(k,c.hex(' ',4),''.join(chr(q) if 32<=q<127 else '.' for q in c), ['%.3g'%q for q in struct.unpack('<4f',c)] if len(c)==16 else '')
