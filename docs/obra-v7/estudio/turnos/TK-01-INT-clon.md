# TK-01 · INT · clon M0 de la Obra

## Plan
- **Objetivo:** clon exacto de la Obra en `ObraV7/` (M0), con censo origen = copia y humo V7 en OK.
- **Tareas del tablero:** V7-001, V7-002 (+ prueba de concepto de clase hija).
- **Riesgo:** A (director). Revisión previa de REV: no hubo (turno concedido directo por el director 02:55).
- **Assets que se CREAN:** `/Game/SoulCharger/ObraV7/L_SoulCharger_V7` · `ObraV7/Maps/V7_{Hall,Entering,Recognizing,Loving,Attracting,Surrounding}` · `ObraV7/Blueprints/BP_ObraV7_SC` · `ObraV7/Partitura/DA_Partitura_V7` · `ObraV7/Blueprints/BP_ObraMarcaV7_SC` (marca inerte, ver hallazgo) · `ObraV7/Blueprints/_poc/*` (si alcanza).
- **Assets que se MODIFICAN:** solo los creados (CDO de `BP_ObraV7_SC`, 2 pines `OpenLevel` en `RunObra`; instancias de los ensayos en las copias).
- **Nivel abierto:** el que haya (`Test_EntornoElegante`) para duplicar y crear BPs; después `L_SoulCharger_V7` y cada copia para el censo. Al devolver: `Shared/QuestController/Test_QuestCtrl`.
- **Hallazgo previo (sin editor):** `BP_StageRunner_SC.RBoot` y `BP_HallRunner_SC.HRBoot` deciden `IsObra` con `GetAllActorsOfClass(BP_Obra_SC)`. Un duplicado `BP_ObraV7_SC` no es de esa clase: sin arreglo, los 6 ensayos correrían DENTRO de la V7 (Alma de ensayo, voces, StageEnv, velo). Arreglo sin tocar nada fuera de `ObraV7/`: una **marca** `BP_ObraMarcaV7_SC`, hija de `BP_Obra_SC` con `BeginPlay` sobreescrito y vacío (no carga celdas, no tickea), oculta a z −5000 en el persistente V7. Los ensayos la cuentan y se apagan igual que en la Obra. Es a la vez la prueba de concepto de override.
- **Duración estimada:** 45 min.
- **Cómo se verifica:** censo por nivel (clase + tags) origen vs copia en `ObraV7/out/censo_obra.json`; valores de instancia del director releídos (diff = solo `LevelPaths/LevelNames/Partitura`); humo `smoke_obra_v7.py` (otro proceso, después de guardar).
- **Punto seguro de corte:** después de guardar las 9 copias sin el reemplazo del director (la V7 aún no corre, no rompe nada).

## Acta (devuelto 03:20)
- **Al empezar (02:55):** `Test_EntornoElegante` abierto, guardado (`is_dirty` false), PIE no.
- **Hecho:**
  1. Duplicados (cada uno en su llamada, guardados antes de abrir nada): `L_SoulCharger_V7`, `Maps/V7_{Hall,Entering,Recognizing,Loving,Attracting,Surrounding}`, `Blueprints/BP_ObraV7_SC`, `Partitura/DA_Partitura_V7`.
  2. `BP_ObraV7_SC`: CDO `LevelPaths`/`LevelNames` → celdas V7, `Partitura` → `DA_Partitura_V7`; `RunObra` 2 `OpenLevel` → `L_SoulCharger_V7`; `LoadPartitura` 2 textos de log → `(DA_Partitura_V7)`. Grep del .uasset guardado: `L_SoulCharger_Obra` 0 · `DA_Partitura_Obra` 0 · `Maps/Test_` 0 · `Hall/Maps/Test_Hall` 0 (R-TK01-5 y 8).
  3. Ensayos de las 6 copias (R-TK01-9): 5 `BP_StageRunner_SC` con `Partitura` = `DA_Partitura_V7` y `LevelName` = `V7_<Etapa>`; `BP_HallRunner_SC` `LevelName` = `V7_Hall`. Nada más tocado. `out/tk01_ensayos.json` (antes/después).
  4. Marca `BP_ObraMarcaV7_SC` (DECISIONES I1, R-TK01-1): hija de `BP_Obra_SC`, `BeginPlay` sin `Parent:` (solo un log "V7 MARCA"). Instancia en `L_SoulCharger_V7` z −5000, `bHidden`, `Veil`/`Title` `bVisible` false, **sin tags** (se le quitó el `TOUR` heredado). No se pudo escribir `bActorEnableCollision` ni `PrimaryActorTick` por MCP (oculta a 50 m bajo el piso, sin lógica).
  5. Director de la copia REEMPLAZADO (R-TK01-4/7): `BP_ObraV7_SC_C_0` (label `Obra_V7`, tag `TOUR`, transform del viejo = origen) con el único valor de instancia propio del viejo: `AmbVolumes` 0,38 ×9 (diff de 297 propiedades contra el CDO). 🔴 El viejo tenía `LevelPaths/LevelNames/Partitura` también en la INSTANCIA: la nueva los hereda del CDO V7 (releído). Sin referencias a actores. `Veil`/`Title` sin overrides. El `BP_Obra_SC` viejo se quitó de la copia (no oculto).
  6. P3 de REV: `Veil` y `Title` cuelgan los dos de `DefaultSceneRoot`; `Title` no cuelga de `Veil`.
  7. PoC de override (R-TK01-2): `_poc/BP_PocPadreV7_SC` (función `PocHola`, BeginPlay → `GetActorOfClass(padre)` → `PocHola`) + `_poc/BP_PocHijaV7_SC` (override como evento `EventPocHola`). En `Maps/_poc/Test_PocV7` (Simulate) el log dice solo la línea de la HIJA. Tracker `BP_PocV7_SC.md`.
- **No hecho:** PIE en el editor a `Speed` 6 (reemplazado por el humo `-game`, mismo recorrido, y por el grep para el reinicio). Quitar a mano los 6 subniveles heredados de `L_SoulCharger_V7` (panel Levels; antes de cocinar).
- **Conteo de actores** (solo los del paquete; `out/censo_obra.json`): `L_SoulCharger_V7` 63 → 64 (`BP_Obra_SC` −1, `BP_ObraV7_SC` +1, `BP_ObraMarcaV7_SC` +1; por tag igual). Celdas copia = origen en nombre, clase, tags y label: Hall 57 · Entering 25 · Recognizing 19 · Loving 17 · Attracting 32 · Surrounding 21. Persistente vs Obra: solo cambian los nombres de 4 actores hijos de `ChildActorComponent` del HUD (misma clase y label).
- **Humo:** `smoke_obra_v7.py --speed 6` **OK** (03:10 → 03:18): 36 marcas en orden, 5 etapas cierran por fin propio, 0 errores de Blueprint, V1-V4 OK (director V7, celdas V7, mapa V7, `DA_Partitura_V7`). Un primer intento (03:02) dio FALLO solo en V4: el texto de log no se había guardado (ver trampa). `--comparar` contra el humo de la Obra de las 02:46 no sirve como prueba: ese corrió a `Speed` 4 y este a 6 (por eso las marcas van hasta 88 s antes y faltan 8 latidos de Heart, cuya etapa dura menos). La comparación a la misma velocidad es de QA (V7-004).
- **Ensayos callan (R-TK01-6):** en el log V7, 10 líneas `ENSAYO:` (las de `RLoadPartitura`/`RBoot`, antes del `IsObra`) y 0 `HALLRUN`, igual que el humo de la Obra de las 02:46 (10 / 0). 1 línea `V7 MARCA`. 0 líneas de `BP_Obra_SC`.
- **Guardado con rutas explícitas:** los 9 duplicados, `BP_ObraMarcaV7_SC`, `_poc/BP_PocPadreV7_SC`, `_poc/BP_PocHijaV7_SC`, `Maps/_poc/Test_PocV7`. Al devolver, `is_dirty` false en todos y en `BP_Obra_SC`, `L_SoulCharger_Obra`, `Test_QuestCtrl`, `Test_EntornoElegante`. Originales sin tocar (fechas de archivo anteriores a 02:55).
- **Paquetes que quedan sucios:** ninguno.
- **Banderas de prueba en normal:** sí (no se tocaron; la instancia nueva hereda `Speed` 1, `DebugStart` −1 del CDO).
- **Nivel abierto al devolver:** `Shared/QuestController/Test_QuestCtrl`, PIE detenido.
- **Evidencia:** `VR_Test/Saved/ClaudeScripts/ObraV7/out/` → `censo_obra.json`, `dir_obra_vals.json`, `dir_obra_diff.json`, `tk01_reponer.json`, `tk01_ensayos.json`, `deps.json`, `tk01_smoke_v7_stdout2.txt`; `VR_Test/Saved/Smoke/smoke_v7_20261123-031047.{json,log}`. Fuentes: `ObraV7/src/tk01/`.
- **Trackers:** `BP_ObraV7_SC.md`, `BP_ObraMarcaV7_SC.md`, `BP_PocV7_SC.md` y la fila `ObraV7/` en `_INDEX.md`.
- **Trampa nueva:** `set_pin_value` y `compile_blueprint` no ensucian el paquete; `save_assets` devuelve true sin escribir (notas/INT.md).
- **Lo que necesita el siguiente:** QA, humo M0 (V7-004) sobre lo guardado. Cualquiera que abra `L_SoulCharger_V7` en el editor: también se abre `Test_Hall` de la Obra (subnivel heredado); no guardarlo.
