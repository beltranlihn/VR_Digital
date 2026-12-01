# BP_StageSurrounding_V6_SC — Soul Charger V6 · tracker

- **refPath**: `/Game/SoulCharger/ObraV6/Blueprints/BP_StageSurrounding_V6_SC.BP_StageSurrounding_V6_SC` · **parent**: Actor · **en nivel**: sí: `V6_Surrounding`
- **Propósito**: el guion de Surrounding (el dibujo de Inner Canvas): tutorial comprimido a 22 s, dibujo libre, presentación del dibujo (guion §9).
- **Estado (2026-11-21, B1)**: 🟢 **guion mínimo construido, colocado en `V6_Surrounding` y probado en PIE** dentro de la obra entera (`bAuto`, `Speed` 3), 0 errores de Blueprint. ⬜ Guion completo (B3). ⬜ Visor.
- **Leer antes**: `docs/obra-v6/PLAN-DESARROLLO-V6.md` (las secciones que nombra la API), `docs/obra-v6/GUION-V6.md`, `docs/obra-v6/REGLAS-AGENTES-NOCHE.md`.

## Componentes
- Sin componentes propios previstos (maneja actores de su celda y spawnea el panel). Lista real al construir.

## Variables
- `bAuto` : bool — simula al usuario (prueba de humo y medición sin nadie) · instance-editable; el director lo pasa en `StagePrepare`.
- `bRight` : bool — mano elegida en el Hall (la pasa el director).
- `bInstrReady`, `bStageDone` : bool — salidas del contrato.
- `Partitura` : `BP_PartituraV6_SC` — se carga al arrancar (`DA_Partitura_V6`); ningún tiempo narrativo como número en el grafo.
- `Panel` : `BP_InstrPanel_V6_SC` — spawneado en `StageIntro`, destruido al cerrar.
- `K` = 4 (constante: la etapa de esta celda).

## API (según el plan)
- `StagePrepare(bRight, bAuto)`: recién cargada la celda, bajo el velo: mano, valores de la Partitura que empuja a la mecánica, oculta lo que no debe verse todavía (§1.4).
- `StageIntro()`: instrucciones; abre el panel, dice sus voces, espera el gesto; pone **`bInstrReady`** al confirmarse o al tope `Instr_Tope[K]`.
- `StageBegin()`: práctica; dice la frase que entrega el turno, arranca la mecánica y sus voces intermedias.
- `StageRequestEnd()`: pide a la mecánica que cierre por su camino; **siempre** termina en `bStageDone`.
- `bStageDone` (bool, lo lee el director): la mecánica cerró y su imagen final está quieta.
- `StageOutro()`: las herramientas dejan las manos; deja listos los resultados (`Res*`).
- El guion **nunca** llama al director; el director lo busca con `GetActorOfClass` en un `switch` por K. Las voces de instrucción e intermedias van por `BP_Alma_SC.SayClip` (el guion busca a Alma por clase).
- Mínimo (T25a): línea `l_draw`, voz `V6_54`; `BP_TBDirector_NC`: su contrato + `SetHandedness`.
- Completo (T25b): desde `ic_flow2_dsl.py` (`GuideTick`, `DrawTick`, `TutAct`, `TrigApply`), sin idioma, nombre, espacio, enlace, PICO ni reinicio. Panel con la maqueta 7 y la tabla `Surr_Tut` (líneas `l_palette`, `l_choose`, `l_draw`; etiquetas `e_color`, `e_brush`, `e_size`, `e_undo`, `e_redo`).
- `TB.SetHandedness(LeftHanded = !bRight)`. Gatillo animado por `IA_Shoot_*` → `TB.TrigApply` (con `AddTickPrerequisiteActor(TB)`).
- El reloj de la etapa arranca con el primer trazo (o a `Surr_AyudaA`). Cierre por `Etapa_Tope[4]` o tinta. La presentación deja el dibujo visible y chico frente al usuario (`v6_sketch_home`); si `BP_TBDirector_NC` lo oculta al terminar, llamar `SketchAppear`.
- Resultados: `ResInk`.

## Grafos
- **Event Tick**: el guion de la etapa (pasos del panel, ayudas a `Instr_AyudaA[K]`, topes, voces intermedias). Lista real al construir.

## Hecho cuando (criterio del plan)
- PIE con `bAuto` (trazo sintético `DbgDrawSynth`): tutorial de 22 s, herramientas en la mano correcta, presentación, `bStageDone`. Capturas del panel con etiquetas y de la demostración del trazo.

## Plan B
- Panel con título y línea, sin maqueta, si la maqueta 7 no queda.

## Fuentes a cosechar
- `ic_flow2_dsl.py`, `BP_TBDirector_NC` (`SketchVanish`, `SketchAppear`, `PlaceSketch`: firmas en T01-7).

## Construido (b1, 2026-11-21)
- Fuentes: `VR_Test/Saved/ClaudeScripts/ObraV6/src/b1/` (`spec_b1.py`, `b1_dsl.py`, `dsl/BP_StageSurrounding_V6_SC/`). Actor `BP_StageSurrounding_V6_SC_C_0` en `V6_Surrounding` (en el origen; no tiene componentes).
- Variables (21): `bAutoSim`, `bRightUse`, `bInstrReady`, `bStageDone`, `VoInstr`, `TitleKey`, `LineKey`, `Steps`, `bGiveOut`, `Partitura`, `Ph`, `PT`, `T`, `VoEndT`, `bSaid`, `bHandsOn`, `Alma`, `Tool`, `Panel`, `TB`, `bWaitTB`. Más `TitleS`/`LineS` (string, del parche 07b/07c, sin uso en b1: los usa la B3).
- 🔴 `TitleKey`/`LineKey` son **string** (no name): `PanelOpen(TitleKey, Steps)` y `PanelLine(LineKey)` del panel de T13 piden string. `PanelClose(GiveOut)` sin la b.
- Funciones (19): `StagePrepare`, `StageIntro`, `StageBegin`, `StageRequestEnd`, `StageOutro`, `SSuTick`, `SSuFind`, `SSuSay`, `SSuSayAlma`, `SSuPanelUp`, `SSuPanelDown`, `SSuHandsBack`, `SSuPrep`, `SSuIntroMech`, `SSuBeginMech`, `SSuEndMech`, `SSuOutroMech`, `SSuMech`, `SSuStart`.
- Prueba B1: Prepare → Intro (panel SURROUNDING + `l_draw`) → Begin (`a dibujar`) → RequestEnd (el TB dijo `se acabo el tiempo - se guarda el dibujo y se presenta`) → ⚠ cerró por `Corte_Espera`: la presentación del TB (`HoldTime` 9, con su propio reloj) no terminó en 15 s reales con `Speed` 3; a `Speed` 1 el tope es 45 s → Outro.

## Done ✅
- 2026-11-21: guion mínimo (T2xa) construido y probado (ver arriba).

## TODO / next
- Construir según la tarea T25a (mínimo); T25b (completo); al terminar, actualizar este tracker (componentes y variables reales, funciones, trampas) y su entrada en `_INDEX.md` (T43).

## Open questions / risks
- Trampa conocida del DSL: quita los guiones bajos de las filas de la Partitura (`Instr_Tope` se lee `GetInstrTope`).

## Session log
- 2026-11-21: esqueleto creado desde el plan (P5, pista paralela, sin Unreal). Nada construido.
- 2026-11-21 (noche, agente Unreal): construido con los jobs 01/04/07, colocado, probado en la corrida B1. Informe: `VR_Test/Saved/ClaudeScripts/ObraV6/out/informe_T14_B1.md`.

## B3 (2026-11-21)
- Guion completo de `b3_etapas.py` (T25b), escrito sobre b1. Compila limpio y corre en la prueba completa (bAuto, Speed 3) con 0 errores. Con Speed 3, las instrucciones terminan por `Instr_Tope`: falta medirlas a Speed 1 y en el visor.

## CORRECCIONES-1, resto (2026-11-21, agente Unreal)
- **Dibujo (5)**: `SSuPanelUpC1` y `SSuTutC1` reemplazan a `SSuPanelUp`/`SSuTut`; las etiquetas salen con cada frase de `Surr_Tut`.
- **PIE**: los trazos van 0 → 1 (práctica) → 0 al entrar en la fase 6 → 1 (el dibujo). El trazo de práctica se borra.
