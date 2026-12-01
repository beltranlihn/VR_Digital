# TK-29 · INT · los resultados en Hall2, con la luz del inicio

Pedido de Beltrán (13:00, por el director): *"La sala donde se nos muestra el resultado debe ser la misma nueva que agregamos para el inicio"*.

## Diagnóstico (sin editor: V7Final, DISENO-FLUJO-V7 §4, actas TK-10/11/13, PIE de MEC TK-17b)
- **Dónde está el usuario: ya dentro de Hall2.** `V7Final` hace `HallTeleport(StopCard)` en el primer cuadro de la fase 11, bajo el negro. `StopCard` = x 396,45, yaw 180 (instancia, TK-08 V10). Hall2 está en (0, 0, 30) con radio interior de 8 m (`assets/hall2.md`), así que el usuario queda a 3,96 m del centro, mirando hacia −X: el disco central y, detrás, la pared de la puerta. El PIE de MEC (TK-17b, fase 12, PT 6, `out/pie_tk17b_res62.json`) lo confirma: pawn en (396,45, 0, 76,97) yaw 180, HUD en (363, 0, 66) y `AnilloCarga` en (206, 112, 82), todos dentro de Hall2. No se usa el regreso del Hall viejo. `Final_Cuadro`, `AnilloCarga` y los botones de SHARE son del persistente y se ponen frente al pawn.
- **Qué se ve alrededor: Hall2, en teoría.** Las celdas no se descargan, solo se apagan (`SetVisibleInSceneCaptureOnly`) y `HallBack` vuelve a encender la del Hall. La cáscara vieja y los otros 11 actores `V7Off` están ocultos en BeginPlay, y nadie los vuelve a mostrar. La luz de Hall2 depende solo de `MPC_Hall_SC.HallLight`/`FrameLight`: grep de `M_Hall2_Luz/Color/LineaLuz`. Esos valores los escribe `BP_HallLights_SC`, que se prende en el paso 4 del inicio. La hija ya no la apaga en el paso 29, y el regreso de la hija no toca la luz. Con la celda apagada no corre el tick, así que la MPC debería conservar el 1.
- **Lo que falta: nadie lo miró.** No hay ninguna foto ni lectura de la luz en la fase 12. Tampoco está verificado que ningún paso entre el inicio y el final llame `HallLight(false)` (por ejemplo `HallLeave` del padre o la Obra).
- **Diferencias con el inicio, que se ven:**
  - se mira desde el lado opuesto, de +X hacia −X, con la puerta cerrada al fondo;
  - Alma no está (`HallAlmaHide`, como en la Obra);
  - el portal aparece recién con la elección (`V7Salida`).

## Plan (rehecho 12:59 por la regla del crash de las 12:53 y la devolución de REV: script < 60 s, sin PIE adentro)
- **A · lectura (riesgo C, sin guardar), en pasos sueltos con `L_SoulCharger_V7` abierto y sin el humo `-game` de QA corriendo:**
  1. `tk29_a1_arrancar.py`: pone `DebugStart` 62 en la instancia (como MEC TK-17b) y lo relee.
  2. `StartPIE` como llamada suelta.
  3. `tk29_a2_fase.py`: una lectura de `Phase`/`PT` por llamada, repetida desde afuera hasta `listo` (fase 12, PT ≥ 6).
  4. `tk29_a3_leer.py`:
     - la distancia del pawn al centro de Hall2 (< 800 = adentro);
     - `Light`/`Target` de `BP_HallLights_SC` (tiene que dar 1, como en el inicio);
     - Hall2 y sus componentes visibles, y los `V7Off` ocultos;
     - la foto (`CaptureEditorImage`) → `out/caps/tk29_resultados`, para comparar con la del inicio (`HighresScreenshot01161`).
  5. `StopPIE` como llamada suelta.
  6. `tk29_a4_cerrar.py`: con el PIE detenido, banderas a −1/false/true y releídas. Se corre siempre, también si 3 o 4 fallan.
  - `tk29_leer.py` (todo en uno) queda retirado: `tk29_leer.py.retirado_REV`.
- **B · solo si A da luz < 1 (riesgo B, `BP_ObraV7_SC`, `Test_QuestCtrl` abierto). Aprobada por REV con nota: la luz se prende con la función del propio Hall, nunca escribiendo la MPC directo, y antes se anota quién la apagó:**
  1. `tk29_b0_quien.py` (solo lectura, por tramos de 40 grafos): anota cada llamada a `HallLight` en el padre, la hija y la Obra V7. Ya se sabe sin editor (volcados TK-08/TK-10): padre `HallEnterIntro`/`HallEnterExit`/`HallEnterReturn`; hija `V7EnterIntro` paso 0 (arranca a oscuras) y `V7EnterExit` (la salida final). Falta saber si la Obra la llama en el medio. Lo que salga va al acta antes de seguir.
  2. `tk29_luz.py`: en `V7Final`, en el salto a `StopCard` y bajo el negro, `HallLight :Lit true` del Hall (pin `Lit`, sacado de `src/tk09/hija_V7EnterIntro`; se confirma con `get_node_type_pins`). Vacía y reescribe solo `V7Final` (si falla, repone lo de antes), compila, relee y guarda `BP_ObraV7_SC`.
  - Si lo visible es un actor viejo, no se toca: va a su dueño.
- **Pedido del director (Restore de las 12:53):** `tk29_hija_check.py`, solo lectura. Vuelca el `EventGraph` (los 5 overrides) y las funciones `V7*` de `BP_HallDirectorV7_SC` a `out/tk29_hija/`, y se comparan fuera del editor con `src/tk09` y `src/tk13`.
- **No se mueven las paradas.** `StopCard` ya está dentro de Hall2, y la caminata al portal final (−350) sale de ahí. Si Beltrán quiere ver los resultados **como en el inicio** (desde `StopInside`, mirando hacia +X), es otra decisión: cambia la caminata y la elección. Se pregunta con la foto de A en la mano.
- **Fuentes probadas en seco:** `seco.py` OK en los 4 modos, incluido "todo falla".
- **Censo:** 0 actores nuevos y 0 borrados. A no guarda nada; B guarda solo `BP_ObraV7_SC`.
- **Duración:** A 5 min (un PIE de ~1 min). B, si hace falta, 5 min + humo V7 (QA).
- **Vuelta atrás:** el `V7Final` de antes queda en `out/tk29_V7Final_antes.dsl.txt`. La fuente original está en `src/tk11/dir_V7Final.dsl.txt`.

## Acta (14:14, INT)
- **Restore de las 12:53 (pedido del director): `BP_HallDirectorV7_SC` está entero.**
  - El `EventGraph` tiene los 5 overrides, cada uno a su función: `HallEnterIntro` → `V7EnterIntro`, `Return` → `V7EnterReturn`, `Exit` → `V7EnterExit`, `HallDoor(East, Open)` → `V7Door`, `HallTickDoors(DT)` → `V7TickDoors`. `BeginPlay`/`Tick`/`Overlap` van al padre.
  - Están las 12 funciones V7. `V7HallTick` tiene el cortafuegos con el log exacto, el boot, la ola, la puerta y el armado del portal.
  - Los volcados están en `out/tk29_hija/`.
- **A (lectura, partida por la regla del crash; `DebugStart` 62):**
  - el usuario está en Hall2: pawn en (396, 0, 77), a 396 cm del centro;
  - Hall2 se ve entero: 0 componentes apagados y 0 de los 17 `V7Off` visibles;
  - **pero la luz da 0**: `BP_HallLights_SC` `Light`/`Target` 0. La foto sale con todo negro alrededor (`out/caps/tk29_resultados.png`).
- **Quién la apagó (nota de REV), con `tk29_b0_quien.py` sobre los 190 grafos (`out/tk29_quien_*.json`):**
  - **la Obra no llama `HallLight` nunca**;
  - el padre: `HallEnterIntro` (prende 2, apaga 2), `HallEnterReturn` (apaga y prende), `HallEnterExit` (apaga);
  - la hija: `V7EnterIntro` (paso 0 apaga = arranque a oscuras; paso 4 prende) y `V7EnterExit` (apaga, salida final).
  - En la obra entera la luz queda en 1 desde el paso 4. Con un salto de depuración al final, el Hall nunca la prende: `bStartDark`.
  - El regreso del padre (que la prendía) está reemplazado por el de la hija, que no la toca. Por eso, en cualquier camino que no pase por el paso 4, los resultados quedaban a oscuras.
- **B aplicado** (aprobado por REV, con la función del Hall y sin escribir la MPC):
  - `V7Final` ahora hace `HallTeleport(StopCard)` + **`HallLight(Lit true)`** bajo el negro;
  - pin `Lit` leído con `get_node_type_pins`; 18 nodos reemplazados; compila; releído;
  - `BP_ObraV7_SC` guardado (archivo 14:12). El de antes está en `out/tk29_V7Final_antes.dsl.txt`.
- **Verificación (mismo PIE `DebugStart` 62):**
  - fase 12, PT 13: `Light` 1 / `Target` 1;
  - **foto para Beltrán: `out/caps/tk29_resultados_luz.png`**, con el cuadro de resultados dentro de Hall2 encendido como en el inicio.
- **Banderas** releídas −1 / false / true (`Speed` 1). `L_SoulCharger_V7` guardado (solo banderas puestas y devueltas, valores = disco) y limpio.
- **Falta:** humo V7 (QA) por el cambio en `BP_ObraV7_SC`. A mirar en la foto: detrás del cuadro se ve un aro (¿la puerta de Hall2 cerrada, al fondo a −833?).
