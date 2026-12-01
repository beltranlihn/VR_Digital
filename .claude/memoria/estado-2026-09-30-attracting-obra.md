---
name: estado-2026-09-30-attracting-obra
description: "2026-09-30 noche: Attracting listo para la Obra — contrato StageIntro/Begin/Outro + bStageDone, SAVE nuevo (arte Mesh 3D), piso blanco liso, paleta Uyuni, ResultsShow/Hide + ResultsBeam; PIE completo; falta visor"
metadata:
  node_type: memory
  type: project
  originSessionId: 7da94bc3-eb24-4d52-87d3-8670b6f92aec
  modified: 2026-09-30T17:43:28.520Z
---

Turno del editor dado por Narrativa (director de la noche, [[narrativa-orquestador-manda]]). Todo en `Test_Sequencer`, guardado, 25 actores. Detalle en los trackers `BP_Sequencer_SC.md`, `BP_SeqRig_SC.md`, `BP_ChladniFloor_SC.md`, `BP_BellArt_SC.md`.

- **Contrato**: `StageIntro` (gusano → esferas +1,2 s → mandos +2,4 s) · `StageBegin` (láser + SAVE + pad) · `bStageDone` tras las 2 pasadas de la coda (`bReplayOnSave` true) · `StageOutro` (2,5 s, idempotente). En la Obra NO se llama `TourWake`. Prueba suelta `bContractTest` (solo sin actor TOUR).
- **SAVE**: `BP_SaveMelody_SC` spawnea `BP_SaveMelodyArt_SC` y lo maneja desde `ScaleLabel → ArtTick`; mira a la cámara. ⬜ visor: `ArtScale`/`ArtRot`.
- **Piso**: `FloorPattern` false = blanco liso (material `Plain`); el patrón NO se borró.
- **Paleta Uyuni** (hex antes→después en los trackers). `PtrColor` previo no quedó registrado (probable #b3edff, el default).
- **Resultados**: `ResultsShow(Xf)`/`ResultsHide()` (gusano 90 cm sobre X local de Xf, suena en bucle) + `BP_SeqRig_SC.ResultsBeam(bOn)` (traza solo Destructible, publica `BeamHitActor/Comp/Loc`).
- Gotchas nuevas 535-539 (SetVolumeMultiplier → helper por cirugía; ObjectTypes con ByteToEnum; read_file de archivo faltante; vars IE nuevas en 0 en la instancia).

**2º turno (misma noche, pedido directo de Beltrán + Narrativa)** — guardado, 25 actores; Obra guardada limpia (53, flags en false, Speed 1):
- **Hover sin sonido ni háptico**: verificado en vivo, ya era así desde el 09-24 (solo crece). Era la web; Narrativa la corrigió.
- **Halo de las esferas** 🟢 PIE / ⬜ visor: `NS_OrbHalo_SC` (CPU, mundo, curl noise, `RampInOut`) + componente `Halo` en `BP_SoundOrb_SC` + `HaloTick`/`HaloEdge`/`HaloFadeStep`/`HaloParams`/`HaloFromDirector`; perillas `9-Halo` en el director (instancia: 9/s, 4 s, ×1,3, 1,6-2,8 cm, α 0,45, ruido 6, 1,6 s / 0,9 s, empuje 70). A/B de rendimiento: `ke * PerfHaloOff/On` → medir en el próximo APK. Riesgo: contraste bajo con la paleta Uyuni.
- **Resultados v5**: `ResultsShow` sin sonido + muestra de 5 esferas si el usuario no colocó ninguna (`PlaceQuiet`, sin háptico) + `ResultsPlay()` aparte (Narrativa lo conecta en la Obra).
- 🔴 **Pendiente (mi próximo turno, después de Breath)**: el gusano atraviesa el cuadro en profundidad (medio 6 cm delante, puntas 17,5 cm detrás). Arreglo diseñado: desenrollar los slots en recta (paso 21,4) antes de `ResultsMeasure` — plan en el scratchpad `turno_proximo_gusano_plano.md` y en el tracker `BP_Sequencer_SC.md`.
- Gotchas 548-553 (Simulate inunda de errores del rig; el error de un script llega al final pero el script sigue; Niagara por MCP; `get_node_type_pins` crea nodos; `find_assets` con ruta de clase; leer marca dirty).

**3er turno (misma noche, cola de Narrativa)** — BPs guardados; Obra limpia (59 actores ahora, los +6 no son míos); Test_Sequencer = 31 (ensayo de Narrativa con runner TOUR):
- ✅ Láser + gusano visibles en resultados: la Obra deja la celda 3 en `SetVisibleInSceneCaptureOnly` → `ResultsUnhideAll` / `RigUnhide`.
- ✅ `ResPressN` en el rig (SHARE). ✅ `StepBPM` 90 → `CalcStepDur` (regla: tiempos por timeline, nunca por duración de sonido). ✅ Gusano desenrollado (`ResultsUnroll`). `ResultsPadDelay` 0,5 (sin re-probar).
- ✅ (vuelta 2) Mando de la obra (`BP_QuestCtrl_SC` spawneado en el grip) con gatillo por `IA_Hand_IndexCurl` → `Target`; perilla `bQuestCtrl` (false = cian viejo). PIE ok; ⬜ visor (gatillo real).
- Reglas nuevas de Beltrán: botones siempre animados (el SAVE ya cumple); tiempos de animación = variables de autor.

**Why:** la etapa entra al nivel final de la Obra esta noche; Beltrán la ve mañana.
**How to apply:** si Beltrán pide ajustes de Attracting, primero leer el tracker; valores de instancia = finales ([[valores-de-test-son-finales]]). Cualquier cambio de mesh/interacción → aviso a Narrativa para la web ([[prototipo-web-sigue-a-unreal]]).
