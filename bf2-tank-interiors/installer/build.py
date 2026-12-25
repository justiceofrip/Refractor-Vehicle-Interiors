"""Pack the finished vehicles and compile BF2TankInteriorsSetup.exe. usage: python build.py (after every vehicle is built; needs only Windows' own C# compiler)"""
import os, glob, subprocess, zipfile
R = 'G:/BF2AbramsInterior/'; OUT = R + 'build/setup/'; HERE = os.path.dirname(os.path.abspath(__file__)); os.makedirs(OUT, exist_ok=True)
BASE = [R + 'build/mod'] + [R + 'fleet/veh/%s/mod' % v for v in 'rutnk_t90 tnk_type98 usapc_lav25 apc_btr90 apc_wz551 aav_tunguska aav_type95 usaav_m6'.split()]; SF = [R + 'fleet/veh/%s/mod' % v for v in ('xpak_bmp3', 'xpak_m1a2')]; DZ = [R + 'dzb2/dist']
args = []
for name, roots in (('TankInteriors', BASE), ('TankInteriorsSF', SF), ('TankInteriorsDZB2', DZ)):
    F = {os.path.relpath(p, r).replace('\\', '/').lower(): p for r in roots for p in glob.glob(r + '/**/*', recursive=True) if os.path.isfile(p)}
    scr = {'TankInteriors': 'us ru cn', 'TankInteriorsSF': 'us ru', 'TankInteriorsDZB2': 'us ru cn'}[name].split(); F.update({'vehicles/common/textures/crew_screen_%s_c.dds' % l: R + 'screen/out/crew_screen_%s_c.dds' % l for l in scr})      # the gun-camera screens
    used = {w for p in F.values() if p.endswith('.bundledmesh') for w in 'us ru cn'.split() if b'crew_screen_%s_c' % w.encode() in open(p, 'rb').read()}; assert used == set(scr), (name, used)
    assert len(F) == len(scr) + (4 * len(roots) if name != 'TankInteriorsDZB2' else 4 * 5 + 1), (name, len(F))          # DZB2: mesh, two textures, .con and .tweak each, and the Abrams' hatch piece
    for side in ('client', 'server'):
        z = '%s_%s.zip' % (name, side)
        with zipfile.ZipFile(OUT + z, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as o:
            for a, p in sorted(F.items()):
                if side == 'client' or a.endswith(('.con', '.tweak')): o.write(p, a)
        args.append('/resource:%s,%s' % ((OUT + z).replace('/', '\\'), z)); print(z, os.path.getsize(OUT + z) // 1024, 'KB')
csc = r'C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe'
subprocess.run([csc, '/nologo', '/target:winexe', '/platform:anycpu', '/optimize+', '/win32manifest:' + os.path.join(HERE, 'app.manifest'), '/out:' + (OUT + 'BF2TankInteriorsSetup.exe').replace('/', '\\'), '/r:System.Windows.Forms.dll', '/r:System.Drawing.dll', '/r:Microsoft.CSharp.dll', '/r:System.Core.dll'] + args + [os.path.join(HERE, 'Setup.cs')], check=True)
print('RESULT', os.path.getsize(OUT + 'BF2TankInteriorsSetup.exe') // 1024, 'KB')
