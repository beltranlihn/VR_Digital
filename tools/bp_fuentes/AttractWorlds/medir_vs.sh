#!/usr/bin/env bash
# medir_vs.sh - V4d (malla densa): GPU app ms con DbgCut 0 / 1 (sin capa de pixel) / 5 (sin capa de vertice ni de pixel)
export MSYS_NO_PATHCONV=1
ADB="$LOCALAPPDATA/Android/Sdk/platform-tools/adb.exe"
PKG=com.almadigital.testattracting
cmd() { "$ADB" shell "am broadcast -a android.intent.action.RUN -e cmd '$1'" >/dev/null; }
med() { "$ADB" logcat -c; sleep "$1"; "$ADB" logcat -d -v time -s VrApi:I | grep "FPS=" | sed -E 's/.*FPS=([0-9]+).*App=([0-9.]+)ms.*/\1 \2/' | awk '{n++; f+=$1; a+=$2} END {if(n) printf "fps %.1f  GPU app %.2f ms (%d)", f/n, a/n, n}'; echo; }
"$ADB" shell am force-stop $PKG
"$ADB" shell am broadcast -a com.oculus.vrpowermanager.prox_close >/dev/null
"$ADB" shell setprop debug.oculus.guardian_pause 1
"$ADB" shell monkey -p $PKG -c android.intent.category.LAUNCHER 1 >/dev/null 2>&1
sleep 14
cmd "open Test_Attract_ContraluzV4d"; sleep 14
for c in 0 1 5 0; do cmd "set BP_AttractWorld_SC_C DbgCut $c"; sleep 2; echo "V4d DbgCut $c: $(med 8)"; done
"$ADB" shell am force-stop $PKG
"$ADB" shell setprop debug.oculus.guardian_pause 0
"$ADB" shell am broadcast -a com.oculus.vrpowermanager.automation_disable >/dev/null
