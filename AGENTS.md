# AGENTS.md

Instructions for AI coding agents and human contributors. This file is the **single source of truth**; `CLAUDE.md` imports it.

## Project overview
- **What it is:** a drivable, fully code-generated 112 ambulance (Mercedes-Benz Sprinter) for Godot
- **Category:** cat-game-dev
- **Main technologies:** Godot 4.7.2 (Forward+, Jolt), GDScript, Python in Blender 5.3
- **Status:** stable

## Commands
```bash
# run (Windows: "112 Ambulans Baslat.bat")
bash baslat.sh
# re-import assets and list script errors
bash tools_dev/imp.sh
# tests: run the three independent groups side by side, then the performance run alone
bash tools_dev/game.sh "func=doors" "func=lamps" "func=drive"
bash tools_dev/game.sh "perf"
# rebuild the model: changed modules, then assembly ("build.sh full" bakes all occlusion again)
bash tools/ambulans/run.sh "cabin,patient" -
bash tools/ambulans/build.sh
```
`GODOT`, `BLENDER` and `SP` (cache folder, default `.cache/`) can be overridden as environment variables.

## Project structure
| Path | Contents |
|---|---|
| `scripts/`, `shaders/` | game code |
| `models/`, `textures/`, `sounds/`, `world/` | generated files, never edit by hand |
| `tools/ambulans/`, `tools/world/` | generators |
| `tools_dev/` | tests and picture scenes |
| `docs/img/` | pictures of the README |

## Code style
- GDScript: tabs, static types, compact style as in the existing files.
- On-screen text is Turkish; code comments are English.

## Rules (all agents)
1. Never commit secrets, signing keys, personal data or unlicensed assets.
2. Never force push, rewrite history, delete/rename the repository or change its visibility.
3. Do not enable paid services or add paid dependencies.
4. Do not change the license.
5. Stay within the task; do not refactor unrelated code.
6. Run the tests before finishing and report failures honestly.
7. Add a line to `CHANGELOG.md` under `[Unreleased]`.
8. Ask the owner before deleting files or making large structural changes.

## Current work (hand-off notes)
- _none_

## Notes / gotchas
- `models/ambulans.glb` is 98.5 MiB. GitHub rejects files over 100 MiB: check the size before committing a new build.
- Every new `ambulans.glb` adds its full size to the history. Commit finished builds only.
- `tools/ambulans/oyun.py` exports a separate version for another game and is not needed here.
- Occlusion baking needs an NVIDIA card with OptiX.
