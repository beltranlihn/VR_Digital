# BP_StageEntering_V6_SC — Soul Charger V6 · tracker

- **refPath**: `/Game/SoulCharger/ObraV6/Blueprints/BP_StageEntering_V6_SC.BP_StageEntering_V6_SC` · **parent**: Actor · **en nivel**: sí: `V6_Entering`
- **Propósito**: el guion de Entering (respiración de BDW): panel de 2 pasos, exploración, pacer y cierre (guion §5).
- **Estado (2026-11-21, B1)**: 🟢 **guion mínimo construido, colocado en `V6_Entering` y probado en PIE** dentro de la obra entera (`bAuto`, `Speed` 3), 0 errores de Blueprint. ⬜ Guion completo (B3). ⬜ Visor.
- **Leer antes**: `docs/obra-v6/PLAN-DESARROLLO-V6.md` (las secciones que nombra la API), `docs/obra-v6/GUION-V6.md`, `docs/obra-v6/REGLAS-AGENTES-NOCHE.md`.

## Componentes
- Sin componentes propios previstos (maneja actores de su celda y spawnea el panel). Lista real al construir.

## Variables
- `bAuto` : bool — simula al usuario (prueba de humo y medición sin nadie) · instance-editable; el director lo pasa en `StagePrepare`.
- `bRight` : bool — mano elegida en el Hall (la pasa el director).
- `bInstrReady`, `bStageDone` : bool — salidas del contrato.
- `Partitura` : `BP_PartituraV6_SC` — se carga al arrancar (`DA_Partitura_V6`); ningún tiempo narrativo como número en el grafo.
- `Panel` : `BP_InstrPanel_V6_SC` — spawneado en `StageIntro`, destruido al cerrar.
- `K` = 0 (constante: la etapa de esta celda).

## API (según el plan)
- `StagePrepare(bRight, bAuto)`: recién cargada la celda, bajo el velo: mano, valores de la Partitura que empuja a la mecánica, oculta lo que no debe verse todavía (§1.4).
- `StageIntro()`: instrucciones; abre el panel, dice sus voces, espera el gesto; pone **`bInstrReady`** al confirmarse o al tope `Instr_Tope[K]`.
- `StageBegin()`: práctica; dice la frase que entrega el turno, arranca la mecánica y sus voces intermedias.
- `StageRequestEnd()`: pide a la mecánica que cierre por su camino; **siempre** termina en `bStageDone`.
- `bStageDone` (bool, lo lee el director): la mecánica cerró y su imagen final está quieta.
- `StageOutro()`: las herramientas dejan las manos; deja listos los resultados (`Res*`).
- El guion **nunca** llama al director; el director lo busca con `GetActorOfClass` en un `switch` por K. Las voces de instrucción e intermedias van por `BP_Alma_SC.SayClip` (el guion busca a Alma por clase).
- Mínimo (T21a): línea `l_belly`, voz `V6_11`; `BP_BreathStage_SC`: `StageIntro`/`StageBegin`/`StageRequestEnd`/`bStageDone`/`StageOutro`.
- Completo (T21b): desde `flow_dsl.py` (`BreathTick`, `BreathCue`, `BreathSay`, `HandsBack`), sin `GrabStep`, sin resultados, sin `OpenLevel`. `StagePrepare` empuja `Entering_Explora` → `BP_BreathStage_SC.ExploreTime`, `Entering_Ciclos` → `Cycles` del pacer, y la mano → `BreathRig.SetHandedness`.
- Panel: paso 1 `l_belly` (maqueta 3, sensor apoyado 1,5 s) → paso 2 `l_breathe` (2 respiraciones); al cerrar, el aro sale hacia la esfera (`PanelClose(true)`).
- `V6_15b` en el arranque del pacer; `V6_15a` a ese instante − (duración + `Entering_CuentaAntes`).
- Resultados: `ResScores` = `GetCycleScores`.

## Grafos
- **Event Tick**: el guion de la etapa (pasos del panel, ayudas a `Instr_AyudaA[K]`, topes, voces intermedias). Lista real al construir.

## Hecho cuando (criterio del plan)
- PIE con `bAuto`: panel 2 pasos → esfera → 5 ciclos con su voz → `bStageDone` → carga. Capturas del panel (pasos 1 y 2) y de la esfera.

## Plan B
- Panel sin maqueta (solo título y línea) si la maqueta 3 no queda.

## Fuentes a cosechar
- `flow_dsl.py` (demo), `BP_BreathStage_SC`, `BP_BreathStage_SC.md`.

## Construido (b1, 2026-11-21)
- Fuentes: `VR_Test/Saved/ClaudeScripts/ObraV6/src/b1/` (`spec_b1.py`, `b1_dsl.py`, `dsl/BP_StageEntering_V6_SC/`). Actor `BP_StageEntering_V6_SC_C_0` en `V6_Entering` (en el origen; no tiene componentes).
- Variables (22): `bAutoSim`, `bRightUse`, `bInstrReady`, `bStageDone`, `VoInstr`, `TitleKey`, `LineKey`, `Steps`, `bGiveOut`, `Partitura`, `Ph`, `PT`, `T`, `VoEndT`, `bSaid`, `bHandsOn`, `Alma`, `Tool`, `Panel`, `BS`, `BRig`, `SensorColor`. Más `TitleS`/`LineS` (string, del parche 07b/07c, sin uso en b1: los usa la B3).
- 🔴 `TitleKey`/`LineKey` son **string** (no name): `PanelOpen(TitleKey, Steps)` y `PanelLine(LineKey)` del panel de T13 piden string. `PanelClose(GiveOut)` sin la b.
- Funciones (20): `StagePrepare`, `StageIntro`, `StageBegin`, `StageRequestEnd`, `StageOutro`, `SEnTick`, `SEnFind`, `SEnSay`, `SEnSayAlma`, `SEnPanelUp`, `SEnPanelDown`, `SEnHandsBack`, `SEnPrep`, `SEnIntroMech`, `SEnBeginMech`, `SEnEndMech`, `SEnOutroMech`, `SEnMech`, `SEnHideMech`, `SEnShowMech`.
- Prueba B1: Prepare → Intro (panel ENTERING + `l_belly`, `V6_11`) → `bInstrReady` al terminar la voz → Begin → RequestEnd a `Etapa_Tope` → `bStageDone` en el acto → Outro (`Release` del sensor, manos).

## Done ✅
- 2026-11-21: guion mínimo (T2xa) construido y probado (ver arriba).

## TODO / next
- Construir según la tarea T21a (mínimo); T21b (completo); al terminar, actualizar este tracker (componentes y variables reales, funciones, trampas) y su entrada en `_INDEX.md` (T43).

## Open questions / risks
- Trampa conocida del DSL: quita los guiones bajos de las filas de la Partitura (`Instr_Tope` se lee `GetInstrTope`).

## Session log
- 2026-11-21: esqueleto creado desde el plan (P5, pista paralela, sin Unreal). Nada construido.
- 2026-11-21 (noche, agente Unreal): construido con los jobs 01/04/07, colocado, probado en la corrida B1. Informe: `VR_Test/Saved/ClaudeScripts/ObraV6/out/informe_T14_B1.md`.

## B3 (2026-11-21)
- Guion completo de `b3_etapas.py` (T21b), escrito sobre b1. Compila limpio y corre en la prueba completa (bAuto, Speed 3) con 0 errores. Con Speed 3, las instrucciones terminan por `Instr_Tope`: falta medirlas a Speed 1 y en el visor.

- Fase C: `SEnTut` cuenta la zona tambien con `bAutoSim`; en la prueba automatica la instruccion cierra por el gesto (11,8 s), no por `Instr_Tope`.
