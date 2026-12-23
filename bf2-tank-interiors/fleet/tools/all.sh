#!/bin/sh
# whole chain + leak check + pictures: all.sh VEH [from-step] [scale]
cd /g/BF2AbramsInterior; sh fleet/tools/run.sh $1 ${2:-1} || exit 1; export VEH=$1; M=$(find fleet/veh/$1/mod -name $1.bundledmesh | head -1)
/g/Blender/blender-5.2.2-windows-x64/blender.exe -b --factory-startup -P fleet/tools/leak.py -- G:/BF2AbramsInterior/$M $1 2>&1 | grep "LEAK\|Error" & sh fleet/tools/shots.sh $1 ${3:-0.5}; wait
