"""Pack every interior and create/refresh two overlay mods: mods/TankInteriors (BF2) and mods/TankInteriorsSF (Special Forces). Never writes to bf2, xpack or BF2-VR files."""
import os, shutil, subprocess, sys, zipfile, glob, re
BF = r'G:\Battlefield 2'; R = 'G:/BF2AbramsInterior/'; OUT = R + 'fleet/dist/'; os.makedirs(OUT, exist_ok=True)
BASE = 'rutnk_t90 tnk_type98 usapc_lav25 apc_btr90 apc_wz551 aav_tunguska aav_type95 usaav_m6'.split(); XP = ['xpak_bmp3', 'xpak_m1a2']
def files(roots):
    F = {}
    for r in roots:
        for p in glob.glob(r + '/**/*', recursive=True):
            if os.path.isfile(p): F[os.path.relpath(p, r).replace('\\', '/').lower()] = p
    return F
bf2 = files([R + 'build/mod'] + [R + 'fleet/veh/%s/mod' % v for v in BASE]); sf = dict(bf2, **files([R + 'fleet/veh/%s/mod' % v for v in XP]))
def pack(name, F):
    for side in ('client', 'server'):
        with zipfile.ZipFile(OUT + '%s_%s.zip' % (name, side), 'w', zipfile.ZIP_DEFLATED) as z:
            for a, p in sorted(F.items()):
                if side == 'client' or a.endswith(('.con', '.tweak')): z.write(p, a)
def make(name, base, F, title, desc, client, server, more=''):
    pack(name, F); src, dst = os.path.join(BF, 'mods', base), os.path.join(BF, 'mods', name); mark = os.path.join(dst, 'made_by_BF2AbramsInterior.txt')
    if os.path.exists(dst) and not os.path.exists(mark): sys.exit(dst + ' exists and is not ours; stopping')
    os.makedirs(dst, exist_ok=True); w = lambda n, t: open(os.path.join(dst, n), 'w', newline='\r\n').write(t)
    w('made_by_BF2AbramsInterior.txt', 'Overlay mod built from G:/BF2AbramsInterior. The linked folders point at mods/%s.\n' % base)
    for d in sorted(os.listdir(src)):
        s, p = os.path.join(src, d), os.path.join(dst, d)
        if os.path.isdir(s):
            if d.lower() in ('logs', 'objects'): continue
            if not os.path.lexists(p): subprocess.run(['cmd', '/c', 'mklink', '/J', p, s], check=True, stdout=subprocess.DEVNULL)
            assert os.path.samefile(p, s), p
        elif not d.lower().endswith(('.zip', '.md5')) and d.lower() not in ('clientarchives.con', 'serverarchives.con', 'init.con', 'mod.desc'): shutil.copyfile(s, p)
    for side in ('client', 'server'): shutil.copyfile(OUT + '%s_%s.zip' % (name, side), os.path.join(dst, '%s_%s.zip' % (name, side)))
    m = 'fileManager.mountArchive '; own = lambda t: re.sub(r'(?im)^(filemanager\.mountarchive )(?!mods/)(\S+)', r'\1mods/%s/\2' % base, t)
    for side, f in (('client', 'ClientArchives.con'), ('server', 'ServerArchives.con')): w(f, m + '%s_%s.zip Objects\n' % (name, side) + own(open(os.path.join(src, f)).read()))
    w('Init.con', 'rem *** %s (skip intro movies) ***\n' % title)
    d = open(os.path.join(src, 'Mod.desc'), encoding='latin1').read(); d = re.sub(r'<title>.*?</title>', '<title> %s </title>' % title, d); d = re.sub(r'<desc>.*?</desc>', '<desc> %s </desc>' % desc, d); w('Mod.desc', d)
    for tag, exe, extra in (('VR', 'BF2-VR.exe', ''), ('Desktop', 'BF2.exe', ' +fullscreen 0 +szx 1600 +szy 900')): w('Play_%s_%s.bat' % (name, tag), '@echo off\ncd /d "%s"\nstart "" "%s\\%s" +modPath mods/%s +menu 1%s\n' % (BF, BF, exe, name, extra))
    print('RESULT', name, len(F), 'files', {s: os.path.getsize(OUT + '%s_%s.zip' % (name, s)) // 1024 for s in ('client', 'server')}, 'KB'); print(open(os.path.join(dst, 'ClientArchives.con')).read())
make('TankInteriors', 'bf2', bf2, 'BF2: Armor Interiors', 'Modelled crew compartments for the tanks, APCs and anti-air vehicles.', 0, 0)
make('TankInteriorsSF', 'xpack', sf, 'BF2 SF: Armor Interiors', 'Modelled crew compartments, for Special Forces.', 0, 0)
