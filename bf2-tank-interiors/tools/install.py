"""Create or refresh G:/Battlefield 2/mods/AbramsInterior: a separate overlay mod. Never writes to bf2 or BF2-VR files."""
import os, shutil, subprocess, sys
BF = r'G:\Battlefield 2'; SRC = BF + r'\mods\bf2'; DST = BF + r'\mods\AbramsInterior'; HERE = r'G:\BF2AbramsInterior\build'
MARK = os.path.join(DST, 'made_by_BF2AbramsInterior.txt')
if os.path.exists(DST) and not os.path.exists(MARK):
    sys.exit('mods/AbramsInterior exists and is not ours; stopping')
os.makedirs(DST, exist_ok=True)
open(MARK, 'w').write('Overlay mod built from G:/BF2AbramsInterior. The linked folders point at mods/bf2.\n')
for d in ('AI', 'Levels', 'Localization', 'menu', 'Movies', 'python', 'Settings', 'shaders'):
    p = os.path.join(DST, d)
    if not os.path.lexists(p):
        subprocess.run(['cmd', '/c', 'mklink', '/J', p, os.path.join(SRC, d)], check=True, stdout=subprocess.DEVNULL)
    assert os.path.samefile(p, os.path.join(SRC, d)), p
for f in ('BF2.mew', 'DefaultEnvMap.tweak', 'GameLogicInit.con', 'Ingame.mep', 'Locale', 'mod.png', 'mod_icon.png'):
    shutil.copyfile(os.path.join(SRC, f), os.path.join(DST, f))
for k in ('client', 'server'):
    shutil.copyfile(rf'{HERE}\AbramsInterior_{k}.zip', rf'{DST}\AbramsInterior_{k}.zip')
def w(n, t): open(os.path.join(DST, n), 'w', newline='\r\n').write(t)
m = 'fileManager.mountArchive '
w('ClientArchives.con', m + 'AbramsInterior_client.zip Objects\n' + ''.join(f'{m}mods/bf2/{a}_client.zip {b}\n' for a, b in (('Objects', 'Objects'), ('Common', 'Common'), ('Menu', 'Menu'), ('Fonts', 'Fonts'), ('Shaders', 'Shaders'), ('Booster', 'Objects'))))
w('ServerArchives.con', m + 'AbramsInterior_server.zip Objects\n' + ''.join(f'{m}mods/bf2/{a}_server.zip {b}\n' for a, b in (('Objects', 'Objects'), ('Menu', 'Menu'), ('Common', 'Common'), ('Booster', 'Objects'))))
w('Init.con', 'rem *** BF2: M1A2 interior (skip intro movies) ***\n')
w('Mod.desc', '<mod>\n\t<title> BF2: M1A2 Interior </title>\n\t<desc> A modelled crew compartment for the M1A2. </desc>\n\t<url> </url>\n\t<logo> mod.png </logo>\n\t<icon> mod_icon.png </icon>\n\t<music> common/sound/menu/music/menu_music.ogg </music>\n\t<version> 0.1 </version>\n</mod>\n')
for name, exe, extra in (('Play_AbramsInterior_VR.bat', 'BF2-VR.exe', ''), ('Play_AbramsInterior_Desktop.bat', 'BF2.exe', ' +fullscreen 0 +szx 1600 +szy 900')):
    open(os.path.join(DST, name), 'w', newline='\r\n').write(f'@echo off\ncd /d "{BF}"\nstart "" "{BF}\\{exe}" +modPath mods/AbramsInterior +menu 1{extra}\n')
print('RESULT installed', sorted(os.listdir(DST)))
