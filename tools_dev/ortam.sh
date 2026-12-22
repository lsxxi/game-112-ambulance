# shared by the test scripts (current folder = project): where Godot is and where pictures go. Override with GODOT=... SP=...
G="${GODOT:-}"
for g in motor/Godot_v4.7.2-stable_win64_console.exe ../../tools/Godot_v4.7.2-stable_win64_console.exe motor/Godot_v4.7.2-stable_linux.x86_64; do [ -z "$G" ] && [ -x "$g" ] && G="$g"; done
[ -n "$G" ] || G="$(command -v godot)" || { echo "Godot not found, set GODOT=/path/to/godot"; exit 1; }
SP="${SP:-$({ pwd -W 2>/dev/null || pwd; })/.cache}"; mkdir -p "$SP"
