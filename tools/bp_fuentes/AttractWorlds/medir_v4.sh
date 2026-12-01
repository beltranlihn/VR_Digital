#!/usr/bin/env bash
# medir_v4.sh (2026-11-17) - abre Test Attracting (ya instalado), enciende las notas automaticas (set ... bDebugNotes True, build
# Development) para cargar el mundo como si alguien tocara, y mide FPS (logcat VrApi) cada 15 s durante SEG s; al final prueba MSAA 2x.
#   bash medir_v4.sh [SEG]
export MSYS_NO_PATHCONV=1
SEG=${1:-180}
ADB="$LOCALAPPDATA/Android/Sdk/platform-tools/adb.exe"
PKG=com.almadigital.testattracting
cmd() { "$ADB" shell "am broadcast -a android.intent.action.RUN -e cmd '$1'" >/dev/null; }
fps() { "$ADB" logcat -c; sleep "$1"; "$ADB" logcat -d -v time -s VrApi:I | grep -o "FPS=[0-9]*/[0-9]*" | awk -F'[=/]' '{n++; s+=$2; if(min==""||$2<min)min=$2} END {if(n) printf "prom %.1f min %d (%d muestras)", s/n, min, n}'; echo; }
"$ADB" shell am force-stop $PKG
"$ADB" shell am broadcast -a com.oculus.vrpowermanager.prox_close >/dev/null
"$ADB" shell setprop debug.oculus.guardian_pause 1
"$ADB" shell monkey -p $PKG -c android.intent.category.LAUNCHER 1 >/dev/null 2>&1
sleep 12
echo "sin notas: $(fps 8)"
cmd "set BP_AttractWorld_SC_C bDebugNotes True"
T=0
while [ $T -lt $SEG ]; do T=$((T+15)); echo "t=${T}s con notas: $(fps 15)"; done
cmd "r.MSAACount 2"
echo "MSAA 2x: $(fps 12)"
"$ADB" shell "cat /sdcard/Android/data/$PKG/files/UnrealGame/VR_Test/VR_Test/Saved/Logs/VR_Test.log" 2>/dev/null | grep -c "Accessed None" | sed 's/^/Accessed None en el log del visor: /'
"$ADB" shell am force-stop $PKG
"$ADB" shell setprop debug.oculus.guardian_pause 0
"$ADB" shell am broadcast -a com.oculus.vrpowermanager.automation_disable >/dev/null
