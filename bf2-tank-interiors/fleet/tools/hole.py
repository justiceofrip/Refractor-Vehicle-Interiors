"""where does one ray slip through: hole.py -- MESH VEH yaw pitch  (from the gunner's camera)"""
import sys; exec(open('G:/BF2AbramsInterior/fleet/tools/leak.py').read().split("eyes = {}")[0]); T = tris(m, 0, lambda t: t.alphamode == 0 and ('interior' in t.maps[0] or 'blur_cockpit' in t.maps[0] or 'hud_c' in t.maps[0] or 'cockpit_c' in t.maps[0]), O)
e = np.array(M.EYE + M.CAM_BACK, float); y0, p0 = map(float, a[2:4]); found = 0
for y in np.arange(y0 - 3, y0 + 3, .1):
    for p in np.arange(p0 - 3, p0 + 3, .1):
        d = np.array([math.sin(math.radians(y)) * math.cos(math.radians(p)), math.cos(math.radians(y)) * math.cos(math.radians(p)), math.sin(math.radians(p))])
        if first(IN, e, d) is None: found += 1; keep = (y, p, d) if found % 40 == 1 else keep; 
        else: continue
        if found % 40 == 1 and found < 200:
            print('HOLE yaw %.1f pitch %.1f' % (y, p)); x = Vector(e); D = 0
            for _ in range(8):
                h, n, i, L = IN.ray_cast(x, Vector(d))
                if h is None: break
                D += L; print('HOLE    back face at %s dist %.3f normal %s tri %s' % (np.round(h, 3).tolist(), D, np.round(n, 2).tolist(), T[i].round(3).tolist())); x = h + Vector(d) * 1e-4
print('HOLE open samples', found, 'of 3600 (0.1 deg)')
