# BP_StageRecognizing_V6_SC — Soul Charger V6 · tracker

- **refPath**: `/Game/SoulCharger/ObraV6/Blueprints/BP_StageRecognizing_V6_SC.BP_StageRecognizing_V6_SC` · **parent**: Actor · **en nivel**: sí: `V6_Recognizing`
- **Propósito**: el guion de Recognizing (latido de BDW): panel de 1 paso con el torso y el aro que late, la esfera del latido y tres voces (guion §6).
- **Estado (2026-11-21, B1)**: 🟢 **guion mínimo construido, colocado en `V6_Recognizing` y probado en PIE** dentro de la obra entera (`bAuto`, `Speed` 3), 0 errores de Blueprint. ⬜ Guion completo (B3). ⬜ Visor.
- **Leer antes**: `docs/obra-v6/PLAN-DESARROLLO-V6.md` (las secciones que nombra la API), `docs/obra-v6/GUION-V6.md`, `docs/obra-v6/REGLAS-AGENTES-NOCHE.md`.

## Componentes
- Sin componentes propios previstos (maneja actores de su celda y spawnea el panel). Lista real al construir.

## Variables
- `bAuto` : bool — simula al usuario (prueba de humo y medición sin nadie) · instance-editable; el director lo pasa en `StagePrepare`.
- `bRight` : bool — mano elegida en el Hall (la pasa el director).
- `bInstrReady`, `bStageDone` : bool — salidas del contrato.
- `Partitura` : `BP_PartituraV6_SC` — se carga al arrancar (`DA_Partitura_V6`); ningún tiempo narrativo como número en el grafo.
- `Panel` : `BP_InstrPanel_V6_SC` — spawneado en `StageIntro`, destruido al cerrar.
- `K` = 1 (constante: la etapa de esta celda).

## API (según el plan)
- `StagePrepare(bRight, bAuto)`: recién cargada la celda, bajo el velo: mano, valores de la Partitura que empuja a la mecánica, oculta lo que no debe verse todavía (§1.4).
- `StageIntro()`: instrucciones; abre el panel, dice sus voces, espera el gesto; pone **`bInstrReady`** al confirmarse o al tope `Instr_Tope[K]`.
- `StageBegin()`: práctica; dice la frase que entrega el turno, arranca la mecánica y sus voces intermedias.
- `StageRequestEnd()`: pide a la mecánica que cierre por su camino; **siempre** termina en `bStageDone`.
- `bStageDone` (bool, lo lee el director): la mecánica cerró y su imagen final está quieta.
- `StageOutro()`: las herramientas dejan las manos; deja listos los resultados (`Res*`).
- El guion **nunca** llama al director; el director lo busca con `GetActorOfClass` en un `switch` por K. Las voces de instrucción e intermedias van por `BP_Alma_SC.SayClip` (el guion busca a Alma por clase).
- Mínimo (T22a): línea `l_heart`, voz `V6_21`; `BP_HeartManager_SC` con el mismo contrato.
- Completo (T22b): desde `HeartTick` y `HeartFig`. `HM.SetAutoHand(false)` + `SetRightHand`. Panel con la maqueta 4 (`SetLive` late con el pulso); 3 pulsos con la mano en el pecho (o 25 s) → `PanelStepOk` y el aro sale hacia el horizonte.
- Resultados: `ResBeats` = `BeatCount` (latidos sentidos, no un BPM salvo señal real del Muse).

## Grafos
- **Event Tick**: el guion de la etapa (pasos del panel, ayudas a `Instr_AyudaA[K]`, topes, voces intermedias). Lista real al construir.

## Hecho cuando (criterio del plan)
- PIE con `bAuto`: aro que late en el panel, sube la esfera, tres voces, cierre solo.

## Plan B
- Panel sin maqueta si la maqueta 4 no queda.

## Fuentes a cosechar
- `HeartTick`, `HeartFig` (demo), `BP_HeartManager_SC`.

## Construido (b1, 2026-11-21)
- Fuentes: `VR_Test/Saved/ClaudeScripts/ObraV6/src/b1/` (`spec_b1.py`, `b1_dsl.py`, `dsl/BP_StageRecognizing_V6_SC/`). Actor `BP_StageRecognizing_V6_SC_C_0` en `V6_Recognizing` (en el origen; no tiene componentes).
- Variables (21): `bAutoSim`, `bRightUse`, `bInstrReady`, `bStageDone`, `VoInstr`, `TitleKey`, `LineKey`, `Steps`, `bGiveOut`, `Partitura`, `Ph`, `PT`, `T`, `VoEndT`, `bSaid`, `bHandsOn`, `Alma`, `Tool`, `Panel`, `HM`, `SensorColor`. Más `TitleS`/`LineS` (string, del parche 07b/07c, sin uso en b1: los usa la B3).
- 🔴 `TitleKey`/`LineKey` son **string** (no name): `PanelOpen(TitleKey, Steps)` y `PanelLine(LineKey)` del panel de T13 piden string. `PanelClose(GiveOut)` sin la b.
- Funciones (18): `StagePrepare`, `StageIntro`, `StageBegin`, `StageRequestEnd`, `StageOutro`, `SReTick`, `SReFind`, `SReSay`, `SReSayAlma`, `SRePanelUp`, `SRePanelDown`, `SReHandsBack`, `SRePrep`, `SReIntroMech`, `SReBeginMech`, `SReEndMech`, `SReOutroMech`, `SReMech`.
- Prueba B1: Prepare → Intro (panel RECOGNIZING + `l_heart`, `V6_21`) → Begin → RequestEnd a `Etapa_Tope` → `bStageDone` en el acto → Outro.

## Done ✅
- 2026-11-21: guion mínimo (T2xa) construido y probado (ver arriba).

## TODO / next
- Construir según la tarea T22a (mínimo); T22b (completo); al terminar, actualizar este tracker (componentes y variables reales, funciones, trampas) y su entrada en `_INDEX.md` (T43).

## Open questions / risks
- Trampa conocida del DSL: quita los guiones bajos de las filas de la Partitura (`Instr_Tope` se lee `GetInstrTope`).

## Session log
- 2026-11-21: esqueleto creado desde el plan (P5, pista paralela, sin Unreal). Nada construido.
- 2026-11-21 (noche, agente Unreal): construido con los jobs 01/04/07, colocado, probado en la corrida B1. Informe: `VR_Test/Saved/ClaudeScripts/ObraV6/out/informe_T14_B1.md`.

## B3 (2026-11-21)
- Guion completo de `b3_etapas.py` (T22b), escrito sobre b1. Compila limpio y corre en la prueba completa (bAuto, Speed 3) con 0 errores. Con Speed 3, las instrucciones terminan por `Instr_Tope`: falta medirlas a Speed 1 y en el visor.
- `SReInstr`: el `IsValid` del panel se movio al final de su rama (si no, era codigo inalcanzable).

- Fase C: `SReInstr` cuenta tambien los picos de `BeatEnv` (`bBeatHi`, `LocalBeats`). Con el latido simulado sigue cerrando por `Instr_Tope`: falta probarlo en el visor.

## CORRECCIONES-1, resto (2026-11-21, agente Unreal)
- **Heart (3)**: la instrucción se cierra por **zona sostenida** (`SReGate`: `ZoneHold` 1,5 s), con `bAutoHand` true en el manager. Respaldo propio `HeartForceAt` 14 y tope `Instr_Tope[1]` 20.
- **Instancia del manager en `V6_Recognizing`**: `BackupAfter` 12, sin las voces de la Obra.
- **BioHub de BDW** colocado en `V6_Recognizing` (+1 actor) con sus valores editables.
- **Prueba PIE sin `bAuto`**: el script lleva el grip a 10 cm al frente y 25 cm bajo la cámara.
  - `HEART: UMBRAL IN h=10 v=25` a los 0,85 s;
  - `mano en el pecho (zona sostenida)` a los 2,35 s (por la mano, no por el tope).
- **Revisión (2026-11-21)**: el BioHub salió de `V6_Recognizing` (19 → 18 actores) y quedó **uno solo**, en el persistente `L_SoulCharger_V6` (65 → 66), con los valores editables de BDW. Ya no hay errores del HUD (`Bio`). La corrida `-game` completa terminó con 0 errores.

## Cierre CORR1 (2026-11-21, agente Unreal): mano real, con el BioHub en el persistente
- PIE `DebugStage` 1 sin `bAuto` (`src/corr1/pie_heart_mano2.py`, `out/pie_heart_mano2.json`): grip derecho a 10 cm al frente y 25 bajo la cámara (medido por el manager: `GeomHoriz` 10,0 · `GeomVDrop` 25,0), `bIgnoreTracking` en el manager (sin visor no hay tracking).
- `bHandSeen` true, `bForceZone` false; zona a 0,67 s de la mano; instrucción cerrada (`mano en el pecho (zona sostenida)`) a 2,17 s de la mano = 8,2 s desde la fase 5. Por la mano, no por `HeartForceAt` 14 ni por el tope 20.
- 🔴 Trampa: `set_properties` sobre un componente del pawn en PIE re-corre su construction script → cámara y mandos nuevos; `CamRef`/`HandR` del manager y las manos del fluido quedan TRASH (inunda el log). La mano se mueve colgando el grip de un TargetPoint (`set_parent_component`) y moviendo el TargetPoint.
