#!/bin/bash
# game.sh "script1" ["script2" "script3"]   plays autotest scripts (see autotest.gd), each in its own window at the same time
cd "$(dirname "$0")/.."; . tools_dev/ortam.sh; i=0
for s in "$@"; do i=$((i+1)); (timeout 110 "$G" --path . --position $((40*i)),$((40*i)) -- "$SP" "$s" 2>&1 | grep -vE "^Godot|^Vulkan|^$|^Jolt|shader_cache|_initialize_cache" | head -${LINES_MAX:-80}) & done; wait
