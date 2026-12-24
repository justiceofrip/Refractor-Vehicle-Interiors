import os, shutil, glob
R = 'G:/BF2AbramsInterior/dzb2/'; shutil.rmtree(R + 'dist', ignore_errors=True); n = 0
for v in ('bf3_abrams', 'bf3_t90', 'bf4_ztz99', 'ff_l2a6m'):
    for p in glob.glob(R + 'mod/%s/**/*' % v, recursive=True):
        if os.path.isfile(p): d = R + 'dist/vehicles/land/%s/' % v + os.path.relpath(p, R + 'mod/' + v).replace('\\', '/').lower(); os.makedirs(os.path.dirname(d), exist_ok=True); shutil.copy2(p, d); n += 1
print(n, 'files'); [print(os.path.relpath(p, R + 'dist')) for p in sorted(glob.glob(R + 'dist/**/*', recursive=True)) if os.path.isfile(p)]
