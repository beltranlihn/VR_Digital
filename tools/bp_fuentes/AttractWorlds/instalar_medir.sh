#!/usr/bin/env bash
# instalar_medir.sh (2026-11-17) - instala Test Attracting (APK + OBB) en el Quest conectado, lo abre con el sensor de proximidad
# forzado y mide el frame rate con las lineas FPS= de logcat VrApi durante SEG segundos. Deja la app cerrada y el visor normal.
#   bash instalar_medir.sh [SEG]
export MSYS_NO_PATHCONV=1
SEG=${1:-170}
ADB="$LOCALAPPDATA/Android/Sdk/platform-tools/adb.exe"
PKG=com.almadigital.testattracting
ROOT="$(cd "$(dirname "$0")/../../../.." && pwd)"
DIR="$ROOT/VR_Test/Saved/Packaged/Android_TestAttracting"
OUT="$ROOT/VR_Test/Saved/Logs/fps_testattracting_$(date +%Y%m%d-%H%M%S).log"
APK=$(find "$DIR" -name "*.apk" -printf "%T@ %p
" | sort -rn | head -1 | cut -d" " -f2-)
OBB=$(find "$DIR" -name "main.*.obb" -printf "%T@ %p
" | sort -rn | head -1 | cut -d" " -f2-)
[ -z "$APK" ] || [ -z "$OBB" ] && { echo "falta APK u OBB en $DIR"; exit 1; }
echo "APK $APK"; echo "OBB $OBB ($(stat -c %s "$OBB") bytes)"
"$ADB" shell am force-stop $PKG
"$ADB" install -r "$(cygpath -w "$APK")" | tail -1
OBN=$(basename "$OBB")
"$ADB" push "$(cygpath -w "$OBB")" "/sdcard/Android/obb/$PKG/$OBN" | tail -1
RS=$("$ADB" shell "stat -c %s /sdcard/Android/obb/$PKG/$OBN 2>/dev/null" | tr -d '\r')
if [ "$RS" != "$(stat -c %s "$OBB")" ]; then
  echo "OBB no quedo ($RS): abro la app una vez y repito"
  "$ADB" shell monkey -p $PKG -c android.intent.category.LAUNCHER 1 >/dev/null; sleep 4; "$ADB" shell am force-stop $PKG
  "$ADB" push "$(cygpath -w "$OBB")" "/sdcard/Android/obb/$PKG/$OBN" | tail -1
fi
echo "OBB en el visor: $("$ADB" shell "stat -c %s /sdcard/Android/obb/$PKG/$OBN" | tr -d '\r') bytes"
"$ADB" shell am broadcast -a com.oculus.vrpowermanager.prox_close >/dev/null
"$ADB" shell setprop debug.oculus.guardian_pause 1
"$ADB" logcat -c
"$ADB" shell monkey -p $PKG -c android.intent.category.LAUNCHER 1 >/dev/null
echo "LAUNCH $(date +%H:%M:%S); midiendo $SEG s..."
timeout $SEG "$ADB" logcat -v time -s VrApi:I UE:I UE4:I LogPlayLevel:I > "$OUT"
"$ADB" shell am force-stop $PKG
"$ADB" shell setprop debug.oculus.guardian_pause 0
"$ADB" shell am broadcast -a com.oculus.vrpowermanager.automation_disable >/dev/null
echo "log: $OUT"
grep -c "FPS=" "$OUT"
grep -o "FPS=[0-9]*/[0-9]*" "$OUT" | awk -F'[=/]' '{n++; s+=$2; if(min==""||$2<min)min=$2; if($2<$3-2)low++} END {printf "muestras %d  promedio %.1f  minimo %d  bajo-refresco %d\n", n, s/n, min, low}'
grep "FPS=" "$OUT" | sed -n '1~10p' | cut -c1-220 | head -20
grep -i "LoadMap\|Accessed None\|Fatal\|crash" "$OUT" | head -5
