#!/bin/sh
# draw.sh VEH ELEV NAME [view]  -> screen/out/NAME/*.png
cd /g/BF2AbramsInterior/screen; PY="python -W ignore -B"; export SCENE=G:/BF2AbramsInterior/screen/out/scene.png
M=$($PY -c "exec(open('screen_mesh.py',encoding='utf8').read().split('if __name__')[0]);v='$1';rig.OVERRIDE[v]=folder(v);print(meshfile(v),v,(['$4'] if '$4' else [c[0] for c in rig.cams(v) if np.abs(c[1]-rig.parts(v)[PART[v]][0]-EYE).max()<.01] or [c[0] for c in rig.cams(v)])[0])")
set -- $M $2 $3; nice -n 19 /g/Blender/blender-5.2.2-windows-x64/blender.exe -b --factory-startup -P look.py -- $1 $2 G:/BF2AbramsInterior/screen/out/$5 .5 elev=$4 $3 > out/$5.log 2>&1; grep -i "error\|NO TEX" out/$5.log
