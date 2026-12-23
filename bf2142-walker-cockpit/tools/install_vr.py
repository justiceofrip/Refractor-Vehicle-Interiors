"""G:/BF2142WalkerCockpit/Game: a stand-in game folder linked to the current VR client, plus mods/RiesigCockpit. Writes nothing inside the VR project."""
import os,subprocess,re,shutil
C=r'G:\BF2142VR\local\multiplayer-lab\Client';G=r'G:\BF2142WalkerCockpit\Game';D=G+r'\mods\RiesigCockpit';B=C+r'\mods\bf2142'
def junction(p,t):
    if not os.path.lexists(p): subprocess.run(['cmd','/c','mklink','/J',p,t],check=True,stdout=subprocess.DEVNULL)
    assert os.path.samefile(p,t),p
os.makedirs(D,exist_ok=True)
for n in os.listdir(C):
    s,p=os.path.join(C,n),os.path.join(G,n)
    if n.startswith('.') or n=='mods': continue
    if os.path.isdir(s): junction(p,s)
    elif not os.path.exists(p): shutil.copyfile(s,p)
junction(G+r'\mods\bf2142',B)
for n in os.listdir(B):
    s,p=os.path.join(B,n),os.path.join(D,n)
    if os.path.isdir(s):
        if n.strip()==n and n!='Objects': junction(p,s)
    elif not n.lower().endswith(('.zip','.md5')) and n.lower() not in ('clientarchives.con','serverarchives.con'): shutil.copyfile(s,p)
for k in ('Client','Server'):
    t,c=re.subn(r'(?im)^(\s*fileManager\.mountArchive\s+)(?!mods/)(\S+)',r'\1mods/bf2142/\2',open(B+rf'\{k}Archives.con',encoding='latin1').read());assert c>8
    open(D+rf'\{k}Archives.con','w',encoding='latin1').write(f'fileManager.mountArchive RiesigPod_{k.lower()}.zip Objects\n'+t);shutil.copyfile(rf'G:\BF2142WalkerCockpit\build\RiesigPod_{k.lower()}.zip',D+rf'\RiesigPod_{k.lower()}.zip')
    for l in open(D+rf'\{k}Archives.con'):
        w=l.split()
        if len(w)>2: assert os.path.exists(os.path.join(G,w[1]) if '/' in w[1] else os.path.join(D,w[1])),l
# ---- my own build of the VR client with live screens (vrsrc), in my own folder; settings start as a copy of the player's
R=C+r'\BF2142VR';V=r'G:\BF2142WalkerCockpit\VR';S=r'G:\BF2142WalkerCockpit\vrsrc\build'
for d in (V+r'\x86',V+r'\x64'): os.makedirs(d,exist_ok=True)
for a,b in ((S+r'\bf2142-x86\bf2142\BF2142VRClient.dll',V+r'\x86'),(S+r'\bf2142-x86\bf2142\BF2142VRLauncher.exe',V+r'\x86'),(S+r'\bf2142-x64\BFVRPresenter.exe',V+r'\x64')): shutil.copy2(a,b)
for n in ('assets','runtime'): shutil.copytree(R+r'\runtime\x64\\'[:-1]+n,V+'\\x64\\'+n,dirs_exist_ok=True)
for a,b in ((R+r'\BF2142VR.ini',V+r'\BF2142VR.ini'),(R+r'\runtime\x64\UserConfig.txt',V+r'\x64\UserConfig.txt')):
    if not os.path.exists(b): shutil.copyfile(a,b)
def bat(name,args,env=''):
    open('G:\\BF2142WalkerCockpit\\'+name,'w').write(f'''@echo off
rem BF2142VR_WALKER_SCREENS: empty = one camera per frame, full = all three every frame (heavier), off = see-through screens
set "BF2142VR_CONFIG={V}\\BF2142VR.ini"
set "BFVR_USER_CONFIG_PATH={V}\\x64\\UserConfig.txt"
set BFVR_DIAGNOSTICS=off
{env}"{V}\\x86\\BF2142VRLauncher.exe" --game-dir "{G}" --mod RiesigCockpit --windowed {args}
if errorlevel 1 pause
''')
bat('Play_RiesigCockpit_VR.bat',f'--presenter "{V}\\x64\\BFVRPresenter.exe" --headset-resolution','set BF2142VR_GPU_TRANSFER=dx9ex\nset BF2142VR_EX_MANAGED_UPLOAD=1\n')
bat('Play_RiesigCockpit_Desktop.bat','--desktop-vr')
print('RESULT',sorted(os.listdir(V+r'\x86')),sorted(os.listdir(V+r'\x64')))
