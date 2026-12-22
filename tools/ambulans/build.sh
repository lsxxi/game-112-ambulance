#!/bin/bash
# build.sh [full]  assembles models/ambulans.glb (without "full" only changed meshes are baked again)
cd "$(dirname "$0")"; . ./ortam.sh
"$BLENDER" -b --factory-startup -P build.py -- $1 "$SP" 2>&1 | grep -E "Error|error|File \"C|wiper|missing|UNUSED|bake|AO |tris|export|^    " | grep -v "Blender Foundation\|INFO"
