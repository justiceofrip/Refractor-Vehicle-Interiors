import sys;sys.path.insert(0,'tools');import rig,numpy as np
for n in ['ustnk_m1a2']+sys.argv[1:]:
    T=rig.load(n);par={}
    for k,t in T.items():
        for c in t['kids']: par.setdefault(c['n'],(k,c['p']))
    print('=====',n)
    for k,t in T.items():
        if t['kind']!='Camera': continue
        ch=[];x=k
        while x: ch.append(x);x=par.get(x,(None,))[0]
        for x in ch:
            q=T[x];p=q['props'];g=lambda a:p.get(a,['-'])[-1]
            print('  ' if x!=k else ' *',q['name'],q['kind'],'part',q['part'],'at',par[x][1].round(3).tolist() if x in par else '','| yaw',g('setinputtoyaw'),'pitch',g('setinputtopitch'),'min',g('setminrotation'),'max',g('setmaxrotation'),'spd',g('setmaxspeed'),*(['sub',p.get('cockpitsubgeom'),'relOff',p.get('hasrelativeoffset'),p.get('relativepositionoffset'),'piv',p.get('setpivotposition'),'sun',p.get('insidestaticsuncolor'),p.get('insidestaticsunambientcolor'),'fov',p.get('insidefov')] if q['kind']=='Camera' else []))
