"""Read the installed mods back the way the game mounts them: first archive wins, names ignore case."""
import zipfile, re, sys, os; sys.path[:0] = ['G:/BF2AbramsInterior/tools']; import bf2mesh as b; BF = 'G:/Battlefield 2/'; bad = 0
for mod in ('TankInteriors', 'TankInteriorsSF'):
    V = {}; own = set(); Z = []
    for side in ('Client', 'Server'):
        for i, l in enumerate(open(BF + 'mods/%s/%sArchives.con' % (mod, side)).read().split('\n')):
            k = re.match(r'(?i)filemanager\.mountarchive (\S+) (\S+)', l.strip())
            if not k: continue
            p = BF + (k[1] if k[1].lower().startswith('mods/') else 'mods/%s/%s' % (mod, k[1])); assert os.path.exists(p), p; z = zipfile.ZipFile(p); Z.append(z)
            for n in z.namelist():
                f = (k[2] + '/' + n).lower().replace('\\', '/'); V.setdefault(f, (z, n))
                if i == 0: own.add(f)
    miss = []; nt = 0
    for f in sorted(own):
        z, n = V[f]; assert os.path.basename(z.filename).startswith(mod), ('shadowed', f); d = z.read(n)
        if f.endswith('.bundledmesh'):
            open('G:/BF2AbramsInterior/build/tmp/v.bin', 'wb').write(d); m = b.BundledMesh.load('G:/BF2AbramsInterior/build/tmp/v.bin')
            for g in m.geoms:
                for l in g:
                    for t in l.mats:
                        for x in t.maps:
                            nt += 1; x = x.lower().replace('\\', '/').lstrip('/')
                            if x and x not in V: miss.append((f.split('/')[-1], x))
        elif f.endswith('.con'):
            for r in re.findall(r'(?im)^\s*(?:run|include) (\S+)', d.decode('latin1')):
                q = os.path.normpath(os.path.join(os.path.dirname(f), r.lower())).replace('\\', '/')
                if q not in V: miss.append((f, r))
    stock = {x for x in miss}; print('VERIFY', mod, 'own files', len(own), 'archives', len(Z), 'texture refs', nt, 'missing', sorted(stock)[:12])
