# shared by build.sh and run.sh: where Blender is and where the cache goes. Override with BLENDER=... SP=...
BLENDER="${BLENDER:-/c/Program Files/Blender Foundation/Blender 5.3/blender.exe}"
[ -x "$BLENDER" ] || BLENDER="$(command -v blender)" || { echo "Blender not found, set BLENDER=/path/to/blender"; exit 1; }
SP="${SP:-$(cd ../.. && { pwd -W 2>/dev/null || pwd; })/.cache}"; mkdir -p "$SP"
