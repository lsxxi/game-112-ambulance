#!/bin/bash
# run.sh "mods to rebuild|-" "mods to show" view...   modules build in parallel (max 4), views render in parallel (max 3)
cd "$(dirname "$0")"; . ./ortam.sh; B="$BLENDER"; b=$1; m=$2; shift 2
flt(){ grep -E "Error|File \"C|File \".*ambulans|built |done|missing|UNUSED|exported|tris|^    " | grep -v "Blender Foundation" | sed "s/^/[$1] /"; }
if [ "$b" != "-" ]; then
 for x in ${b//,/ }; do rm -f "$SP/ok_$x"; while [ $(jobs -rp | wc -l) -ge 4 ]; do sleep .3; done; ( "$B" -b --factory-startup -P cache.py -- "$SP" $x 2>&1 | flt $x ) & done; wait
 for x in ${b//,/ }; do [ -f "$SP/ok_$x" ] || { echo "BUILD FAILED: $x"; bad=1; }; done; [ -n "$bad" ] && exit 1
fi
G=("" "" ""); i=0; for v in "$@"; do k=$((i%3)); G[$k]="${G[$k]:+${G[$k]},}$v"; i=$((i+1)); done
for g in "${G[@]}"; do [ -n "$g" ] && ( "$B" -b --factory-startup -P t_view.py -- "$SP" "$g" $m 2>&1 | flt "$g" ) & done; wait
