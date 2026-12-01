# TK-35 · INT · los rápidos de la prueba de Beltrán (sin disclaimer, pose de salida, subniveles)

## Plan
- **(a)** Al iniciar no aparece el disclaimer. `StartDisc` lo muestra solo con `bDisclaimer`, así que va `bDisclaimer` = false en la instancia del director V7 de `L_SoulCharger_V7` (dato; el CDO no se toca). `BP_Disclaimer_SC_C_0` queda como está, sin uso.
- **(b)** Al salir, la misma pose que al inicio, mirando al Hall. `V7EnterExit` paso 2 hace `HallTeleport(StopExit)` bajo el blanco; el inicio usa `HallTeleport(StopStart)`. Se cambia esa sola flecha en la hija (grafo propio). Ojo: la constelación (30 `CreditStar` en x −1961…−1601, al oeste) se ve después de la salida (ver acta).
- **(c)** Las 6 celdas `V7_*` como subniveles de `L_SoulCharger_V7`, como la Obra con las suyas, y verificar que el director las siga cargando bien.
- Reglas del crash; turno hasta ~16:15.

## Acta
- **(a) HECHO (15:5x).** `bDisclaimer` true → **false** en la instancia; releído; `L_SoulCharger_V7` guardado y limpio. PIE: el log va de `OBRA: datos biometricos...` directo a `OBRA: Hall - inicio` (sin la fase 16); banderas −1/false/true sin tocar.
- **(b) HECHO (15:49), falta verlo con el humo.**
  - Paso 2 de `V7EnterExit` (bajo el blanco pleno): `HallTeleport(StopExit)` → **`HallTeleport(StopStart)`**, la flecha del inicio: (−3600, 0, 77), yaw 0, mirando al Hall.
  - Antes era `StopExit` (−1500, 0, 77), yaw 180, de espaldas al Hall.
  - Vaciado y reescrito solo `V7EnterExit` (28 nodos), compila, releído (`StopStart` sí, `StopExit` no). `BP_HallDirectorV7_SC` guardado 15:49.
  - El grafo de antes está en `out/tk35_V7EnterExit_antes.dsl.txt`; la fuente nueva, en `src/tk35/`.
  - 🔴 **Consecuencia para la constelación:** las 30 `CreditStar` están en x −1961…−1601, y −401…371, z 152…528. Fueron puestas para verse desde `StopExit` mirando al oeste, a 1-4,6 m. Desde `StopStart` mirando al Hall quedan **adelante pero a 16-20 m**, entre el usuario y el Hall: chicas y superpuestas al Hall.
  - **Propuesta, para decidir:** mover la constelación (30 estrellas + `Final_Creditos`) a la misma pose relativa frente a `StopStart`: x' = −3600 + (−1500 − x), y' = −y (es dato del persistente). Otra opción: volver a `StopExit` y girar solo la orientación.
- **(c) NO EMPEZADO** (corte por TK-38 de MEC).
## Próximo turno (preparado sin editor, 16:0x)
- **(b2) Constelación** (decisión del director: se queda `StopStart` y se mueve la constelación, fila I9 en DECISIONES): `src/tk35/tk35_constelacion.py`, en seco OK.
  1. `leer` anota las 31 poses en `out/tk35_constelacion_antes.json`;
  2. `mover` aplica x' = −5100 − x, y' = −y, yaw + 180 (location y rotation en llamadas separadas, trampa T7), relee cada una (±0,5) y guarda `L_SoulCharger_V7` solo si todas dan bien;
  3. después, una foto en PIE desde `StopStart` con los créditos (`DebugStart` de créditos, 64).
- **(c) Subniveles.** 🔴 Por MCP **no se pueden registrar** sublevels (gotcha 106: se leen y se editan sus flags por `LevelStreamingDynamic_N`, pero agregarlos es del panel Levels). Plan:
  1. `tk35_subniveles_leer.py` en `L_SoulCharger_Obra` (la referencia): qué subniveles tiene y con qué flags (`bInitiallyLoaded`/`bInitiallyVisible`).
  2. **A mano en el panel Levels** (director o Beltrán): *Add Existing* de las 6 `ObraV7/Maps/V7_*`, en `L_SoulCharger_V7`.
  3. El mismo script en `L_SoulCharger_V7` + `set_properties` para copiar los flags de la Obra (si en la Obra arrancan sin cargar, igual, para que el director no las cargue **dos veces**: `LoadLevelInstance` `SCTour<k>` + el subnivel). Se guarda el persistente.
  4. PIE: contar los actores por mundo (gotcha 108). Tienen que verse solo las 6 instancias `SCTour<k>` y ninguna `V7_*` cargada aparte, y el humo V7 tiene que dar OK.
  - Si la Obra no tiene subniveles registrados, la hipótesis cae y se investiga "preview platform generic XR" (vista previa móvil del editor) aparte.

## Acta turno 16:4x
- **(c) lectura HECHA** (sin abrir niveles: los objetos de streaming se leen por refPath; `out/tk35_sub_lectura.json`).
  - `L_SoulCharger_Obra` tiene **6 subniveles `LevelStreamingDynamic`** (método **Blueprint**): `Test_Draw`, `Test_Breath`, `Test_Mind`, `Test_Heart`, `Test_Sequencer` y `Test_Hall`.
  - **Los 6 con:** Initially Loaded **off**, Initially Visible **off**, `bShouldBeLoaded`/`bShouldBeVisible` off, Level Transform 0 (posición, giro y escala 1), Block On Load off, Disable Distance Streaming off. El color del panel es distinto en cada uno; es solo visual.
  - `L_SoulCharger_V7`: **0 subniveles**, confirmado.
  - En la Obra los subniveles están registrados pero **no se cargan al jugar**: el director los carga con `LoadLevelInstance`.
- **(b2) constelación NO HECHA:** el editor estaba en **`Test_V7Objetos` con cambios sin guardar** (el lab de MEC/Beltrán). Abrir `L_SoulCharger_V7` los descartaría (memoria `load-level-descarta-cambios`), así que no se tocó. El script está listo (`tk35_constelacion.py`, `leer` → `mover`).
- El editor queda como lo encontré: `Test_V7Objetos` sucio, sin PIE. No guardé nada; no es mío.
- **(b2) constelación HECHA (16:5x),** después de que el director guardó `Test_V7Objetos`. `leer`: 31 actores (30 `CreditStar` + `BP_Credits_SC_C_0`, que estaba en (−1500, 0, 197), yaw 180 = el ojo de `StopExit`). `mover`: x' = −5100 − x, y' = −y, yaw + 180, en dos llamadas; releídos los 31 (0 malos). `BP_Credits_SC` queda en (−3600, 0, 197), yaw 0 = el ojo de `StopStart`. `L_SoulCharger_V7` guardado y limpio. Los valores de antes están en `out/tk35_constelacion_antes.json` (fila I9). Falta la foto en PIE de los créditos y el humo (QA).
- Editor devuelto en `Test_QuestCtrl`, con PIE detenido.

