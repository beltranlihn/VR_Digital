#!/usr/bin/env bash
# medir_terrperf.sh (2026-11-23, E9) - A/B en el Quest del TERRENO del Entorno Elegante: malla E5f entera contra los 9 sectores E9,
# mirando al frente y atras. Copia de tools/metaball_opt/medir_mbperf.sh con el flag -TerrPerf (BP_ElegTerrPerf_SC).
#   bash tools/entorno_elegante/medir_terrperf.sh [PASADAS] [SEG_FASE]   (2 25)
# Fases (25 s): nuevo_frente / viejo_frente / sin_terreno_frente / nuevo_atras / viejo_atras / sin_terreno_atras / todo_frente
# (en las de terreno van ocultas las motas; todo_frente = terreno nuevo + motas + metaball = lo que ve Beltran).
# Terreno = fase - sin_terreno (misma direccion). Normalizar con tools/metaball_opt/parse_norm.py.
# (lo de abajo es el encabezado original)
# Copia adaptada de tools/entorno_lomas/medir_lomas.sh (guardias, visor sin nadie, UECommandLine.txt, prox_close, limpieza).
#   bash tools/metaball_opt/medir_mbperf.sh [PASADAS] [SEG_FASE] [NFASES] [PAQUETE]  (Entorno Elegante: 2 25 7 com.almadigital.entornoelegante)
# Con -MBPerf el nivel (BP_MBPerf_SC) apaga el rig, fija MPC_Breath y alterna cada SEG_FASE s (25 en el BP):
#   malla (Signed 0) / raymarch (Signed 0) / ninguno / malla_exhalar (Signed -1) / raymarch_exhalar (Signed -1)
# y escribe "MBPERF fase=<nombre>" en cada cambio. Se descartan los primeros 6 s de cada fase (entrada/salida de 2,5 s).
# Costo de la malla = malla - ninguno; del raymarch = raymarch - ninguno. Linea de base = DOS pasadas (regla del proyecto).
export MSYS_NO_PATHCONV=1
PASADAS=${1:-2}
SEG_FASE=${2:-25}
NFASES=${3:-7}
ADB="$LOCALAPPDATA/Android/Sdk/platform-tools/adb.exe"
PKG=${4:-com.almadigital.entornoelegante}
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
OUT="$ROOT/tools/entorno_elegante/out/e9"
TAG=$(date +%Y%m%d-%H%M%S)
LOG="$OUT/terrperf_${TAG}.raw"
mkdir -p "$OUT"
RUTAS="/sdcard/Android/data/$PKG/files/UnrealGame/VR_Test /sdcard/UnrealGame/VR_Test"

if ! "$ADB" devices | grep -q "device$"; then echo "no hay visor conectado"; exit 1; fi
if ! "$ADB" shell pm list packages | grep -q "package:$PKG\$"; then echo "$PKG no esta instalada"; exit 1; fi
RES=$("$ADB" shell "dumpsys activity activities | grep mResumedActivity" | tr -d '\r')
FG=$(echo "$RES" | sed -nE 's/.* u0 ([A-Za-z0-9_.]+)\/.*/\1/p' | head -1)
if [ -n "$FG" ] && ! echo "$FG" | grep -qE '^(com\.oculus|com\.meta|com\.android)'; then
  echo "El visor esta en uso ($FG): no lanzo nada."; exit 2
fi

limpiar() {
  "$ADB" shell am force-stop $PKG
  for r in $RUTAS; do "$ADB" shell rm -f "$r/UECommandLine.txt" >/dev/null 2>&1; done
  "$ADB" shell setprop debug.oculus.guardian_pause 0
  "$ADB" shell am broadcast -a com.oculus.vrpowermanager.prox_open >/dev/null
  "$ADB" shell am broadcast -a com.oculus.vrpowermanager.automation_disable >/dev/null
}
trap 'kill $LC 2>/dev/null; limpiar' EXIT

# la carpeta de la app tiene que existir (la crea la app) antes de escribir la linea (gotcha 640)
if [ -z "$("$ADB" shell "ls -d /sdcard/Android/data/$PKG/files/UnrealGame/VR_Test 2>/dev/null" | tr -d '\r')" ]; then
  "$ADB" shell monkey -p $PKG -c android.intent.category.LAUNCHER 1 >/dev/null 2>&1
  for i in $(seq 1 30); do sleep 2; [ -n "$("$ADB" shell "ls -d /sdcard/Android/data/$PKG/files/UnrealGame/VR_Test 2>/dev/null" | tr -d '\r')" ] && break; done
  "$ADB" shell am force-stop $PKG
fi
LINEA="../../../VR_Test/VR_Test.uproject -TerrPerf"
# el temporal va en out/ con ruta de Windows: adb.exe no ve el /tmp de Git Bash (con MSYS_NO_PATHCONV=1 el push falla)
TMPF="$OUT/UECommandLine_terrperf.txt"; printf '%s\n' "$LINEA" > "$TMPF"; TMPW="$(cygpath -w "$TMPF")"
for r in $RUTAS; do "$ADB" shell mkdir -p "$r" >/dev/null; "$ADB" push "$TMPW" "$r/UECommandLine.txt" >/dev/null || echo "NO SE PUDO ESCRIBIR $r"; done
rm -f "$TMPF"
echo "linea de comandos: $LINEA"
for r in $RUTAS; do echo "  $r -> $("$ADB" shell cat "$r/UECommandLine.txt" 2>/dev/null | tr -d '\r')"; done

"$ADB" shell am force-stop $PKG
"$ADB" shell am broadcast -a com.oculus.vrpowermanager.prox_close >/dev/null
"$ADB" shell setprop debug.oculus.guardian_pause 1
"$ADB" logcat -c
: > "$LOG"; "$ADB" logcat -v time -s VrApi:I UE:D >> "$LOG" &
LC=$!
"$ADB" shell monkey -p $PKG -c android.intent.category.LAUNCHER 1 >/dev/null 2>&1
# espera: arranque (~15 s) + PASADAS ciclos de 5 fases + una fase de margen
TOTAL=$(( 18 + PASADAS * NFASES * SEG_FASE + SEG_FASE ))
echo "midiendo ${TOTAL}s ..."
sleep 20
if ! grep -aq "MBPERF config" "$LOG"; then echo "ABORTO: a los 20 s no aparecio MBPERF config (el flag no llego)"; exit 3; fi
grep -a -m1 "MBPERF config" "$LOG"
for i in $(seq 1 $(( (TOTAL - 20) / 10 ))); do sleep 10; done
kill $LC 2>/dev/null; wait $LC 2>/dev/null
grep -m1 "MBPERF config" "$LOG" || echo "(sin la linea MBPERF config: el flag no llego)"
echo "errores de Blueprint: $(grep -cE "Accessed None|Runtime Error|Fatal error|Assertion failed" "$LOG")"
python "$(cygpath -w "$ROOT/tools/metaball_opt/parse_norm.py")" "$(cygpath -w "$LOG")" | tee "$OUT/terrperf_${TAG}.txt"
echo "log: $LOG"
