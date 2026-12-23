#!/bin/sh
# repaint -> combine -> build -> render ten views (about a minute); usage: all.sh OUTPNG
PY=python; B=/g/Blender/blender-5.2.2-windows-x64/blender.exe
export TEMP='G:\BF2AbramsInterior\build\tmp' TMP='G:\BF2AbramsInterior\build\tmp'; cd /g/BF2AbramsInterior
$PY -W ignore -B tools/paint.py && $PY -B tools/compose.py && $PY -W ignore -B tools/build_mod.py | tail -3 || exit 1
for v in "elev=0 game gunner_left loader" "elev=0 commander breech" "elev=0 gunner_back rack driver" "elev=0 down gunner_right high"; do $B -b --factory-startup -P tools/preview.py -- G:/BF2AbramsInterior/build/p3 ${2:-0.65} $v 2>&1 | grep "Error\|line " & done; wait
$PY -B tools/sheet.py $1 2 1000 build/p3/game.png build/p3/gunner_left.png build/p3/commander.png build/p3/breech.png build/p3/gunner_back.png build/p3/rack.png build/p3/loader.png build/p3/high.png build/p3/down.png build/p3/driver.png
