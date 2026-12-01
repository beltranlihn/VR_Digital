#!/bin/bash
# uso: run_base.sh <tag> '<json>'   → renders/base_<tag>.png (comparación) + renders/base_<tag>_overlay.png
S="/c/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/Hall2"
B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
TAG="$1"; J="${2:-{\}}"
"$B" --background --factory-startup --python "$(cygpath -w "$S/scripts/base_study.py")" -- "$(cygpath -w "$S/renders/base")" 64 "$J" > "$S/renders/logbase.txt" 2>&1
grep -o 'BS_REPORT.*' "$S/renders/logbase.txt" | cut -c1-600
python "$(cygpath -w /c/Users/beltr/AppData/Local/Temp/claude/a244a1d7417de3b6/13762307-9df3-421c-8a78-38782b479a3a/scratchpad/cmp_base.py)" "$(cygpath -w "$S/renders")" "$TAG"
