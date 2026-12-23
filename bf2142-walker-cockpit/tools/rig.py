"""Read the walker's skeleton and poses: how far the torso moves against the root (the VR view is pinned to the root)."""
import struct,glob,os,numpy as np
d=open('stock/us_heavy_mech/us_heavy_mech.ske','rb').read();o=0
def g(f):
    global o;v=struct.unpack_from('<'+f,d,o);o+=struct.calcsize('<'+f);return v if len(v)>1 else v[0]
ver,n=g('2I');B=[]
for i in range(n):
    l=g('H');nm=d[o:o+l].rstrip(b'\0').decode();o+=l;p=g('h');q=g('4f');t=g('3f');B.append((nm,p,q,t))
print('ske',ver,n,'left',len(d)-o)
for i,b in enumerate(B): print(i,b[0],b[1],np.round(b[2],3),np.round(b[3],3))
def M(q,t):
    x,y,z,w=q;m=np.array([[1-2*(y*y+z*z),2*(x*y-w*z),2*(x*z+w*y)],[2*(x*y+w*z),1-2*(x*x+z*z),2*(y*z-w*x)],[2*(x*z-w*y),2*(y*z+w*x),1-2*(x*x+y*y)]]);r=np.eye(4);r[:3,:3]=m;r[:3,3]=t;return r
def baf(p):
    d=open(p,'rb').read();v,nb=struct.unpack_from('<IH',d);ids=struct.unpack_from('<%dH'%nb,d,6);o=6+2*nb;nf,pr=struct.unpack_from('<IB',d,o);o+=5;R={}
    for b in ids:
        o+=2;ch=[]
        for c in range(7):
            left=struct.unpack_from('<H',d,o)[0];o+=2;vals=[]
            while left>0:
                h,nx=d[o],d[o+1];k=h&127
                if h&128: vals+=[struct.unpack_from('<h',d,o+2)[0]]*k;o+=4
                else: vals+=struct.unpack_from('<%dh'%k,d,o+2);o+=2+2*k
                left-=nx
            ch.append(np.array(vals[:nf])/(32767. if c<4 else 32767/(1<<(15-pr))))
        R[b]=np.array(ch).T
    return nf,R
if __name__=='__main__':
    for p in sorted(glob.glob('stock/us_heavy_mech/animations/*.baf')):
        nf,R=baf(p);e=[]
        for k in (0,nf//2,nf-1):
            W=[]
            for i,b in enumerate(B):
                q,t=(R[i][k][:4],R[i][k][4:]) if i in R else (b[2],b[3])
                L=M(q,t);W.append(W[b[1]]@L if b[1]>=0 else L)
            e.append([ (B[i][0][:14],W[i][:3,3].round(2).tolist()) for i in range(n) if any(s in B[i][0].lower() for s in ('spring','torso','pelvis'))])
        print(os.path.basename(p)[14:-4],nf,e[0],'| mid',[x[1] for x in e[1]],'| end',[x[1] for x in e[2]])
