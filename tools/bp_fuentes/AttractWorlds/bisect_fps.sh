#!/usr/bin/env bash
# bisect_fps.sh - abre Test Attracting en el Quest y mide FPS (logcat VrApi) antes y despues de cada comando de consola
# (adb broadcast android.intent.action.RUN, build Development). Uso: bash bisect_fps.sh "cmd1" "cmd2" ...
export MSYS_NO_PATHCONV=1
ADB="$LOCALAPPDATA/Android/Sdk/platform-tools/adb.exe"
PKG=com.almadigital.testattracting
fps() { "$ADB" logcat -c; sleep 6; "$ADB" logcat -d -v time -s VrApi:I | grep -o "FPS=[0-9]*/[0-9]*,Prd=[0-9]*ms" | tail -2 | tr '\n' ' '; echo; }
"$ADB" shell am force-stop $PKG
"$ADB" shell am broadcast -a com.oculus.vrpowermanager.prox_close >/dev/null
"$ADB" shell setprop debug.oculus.guardian_pause 1
"$ADB" shell monkey -p $PKG -c android.intent.category.LAUNCHER 1 >/dev/null 2>&1
sleep 14
echo "base: $(fps)"
for c in "$@"; do
  "$ADB" shell "am broadcast -a android.intent.action.RUN -e cmd '$c'" >/dev/null
  echo "$c -> $(fps)"
done
"$ADB" shell am force-stop $PKG
"$ADB" shell setprop debug.oculus.guardian_pause 0
"$ADB" shell am broadcast -a com.oculus.vrpowermanager.automation_disable >/dev/null
