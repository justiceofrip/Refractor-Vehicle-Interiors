#!/bin/sh
# previews of the finished file and both checks, side by side
export TEMP='G:\BF2142WalkerCockpit\build\tmp' TMP='G:\BF2142WalkerCockpit\build\tmp'; cd /g/BF2142WalkerCockpit; B=/g/Blender/blender-5.2.2-windows-x64/blender.exe
P(){ $B -b --factory-startup -P tools/preview.py -- build/p "$@" 2>&1 | grep "Error\|line " ; }
P 1 fwd & P .6 down left right & P .6 third over back up & wait
P .6 anim=walk:10 yaw=50 tag=_w50 right fwd & ($B -b --factory-startup -P tools/holes.py 2>&1 | grep "from \|RESULT\|Error") & wait
python -B tools/sheet.py build/p/sheet.png 2 800 build/p/{down,left,right,third,over,back,up,right_w50}.png
