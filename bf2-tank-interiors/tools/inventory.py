"""Every BF2 land vehicle: seats, cameras, and how much of a first-person interior DICE gave it. Read-only on the game."""
import sys,zipfile,re,os,io,tempfile
sys.path.insert(0,'G:/BF2AbramsInterior/tools');import bf2mesh as b
M=r'G:\Battlefield 2\mods'
for mod,arcs in (('bf2',('Objects','Booster')),('xpack',('Objects',))):
    for a in arcs:
        c,s=(os.path.join(M,mod,'%s_%s.zip'%(a,k)) for k in ('client','server'))
        if not os.path.exists(c): print('--',c,'absent');continue
        C=zipfile.ZipFile(c);S=zipfile.ZipFile(s) if os.path.exists(s) else C
        tw={n.lower():n for n in S.namelist() if n.lower().endswith('.tweak') and 'vehicles/' in n.lower()}
        for n in sorted(C.namelist()):
            l=n.lower()
            if not l.endswith('.bundledmesh') or 'vehicles/' not in l or '/air/' in l or '/sea/' in l: continue
            name=l.split('/')[-1][:-12];p='build/tmp_inv.bundledmesh';open(p,'wb').write(C.read(n))
            try: m=b.BundledMesh.load(p);g=[[sum(t.inum for t in lo.mats)//3 for lo in ge] for ge in m.geoms];tech=[t.technique for t in m.geoms[0][0].mats]
            except Exception as e: g=repr(e)[:60];tech=''
            k=l.replace('/meshes/','/').replace('.bundledmesh','.tweak');t=S.read(tw[k]).decode('latin1') if k in tw else ''
            cams=len(re.findall(r'(?i)create Camera ',t));pco=len(re.findall(r'(?i)create PlayerControlObject ',t));sub=re.findall(r'(?i)cockpitSubGeom (\d+)',t)
            print('%-5s %-46s tris %s seats %d cams %d sub %s %s'%(mod,l.split('vehicles/')[1].split('/meshes/')[0]+' :: '+name,[x[0] if x else 0 for x in g] if isinstance(g,list) else g,pco,cams,sub[:6],tech))
