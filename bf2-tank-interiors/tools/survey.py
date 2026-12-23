"""Extract each vehicle's stock files (read-only on the game) and print its rig, cameras and first-person parts."""
import sys,zipfile,re,os;sys.path.insert(0,'tools');import numpy as np,bf2mesh as b
M='G:/Battlefield 2/mods/';WANT=dict(rutnk_t90='bf2',tnk_type98='bf2',usapc_lav25='bf2',apc_btr90='bf2',apc_wz551='bf2',aav_tunguska='bf2',aav_type95='bf2',usaav_m6='bf2',xpak_bmp3='xpack')
Z={}
for name,mod in WANT.items():
    for k in ('client','server'):
        z=Z.setdefault((mod,k),zipfile.ZipFile(M+mod+'/Objects_%s.zip'%k))
        for n in z.namelist():
            l=n.lower()
            if '/'+name+'/' in l and not n.endswith('/') and not l.endswith(('.ogg','.wav')) and ('/meshes/' not in l or l.endswith(('.bundledmesh','.collisionmesh'))):
                p='stock/'+l;os.makedirs(os.path.dirname(p),exist_ok=True)
                if not os.path.exists(p): open(p,'wb').write(z.read(n))
    d=next(r for r,_,f in os.walk('stock/vehicles') if r.replace('\\','/').endswith('/'+name))
    t=open(d+'/'+name+'.tweak',encoding='latin1').read() if os.path.exists(d+'/'+name+'.tweak') else '';c=open(d+'/'+name+'.con',encoding='latin1').read()
    print('=====',name,d)
    for blk in re.split(r'(?i)\n(?=ObjectTemplate\.create )',t):
        h=blk.strip().split('\n')[0]
        if re.match(r'(?i)ObjectTemplate\.create (Camera|PlayerControlObject|RotationalBundle)',h):
            kids=re.findall(r'(?im)^ObjectTemplate\.addTemplate (\S+)\s*\n(?:ObjectTemplate\.setPosition (\S+))?',blk)
            lim=re.findall(r'(?im)^ObjectTemplate\.(set(?:Min|Max)Rotation \S+|cockpitSubGeom \S+|geometryPart \d+|setInputTo\w+ \w+|relativePositionOffset \S+|.*[vV]iew.*|.*[fF]ov.*)\s*$',blk)
            print(' ',h[22:],'|',[k for k in kids if k[1] or 'amera' in k[0]][:14],'|',lim[:8])
    m=b.BundledMesh.load(d+'/meshes/'+name+'.bundledmesh');F=np.frombuffer(bytes(m.verts),'<f4').reshape(m.vnum,-1);B=np.frombuffer(bytes(m.verts),'u1').reshape(m.vnum,-1);io=m.attr(2)[0]
    for g in range(2):
        for i,k in enumerate(m.geoms[g][0].mats):
            v=slice(k.vstart,k.vstart+k.vnum)
            for q in sorted(set(B[v,io].tolist())):
                P=F[v,:3][B[v,io]==q];print('   g%d m%d %-22s a%d part %d v%d %s..%s %s'%(g,i,k.technique,k.alphamode,q,len(P),np.round(P.min(0),2).tolist(),np.round(P.max(0),2).tolist(),k.maps[0].split('/')[-1].split('\\')[-1]))
    print('   stride',m.stride,'ver',m.version,'attr',[(a[3],a[1]) for a in m.attribs if a[0]!=255],'nodes',m.geoms[0][0].nodenum)
