import os, shutil, glob
R = 'G:/BF2AbramsInterior/dzb2/'; shutil.rmtree(R + 'dist', ignore_errors=True); n = 0
for v in ('bf3_abrams', 'bf3_t90', 'bf4_ztz99', 'ff_l2a6m'):
    for p in glob.glob(R + 'mod/%s/**/*' % v, recursive=True):
        if os.path.isfile(p): d = R + 'dist/vehicles/land/%s/' % v + os.path.relpath(p, R + 'mod/' + v).replace('\\', '/').lower(); os.makedirs(os.path.dirname(d), exist_ok=True); shutil.copy2(p, d); n += 1
# The T-90's barrel must not kick back: in DZB2 it sinks further into the turret on every respawn. Its guns keep only the camera shake, as on DICE's own AHE_AH1Z_Gun.
p = R + 'dist/vehicles/land/bf3_t90/bf3_t90.tweak'; L = open(p, newline='', encoding='latin1').read().splitlines(True); gun, out, cut = '', [], 0
for l in L:
    w = l.split()
    if len(w) > 2 and w[0].lower() in ('objecttemplate.create', 'objecttemplate.activesafe'): gun = w[2].lower()
    if gun in ('bf3_t90_2a46m', 'bf3_t90_apgun', 'bf3_t90_atgm') and w and w[0].lower() in ['objecttemplate.recoil.' + x for x in ('recoilsize', 'recoilspeed', 'recoilspeedgb', 'recoilforce')]: cut += 1; continue
    out.append(l)
assert cut == 12, cut; open(p, 'w', newline='', encoding='latin1').write(''.join(out))
print(n, 'files'); [print(os.path.relpath(p, R + 'dist')) for p in sorted(glob.glob(R + 'dist/**/*', recursive=True)) if os.path.isfile(p)]
