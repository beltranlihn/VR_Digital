#!/usr/bin/env bash
# medir_app.sh (2026-11-17) - FPS y tiempo de GPU de la app (VrApi "App=" ms) por nivel, con notas automaticas.
# Niveles por "open". Uso: bash medir_app.sh Nivel1 Nivel2 ... (el primero es el que abre la app)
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
first=1
for L in "$@"; do
  if [ $first -eq 0 ]; then cmd "open $L"; sleep 14; fi
  first=0
  echo "$L sin notas: $(med 8)"
  cmd "set BP_AttractWorld_SC_C bDebugNotes True"; sleep 20
  echo "$L con notas: $(med 10)"
done
"$ADB" shell am force-stop $PKG
"$ADB" shell setprop debug.oculus.guardian_pause 0
"$ADB" shell am broadcast -a com.oculus.vrpowermanager.automation_disable >/dev/null
