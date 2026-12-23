"""The finished Abrams interior in Special Forces' own M1A2 (same mesh, other names): runs tools/build_mod.py on the xpack files, writes fleet/veh/xpak_m1a2/mod."""
import os, re; os.chdir('G:/BF2AbramsInterior'); s = open('tools/build_mod.py', encoding='utf8').read()
D = 'stock/vehicles/xpak_vehicles/xpak_m1a2/'; O = 'fleet/veh/xpak_m1a2/mod/vehicles/xpak_vehicles/xpak_m1a2/'
def r(a, b, n=None):
    global s
    assert s.count(a) >= 1 if n is None else s.count(a) == n, (a, s.count(a)); s = s.replace(a, b)
r("MESH = 'stock/vehicles/land/ustnk_m1a2/meshes/ustnk_m1a2.bundledmesh'", "MESH = '%smeshes/xpak_m1a2.bundledmesh'" % D, 1); r("out = 'build/mod/vehicles/land/ustnk_m1a2/'", "out = '%s'" % O, 1); r("src = 'stock/vehicles/land/ustnk_m1a2/'", "src = '%s'" % D, 1)
r("meshes/ustnk_m1a2.bundledmesh", "meshes/xpak_m1a2.bundledmesh"); r("'ustnk_m1a2.con'", "'xpak_m1a2.con'"); r("'ustnk_m1a2.tweak'", "'xpak_m1a2.tweak'")
t = open(D + 'xpak_m1a2.tweak', newline='', encoding='latin1').read(); c = re.search(r'create Camera (\S*Driver_Camera)', t, re.I)[1]; print('camera', c); r('ustnk_m1a2_Driver_Camera', c)
s = s[:s.index('# ---- archives')]; exec(compile(s, 'build_xpak', 'exec'))
