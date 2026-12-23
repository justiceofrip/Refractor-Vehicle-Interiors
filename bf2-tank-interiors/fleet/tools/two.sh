#!/bin/sh
# build several vehicles at once (two is comfortable): two.sh "VEH [step]" "VEH [step]"
cd /g/BF2AbramsInterior; n=0; for a in "$@"; do n=$((n+1)); sh fleet/tools/all.sh $a > build/tmp/r$n.txt 2>&1 & done; wait
for i in $(seq $n); do grep -v "RESULT\|LEAK.* 0 of\|mips\|2048\|WARN\|unwrapped\|shadow\|light pass\|painted\]" build/tmp/r$i.txt; done
