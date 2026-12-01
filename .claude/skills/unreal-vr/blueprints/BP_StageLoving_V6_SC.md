# BP_StageLoving_V6_SC — Soul Charger V6 · tracker

- **refPath**: `/Game/SoulCharger/ObraV6/Blueprints/BP_StageLoving_V6_SC.BP_StageLoving_V6_SC` · **parent**: Actor · **en nivel**: sí: `V6_Loving`
- **Propósito**: el guion de Loving (el ejercicio de foco): panel solo narrativo, la primera mirada sostenida arranca la práctica, voces por foco ganado o perdido (guion §7).
- **Estado (2026-11-21, B1)**: 🟢 **guion mínimo construido, colocado en `V6_Loving` y probado en PIE** dentro de la obra entera (`bAuto`, `Speed` 3), 0 errores de Blueprint. ⬜ Guion completo (B3). ⬜ Visor.
- **Leer antes**: `docs/obra-v6/PLAN-DESARROLLO-V6.md` (las secciones que nombra la API), `docs/obra-v6/GUION-V6.md`, `docs/obra-v6/REGLAS-AGENTES-NOCHE.md`.

## Componentes
- Sin componentes propios previstos (maneja actores de su celda y spawnea el panel). Lista real al construir.

## Variables
- `bAuto` : bool — simula al usuario (prueba de humo y medición sin nadie) · instance-editable; el director lo pasa en `StagePrepare`.
- `bRight` : bool — mano elegida en el Hall (la pasa el director).
- `bInstrReady`, `bStageDone` : bool — salidas del contrato.
- `Partitura` : `BP_PartituraV6_SC` — se carga al arrancar (`DA_Partitura_V6`); ningún tiempo narrativo como número en el grafo.
- `Panel` : `BP_InstrPanel_V6_SC` — spawneado en `StageIntro`, destruido al cerrar.
- `K` = 2 (constante: la etapa de esta celda).

## API (según el plan)
- `StagePrepare(bRight, bAuto)`: recién cargada la celda, bajo el velo: mano, valores de la Partitura que empuja a la mecánica, oculta lo que no debe verse todavía (§1.4).
- `StageIntro()`: instrucciones; abre el panel, dice sus voces, espera el gesto; pone **`bInstrReady`** al confirmarse o al tope `Instr_Tope[K]`.
- `StageBegin()`: práctica; dice la frase que entrega el turno, arranca la mecánica y sus voces intermedias.
- `StageRequestEnd()`: pide a la mecánica que cierre por su camino; **siempre** termina en `bStageDone`.
- `bStageDone` (bool, lo lee el director): la mecánica cerró y su imagen final está quieta.
- `StageOutro()`: las herramientas dejan las manos; deja listos los resultados (`Res*`).
- El guion **nunca** llama al director; el director lo busca con `GetActorOfClass` en un `switch` por K. Las voces de instrucción e intermedias van por `BP_Alma_SC.SayClip` (el guion busca a Alma por clase).
- Mínimo (T23a): línea `l_look`, voz `V6_31`; `BP_MindDirector_SC` Mode 1 **tal cual** en la copia (arranca solo al cargar; el guion solo lee `bStageDone`).
- Completo (T23b): maneja `BP_LovingFocus_V6_SC`; panel narrativo con la maqueta 5 y las líneas `l_look` → `l_drift` por la tabla `Loving_Tut`; lee `Focus`, `Merged` y los contadores `FocusGainN`/`FocusLostN` para las voces (`Loving_Voz36A`, `Loving_Voz37A`, `Loving_DistraeA`, `Loving_DistraeEntre`); gracia a `Loving_Gracia`.
- Resultados: `ResFocusSec`, `ResFocusTotal`, `ResMerged`.

## Grafos
- **Event Tick**: el guion de la etapa (pasos del panel, ayudas a `Instr_AyudaA[K]`, topes, voces intermedias). Lista real al construir.

## Hecho cuando (criterio del plan)
- T23b: ver el tracker de `BP_LovingFocus_V6_SC` (par de capturas foco 1 / 0 y una pasada con `bAuto`: 6 fusiones, cierre, 0 errores).

## Plan B
- Si `BP_LovingFocus_V6_SC` no queda estable: queda el Loving mínimo (`BP_MindDirector_SC` Mode 1 sin modificar) y el guion le escribe `EEGIn` = foco calculado en el propio guion (cono de mirada × quietud).

## Fuentes a cosechar
- `BP_MindDirector_SC.md`, `tools/bp_fuentes/MindVersions/`.

## Construido (b1, 2026-11-21)
- Fuentes: `VR_Test/Saved/ClaudeScripts/ObraV6/src/b1/` (`spec_b1.py`, `b1_dsl.py`, `dsl/BP_StageLoving_V6_SC/`). Actor `BP_StageLoving_V6_SC_C_0` en `V6_Loving` (en el origen; no tiene componentes).
- Variables (21): `bAutoSim`, `bRightUse`, `bInstrReady`, `bStageDone`, `VoInstr`, `TitleKey`, `LineKey`, `Steps`, `bGiveOut`, `Partitura`, `Ph`, `PT`, `T`, `VoEndT`, `bSaid`, `bHandsOn`, `Alma`, `Tool`, `Panel`, `MD`, `HoldDelay`. Más `TitleS`/`LineS` (string, del parche 07b/07c, sin uso en b1: los usa la B3).
- 🔴 `TitleKey`/`LineKey` son **string** (no name): `PanelOpen(TitleKey, Steps)` y `PanelLine(LineKey)` del panel de T13 piden string. `PanelClose(GiveOut)` sin la b.
- Funciones (18): `StagePrepare`, `StageIntro`, `StageBegin`, `StageRequestEnd`, `StageOutro`, `SLoTick`, `SLoFind`, `SLoSay`, `SLoSayAlma`, `SLoPanelUp`, `SLoPanelDown`, `SLoHandsBack`, `SLoPrep`, `SLoIntroMech`, `SLoBeginMech`, `SLoEndMech`, `SLoOutroMech`, `SLoMech`.
- Prueba B1: Prepare (retiene al MindDirector) → Intro (panel LOVING + `l_look`, 2 puntos) → Begin (lo suelta) → RequestEnd → `bStageDone` 10 s después (por la mecánica, no por el tope) → Outro.

## Done ✅
- 2026-11-21: guion mínimo (T2xa) construido y probado (ver arriba).

## TODO / next
- Construir según la tarea T23a (mínimo); T23b (completo); al terminar, actualizar este tracker (componentes y variables reales, funciones, trampas) y su entrada en `_INDEX.md` (T43).

## Open questions / risks
- Trampa conocida del DSL: quita los guiones bajos de las filas de la Partitura (`Instr_Tope` se lee `GetInstrTope`).

## Session log
- 2026-11-21: esqueleto creado desde el plan (P5, pista paralela, sin Unreal). Nada construido.
- 2026-11-21 (noche, agente Unreal): construido con los jobs 01/04/07, colocado, probado en la corrida B1. Informe: `VR_Test/Saved/ClaudeScripts/ObraV6/out/informe_T14_B1.md`.

## B3 (2026-11-21)
- Grafos de `b3_dsl.py` escritos sobre los de b1 (`reemplazos_b1.json`). Guion de foco con `BP_LovingFocus_V6_SC`. Probado en PIE: StagePrepare -> StageIntro -> bInstrReady (al terminar V6_32) -> StageBegin -> primera mirada. No hizo falta el plan B (job 16).
