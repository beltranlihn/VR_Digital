#!/usr/bin/env bash
# medir_final.sh (2026-11-17) - V4 en el Quest: sin notas y con notas (MSAA 4x y 2x), y despues 2 min con notas en MSAA 2x
# para ver si se sostiene. Uso: bash medir_final.sh
export MSYS_NO_PATHCONV=1
ADB="$LOCALAPPDATA/Android/Sdk/platform-tools/adb.exe"
PKG=com.almadigital.testattracting
cmd() { "$ADB" shell "am broadcast -a android.intent.action.RUN -e cmd '$1'" >/dev/null; }
fps() { "$ADB" logcat -c; sleep "$1"; "$ADB" logcat -d -v time -s VrApi:I | grep -o "FPS=[0-9]*/[0-9]*" | awk -F'[=/]' '{n++; s+=$2; if(min==""||$2<min)min=$2} END {if(n) printf "prom %.1f min %d (%d)", s/n, min, n}'; echo; }
"$ADB" shell am force-stop $PKG
"$ADB" shell am broadcast -a com.oculus.vrpowermanager.prox_close >/dev/null
"$ADB" shell setprop debug.oculus.guardian_pause 1
"$ADB" shell monkey -p $PKG -c android.intent.category.LAUNCHER 1 >/dev/null 2>&1
sleep 14
echo "sin notas MSAA4: $(fps 10)"
cmd "r.MSAACount 2"; echo "sin notas MSAA2: $(fps 10)"; cmd "r.MSAACount 4"
cmd "set BP_AttractWorld_SC_C bDebugNotes True"; sleep 25
echo "con notas MSAA4: $(fps 12)"
cmd "r.MSAACount 2"
for t in 15 30 45 60 75 90 105 120; do echo "con notas MSAA2 t=$t: $(fps 15)"; done
"$ADB" shell am force-stop $PKG
"$ADB" shell setprop debug.oculus.guardian_pause 0
"$ADB" shell am broadcast -a com.oculus.vrpowermanager.automation_disable >/dev/null
