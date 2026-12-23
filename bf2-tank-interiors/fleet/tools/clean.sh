#!/bin/sh
# after a build: find DICE plates inside the crew space, rebuild without them, check again: clean.sh VEH
cd /g/BF2AbramsInterior; export VEH=$1 TEMP='G:\BF2AbramsInterior\build\tmp' TMP='G:\BF2AbramsInterior\build\tmp'; BL=/g/Blender/blender-5.2.2-windows-x64/blender.exe; M=$(find fleet/veh/$1/mod -name $1.bundledmesh | head -1); i(){ $BL -b --factory-startup -P fleet/tools/intrude.py -- G:/BF2AbramsInterior/$M $1 2>&1 | grep "INTRUDE\|Error"; }
echo "== $1"; i $1 | grep "outside view\|Error"; sh fleet/tools/run.sh $1 3 | grep "dropped\|winding\|Error"; i $1 | grep -v " 0 of" | head -${2:-8}
