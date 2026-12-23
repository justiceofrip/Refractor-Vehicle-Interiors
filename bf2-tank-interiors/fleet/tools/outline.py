"""Inside outline of DICE's hull and turret for laying a vehicle out (modelling axes: x right, y forward, z up)."""
import sys;sys.path[:0]=['G:/BF2AbramsInterior/fleet/tools','G:/BF2AbramsInterior/tools'];import numpy as np,kit,rig
v,tp,cx,cy=sys.argv[1],[int(x) for x in sys.argv[2].split(',')],float(sys.argv[3]),float(sys.argv[4]);zs=[float(x) for x in sys.argv[5].split(',')];S=kit.Shell(v)
print('==',v,'turret parts',tp,'about',(cx,cy));A=range(0,360,30);print('   z  '+''.join('%7d'%a for a in A)+'   (0 right, 90 front, 180 left, 270 rear)')
for z in zs:
    try: r=S.polar(tp,2,z,(cx,cy),.25);print('%5.2f '%z+''.join('%7.2f'%r[int(a/1.5)] for a in A))
    except Exception as e: print('%5.2f nothing'%z)
T=S.T[np.isin(S.Q,[0])];print('  hull: y  half-width by height, roof, floor')
for y in [float(x) for x in sys.argv[6].split(',')]:
    try: r=S.polar([0],1,y,(0,float(sys.argv[7])),.2)
    except Exception: print('%6.2f nothing'%y);continue
    o=float(sys.argv[7]);P=[(np.cos(np.radians(1.5*i))*r[i],o+np.sin(np.radians(1.5*i))*r[i]) for i in range(240)];print('%6.2f  roof %.2f floor %.2f  right side: %s'%(y,P[60][1],P[180][1],' '.join('(%.2f,%.2f)'%P[i] for i in(-40%240,-26%240,-14%240,0,14,26,40))))
