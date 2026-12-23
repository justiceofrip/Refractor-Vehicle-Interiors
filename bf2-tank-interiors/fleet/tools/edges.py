import sys,glob,os;os.chdir('G:/BF2AbramsInterior');sys.path[:0]=['tools'];import edge_profile as e
print('EDGE distance',e.DS)
for v in sys.argv[1:]:
    m=glob.glob('fleet/veh/%s/mod/**/%s.bundledmesh'%(v,v),recursive=True)[0];d=glob.glob('fleet/veh/%s/mod/**/*_interior_c.dds'%v,recursive=True)[0]
    a,f,c=e.profile(m,0,'_interior',d);print('EDGE %-13s median %s under60%% %s n=%d'%(v,a,f,c))
