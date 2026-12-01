# TK-03 · QA · prueba de cabeza validada sobre la Obra original

## Plan
- **Objetivo:** validar el instrumento de la prueba de cabeza (V7-003 paso 5) sobre la **Obra original**, con las reglas que fijó el director para D19 (el velo puede seguir la posición del ojo pero no el giro; solo el HUD sigue la cabeza; título, Alma, partículas y protoameba, nada). Tiene que **pasar** sobre la Obra, y tiene que **fallar** con un control positivo (un actor colgado de la cámara a propósito, solo en el mundo PIE).
- **Tareas del tablero:** V7-003.
- **Riesgo:** B. Es PIE y lectura. La única escritura es una perilla de prueba del director de la Obra (`DebugStart`), que se devuelve a −1 y **no se guarda**. No se crea ningún asset.
- **Revisión previa de REV:** no hace falta (riesgo B). El script está validado sin editor contra un mundo simulado (`src/qa/mock_cabeza.py`: título pegado, velo en el ojo, velo que gira, actor que se mueve solo).
- **Assets que se CREAN:** ninguno.
- **Assets que se MODIFICAN:** ninguno guardado. En memoria: `L_SoulCharger_Obra` → instancia `BP_Obra_SC_C_0`, `DebugStart` 10 durante la corrida 2 y vuelta a −1 (releído). Al salir, el nivel se cierra **sin guardar**.
- **Nivel abierto que necesito:** `/Game/SoulCharger/Obra/L_SoulCharger_Obra`. Antes del `load_level`, `is_dirty` del nivel abierto: si está sucio por cambios que no son míos, no cargo nada y aviso.
- **Fuentes y scripts:** `VR_Test/Saved/ClaudeScripts/ObraV7/src/qa/prueba_cabeza.py` (para `execute_tool_script`, con `try/except BaseException`, escribe `ObraV7/out/<SALIDA>.json`).
- **Duración estimada:** 30 min (tope 40).
- **Corridas:**
  1. **Hall, sin tocar nada.** `StartPIE` y, a los ~8 s de `TourT` (fase 9: se abre el velo del Hall y está el título SOUL CHARGER), `prueba_cabeza` con `SALIDA cabeza_obra_hall`, `RIG_TAG sc4_title`. `StopPIE`.
  2. **Entering, apertura.** `DebugStart` 10 → `StartPIE` → en la fase 0 (velo de la etapa y su título; el HUD ya nació con `ObraDbgPrep`), `prueba_cabeza` con `SALIDA cabeza_obra_entering`, `RIG_TAG sc4_title`. `StopPIE`. `DebugStart` −1 y releído.
  3. **Control positivo.** La corrida 1 otra vez, con `CONTROL_PEGAR` = una estrella de los créditos (`CreditStar`, un `StaticMeshActor` que no se mueve) colgada de la cámara solo en el mundo PIE: el veredicto **tiene que** marcarla como que sigue la cabeza; si no, el instrumento no sirve.
- **Cómo se verifica dentro del turno:** en cada json, `instrumento.valido` = true (la cámara se movió, el HUD salió siguiendo si estaba, el control salió siguiendo), `velo_sigue_traslacion` = true para `BP_Obra_SC_C_0.Veil` (lo que dice REV en P2) y veredicto PASA en las corridas 1 y 2. Si la Obra da FALLA, se lee cuál elemento es antes de concluir nada: puede ser un elemento de la Obra que hay que clasificar (el instrumento no tiene la razón por ser el instrumento).
- **Conteo de actores:** del nivel del editor (no PIE), antes y después.
- **Punto seguro de corte:** después de cualquier `StopPIE`, con `DebugStart` en −1.
- **Al devolver:** PIE detenido, `DebugStart` −1 releído, sin guardar nada, el editor en `Test_QuestCtrl` (cerrando la Obra sin guardar).

## Acta (devuelto 03:41)
- **Al empezar (03:20):** `Test_QuestCtrl` abierto, PIE detenido. `is_dirty` en false en `Test_QuestCtrl`, `L_SoulCharger_Obra` y `BP_Obra_SC`.
- **Hecho:**
  1. **Prueba de cabeza validada sobre la Obra original.**
     - `Hall` (fase 9, PT 156): **PASA** (`out/cabeza_obra_hall3.json`).
     - `Entering` en la apertura (`DebugStart` 10, fase 0 con velo y título; HUD nacido): **PASA** con `BP_BreathAir_SC` como conocido de la Obra (`out/cabeza_obra_entering.json`).
     - En las dos corridas el instrumento sale válido: la vista queda exacta en cada pose (0,0 cm / 0,0°, leída del `PlayerCameraManager`). El HUD sigue la cabeza (control interno) y `StaticMeshActor_29`, colgado de la cámara solo en el PIE, también la sigue (control positivo).
     - `BP_Obra_SC_C_0.Veil`: sigue la traslación y no el giro. Es lo que describe REV en P2.
     - Título, títulos del Hall, Alma, créditos y protoamebas: no siguen ni el giro ni la traslación.
  2. **El instrumento se corrigió dos veces durante el turno** (por eso hay corridas que no cuentan):
     - (a) `set_parent_component` **conserva la pose de mundo**: la cámara quedaba a ~9,6 m del rig y el "giro" era una órbita. Ahora el rig se pone primero en la pose de la vista y recién después se cuelga la cámara de él. `cabeza_obra_hall.json` queda **inválido**.
     - (b) Si la cámara se mueve al colgarla (el Hall caminando), queda corrida unos 4 cm. Ahora ese corrimiento se mide y se descuenta. `cabeza_obra_hall2.json` dio INSTRUMENTO INVÁLIDO con 4,11 cm de error constante: el control del instrumento lo detectó.
     - (c) "Sigue" pasó a medirse por residuo contra el movimiento de la cabeza y no por "cambió". Lo que se mueve solo (Alma en vuelo, Niagara, la puerta del Hall que reacciona a la posición) sale como **dudoso**, no como falla.
  3. **V7 (M0):**
     - Prueba de cabeza en `L_SoulCharger_V7` (Hall, fase 9, PT 81): **PASA**, instrumento válido (`out/cabeza_v7_hall.json`).
     - `I-b` de REV: en el PIE de la V7 hay **1** `BP_HallDirector_SC` (el de `V7_Hall`, instancia SCTour5). El `Test_Hall` heredado se carga en el editor pero no entra al PIE. Los demás también son 1: Alma, HUD, pawn, BioHub, cada etapa. Comparado con el PIE de la Obra: 189 contra 188 actores, la diferencia es la marca (`out/censo_v7_pie.json`, `out/censo_obra_pie.json`).
     - La marca `BP_ObraMarcaV7_SC` no corre: su `TourT`, `T` y `PT` quedan en 0 mientras el director llega a 18 s.
  4. **Humo V7 a Speed 4 contra la Obra a Speed 4:** OK, 0 errores y V1-V4 OK. V4 ya no se fía del texto del log (`I-a`): lee el binario. Las 36 marcas quedan a menos de 5 s. Los mensajes distintos son 2, los dos esperados: la línea `V7 MARCA` y el literal de la partitura (`Smoke/smoke_v7_20261123-032018.json`). Corrió en paralelo con el PIE.
- **No hecho:** el control positivo en un nivel de prueba propio. Se hizo colgando un actor de la cámara en el mundo PIE de la Obra y de la V7, sin crear ningún asset.
- **Conteo de actores:** `L_SoulCharger_Obra` en el editor: 114 → 114 (63 + 51 del `Test_Hall` cargado en el editor).
- **Guardado con rutas explícitas:** nada.
- **Paquetes que quedan sucios:** ninguno. `L_SoulCharger_Obra` quedó sucio por `DebugStart` 10 → −1 (releído −1) y se descartó al cambiar de nivel, sin guardar. Fechas de archivo de `L_SoulCharger_Obra.umap` y `BP_Obra_SC.uasset`: sin cambios (10-02 y 11-21).
- **Banderas de prueba en normal:** sí (`DebugStart` −1 releído).
- **Nivel abierto al devolver:** `Shared/QuestController/Test_QuestCtrl`, PIE detenido.
- **Evidencia:** `VR_Test/Saved/ClaudeScripts/ObraV7/out/` → `cabeza_obra_hall3.json`, `cabeza_obra_entering.json`, `cabeza_v7_hall.json`, `censo_obra_editor.json`, `censo_obra_pie.json`, `censo_v7_pie.json`, `smoke_v7_M0_s4.txt`, `referencias_M0.json`, `git_M0.txt`; respaldo `_Deprecated/respaldo-v7/M0/`.
- **Trackers escritos o actualizados:** ninguno (no se tocó ningún BP).
- **Lo que necesita el siguiente:**
  - La prueba de cabeza vigente es `src/qa/prueba_cabeza.py`.
  - Las clasificaciones nuevas, para que el director las confirme: `BP_HallFog_SC` como "solo traslación", igual que el velo, y `BP_BreathAir_SC` como "conocido de la Obra". Este último sigue la cabeza por pedido escrito de Beltrán (tracker `BP_BreathAir_SC`: "attached a la cabeza del pawn").
