"""The gun must be the very bytes the game is known to draw (0.3.3): same triangles, same corners, for all four tanks."""
exec(open('G:/BF2AbramsInterior/screen/screen_mesh.py',encoding='utf8').read().split("if __name__")[0])
def gun(p):
    m=b.BundledMesh.load(p); raw=np.frombuffer(bytes(m.verts),'u1').reshape(m.vnum,-1); io=m.attr(2)[0]; o=[]
    for t in m.geoms[0][0].mats:
        if 'ockpit' in t.technique: continue
        I=np.array(m.indices[t.istart:t.istart+t.inum],int).reshape(-1,3)+t.vstart; I=I[raw[I[:,0],io]==3]
        if len(I): o.append((t.technique,tuple(t.maps),raw[I].tobytes()))
    return o
for v in DZ: rig.OVERRIDE[v]=folder(v); A,B_=gun(R+'screen/before/%s.bundledmesh'%v),gun(meshfile(v)); print('PASS' if A==B_ and A else 'FAIL','gun unchanged',v,len(A))
