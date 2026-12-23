"""Create or refresh mods/RiesigCockpit in the 2142 folder: a separate overlay mod. Never writes to mods/bf2142 or to the VR project."""
import os,shutil,subprocess,sys
BF=r'G:\2142\Battlefield 2142 Deluxe';SRC=BF+r'\mods\bf2142';DST=BF+r'\mods\RiesigCockpit';HERE=r'G:\BF2142WalkerCockpit\build';VR=r'G:\BF2142VR\checkpoints\v30-vehicles-parachute'
MARK=os.path.join(DST,'made_by_BF2142WalkerCockpit.txt')
if os.path.exists(DST) and not os.path.exists(MARK): sys.exit('mods/RiesigCockpit exists and is not ours; stopping')
os.makedirs(DST,exist_ok=True);open(MARK,'w').write('Overlay mod built from G:/BF2142WalkerCockpit. The linked folders point at mods/bf2142.\n')
for d in sorted(x for x in os.listdir(SRC) if os.path.isdir(os.path.join(SRC,x)) and x.lower() in ('ai','levels','localization','menu','movies','python','settings','reclamation_mappack_2025.1','shaders')):
    p=os.path.join(DST,d)
    if not os.path.lexists(p): subprocess.run(['cmd','/c','mklink','/J',p,os.path.join(SRC,d)],check=True,stdout=subprocess.DEVNULL)
    assert os.path.samefile(p,os.path.join(SRC,d)),p
skip=('clientarchives.con','serverarchives.con','mod.desc','std_archive.md5')
for f in os.listdir(SRC):
    if os.path.isfile(os.path.join(SRC,f)) and not f.lower().endswith('.zip') and f.lower() not in skip and os.path.getsize(os.path.join(SRC,f))<4e6: shutil.copyfile(os.path.join(SRC,f),os.path.join(DST,f))
for k in ('client','server'): shutil.copyfile(rf'{HERE}\RiesigPod_{k}.zip',rf'{DST}\RiesigPod_{k}.zip')
import re
def arch(kind):
    name=next(f for f in os.listdir(SRC) if f.lower()==kind+'archives.con');t=open(os.path.join(SRC,name),encoding='latin1').read().replace('\r','')
    t,n=re.subn(r'(?im)^(\s*fileManager\.mountArchive\s+)(?!mods/)(\S+)',r'\1mods/bf2142/\2',t);assert n>8,n
    open(os.path.join(DST,name),'w',newline='\r\n',encoding='latin1').write(f'fileManager.mountArchive RiesigPod_{kind}.zip Objects\n'+t);print(name,n,'archives linked');return t
for k in ('client','server'): arch(k)
d=open(os.path.join(SRC,'Mod.desc'),encoding='latin1').read();print(d[:600])
d=re.sub(r'(?is)<title>.*?</title>','<title> BF2142: Riesig Cockpit </title>',d,1);open(os.path.join(DST,'Mod.desc'),'w',encoding='latin1',newline='').write(d)
open(os.path.join(DST,'Play_RiesigCockpit_VR.bat'),'w',newline='\r\n').write(f'''@echo off
set "BF2142VR_CONFIG={VR}\\BF2142VR.ini"
"{VR}\\x86\\BF2142VRLauncher.exe" --game-dir "{BF}" --mod RiesigCockpit --windowed --presenter "{VR}\\x64\\BFVRPresenter.exe"
''')
print('RESULT installed',sorted(os.listdir(DST)))
