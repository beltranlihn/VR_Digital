# TK-34 · INT · Loving pasa a ser La corriente (D1 revocada también para Loving, Beltrán 14:45)

Pedido: *"Mind, pasa a la versión nueva"*. Base: **`Mechanics/Mind/Maps/Test_Mind_Drift`** (La corriente, `BP_MindDirector_SC` Mode 0), la que eligió Beltrán el 11-20: palabra en cada amebita, punto de mira, las palabras quedan bajo la ameba, crecimiento lineal y la ameba a la altura de los ojos. Va **después de TK-30**. La V6 usó `Test_Mind_Still` (Mode 1) con `BP_StageLoving_V6_SC`: sirve de guía del contrato, pero la base es Drift. Hoy `V7_Loving` es copia de `Test_Mind` (la célula con EEG) y queda de respaldo, sin borrar.

## Lo que se sabe sin editor (volcados de TK-30, `out/tk30_inv/`; trackers `BP_MindDirector_SC`, `BP_LovingCell_SC`, `BP_StageLoving_V6_SC`)
- **Cómo encuentra el director V7 a Loving: por la clase `BP_LovingCell_SC`.** Llamadas:
  - `CallIntro/CallBegin/CallOutro/RequestEnd`: `StageIntro/Begin/Outro/RequestEnd`;
  - `ReadDone`: `bStageDone`;
  - `WakeObra`: `TourWake`;
  - `WakeStage`(K=2) → `WakeMind` y `PrimeMind` (en `StartObra`/`StartTour`): `SetFakePeriod 60` y `bFakeSignal` true en la célula, `SetFakePeriod 60` y `bFakeEEG` true en `BP_FluidMedium_SC`;
  - el ensayo hace lo mismo (`RIntro/RBegin/ROutro/RRead/RRequestEnd/RWake`).
- **🔴 Drift YA TIENE una `BP_LovingCell_SC`** (`_C_0`): es la ameba, que el `BP_MindDirector_SC` usa como pantalla (`MdBootMain`, `MdMain`, `MdLook`). Si la Obra le llama el contrato del padre, la célula corre su Loving con EEG (fases 1-5, escala 0,001 en `TourWake`, `bStageDone` a `StageDuration` 80) **encima** de lo que hace el director de Mind. Dos dueños.
- **🔴 El `BP_MindDirector_SC` arranca solo en `BeginPlay`** (`StartDelay` 2). En la Obra, las 6 celdas se cargan al arrancar, así que La corriente correría durante el Hall. Es el mismo caso que el AW del hang.
- **🔴 `bFakeEEG` del fluido:** el director de Mind escribe el `EEG` del fluido con su `Calm`, y `WakeMind` le prende el falso al fluido. Hay que medir cuál gana (P5). Si gana el falso, el adaptador lo apaga después de `WakeMind`.

## Plan (scripts < 60 s, sin PIE adentro; `StartPIE`/`StopPIE`/`load_level` como llamadas sueltas, nunca con el humo `-game` de QA)
- **P0 · leer (riesgo C):**
  - `tk34_inventario.py`: vuelca los grafos de `BP_MindDirector_SC`, `BP_LovingCell_SC` y `BP_FluidMedium_SC` a `out/tk34_inv/` y lista **cada** `GetActorOfClass`/`GetAllActorsOfClass`, contra las clases que también están en otras celdas (el fluido, la célula, el pawn, el valle). Es el riesgo C30-2 del hang.
  - `tk34_leer_nivel.py` en la copia y en `V7_Loving`: valores de instancia del director de Mind (`Mode` 0, `StageTime`, `StartDelay`, `EndHold`, `FillMotes`, `GazeDeg`, `SelDist`, `MoteWordScale`…), de la célula (z 120, `RecvScale`/`PulseScale` 0) y del fluido (`MidCellCount`/`FarCellCount` 0).
  - En el director V7, la pose de la celda 2 (`out/tk30_director.json`: `StartLoc`/`StartYaw` en 0).
- **P1 · celda nueva (riesgo B):** `tk34_duplicar.py`, con `Test_QuestCtrl` abierto: `Test_Mind_Drift` → **`ObraV7/Maps/V7_LovingDrift`**. `V7_Loving` intacta.
- **P2 · contenido (riesgo B):**
  - en la copia, `StartDelay` del director de Mind = 99999 (dato; el valor de Drift va al acta). Es la receta del hang: no arranca al cargar la obra;
  - se copian de `V7_Loving`, con sus valores: el ensayo `BP_StageRunner_SC` (`TestOnly`), `Alma_Ensayo` y los TP `sc2_*` (si no están en Drift, de `ensayo_place_2`);
  - las manos: Drift trae las de Inner Canvas (`MdHands`), y TK-27 de MEC trae `BP_ManosV7_SC`. MEC decide cuál va y que no haya dos;
  - censo antes y después.
- **P3 · adaptador `BP_LovingCellV7_SC`, hija de `BP_LovingCell_SC` (riesgo B):** **reemplaza** a la instancia de la ameba en la copia, con todos sus valores (como `BP_SeqRigV7_SC` de MEC). La familia `BP_LovingCell_SC` tiene así un solo actor en la celda, y el director de Mind la sigue usando de pantalla (`IsA`). A diferencia del hang, el padre **no** queda inerte: su `BeginPlay`/`Tick` (la vida de la ameba) siguen. Lo que se sobreescribe es la entrada del contrato:
  - `TourWake`/`TourSleep`: no esconder (escala 0,001) ni tocar el fluido. Queda como está en Drift, y el director de Mind maneja la ameba.
  - `StageIntro`: muestra (V6: `SLoPrep` retiene al director de Mind; Intro solo revela) + las voces de instrucción (NAR).
  - `StageBegin`: el director de Mind arranca (`StartDelay` = 0, como `AW.StartDelay` en el hang).
  - `StageRequestEnd`: el director de Mind cierra por su camino. Su fase 1 dura `StageTime`, así que, si está en la fase 1, `StageTime` = su reloj de fase (misma receta que `AW.StageTime = AW.PhaseT`). Después vienen el cierre propio (`FloorCharge`, `FinaleSound`) y `EndHold`.
  - **`bStageDone`: lo escribe solo el adaptador**, cuando el director de Mind pone el suyo (la imagen final quieta). Nunca el `StageDuration` 80 del padre.
  - `StageOutro`: `MdTravel(false)` y las manos de vuelta.
  - `SetFakePeriod`/`bFakeSignal` (de `WakeMind`/`PrimeMind`) quedan inofensivos si el padre está en la fase 0 ("la célula de siempre"). Se verifica en P5.
  - El inventario de P0 confirma que no queda otra entrada sin cubrir (C30-1).
- **P4 · el director carga la celda nueva (riesgo A):**
  - `tk34_director_celda.py`: `V7_Loving` → `V7_LovingDrift` en `LevelPaths`/`LevelNames` (instancia y/o CDO, solo donde aparece);
  - `StartLoc[2]`/`StartYaw[2]` solo si P0 da otra pose;
  - vuelta atrás: `out/tk34_director.json`.
- **P5 · PIE (lecturas sueltas):**
  - el director de Mind quieto hasta `StageBegin`;
  - una sola `BP_LovingCell_SC` (el adaptador);
  - `EEG` del fluido = el `Calm` del director de Mind, no el falso;
  - palabras y punto de mira en la obra;
  - `bStageDone` por el cierre de Drift, no por `Corte_Espera`;
  - prueba de cabeza (nada pegado a la cámara: el punto de mira es el único que sigue la mirada, por diseño, y va aparte);
  - foto. Después, humo V7 (QA) con la celda nueva y otro con `V7_Loving` de respaldo.
- **Tiempos (NAR, `DA_PartituraV7`):** `StageTime` 80, `EndHold` 10, `RevealTime` 2,5 y las voces de Loving (las del Obra: VO_20/VO_22; reescribir el guion §7.3 si Drift lo pide, según la memoria). `Etapa_Tope[2]`/`Corte_Espera` ≥ `EndHold` + el cierre.
- **Alma V7:** la de la obra está en el persistente (pieles de ANI); en la celda va solo la del ensayo (`TestOnly`).

## Resultados: qué espera la ventana de calma y qué puede dar La corriente
- **Hoy:** la ventana "calma" (`WinCalm`) la llena `BP_JourneyContent_SC.JcFromHub` desde **`BP_BioHub`** (`BinHasCalm`/`GetCalmBinAvg` por tramo de tiempo, en toda la experiencia). No es un dato de Loving: es el EEG (Muse) o su falso.
- **Lo que mide La corriente de verdad:**
  - `Calm` del director de Mind (quietud de la cabeza × quietud de las manos, mezclada con `EEGIn` si hay sensor);
  - **las palabras que el usuario eligió** (TRUST, PATIENCE…: `CollComp`, en orden);
  - cuántas amebitas entregó.
- **No hay un equivalente directo** que la ventana de calma pida de Loving. Sin sensor, la curva de calma sigue saliendo del BioHub como hoy, y en eso Drift no cambia nada. → **Duda nueva para Beltrán (D38):** ¿los resultados muestran las palabras que eligió en Loving, por ejemplo en la tarjeta de calma o en el tip? ¿Y la quietud medida por La corriente se suma a la curva de calma en el tramo de Loving? Por defecto: la curva de calma como hoy y las palabras no se muestran (no hay dónde, sin MEC). Nada simulado (R11).

## Condiciones de REV (notas/REV.md) incorporadas, leídas sin editor (`tools/bp_fuentes/MindVersions/mind_src.dsl`, volcados `out/tk30_inv/`)
- **(1) Entradas del padre `BP_LovingCell_SC`, lista:**

  | Quién | Qué | En el adaptador |
  |---|---|---|
  | Obra `CallIntro/CallBegin/CallOutro/RequestEnd`, ensayo `RIntro/RBegin/ROutro/RRequestEnd` | `StageIntro/Begin/Outro/RequestEnd` | sobreescritas (receta de abajo) |
  | Obra `ReadDone`, ensayo `RRead` | `bStageDone` | la escribe solo el adaptador |
  | Obra `WakeObra` (K=2), ensayo `RWake` | `TourWake` | sobreescrita **vacía**: no esconder (escala 0,001) ni tocar el fluido |
  | Obra `WakeStage` → `WakeMind` | `SetFakePeriod 60` + **`bFakeSignal` true** (célula); `SetFakePeriod` + `bFakeEEG` true (fluido) | ver (3) |
  | Obra `StartObra`/`StartTour` → `PrimeMind` | `SetFakePeriod 60` (célula y fluido) | inofensivo: es solo el período del falso |
  | `BP_MindDirector_SC` (`MdBootMain`, `MdMain`, `MdLook`) | lee `NoiseAmount`/`StrandCurl`/`OrganicMotion`/`FloatAmount`/`PulseSpeed`/colores/`OuterShell`; escribe `GlobalState`, `Agitation`, la vida, los 6 colores, `PushLook` | **padre vivo**: es la pantalla de Mind; no se toca |
  | `SleepStage` | no tiene caso para K=2 | — |
  - El inventario de P0 (`tk34_inventario.py`) suma lo que llamen `BP_FluidMedium_SC` y la propia célula.
  - 🔴 **Referencia guardada:** el director de Mind guarda la ameba en **`Main`** (C-Mundo, editable en la instancia, puesto por `setup_level.py`), y el fluido en `Fluid`. Al reponer la ameba por el adaptador, `Main` quedaría en None. **P3 escribe `Main` = la instancia del adaptador** en la instancia del director de Mind de la copia y la relee. `MdBootMain` la cachea en su `BeginPlay`, que corre al cargar la celda con la referencia nueva.
- **(2) `StartDelay`, verificado en la fuente:**
  - `MdStep` compara **en cada cuadro** `Phase == 0 and Clock >= StartDelay` (no hay timer en `BeginPlay`: `BeginPlay` → `MdBoot` → `MdBootMain`), así que 99999 en la copia sirve;
  - el adaptador lo arranca en `StageBegin` con `StartDelay` = `Clock` actual del director de Mind (no 0, para que el log diga cuándo);
  - **`StageTime` 80 se cuenta desde la etapa:** al pasar a la fase 1, `PhaseT` = 0, y la fase 1 termina con `PhaseT ≥ StageTime`;
  - el pedido de cierre (`StageRequestEnd`), si `Phase == 1`, pone `StageTime` = `PhaseT`. Entra al cierre propio en el cuadro siguiente: fase 2, `FloorCharge`, `FinaleSound`, `MdTravel(false)`, y fase 3 tras `EndHold`. `bStageDone` del adaptador = `StageDone` del director de Mind.
- **(3) 🔴 `bFakeSignal`:** con true, la célula usa la señal de prueba (`0,5 − 0,5·cos`) en lugar de `GlobalState`: movería la ameba con datos simulados.
  - El adaptador (que **es** la célula) pone `bFakeSignal` false en `StageIntro` y en cada cuadro mientras la etapa está despierta, después de `WakeMind`.
  - Hace lo mismo con `bFakeEEG` del fluido, porque el director de Mind le escribe el `EEG` con su `Calm`.
  - **Medición en PIE:** en la fase 6, `bFakeSignal` false; `GlobalState` de la célula = `Calm × StateCalm` del director de Mind; el `EEG` del fluido = el que escribe el director de Mind.
- **(4) Manos, un solo escritor:** `MdHands` (al pasar a la fase 1) pone en el pawn las mallas `SKM_ICMano8_R/L` con `MI_Hand_SC` y escala 0,9. No tiene perilla para apagarlo.
  - Si va **`BP_ManosV7_SC`** (lo que prefiere el director): una hija **`BP_MindDirectorV7_SC`** con `MdHands` sobreescrita **vacía**, que reemplaza a la instancia del director de Mind en la copia, con todos sus valores (`Main`, `Fluid`, `Mode` 0, los de Drift).
  - **Resuelto con MEC:** va la hija `BP_MindDirectorV7_SC` con override **vacío** de `MdHands` (`add_event "MdHands"` sin cuerpo, patrón de la PoC de TK-01). `MdStep` la llama una sola vez, al pasar de la fase 0 a la 1 (`mind_src.dsl`:166). `BP_ManosV7_SC` queda como único escritor de las manos. El BP de Mind original no se toca. La hija se crea con `Test_QuestCtrl` abierto; en P3 reemplaza a la instancia de la copia con sus valores y `Main`/`Fluid`, y se relee.
- **(5) Dos humos:** uno con `V7_LovingDrift` (`LevelPaths[2]`) y otro con `V7_Loving` de respaldo. Se cambia con `tk34_director_celda.py`, y de vuelta, con `VIEJA`/`NUEVA` invertidos.

## Fuentes en seco (`src/seco.py`, OK en los 4 modos), `VR_Test/Saved/ClaudeScripts/ObraV7/src/tk34/`
- `tk34_inventario.py`, `tk34_leer_nivel.py`, `tk34_duplicar.py`, `tk34_director_celda.py`.
- P2 y P3 se escriben con lo que lea P0, sin adivinar nombres. El DSL del adaptador porta `SLo*` de la V6 (`ObraV6/src/b3/b3_dsl.py`, T23) con los cambios de Drift.

## Duración y corte
- P0 10 min · P1+P2 10 · P3 30 · P4 5 · P5 15 + 2 humos (QA).
- **Corte seguro** después de cada parte: hasta P4, la obra sigue con `V7_Loving`.

## Pide a otros
- **NAR:** tiempos y voces de Loving con Drift; D38.
- **MEC:** manos (Drift `MdHands` contra `BP_ManosV7_SC`); si D38 sale que sí, dónde van las palabras en el cuadro.
- **REV:** adaptador hija de `BP_LovingCell_SC` **reemplazando** la ameba de Drift (el padre sigue vivo, a diferencia del hang), y `StartDelay` 99999 en la copia.

## Acta
(al devolver)
