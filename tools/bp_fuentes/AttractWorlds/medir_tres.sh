#!/usr/bin/env bash
# medir_tres.sh (2026-11-17) - con Test Attracting instalado (3 mapas): mide FPS en V4, V4x (valle con el material de Breath sin la
# capa de Attracting) y Test_Breath, cambiando de nivel con "open" por consola (adb broadcast, build Development). Sin notas.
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
echo "V4: $(fps 10)"
cmd "r.MSAACount 2"; echo "V4 MSAA2: $(fps 8)"; cmd "r.MSAACount 4"
cmd "open Test_Attract_ContraluzV4x"; sleep 12
echo "V4x (valle de Breath puro + resto): $(fps 10)"
cmd "r.MSAACount 2"; echo "V4x MSAA2: $(fps 8)"; cmd "r.MSAACount 4"
cmd "open Test_Breath"; sleep 14
echo "Test_Breath: $(fps 10)"
cmd "r.MSAACount 2"; echo "Breath MSAA2: $(fps 8)"; cmd "r.MSAACount 4"
"$ADB" shell am force-stop $PKG
"$ADB" shell setprop debug.oculus.guardian_pause 0
"$ADB" shell am broadcast -a com.oculus.vrpowermanager.automation_disable >/dev/null
