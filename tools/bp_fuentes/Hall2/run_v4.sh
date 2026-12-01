#!/bin/bash
B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
S="/c/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/Hall2"
G="$(cygpath -w "$S/scripts/gen_hall2.py")"
mkdir -p "$S/renders/v4"
HL_RES=1600x1000 "$B" --background --factory-startup --python "$G" -- "$(cygpath -w "$S/renders/v4")" 128 1,2,3,4,5,6,7,8,9,10,11,12 2>&1 | grep -o '"renders.*\|"error.*' | cut -c1-600
HL_RES=1280x720 HL_WALK=1 "$B" --background --factory-startup --python "$G" -- "$(cygpath -w "$S/renders/v4")" 24 none 2>&1 | grep -o '"walk.*\|"error.*' | cut -c1-300
cd "$S/renders/v4/recorrido" && ffmpeg -y -loglevel error -framerate 24 -i w_%04d.png -c:v libx264 -pix_fmt yuv420p -crf 18 ../hall2_recorrido.mp4 && echo MP4_OK
