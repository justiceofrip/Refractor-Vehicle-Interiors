#!/bin/sh
# pictures of a built vehicle: shots.sh VEH [scale] -> fleet/veh/VEH/shots/*.png and sheet.png
VEH=$1; export VEH; PY="python -W ignore -B"; T=/g/BF2AbramsInterior/fleet/tools; cd /g/BF2AbramsInterior; export TEMP='G:\BF2AbramsInterior\build\tmp' TMP='G:\BF2AbramsInterior\build\tmp'
D=G:/BF2AbramsInterior/fleet/veh/$VEH; M=$(find fleet/veh/$VEH/mod -name $VEH.bundledmesh | head -1); A=$($PY -c "
import sys;sys.path[:0]=['fleet/tools'];import model
m=model.m;L=([m.CAMERA] if m.SPR is not None else [])+list(getattr(m,'SHOTCAMS',[]))+['%.3f,%.3f,%.3f,%g,%g,%g,%s'%(p[0],p[2],p[1],y,q,f,n) for n,(p,y,q,f) in m.VIEWS.items()];print(' '.join(L))" | tr -d '\r')
rm -f $D/shots/*.png; set -- ${2:-0.6} $A; SC=$1; shift; N=$(( ($# + 2) / 3 )); i=0; while [ $# -gt 0 ]; do C=""; k=0; while [ $k -lt $N ] && [ $# -gt 0 ]; do C="$C $1"; shift; k=$((k+1)); done; i=$((i+1)); /g/Blender/blender-5.2.2-windows-x64/blender.exe -b --factory-startup -P fleet/tools/look.py -- G:/BF2AbramsInterior/$M $VEH $D/shots $SC $C > $D/build/look$i.log 2>&1 & done; wait
grep -h "Error\|NO TEX" $D/build/look*.log; $PY tools/sheet.py $D/sheet.png 3 640 $(ls -tr $D/shots/*.png | grep -v sheet)
