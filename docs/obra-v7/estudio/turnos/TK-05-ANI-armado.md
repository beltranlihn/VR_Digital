# TK-05 · ANI · `BPC_ArmadoV7_SC` y su prueba con el sensor

## Plan
- **Objetivo:** construir el componente común de armado y desarmado y probarlo con el sensor v4 en `Test_V7Modelos`: 1,5 s y 1,2 s medidos en el log; el color aparece con su relieve; armado y quieto = la pose de reposo.
- **Tareas del tablero:** V7-104.
- **Depende de:** V7-101 (MEC: `ObraV7/Modelos/SensorBio/` con `SK_Sensor4_SC`, `A_Sensor4_Armado_SC`, `A_Sensor4_Desarmado_SC`, `SM_Sensor4_SC`, `SM_Sensor4Waves_SC`, y el nivel `Test_V7Modelos`) y V7-102 (MAT: `MI_Sensor4_SC` con `ArmadoT` default 1,5 y `M_Sensor4Waves_SC` con `OndaOpacidad`).
- **Riesgo:** B (componente nuevo; nivel de prueba sin sistemas; no toca ninguna instancia de la obra).
- **Assets que se CREAN:** `/Game/SoulCharger/ObraV7/Blueprints/BPC_ArmadoV7_SC` (ActorComponent). En `Test_V7Modelos`, **un actor** `ArmadoPrueba_Sensor` (StaticMeshActor + 3 componentes de instancia). Ningún BP de prueba.
- **Assets que se MODIFICAN:** `/Game/SoulCharger/ObraV7/Maps/Test_V7Modelos` (+1 actor).
- **Nivel abierto que necesito:** `Test_QuestCtrl` para crear el componente (estructura de BP); después `Test_V7Modelos` (`is_dirty` antes de cada `load_level`).
- **Fuentes y scripts ya escritos** (`VR_Test/Saved/ClaudeScripts/ObraV7/src/ani/`): `armadov7_src.dsl`, `build_armadov7.py`, `bp_builder_v7_mcp.py`, `ids_lista.py`, `ids_check_mcp.py`, `writer_v7_mcp.py`, `armado_prueba_mcp.py`; datos en `out/ani/armadov7_spec.json`, `armadov7_dsl.json`, `armadov7_ids_check.json`.
- **Pasos:**
  1. Nivel, `IsPIERunning`, sucios.
  2. `bp_builder_v7_mcp.py` con `SPECF = out/ani/armadov7_spec.json` (crea el componente: 29 variables, 16 funciones, 2 dispatchers, defaults del CDO).
  3. `ids_check_mcp.py` con `X = 'armadov7'` (79 ids). Corregir la fuente si falta alguno (`Utilities|Casting|CastToBPC_AppearLuz_SC`, `Class|SkinnedMeshComponent|SetVisibilityBasedAnimTickOption`, `Development|SetHiddenInGame`, `Utilities|GetDisplayName` son los dudosos) y `python build_armadov7.py dsl`.
  4. `writer_v7_mcp.py` con `PATH = out/ani/armadov7_dsl.json`; `read_graph_dsl` de `Armar`, `ArmApply`, `ArmPuente`; compilar; guardar el componente con su ruta.
  5. `Test_V7Modelos`: `armado_prueba_mcp.py` (+1 actor, conteo) → guardar el nivel con su ruta.
  6. PIE en `Test_V7Modelos` 12 s (`bDemo`: arma, reposa 1,2 s, desarma, reposa): log `ARMADO ArmadoPrueba_Sensor: armado en …` / `desarmado en …`; `Accessed None` = 0. Captura del sensor a 0,5 · 1,2 · 1,5 · 3,0 s (recorte ×2 del elemento) y lado a lado con `ParaImportar/SensorBio/preview/sensor_importada_armado_desarmado.mp4`. `ArmadoT` efectivo del MID del SK a los 3 s: 1,5.
  7. StopPIE. `bDemo` queda true **solo** en la instancia de prueba (es su función). Tracker `.claude/skills/unreal-vr/blueprints/BPC_ArmadoV7_SC.md` + `_INDEX.md`.
- **Duración estimada:** 35 min.
- **Cómo se verifica dentro del turno:** compila sin errores; log con las dos duraciones (1,50 ± 0,03 y 1,20 ± 0,03); a 3 s de armado: SK oculto, `SM_Sensor4_SC` visible, ondas en 0,75; durante el armado: estática oculta; sin cuadro de la pose armada al empezar (captura en el primer cuadro).
- **Partido en dos (04:20, cola del director):** **TK-05a = pasos 1-4** (construir y guardar `BPC_ArmadoV7_SC`; ~15 min; no depende de MEC: INT lo necesita para el P1 del portal). **TK-05b = pasos 5-7** (la prueba con el sensor; después de la reimportación de MEC TK-12). TK-05a puede ir a continuación de TK-07 en el mismo turno si sobra tiempo.
- **Punto seguro de corte:** con el componente compilado y guardado (paso 4) se puede devolver; la prueba (5-7) es otro turno.

## Acta
### TK-05b · estado previo (11:20)
- **REV: APROBADO CON NOTAS** (`notas/REV.md` l. 351): primer cuadro capturado, 1,50/1,20 ± 0,03, `ArmadoT` efectivo, estática visible al terminar. La prueba usa `bDemo` (**modo directo**); el **modo puente** (`bSeguirAparicion`: sensor, paleta, HUD) queda **"sin probar" hasta V7-302** y así se escribe en el acta.
- **Listo:** `armado_prueba_mcp.py` con las rutas reales (`ObraV7/Modelos/SensorBio/`, `Materials/SensorBio/MI_Sensor4_SC`, `M_Sensor4Waves_SC`; verificadas en disco 11:15), actor en (70, 80, 150) para no pisar las instancias de MEC. Criterio medible: líneas `ARMADO ArmadoPrueba_Sensor: armado en X` (1,50 ± 0,03) y `desarmado en X` (1,20 ± 0,03); válido con PIE ≥ 30 fps (el componente topa `Dt` en 0,0333: por debajo, la duración se estira y se anota). Va después de MEC TK-20 (~12:45).

### TK-05a (06:05-06:16, en el turno de TK-07)
- **Al empezar:** `Test_QuestCtrl` · PIE no · sucios ajenos por lectura: `BP_HallDirector_SC`, `BP_HallLights_SC`, `BP_HallTitle_SC`, `BP_HallGlow_SC`, `BP_HallAmbience_SC` (no se guardaron).
- **Hecho:** `BPC_ArmadoV7_SC` creado (ActorComponent): 29 variables, 16 funciones, 2 dispatchers (`OnArmado`, `OnDesarmado`), defaults del CDO leídos (1,5 / 1,2 / ondas 0,75, 0,1, 0,7, 0,3 / `bStartArmado` true). Ids 79/79 tras corregir 5 en la fuente (`Actor|GetComponentsbyTag`, `Actor|GetComponentbyClass`, `Animation|GetPlayLength`, `GetOndainA/B`). 16 funciones + EventGraph escritos `ok`. Relectura: `SetVisibilityBasedAnimTickOption` con valor `AlwaysTickPoseAndRefreshBones` y self = SK (`get_node_infos`). Compila sin errores ni avisos en `LogBlueprint`. Guardado.
- **No hecho:** la prueba con el sensor (TK-05b, pasos 5-7).
- **Guardado con rutas explícitas:** `/Game/SoulCharger/ObraV7/Blueprints/BPC_ArmadoV7_SC`.
- **Evidencia:** `VR_Test/Saved/ClaudeScripts/ObraV7/out/ani/armadov7_dsl_write_result.json`, `armadov7_readback.txt`, `armadov7_ids_check_result.json`.
- **Trackers:** `.claude/skills/unreal-vr/blueprints/BPC_ArmadoV7_SC.md` (nuevo) · `_INDEX.md`.
- **Lo que necesita el siguiente:** INT puede usarlo ya (portal P1): tags `ArmadoSK` en el SK del portal (sin `ArmadoUso`: queda visible armado), `AnimArmar`/`AnimDesarmar` en el componente, `SetDuraciones(Armado_Dur, Desarmado_Dur)` y `Armar()`/`Desarmar()` por estado.
