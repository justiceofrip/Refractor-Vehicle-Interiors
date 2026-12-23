"""Vehicle rig from the .con/.tweak pair: where every part and camera sits, in BF2 axes (X right, Y up, Z forward)."""
import re,math,numpy as np
from functools import lru_cache
DIR=dict(ustnk_m1a2='land/ustnk_m1a2',rutnk_t90='land/rutnk_t90',tnk_type98='land/tnk_type98',usapc_lav25='land/usapc_lav25',apc_btr90='land/apc_btr90',apc_wz551='land/apc_wz551',aav_tunguska='land/aav_tunguska',aav_type95='land/aav_type95',usaav_m6='land/usaav_m6',xpak_bmp3='xpak_vehicles/xpak_bmp3')
import os
def folder(n):
    for r,_,f in os.walk('G:/BF2AbramsInterior/stock/vehicles'):
        if r.replace('\\','/').endswith('/'+n): return r.replace('\\','/')
def euler(y,p,r):
    y,p,r=map(math.radians,(y,p,r));cy,sy,cp,sp,cr,sr=math.cos(y),math.sin(y),math.cos(p),math.sin(p),math.cos(r),math.sin(r)
    return np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[1,0,0],[0,cp,-sp],[0,sp,cp]])@np.array([[cr,-sr,0],[sr,cr,0],[0,0,1]])
@lru_cache(None)
def load(n):
    d=folder(n);T={};cur=None;last=None
    for ext in ('.con','.tweak'):
        p=d+'/'+n+ext
        if not os.path.exists(p): continue
        for l in open(p,encoding='latin1'):
            w=l.split()
            if len(w)<2 or w[0].lower()=='rem': continue
            c=w[0].lower()
            if c in('objecttemplate.create','objecttemplate.activesafe','objecttemplate.active'):
                k=w[-1].lower();cur=T.setdefault(k,dict(name=w[-1],kind='',kids=[],part=None,props={}));last=None
                if c.endswith('create'): cur['kind']=w[1]
            elif cur is None: continue
            elif c=='objecttemplate.addtemplate': last=dict(n=w[1].lower(),p=np.zeros(3),r=np.eye(3));cur['kids'].append(last)
            elif c=='objecttemplate.setposition' and last: last['p']=np.array([float(x) for x in w[1].split('/')])
            elif c=='objecttemplate.setrotation' and last: last['r']=euler(*[float(x) for x in w[1].split('/')])
            elif c=='objecttemplate.geometrypart': cur['part']=int(w[1])
            else: cur['props'].setdefault(c[15:],[]).append(' '.join(w[1:]))
    return T
def resolve(n):
    """[(depth, template, kind, part, position, parent part)] in vehicle space"""
    T=load(n);out=[]
    def go(k,p,R,dep,pp,seen):
        t=T.get(k)
        if t is None or k in seen: return
        q=t['part'] if t['part'] is not None else (0 if dep==0 else None)
        out.append((dep,t['name'],t['kind'],q,p,R,pp,t['props']))
        for c in t['kids']: go(c['n'],p+R@c['p'],R@c['r'],dep+1,q if q is not None else pp,seen|{k})
    go(n,np.zeros(3),np.eye(3),0,None,frozenset());return out
def parts(n):
    o={}
    for d,name,kind,q,p,R,pp,pr in resolve(n):
        if q is not None and q not in o: o[q]=(p,R,name,pp)
    return o
def cams(n): return [(name,p,pp,pr) for d,name,kind,q,p,R,pp,pr in resolve(n) if kind=='Camera']
OVERRIDE={}
_f=folder
def folder(n): return OVERRIDE.get(n) or _f(n)
def _walk(n,elev,turn):
    """resolve() with every pitch-by-mouse part raised by elev degrees and the turret turned"""
    T=load(n);out=[]
    def go(k,p,R,dep,pp,seen):
        t=T.get(k)
        if t is None or k in seen: return
        pr=t['props']
        if t['kind']!='Camera':
            if pr.get('setinputtopitch',[''])[-1].lower()=='pimouselooky' and 'passenger' not in k and 'cupola' not in k: R=R@euler(0,-elev,0)
            if pr.get('setinputtoyaw',[''])[-1].lower()=='pimouselookx' and 'passenger' not in k and 'cupola' not in k and dep==1: R=R@euler(turn,0,0)
        q=t['part'] if t['part'] is not None else (0 if dep==0 else None);out.append((t['name'],t['kind'],q,p,R))
        for c in t['kids']: go(c['n'],p+R@c['p'],R@c['r'],dep+1,q if q is not None else pp,seen|{k})
    go(n,np.zeros(3),np.eye(3),0,None,frozenset());return out
def pose(n,elev=0,turn=0):
    o={}
    for nm,kind,q,p,R in _walk(n,elev,turn):
        if q is not None and q not in o: o[q]=(p,R)
    return o
def campose(n,elev=0,turn=0): return [(nm,p,R) for nm,kind,q,p,R in _walk(n,elev,turn) if kind=='Camera']
