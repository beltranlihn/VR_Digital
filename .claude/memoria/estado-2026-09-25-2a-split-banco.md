---
name: estado-2026-09-25-2a-split-banco
description: Split cadena vs esferas construido y verificado (modos 4/5 del banco PerfMode) + FFR 3 a prueba en config; falta el build y los 4 min de visor
metadata:
  node_type: memory
  type: project
  originSessionId: 2cfa6a98-aa59-486a-906e-63a5c1a4cb2b
  modified: 2026-09-25T12:11:25.451Z
---

# Estado 2026-09-25 (2ª pasada): EL SPLIT del banco — construido, verificado, SIN CORRER

Continúa [[banco-medicion-perfmode]] y [[estado-2026-09-24-5a-performance-attracting]]. Camino
elegido para el secuenciador: **enfoque C (esferas → misma matemática por VÉRTICE)**, pero antes
el split que dimensiona C: ¿cuánto de los 12,28 ms es cadena y cuánto esferas?

## Qué quedó hecho (verificado, guardado, SIN commitear)
- **`M_SlotChain_SC`**: modos **4 = solo cadena** / **5 = solo esferas** — 3 líneas tras el
  early-out del modo 3; discriminante `WobAFS.x > 0.001` (esferas 0,09; cadena 0 del master).
  Verificado **por preview de asset en los dos caminos** (SPLIT45_* en perf_shots): cada modo
  vacía SOLO su superficie, el 0 restaura. ⚠ El viewport no sirve acá: orbes anclados en el
  centro de las gotas = superficies co-ubicadas.
- **`BP_PerfSwitch_SC`**: eventos `Perf4`/`Perf5` (DSL para evento+print, cirugía para el nodo
  MPC con `declaring_class=KismetMaterialLibrary`). Compilado, leído de vuelta, guardado.
- **`quest_perfmodes.ps1 -Modos 0,4,5,3`** + **`resumen_modos.py`** con la cuenta del split:
  **piso derivado = m4 + m5 − m0** (esquiva el cap de 72 Hz del modo 3), reparto %, y veredicto
  "¿C sobre las esferas alcanza solo?". Control positivo con CSVs sintéticos: recupera exacto.
- **FFR hardware 1→3 A PRUEBA** en `Config/Android/AndroidEngine.ini` (línea vieja comentada al
  lado). El juicio es A OJO de Beltrán en la misma sesión; la queja de aliasing del 08-21 fue por
  el DINÁMICO escalando, esta prueba es nivel fijo con dinámico en 0.

## Falta (el APK instalado 12:18 NO tiene modos 4/5 ni FFR3)
1. Build Development (PackageName a mano → restaurar DefaultEngine.ini).
2. `quest_perfmodes.ps1 -Modos 0,4,5,3` (~4 min de visor) + `resumen_modos.py`.
3. Beltrán juzga la periferia (FFR 3): si degrada, revertir a 1.

**Lo que decide:** modo 4 ≤ ~14 ms → C sobre las esferas alcanza solo; si no, la cadena necesita
trabajo propio (proxy ajustado — hoy es una caja de diagonal ~500 para gotas de ~40 —, poda A4, o C).

## Para C (cuando arranque): la incógnita del lóbulo
Con `N=1, NA=2` el march recorre **j=0,1 → P[1]/Rad0.y**, NO el P[8]/COrb que dice la nota de
autoría. **Leer `ApplyLook` del orbe/director ANTES del primer vértice** (ya anotado en el tracker
de BP_SlotChain_SC). Y el borde actual es `hit` binario (0/1, sin cobertura sub-píxel) → una
silueta de malla con MSAA 4x es igual o MEJOR: el miedo "opaco = pixelado como el masked" no aplica.

## Dato operativo (gotcha 381)
Errores de VALIDACIÓN de argumentos escapan del try/except del sandbox pero (2 muestras) NO
dispararon Undo y el trabajo previo del script sobrevivió → verificar el estado real antes de
asumir pérdida. No relaja §60.

⚠ `BP_DrawDirector_NC.md` tiene cambios del 2026-09-25 de la sesión paralela de Neural Canvas
(pinceles texturados) — no son de esta sesión, no revertir.
