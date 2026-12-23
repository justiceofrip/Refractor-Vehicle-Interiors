"""Pod into the Riesig's first-person geometry, camera into the pod, mod archives. Reads stock/, writes build/ only."""
import os,re,sys,io,zipfile,contextlib,numpy as np
sys.path.insert(0,'tools');import bf2mesh as b, model, hullfit
with contextlib.redirect_stdout(io.StringIO()): sys.argv=['x'];import sweep as S
rig=S.rig;R='vehicles/us_heavy_mech/';OUT='build/mod/'+R
SRC='stock/pristine/us_heavy_mech.bundledmesh';TEX='objects/vehicles/us_heavy_mech/textures/riesig_pod_c.dds'
m=b.BundledMesh.load(SRC);d=dict(np.load('build/interior.npz'));B=lambda v:v[:,[0,2,1]]
def pack(pos,nrm,tan,uv,sgn):
    """loops (Blender axes, ccw) -> vertex bytes + indices in the game's axes"""
    pos,nrm,tan=B(pos.astype(float)),B(nrm),B(tan);uv=uv.copy();uv[:,1]=1-uv[:,1];fl=(sgn<0).astype(int)
    key=np.concatenate([np.round(pos,5),np.round(nrm,3),np.round(uv,6),fl[:,None]],1);_,first,inv=np.unique(key,axis=0,return_index=True,return_inverse=True);tri=inv.reshape(-1,3)[:,::-1]
    e=lambda i:pos[first][tri[:,i]];tri=tri[np.linalg.norm(np.cross(e(1)-e(0),e(2)-e(0)),axis=1)>1e-9];n=len(first);assert n<65536
    vb=np.zeros((n,m.stride),'u1');put=lambda o,a:vb.__setitem__((slice(None),slice(o,o+4*a.shape[1])),np.ascontiguousarray(a,'<f4').view('u1').reshape(n,-1))
    at=lambda u:m.attr(u)[0];put(at(0),pos[first]);put(at(3),nrm[first]);put(at(5),uv[first]);put(at(6),tan[first]);vb[:,at(2)+2]=fl[first];return vb,tri,pos[first]   # part 0 = the hips
lod=m.geoms[0][0];hull=lod.mats[0];fv=np.frombuffer(bytes(m.verts),'<f4').reshape(m.vnum,-1);bv=np.frombuffer(bytes(m.verts),'u1').reshape(m.vnum,-1)
# ---- DICE's first-person walker: keep legs and barrels, drop what would pass through the pod
hi=np.array(m.indices[hull.istart:hull.istart+hull.inum]).reshape(-1,3);q=bv[hi[:,0]+hull.vstart,24];cnt=np.bincount(q,minlength=49)
P=fv[hull.vstart:hull.vstart+hull.vnum,:3].astype(float);T=P[hi]                         # part-local triangles, x right y up z fwd
gp={n:p for n,p in S.gp.items()};bone={gp[n]:i for i,n in enumerate(S.names)}
SH=hullfit.planes();DEEP=.10                                                             # the shell is 13 cm thick: a part may graze it, not come through
import glob
hit=np.zeros(len(hi),bool);legs=np.isin(q,range(27,49))
def boxhit(t):                                                                          # corners, edge middles and centre of each triangle against the pod's real shape
    return (hullfit.depth(np.concatenate([t,t.mean(1,keepdims=True),(t+np.roll(t,1,1))/2],1),SH)>DEEP).any(1)
anim=[rig.baf(p)[::1] for p in sorted(glob.glob('stock/us_heavy_mech/animations/*.baf'))]
for nf,A in anim:
    for k in range(0,nf,3):
        for pt in range(27,49):
            i=bone[pt];M=rig.M(A[i][k][:4],A[i][k][4:]);s=q==pt;hit[s]|=boxhit(T[s]@M[:3,:3].T+M[:3,3])
stub=np.isin(q,[p for p in range(49) if cnt[p]<=2]);frame=q==10                          # one-triangle markers, and the visor frame made for the old camera spot
print('left out: legs',{int(p):'%d of %d'%((hit&(q==p)).sum(),cnt[p]) for p in np.unique(q[hit])},'markers',stub.sum(),'visor',frame.sum())
new=hi.copy();dead=hit|stub|frame;new[dead]=new[dead][:,:1]                              # collapsed, not removed: every rig part keeps its vertices
# ---- closed gun housings on the torso (part 10) so they turn with the barrels; surfaces cut from DICE's own hull sheet
A_=dict(bar=(85,600,318,630),side=(196,490,291,592),end=(264,198,334,306),top=(28,372,118,520))
gp_,gn_,gu_=[],[],[]
def face4(q,a,flip=False):
    """q: 4 corners in TURRET space (x right, y fwd, z up), ccw from outside"""
    x0,y0,x1,y1=[c/1024 for c in A_[a]];w=[(x0,1-y1),(x1,1-y1),(x1,1-y0),(x0,1-y0)];q=[np.array(c,float) for c in q];n=np.cross(q[1]-q[0],q[2]-q[0]);n/=np.linalg.norm(n)
    for a_ in (0,1,2,0,2,3): gp_.append(q[a_]);gn_.append(n);gu_.append(w[a_])
def block_(c,R,sx,sy,sz,ch,sk):
    """long box along local y, its long edges cut off"""
    c=np.array(c,float);h=[(-sx+ch,-sz),(sx-ch,-sz),(sx,-sz+ch),(sx,sz-ch),(sx-ch,sz),(-sx+ch,sz),(-sx,sz-ch),(-sx,-sz+ch)];P=lambda e:[c+R@np.array([x,e*sy,z]) for x,z in h];a,b_=P(-1),P(1)
    for i in range(8): j=(i+1)%8;face4((a[i],a[j],b_[j],b_[i]),sk[0] if i in (2,6) else sk[1] if i in (0,4) else 'bar')
    for e,o in ((a,1),(b_,-1)):
        for q in ((0,1,2,7),(7,2,3,6),(6,3,4,5)): t=[e[k] for k in q];face4(t if o>0 else [t[1],t[0],t[3],t[2]],'end')
for sx in (1,-1):
    a_=np.arctan2(1.93,1.48);I3=np.eye(3);block_((sx*1.481,2.115,-.570),I3,.215,.175,.215,.075,('side','top'))           # housing round the back of the barrels
gp_,gn_,gu_=map(np.array,(gp_,gn_,gu_))
W0=gp_[:,[0,2,1]];cn=0
for nf,A in anim:
    for k in range(0,nf,3):
        M=rig.M(A[1][k][:4],A[1][k][4:])
        for yaw in range(0,360,20):
            e=np.radians(yaw);Y=np.array([[np.cos(e),0,np.sin(e)],[0,1,0],[-np.sin(e),0,np.cos(e)]]);cn=max(cn,float(hullfit.depth((W0@Y.T+[0,.4805,-.0429])@M[:3,:3].T+M[:3,3],SH).max()))
assert cn<DEEP;print('gun housings %d tris, deepest into the capsule shell at any time: %.3f m'%(len(gp_)//3,cn))
vg_,tg_,_=pack(gp_,gn_,np.tile([1.,0,0],(len(gp_),1)),gu_.astype(float),np.ones(len(gp_)));vg_[:,m.attr(2)[0]]=10
base,ib=m.vnum,len(m.indices);hv=bytes(m.verts[hull.vstart*m.stride:(hull.vstart+hull.vnum)*m.stride]);m.verts+=hv+vg_.tobytes();m.indices+=new.reshape(-1).tolist()+(tg_.reshape(-1)+hull.vnum).tolist()
hull.vstart,hull.istart,hull.inum,hull.vnum=base,ib,new.size+tg_.size,hull.vnum+len(vg_)
def add(vb,tri,tech,maps,alpha=0,fx=None):
    t=b.Material();t.fx=fx or hull.fx;t.technique=tech;t.maps=maps;t.alphamode=alpha;t.u4,t.u5=hull.u4,hull.u5;t.vstart,t.vnum,t.istart,t.inum=m.vnum,len(vb),len(m.indices),tri.size;m.verts+=vb.tobytes();m.indices+=tri.reshape(-1).tolist();return t
vb,tri,pv=pack(d['pos'],d['nrm'],d['tan'],d['uv'],d['sgn']);pod=add(vb,tri,'Cockpit',[TEX,'Common\\Textures\\SpecularLUT_pow36.dds'])
ov=m.geoms[0][0].mats[1];assert ov.technique=='AlphaCockpitNoHemiLight'                       # DICE's own nose-camera layer material, on my three screens
T_='objects/vehicles/us_heavy_mech/textures/';scr=[]
COUNT=dict(main=1987,side=1999)                                                      # no other BF2142 mesh has these (tools/count_free.py): how the VR client knows the screens
def split(T,n):
    """[[(pos,uv)*3]...] cut at its longest edges until there are exactly n triangles, neighbours kept joined"""
    key=lambda q:tuple(np.round(q[0],6));L=lambda a,b_:np.linalg.norm(a[0]-b_[0])
    while len(T)<n:
        E={}
        for i,t_ in enumerate(T):
            for k in range(3): E.setdefault(frozenset((key(t_[k]),key(t_[(k+1)%3]))),[]).append((i,k))
        c=sorted(((L(T[v[0][0]][v[0][1]],T[v[0][0]][(v[0][1]+1)%3]),j) for j,v in enumerate(E.values())),reverse=True);V_=list(E.values());used=set();new_=[]
        for _,j in c:                                                                    # one sweep: every edge whose triangles are still whole
            v=V_[j];room=n-len(T)-len(new_)
            if room<len(v) or any(i in used for i,_ in v): continue
            if room>1 and _<c[0][0]*.55: break
            for i,k in v:
                a_,b_,c_=T[i][k],T[i][(k+1)%3],T[i][(k+2)%3];h=((a_[0]+b_[0])/2,(a_[1]+b_[1])/2);used.add(i);T[i]=[a_,h,c_];new_.append([h,b_,c_])
        T+=new_
    assert len(T)==n;return T
for name in ('main','side'):
    gl,gu,gn=[],[],[];TT=[]
    for nm,vs,uv,n in model.glass:
        if nm!=name: continue
        half=0 if name=='main' or np.mean([v_[0] for v_ in vs])<0 else .5                # both side screens share one picture: left half, right half
        W=lambda k:(np.array(vs[k],float),np.array((uv[k][0]*(1 if name=='main' else .5)+half,uv[k][1]),float));TT.append((n,[[W(0),W(i),W(i+1)] for i in range(1,len(vs)-1)]))
    for j,(n,t_) in enumerate(TT):
        for q_ in split(t_,COUNT[name]//len(TT)+(j<COUNT[name]%len(TT))):
            for p_,u_ in q_: gl.append(p_);gu.append(u_);gn.append(n)
    gl,gu,gn=map(np.array,(gl,gu,gn));vg,tg,_=pack(gl,gn,np.tile([1.,0,0],(len(gl),1)),gu.astype(float),np.ones(len(gl)));scr.append(add(vg,tg,ov.technique,[T_+'riesig_screen_%s_c.dds'%name,T_+'riesig_screen_b.dds','Common\\Textures\\SpecularLUT_pow36.dds'],1,ov.fx))
lod.mats=[hull,pod]+scr;lod.bmin=tuple(float(x) for x in np.minimum(lod.bmin,pv.min(0)));lod.bmax=tuple(float(x) for x in np.maximum(lod.bmax,pv.max(0)))
for x in ('meshes','textures'): os.makedirs(OUT+x,exist_ok=True)
data=m.dump();open(OUT+'meshes/us_heavy_mech.bundledmesh','wb').write(data)
v=b.BundledMesh.load(OUT+'meshes/us_heavy_mech.bundledmesh');s=b.BundledMesh.load(SRC);assert v.dump()==data and v.verts[:len(s.verts)]==s.verts and v.indices[:len(s.indices)]==s.indices
for k in (1,2):
    for x,y in zip(v.geoms[k],s.geoms[k]): assert [vars(a) for a in x.mats]==[vars(a) for a in y.mats]
a=np.frombuffer(bytes(v.verts),'<f4').reshape(v.vnum,-1)
for t in v.geoms[0][0].mats:
    I=np.array(v.indices[t.istart:t.istart+t.inum]).reshape(-1,3);assert I.max()<t.vnum and t.vstart+t.vnum<=v.vnum and t.vnum<65536;p=a[t.vstart:t.vstart+t.vnum];fn=np.cross(p[I[:,1],:3]-p[I[:,0],:3],p[I[:,2],:3]-p[I[:,0],:3]);w=np.linalg.norm(fn,axis=1)>1e-9
    if t is v.geoms[0][0].mats[1]:
        k=np.where(((fn*p[I[:,0],3:6]).sum(1)<=0)&w)[0]
        for x in k: print('  facing',p[I[x],:3].mean(0).round(3),'n',p[I[x,0],3:6].round(2),'f',(fn[x]/np.linalg.norm(fn[x])).round(2),'area cm2 %.2f'%(np.linalg.norm(fn[x])*5000))
    print(t.technique,'%d verts %d tris, winding %.4f'%(t.vnum,len(I),((fn*p[I[:,0],3:6]).sum(1)>0)[w].mean()),t.maps[0])
# ---- rig: the camera leaves the swinging torso for its own yaw + pitch bundles on the hips, same limits and speeds as the guns
con=open('stock/us_heavy_mech/us_heavy_mech.con',newline='').read();tw=open('stock/us_heavy_mech/us_heavy_mech.tweak',newline='').read();NL='\r\n' if '\r\n' in tw else '\n';tw=tw.replace('\r\n','\n')
def block(name):
    i=tw.index('ObjectTemplate.activeSafe RotationalBundle %s\n'%name);j=tw.find('\nObjectTemplate.activeSafe',i+5);k=tw.find('\nObjectTemplate.create ',i+5);return tw[i:min(x for x in (j,k,len(tw)) if x>0)]
def once(a,c):
    global tw;assert tw.count(a)==1,(tw.count(a),a);tw=tw.replace(a,c)
once('ObjectTemplate.addTemplate us_heavy_mech_Camera\nObjectTemplate.setPosition -9.14022e-005/0.106172/-0.748092\n','')
once('ObjectTemplate.addTemplate us_heavy_mech_MechLegs\n','ObjectTemplate.addTemplate us_heavy_mech_PodYaw\nObjectTemplate.setPosition %g/%g/%g\nObjectTemplate.addTemplate us_heavy_mech_MechLegs\n'%(model.EYE[0],model.EYE[2],model.EYE[1]))
def bundle(name,like,kid):
    keep=[l for l in block(like).split('\n')[1:] if re.match(r'ObjectTemplate\.(setMinRotation|setMaxRotation|setMaxSpeed|setAcceleration|setDeAcceleration|setInputTo|setNetworkableInfo|floaterMod|set[A-Z]\w*Reset)',l)]
    return '\n'.join(['ObjectTemplate.create RotationalBundle '+name,'ObjectTemplate.createdInEditor 1']+keep+['ObjectTemplate.hasMobilePhysics 0','ObjectTemplate.addTemplate '+kid,'ObjectTemplate.setPosition 0/0/0',''])+'\n'
add_=bundle('us_heavy_mech_PodYaw','US_heavy_mech_turret','us_heavy_mech_PodPitch')+bundle('us_heavy_mech_PodPitch','US_heavy_mech_cam_cyl','us_heavy_mech_Camera')
i=tw.index('ObjectTemplate.create Camera us_heavy_mech_Camera\n');j=tw.index('ObjectTemplate.activeSafe Sound S_us_heavy_mech_Camera_RotationRpm');cam=tw[i:j]
for a_,c_ in (('relativePositionOffset 0/1/0','relativePositionOffset 0/0/0'),('insideStaticSunDirection 0/0/0','insideStaticSunDirection 0/-1/0'),('insideStaticSunColor 0/0/0','insideStaticSunColor 0.25/0.25/0.25'),('insideStaticSunAmbientColor 0/0/0','insideStaticSunAmbientColor 0.88/0.88/0.88')): assert cam.count(a_)==1,a_;cam=cam.replace(a_,c_)
tw=tw[:i]+add_+cam+tw[j:]
open(OUT+'us_heavy_mech.con','w',newline='').write(con);open(OUT+'us_heavy_mech.tweak','w',newline='').write(tw.replace('\n',NL));TX=['riesig_pod_c.dds','riesig_screen_main_c.dds','riesig_screen_side_c.dds','riesig_screen_b.dds']
for x in TX: open(OUT+'textures/'+x,'wb').write(open('textures/'+x,'rb').read())
def arc(n,fs):
    with zipfile.ZipFile('build/'+n,'w',zipfile.ZIP_DEFLATED) as z:
        for f in fs: z.write('build/mod/'+f,f)
    print(n,os.path.getsize('build/'+n))
arc('RiesigPod_client.zip',[R+'us_heavy_mech.con',R+'us_heavy_mech.tweak',R+'meshes/us_heavy_mech.bundledmesh']+[R+'textures/'+x for x in TX]);arc('RiesigPod_server.zip',[R+'us_heavy_mech.con',R+'us_heavy_mech.tweak'])

# ---- what the VR client needs to know to put live pictures on the screens (vrsrc/src/bf2142/WalkerScreens.cpp)
F3=lambda v:'{%.6ff,%.6ff,%.6ff}'%tuple(v[i] for i in (0,2,1));rows=[]
for nm,left in (('main',None),('side',True),('side',False)):
    vs,uv=next((np.array(g[1]),np.array(g[2])) for g in model.glass if g[0]==nm and (left is None or (np.mean([p[0] for p in g[1]])<0)==left))
    k_=np.linalg.lstsq(np.c_[uv,np.ones(len(uv))],vs,rcond=None)[0];rows.append(' {%s,%s,%s,%.4ff,%.4ff},'%(F3(k_[2]),F3(k_[0]),F3(k_[1]),np.linalg.norm(k_[0]),np.linalg.norm(k_[1])))
n3=[t.inum//3 for t in v.geoms[0][0].mats];assert n3[2:]==[COUNT['main'],COUNT['side']] and n3[1] not in (n3[0],*COUNT.values())
if os.path.isdir('vrsrc/src/bf2142'): open('vrsrc/src/bf2142/WalkerMesh.inl','w').write('// Written by tools/build_mod.py from the finished mesh.\nnamespace bfvr::bf2142::walkerMesh {\nconstexpr unsigned front=%d,sides=%d,capsule=%d; // triangles\nconst std::array<WalkerScreen,3> screens{{\n%s\n}};\n}\n'%(n3[2],n3[3],n3[1],'\n'.join(rows)))
