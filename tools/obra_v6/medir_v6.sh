#!/usr/bin/env bash
# medir_v6.sh (2026-11-21) - mide Soul Charger V6 en el Quest, por tramo de la obra (PLAN-DESARROLLO-V6 §5.2 pasos 3, 5-8).
# Copia adaptada de VR_Test/Saved/ClaudeScripts/AttractWorlds/medir_v4.sh y medir_app.sh: en vez de un nivel con notas
# automaticas, lanza la V6 entera con -V6Auto (los guiones simulan al usuario) y reparte cada linea de VrApi en el tramo
# que marca la ultima "V6 FASE <n> K=<K>" del director.
#
#   bash tools/obra_v6/medir_v6.sh [PASADAS] [TOPE_S] [EXTRA]
#     PASADAS  2 por defecto (una sola no es linea de base)
#     TOPE_S   tope por pasada en segundos (1500 por defecto; la V6 sin usuario dura ~19:30 a Speed 1)
#     EXTRA    argumentos extra para la linea de comandos, p. ej. "-V6Start=3" (solo Attracting en adelante)
#
# Antes: la app instalada (powershell -File tools/unreal/instalar_quest.ps1 -Variante v6).
# Si hay una app en primer plano que no sea del sistema, alguien esta usando el visor: NO se lanza nada (sale con 2).
# La linea de comandos va en UECommandLine.txt (un build Development la reemplaza por la del archivo: ver
# tools/innercanvas/instalar_pico_ic.ps1); al terminar se BORRA, para que la app instalada no quede en -V6Auto.
#
# Salidas en VR_Test/Saved/ClaudeScripts/ObraV6/out/: medir_v6_<fecha>_p<n>.log (VrApi + UE en orden), la tabla por tramo
# medir_v6_<fecha>.txt, meminfo en Attracting y en resultados; capturas (primera pasada) en ../caps/medir_v6_<fecha>_*.png.
# Veredicto contra §5.1: fps promedio >= 71 y App <= 11,5 ms; en "Transicion" se permiten cuadros repetidos.
export MSYS_NO_PATHCONV=1
PASADAS=${1:-2}
TOPE=${2:-1500}
EXTRA=${3:-}
ADB="$LOCALAPPDATA/Android/Sdk/platform-tools/adb.exe"
PKG=com.almadigital.soulchargerv6
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
OUT="$ROOT/VR_Test/Saved/ClaudeScripts/ObraV6/out"
CAPS="$ROOT/VR_Test/Saved/ClaudeScripts/ObraV6/caps"
TAG=$(date +%Y%m%d-%H%M%S)
mkdir -p "$OUT" "$CAPS"
RUTAS="/sdcard/Android/data/$PKG/files/UnrealGame/VR_Test /sdcard/UnrealGame/VR_Test"

# --- paso 3: hay visor y nadie lo esta usando
if ! "$ADB" devices | grep -q "device$"; then echo "no hay visor conectado"; exit 1; fi
if ! "$ADB" shell pm list packages | grep -q "package:$PKG\$"; then echo "$PKG no esta instalada"; exit 1; fi
RES=$("$ADB" shell "dumpsys activity activities | grep mResumedActivity" | tr -d '\r')
echo "en primer plano: $RES"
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

# la carpeta de la app tiene que existir (creada por la app) antes de escribir la linea (gotcha 640)
if [ -z "$("$ADB" shell "ls -d /sdcard/Android/data/$PKG/files/UnrealGame/VR_Test 2>/dev/null" | tr -d '\r')" ]; then
  echo "la app todavia no creo su carpeta: la abro y espero"
  "$ADB" shell monkey -p $PKG -c android.intent.category.LAUNCHER 1 >/dev/null 2>&1
  for i in $(seq 1 30); do sleep 2; [ -n "$("$ADB" shell "ls -d /sdcard/Android/data/$PKG/files/UnrealGame/VR_Test 2>/dev/null" | tr -d '\r')" ] && break; done
  "$ADB" shell am force-stop $PKG
fi
LINEA="../../../VR_Test/VR_Test.uproject -V6Auto $EXTRA"
TMPF="$(mktemp)"; printf '%s\n' "$LINEA" > "$TMPF"
for r in $RUTAS; do "$ADB" shell mkdir -p "$r" >/dev/null; "$ADB" push "$TMPF" "$r/UECommandLine.txt" >/dev/null; done
rm -f "$TMPF"
echo "linea de comandos: $LINEA"

cap() { "$ADB" exec-out screencap -p > "$CAPS/medir_v6_${TAG}_$1.png" 2>/dev/null && echo "  captura $1"; }
mem() { echo "  meminfo $1: $("$ADB" shell dumpsys meminfo $PKG | grep -E 'TOTAL( PSS)?:' | head -1 | tr -s ' ')" | tee -a "$OUT/medir_v6_${TAG}_meminfo.txt"; }

for P in $(seq 1 "$PASADAS"); do
  LOG="$OUT/medir_v6_${TAG}_p${P}.log"
  echo "== pasada $P (tope $TOPE s): $LOG"
  "$ADB" shell am force-stop $PKG
  "$ADB" shell am broadcast -a com.oculus.vrpowermanager.prox_close >/dev/null   # paso 5: visor sin nadie
  "$ADB" shell setprop debug.oculus.guardian_pause 1
  "$ADB" logcat -c
  "$ADB" logcat -v time -s VrApi:I UE:D > "$LOG" &
  LC=$!
  "$ADB" shell monkey -p $PKG -c android.intent.category.LAUNCHER 1 >/dev/null 2>&1
  T0=$(date +%s); HECHO=""
  while :; do
    sleep 5
    NOW=$(( $(date +%s) - T0 ))
    ULT=$(grep -o "V6 FASE [0-9]* K=-*[0-9]*" "$LOG" | tail -1)
    # capturas (primera pasada) y meminfo, una vez cada una, al entrar en su tramo
    for marca in "FASE 5 K=0:panel_entering" "FASE 6 K=2:loving_foco" "FASE 6 K=3:hang" "FASE 13 :resultados"; do
      m=${marca%%:*}; n=${marca##*:}
      case "$HECHO" in *"|$n|"*) continue;; esac
      if grep -q "V6 $m" "$LOG"; then
        sleep 8  # que la escena se asiente (Loving: que el foco forzado encienda la ameba)
        [ "$P" = 1 ] && cap "$n"
        [ "$n" = hang ] && mem "Attracting p$P"
        [ "$n" = resultados ] && mem "resultados p$P"
        HECHO="$HECHO|$n|"
      fi
    done
    [ $((NOW % 60)) -lt 5 ] && echo "  ${NOW}s  ${ULT:-(sin marcas todavia)}"
    if grep -q "V6 END" "$LOG"; then echo "  V6 END a los ${NOW}s"; sleep 3; break; fi
    if [ $NOW -gt "$TOPE" ]; then echo "  TOPE de tiempo (${NOW}s) en ${ULT}"; break; fi
  done
  kill $LC 2>/dev/null; wait $LC 2>/dev/null
  "$ADB" shell am force-stop $PKG
  ERRS=$(grep -cE "Accessed None|Runtime Error|Fatal error|Assertion failed|Infinite loop" "$LOG")
  echo "  errores de Blueprint en logcat: $ERRS"
done

# --- tabla por tramo (las dos pasadas, cada una por separado)
python - "$OUT" "$TAG" "$PASADAS" <<'EOF' | tee "$OUT/medir_v6_${TAG}.txt"
import re, sys, os
out, tag, n = sys.argv[1], sys.argv[2], int(sys.argv[3])
ETAPAS = ["Entering", "Recognizing", "Loving", "Attracting", "Surrounding"]
def tramo(f, k):
    if f is None or f <= 1: return "Hall (inicio)"
    if f in (2, 3): return "Transicion (velo)"
    if 4 <= f <= 9: return ETAPAS[k] if k is not None and 0 <= k <= 4 else "Etapa ?"
    if f in (10, 11): return "Carga final y viaje"
    if 12 <= f <= 16: return "Resultados"
    return "Constelacion y creditos"
ORDEN = ["Hall (inicio)"] + ETAPAS + ["Carga final y viaje", "Resultados", "Constelacion y creditos", "Transicion (velo)"]
FA = re.compile(r"V6 FASE\s+(\d+)(?:\s+K\s*=\s*(-?\d+))?")
VR = re.compile(r"FPS=(\d+)/\d+.*?Stale=(\d+).*?App=([\d.]+)ms")
for p in range(1, n + 1):
    lp = os.path.join(out, "medir_v6_%s_p%d.log" % (tag, p))
    if not os.path.exists(lp): continue
    f = k = None; d = {}
    for line in open(lp, encoding="utf-8", errors="ignore"):
        m = FA.search(line)
        if m:
            f = int(m.group(1)); k = int(m.group(2)) if m.group(2) is not None else k
            continue
        v = VR.search(line)
        if v:
            d.setdefault(tramo(f, k), []).append((int(v.group(1)), int(v.group(2)), float(v.group(3))))
    print("\n== pasada %d ==" % p)
    print("%-26s %6s %5s %8s %8s %7s %5s  %s" % ("tramo", "fps", "min", "App ms", "App max", "stale", "n", "veredicto"))
    for t in ORDEN:
        s = d.get(t)
        if not s: continue
        fps = sum(x[0] for x in s) / len(s); mn = min(x[0] for x in s)
        app = sum(x[2] for x in s) / len(s); amax = max(x[2] for x in s); st = sum(x[1] for x in s)
        if t.startswith("Transicion"): ver = "(se permiten repetidos)"
        else: ver = "OK" if fps >= 71 and app <= 11.5 else "NO LLEGA"
        print("%-26s %6.1f %5d %8.2f %8.2f %7d %5d  %s" % (t, fps, mn, app, amax, st, len(s), ver))
EOF
echo "tabla: $OUT/medir_v6_${TAG}.txt"
