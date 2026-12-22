#!/bin/bash
# shot.sh view[:flags] ...   studio pictures, two Godot windows share the views
cd "$(dirname "$0")/.."; . tools_dev/ortam.sh
A=(); B=(); i=0; for v in "$@"; do if [ $((i%2)) = 0 ]; then A+=("$v"); else B+=("$v"); fi; i=$((i+1)); done
timeout 100 "$G" --path . res://tools_dev/shot.tscn --position 50,50 -- "$SP" "${A[@]}" 2>&1 | grep -E "ERROR|error|at:" | head -20 &
[ ${#B[@]} -gt 0 ] && timeout 100 "$G" --path . res://tools_dev/shot.tscn --position 90,90 -- "$SP" "${B[@]}" 2>&1 | grep -E "ERROR|error|at:" | head -20 & wait
