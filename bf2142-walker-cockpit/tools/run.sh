#!/bin/sh
# geometry -> art -> unwrap -> three bakes at once -> paint -> colour map
PY="python -W ignore -B"; B=/g/Blender/blender-5.2.2-windows-x64/blender.exe
export OPENBLAS_NUM_THREADS=4 TEMP='G:\BF2142WalkerCockpit\build\tmp' TMP='G:\BF2142WalkerCockpit\build\tmp'; cd /g/BF2142WalkerCockpit
$PY tools/make_art.py; $PY tools/make_screens.py; $B -b --factory-startup -P tools/unwrap.py 2>&1 | grep "RESULT\|Error\|line " ; ($B -b build/interior.blend -P tools/faces.py 2>&1 | grep "RESULT\|Error") & ($B -b build/interior.blend -P tools/export_mesh.py 2>&1 | grep "RESULT\|Error") & wait
for w in ao light emit; do $B -b build/interior.blend -P tools/bake.py -- $w 2>&1 | grep "RESULT\|Error" & done; wait
$PY tools/paint.py && $PY tools/compose.py && $PY tools/build_mod.py
