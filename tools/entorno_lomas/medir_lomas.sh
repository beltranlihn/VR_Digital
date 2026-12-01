#!/usr/bin/env bash
# medir_lomas.sh (2026-11-21) - mide el Entorno Lomas en el Quest (PLAN-ENTORNO-LOMAS.md 3.3). NO empaqueta ni instala.
# Copia adaptada de tools/obra_v6/medir_v6.sh (guardias, visor sin nadie, UECommandLine.txt, logcat, limpieza) y de
# tools/bp_fuentes/AttractWorlds/medir_cortes.sh (cortes en vivo con "set <Clase> DbgCut N" por android.intent.action.RUN).
#
#   bash tools/entorno_lomas/medir_lomas.sh [SEG_POR_ESTADO] [CORTES] [BANDERAS]
#     SEG_POR_ESTADO  segundos medidos por estado (20 por defecto; antes de cada uno se esperan 3 s)
#     CORTES          lista de DbgCut, ida y vuelta (por defecto "0 0 1 2 3 4 5 6 7 0 0": la linea de base son DOS pasadas)
#     BANDERAS        para UECommandLine.txt, p. ej. "-LomasMsaa2" o "-LomasPal=3 -LomasNoTufts" (vacio = ninguna)
#
# DbgCut v2 (2026-11-22, terreno unico): 0 todo . 2 terreno de pixel plano . 3 sin familias (heroes sin su pixel) . 5 sin bruma
#         (boton ATMOS) . 6 cielo plano . 7 terreno colapsado y cielo oculto (piso de la app; comparar con los 3,7 ms de Alma Lab).
#         1 y 4 ya no hacen nada (las lomas v1 estan ocultas). El polvo no responde a DbgCut.
# Banderas: -LomasNoMorph -LomasNoMirror -LomasNoTufts -LomasMsaa2 -LomasCycle -LomasCut=N -LomasPal=N (0..3)
# La app escribe "LOMAS PERF config: ..." al arrancar y "LOMAS PERF fps=.. dtmax=.. cut=.. pal=.." cada segundo.
# Control positivo del canal: primero "t.MaxFPS 30"; si los FPS no bajan a ~30, los comandos no llegan (se corta).
# Se lee App= (ms de GPU de la app, VrApi), no solo los FPS: un costo de vertice se esconde mientras los FPS esten en 72.
# Pose: el visor quieto en un soporte. Hacer una corrida mirando al horizonte y otra mirando ~35 grados abajo.
export MSYS_NO_PATHCONV=1
SEG=${1:-20}
CORTES=${2:-"0 0 2 3 5 6 7 0 0"}
BANDERAS=${3:-}
ADB="$LOCALAPPDATA/Android/Sdk/platform-tools/adb.exe"
PKG=com.almadigital.entornolomas
CLASE=BP_EntornoLomas_SC_C
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
OUT="$ROOT/VR_Test/Saved/ClaudeScripts/EntornoLomas/out"
TAG=$(date +%Y%m%d-%H%M%S)
LOG="$OUT/medir_lomas_${TAG}.log"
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

if [ -n "$BANDERAS" ]; then
  # la carpeta de la app tiene que existir (creada por la app) antes de escribir la linea (gotcha 640)
  if [ -z "$("$ADB" shell "ls -d /sdcard/Android/data/$PKG/files/UnrealGame/VR_Test 2>/dev/null" | tr -d '\r')" ]; then
    "$ADB" shell monkey -p $PKG -c android.intent.category.LAUNCHER 1 >/dev/null 2>&1
    for i in $(seq 1 30); do sleep 2; [ -n "$("$ADB" shell "ls -d /sdcard/Android/data/$PKG/files/UnrealGame/VR_Test 2>/dev/null" | tr -d '\r')" ] && break; done
    "$ADB" shell am force-stop $PKG
  fi
  LINEA="../../../VR_Test/VR_Test.uproject $BANDERAS"
  TMPF="$(mktemp)"; printf '%s\n' "$LINEA" > "$TMPF"
  for r in $RUTAS; do "$ADB" shell mkdir -p "$r" >/dev/null; "$ADB" push "$TMPF" "$r/UECommandLine.txt" >/dev/null; done
  rm -f "$TMPF"
  echo "linea de comandos: $LINEA"
fi

cmd() { "$ADB" shell "am broadcast -a android.intent.action.RUN -e cmd '$1'" >/dev/null; }

"$ADB" shell am force-stop $PKG
"$ADB" shell am broadcast -a com.oculus.vrpowermanager.prox_close >/dev/null
"$ADB" shell setprop debug.oculus.guardian_pause 1
"$ADB" logcat -c
: > "$LOG.raw"; "$ADB" logcat -v time -s VrApi:I UE:D >> "$LOG.raw" &   # >> (O_APPEND): las marcas MEDIR van al mismo archivo
LC=$!
"$ADB" shell monkey -p $PKG -c android.intent.category.LAUNCHER 1 >/dev/null 2>&1
sleep 16
grep -m1 "LOMAS PERF config" "$LOG.raw" || echo "(todavia sin la linea LOMAS PERF config)"

# control positivo
cmd "t.MaxFPS 30"; sleep 6
CTRL=$(tail -n 40 "$LOG.raw" | grep -o "FPS=[0-9]*" | tail -3 | tr '\n' ' ')
echo "control t.MaxFPS 30: $CTRL"
cmd "t.MaxFPS 0"; sleep 4

# estados: cada uno espera 3 s y mide SEG s; las marcas van al mismo log para partirlo despues
for c in $CORTES; do
  cmd "set $CLASE DbgCut $c"; sleep 3
  echo "MEDIR inicio cut=$c" >> "$LOG.raw"
  sleep "$SEG"
  echo "MEDIR fin cut=$c" >> "$LOG.raw"
  echo "  DbgCut $c medido ${SEG}s"
done
cmd "set $CLASE DbgCut 0"
sleep 1
kill $LC 2>/dev/null; wait $LC 2>/dev/null
ERRS=$(grep -cE "Accessed None|Runtime Error|Fatal error|Assertion failed" "$LOG.raw")
echo "errores de Blueprint en logcat: $ERRS"

python - "$LOG.raw" <<'EOF' | tee "$OUT/medir_lomas_${TAG}.txt"
import re, sys
VR = re.compile(r"FPS=(\d+)/\d+.*?Stale=(\d+).*?App=([\d.]+)ms")
cur, rows = None, []
for line in open(sys.argv[1], encoding="utf-8", errors="ignore"):
    if line.startswith("MEDIR inicio"):
        cur = [line.split("cut=")[1].strip(), []]
    elif line.startswith("MEDIR fin"):
        if cur: rows.append(cur)
        cur = None
    elif cur is not None:
        v = VR.search(line)
        if v: cur[1].append((int(v.group(1)), int(v.group(2)), float(v.group(3))))
NOM = {"0": "todo", "2": "terreno plano", "3": "sin familias", "5": "sin bruma", "6": "cielo plano", "7": "todo oculto"}
print("%-4s %-20s %6s %5s %8s %8s %6s %4s" % ("cut", "estado", "fps", "min", "App ms", "App max", "stale", "n"))
for c, s in rows:
    if not s: print("%-4s %-20s (sin lineas VrApi)" % (c, NOM.get(c, "?"))); continue
    print("%-4s %-20s %6.1f %5d %8.2f %8.2f %6d %4d" % (c, NOM.get(c, "?"), sum(x[0] for x in s) / len(s), min(x[0] for x in s),
          sum(x[2] for x in s) / len(s), max(x[2] for x in s), sum(x[1] for x in s), len(s)))
print("Restas (PLAN 3.3): lomas = 0-1 . reflejo = 0-2 . pixel de lomas = 0-3 . vertices = 3-4 . flecos = 0-5 . cielo+agua = 1-6 .")
print("La resolucion del instrumento es la separacion entre las dos pasadas de base (los 0 del principio y del final).")
EOF
echo "log: $LOG.raw"
