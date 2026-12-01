#!/usr/bin/env bash
# medir_v7.sh (2026-11-23, QA) - mide Soul Charger V7 en el Quest, por tramo de la obra (PLAN-V7 §5). Copia de
# tools/obra_v6/medir_v6.sh. El director V7 es un duplicado del de la Obra: en vez de -V6Auto se lanza con -ObraSmoke (sin
# aviso, datos simulados, cada etapa cierra por su tope, se cierra sola al final) y cada linea de VrApi se reparte en el tramo
# que marca la ultima "OBRA SMOKE: fase F etapa K" del director.
#
#   bash tools/obra_v7/medir_v7.sh [PASADAS] [TOPE_S] [EXTRA]
#     PASADAS  2 por defecto (una sola no es linea de base)
#     TOPE_S   tope por pasada en segundos (1500 por defecto; la Obra sin usuario dura ~8,5 min a Speed 4 y ~17 a Speed 1)
#     EXTRA    argumentos extra para la linea de comandos, p. ej. "-ObraSpeed=1"
#
# 🔴 Solo con la orden del director (duda D9) y con la app instalada (tools/unreal/instalar_quest.ps1 -Variante v7).
# Si hay una app en primer plano que no sea del sistema, alguien esta usando el visor: NO se lanza nada (sale con 2).
# La linea de comandos va en UECommandLine.txt (un build Development la lee); al terminar se BORRA, para que la app instalada
# no quede en modo humo.
# Limites de lo que mide: sin usuario no hay trazos en Surrounding ni notas tocadas en Attracting (lo que mandan en esos
# tramos); el numero de esos dos tramos es un piso, no el caso real.
#
# Salidas en VR_Test/Saved/ClaudeScripts/ObraV7/out/: medir_v7_<fecha>_p<n>.log (VrApi + UE en orden), la tabla por tramo
# medir_v7_<fecha>.txt, meminfo en Attracting y en resultados; capturas (primera pasada) en ../caps/medir_v7_<fecha>_*.png.
# Veredicto contra PLAN-V7 §5: fps promedio >= 71 y App <= 11,5 ms, y el techo de App del tramo cuando el plan lo fija;
# en "Transicion" se permiten cuadros repetidos.
export MSYS_NO_PATHCONV=1
PASADAS=${1:-2}
TOPE=${2:-1500}
EXTRA=${3:-}
ADB="$LOCALAPPDATA/Android/Sdk/platform-tools/adb.exe"
PKG=com.almadigital.soulchargerv7
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
OUT="$ROOT/VR_Test/Saved/ClaudeScripts/ObraV7/out"
CAPS="$ROOT/VR_Test/Saved/ClaudeScripts/ObraV7/caps"
TAG=$(date +%Y%m%d-%H%M%S)
mkdir -p "$OUT" "$CAPS"
RUTAS="/sdcard/Android/data/$PKG/files/UnrealGame/VR_Test /sdcard/UnrealGame/VR_Test"

# --- hay visor y nadie lo esta usando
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
LINEA="../../../VR_Test/VR_Test.uproject -ObraSmoke $EXTRA"
TMPF="$(mktemp)"; printf '%s\n' "$LINEA" > "$TMPF"
for r in $RUTAS; do "$ADB" shell mkdir -p "$r" >/dev/null; "$ADB" push "$TMPF" "$r/UECommandLine.txt" >/dev/null; done
rm -f "$TMPF"
echo "linea de comandos: $LINEA"

cap() { "$ADB" exec-out screencap -p > "$CAPS/medir_v7_${TAG}_$1.png" 2>/dev/null && echo "  captura $1"; }
mem() { echo "  meminfo $1: $("$ADB" shell dumpsys meminfo $PKG | grep -E 'TOTAL( PSS)?:' | head -1 | tr -s ' ')" | tee -a "$OUT/medir_v7_${TAG}_meminfo.txt"; }

for P in $(seq 1 "$PASADAS"); do
  LOG="$OUT/medir_v7_${TAG}_p${P}.log"
  echo "== pasada $P (tope $TOPE s): $LOG"
  "$ADB" shell am force-stop $PKG
  "$ADB" shell am broadcast -a com.oculus.vrpowermanager.prox_close >/dev/null   # visor sin nadie
  "$ADB" shell setprop debug.oculus.guardian_pause 1
  "$ADB" logcat -c
  "$ADB" logcat -v time -s VrApi:I UE:D > "$LOG" &
  LC=$!
  "$ADB" shell monkey -p $PKG -c android.intent.category.LAUNCHER 1 >/dev/null 2>&1
  T0=$(date +%s); HECHO=""
  while :; do
    sleep 5
    NOW=$(( $(date +%s) - T0 ))
    ULT=$(grep -o "OBRA SMOKE: fase [0-9]* etapa [0-9]*" "$LOG" | tail -1)
    # capturas (primera pasada) y meminfo, una vez cada una, al entrar en su tramo
    for marca in "fase 9 etapa 0:hall" "fase 6 etapa 0:entering" "fase 6 etapa 3:attracting" "fase 12 etapa 4:resultados"; do
      m=${marca%%:*}; n=${marca##*:}
      case "$HECHO" in *"|$n|"*) continue;; esac
      if grep -q "OBRA SMOKE: $m\b" "$LOG"; then
        sleep 8  # que la escena se asiente
        [ "$P" = 1 ] && cap "$n"
        [ "$n" = attracting ] && mem "Attracting p$P"
        [ "$n" = resultados ] && mem "resultados p$P"
        HECHO="$HECHO|$n|"
      fi
    done
    [ $((NOW % 60)) -lt 5 ] && echo "  ${NOW}s  ${ULT:-(sin marcas todavia)}"
    if grep -q "OBRA SMOKE: FIN OK" "$LOG"; then echo "  FIN OK a los ${NOW}s"; sleep 3; break; fi
    if [ $NOW -gt "$TOPE" ]; then echo "  TOPE de tiempo (${NOW}s) en ${ULT}"; break; fi
  done
  kill $LC 2>/dev/null; wait $LC 2>/dev/null
  "$ADB" shell am force-stop $PKG
  ERRS=$(grep -cE "Accessed None|Runtime Error|Fatal error|Assertion failed|Infinite loop" "$LOG")
  echo "  errores de Blueprint en logcat: $ERRS"
done

# --- tabla por tramo (cada pasada por separado)
python "$ROOT/tools/obra_v7/tabla_medir_v7.py" "$OUT" "$TAG" "$PASADAS" | tee "$OUT/medir_v7_${TAG}.txt"
echo "tabla: $OUT/medir_v7_${TAG}.txt"
