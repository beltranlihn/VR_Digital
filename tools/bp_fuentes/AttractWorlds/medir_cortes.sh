#!/usr/bin/env bash
# medir_cortes.sh (2026-11-17) - V4 en el Quest: FPS con cada parte de la capa de Attracting apagada por DbgCut
# (set BP_AttractWorld_SC_C DbgCut N, lo empuja AwWellPush al material): 0 todo · 1 sin capa de pixel · 2 sin trama ·
# 3 sin pozos · 5 sin capa de vertice ni de pixel. Sin notas y despues con notas.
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
for c in 0 1 5 2 3 0; do cmd "set BP_AttractWorld_SC_C DbgCut $c"; sleep 2; echo "sin notas DbgCut $c: $(fps 8)"; done
cmd "set BP_AttractWorld_SC_C bDebugNotes True"; sleep 30
for c in 0 1 5 2 3 0; do cmd "set BP_AttractWorld_SC_C DbgCut $c"; sleep 2; echo "con notas DbgCut $c: $(fps 8)"; done
"$ADB" shell am force-stop $PKG
"$ADB" shell setprop debug.oculus.guardian_pause 0
"$ADB" shell am broadcast -a com.oculus.vrpowermanager.automation_disable >/dev/null
