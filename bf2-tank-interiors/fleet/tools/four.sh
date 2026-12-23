#!/bin/sh
# geometry+bakes two at a time, everything else in parallel; prints only what matters
cd /g/BF2AbramsInterior; sh fleet/tools/two.sh "$@" | grep -v "sight opening\|bored\|camera now\|painted\|done"
