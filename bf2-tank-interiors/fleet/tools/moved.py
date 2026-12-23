"""Everything on the vehicle except the sight, its camera and what we meant to move must stay where DICE put it: moved.py VEH ..."""
import sys, os, glob; sys.path[:0] = ['G:/BF2AbramsInterior/tools']; import numpy as np, rig
for v in sys.argv[1:]:
    A = {}; 
    for q in rig.resolve(v): A.setdefault(q[1].lower(), []).append((np.array(q[4], float), np.array(q[5], float)))
    rig.OVERRIDE[v] = os.path.dirname(glob.glob('G:/BF2AbramsInterior/fleet/veh/%s/mod/**/%s.con' % (v, v), recursive=True)[0]); rig.load.cache_clear(); B = {}
    for q in rig.resolve(v): B.setdefault(q[1].lower(), []).append((np.array(q[4], float), np.array(q[5], float)))
    out = sorted(set(A) ^ set(B)); mv = []
    for n in sorted(set(A) & set(B)):
        for (a, ra), (b, rb) in zip(A[n], B[n]):
            if np.abs(a - b).max() > 2e-3 or np.abs(ra - rb).max() > 2e-3: mv.append('%s %s->%s' % (n, a.round(2).tolist(), b.round(2).tolist()))
    print('MOVED', v, 'objects', len(A), 'missing/new', out); [print('   ', x) for x in mv]
