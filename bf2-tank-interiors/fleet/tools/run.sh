#!/bin/sh
# One vehicle through the whole chain: run.sh VEH [from-step 1..4]  (1 geometry+bakes, 2 paint, 3 mesh, 4 pictures)
VEH=$1; export VEH; export VROOT=G:/BF2AbramsInterior/fleet/veh/$VEH; W=/g/BF2AbramsInterior/fleet/veh/$VEH; T=G:/BF2AbramsInterior/fleet/tools; mkdir -p $W/build
PY="python -W ignore -B"; B="/g/Blender/blender-5.2.2-windows-x64/blender.exe -b"; export TEMP='G:\BF2AbramsInterior\build\tmp' TMP='G:\BF2AbramsInterior\build\tmp'; cd $W; S=${2:-1}
t0=$(date +%s); el(){ echo "  [$(( $(date +%s) - t0 )) s] $1"; }
if [ $S -le 1 ]; then
  A=$(sed -n "s/.*ART_SET = '[^']*', '\([a-z]*\)'.*/\1/p" ../../vehicles/$VEH.py); cp ../../art/$A.png build/art.png; cp ../../art/${A}_emit.png build/art_emit.png; cp ../../../build/art.json build/art.json
  $B --factory-startup -P $T/unwrap.py > build/unwrap.log 2>&1; grep "RESULT\|Error" build/unwrap.log; el unwrapped
  $B build/interior.blend -P $T/bake.py -- light > build/bake_light.log 2>&1 & L=$!; $B build/interior.blend -P $T/bake.py -- emit > build/bake_emit.log 2>&1 & E=$!; $B build/interior.blend -P $T/export_mesh.py > build/export.log 2>&1 & X=$!
  $B build/interior.blend -P $T/bake.py -- ao > build/bake_ao.log 2>&1 & Q=$!; $B build/interior.blend -P $T/faces.py 2>&1 | grep "RESULT\|Error"; wait $Q; el "shadow pass"; $PY $T/paint.py || exit 1; el painted; wait $L $E $X; grep -h "RESULT\|Error" build/bake_*.log build/export.log; el "light pass"
  $PY $T/compose.py || exit 1
elif [ $S -le 2 ]; then $PY $T/paint.py && $PY $T/compose.py || exit 1; fi
if [ $S -le 3 ]; then $PY $T/build_vehicle.py $VEH || exit 1; fi; el done
