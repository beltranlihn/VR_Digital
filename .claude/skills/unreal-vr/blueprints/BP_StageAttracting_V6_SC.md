# BP_StageAttracting_V6_SC — Soul Charger V6 · tracker

- **refPath**: `/Game/SoulCharger/ObraV6/Blueprints/BP_StageAttracting_V6_SC.BP_StageAttracting_V6_SC` · **parent**: Actor · **en nivel**: sí: `V6_Attracting`
- **Propósito**: el guion de Attracting (el hang): sube el hang, panel de 1 paso (3 notas), llamada y respuesta, coda y salida del hang por sus rieles (guion §8). Maneja `BP_AttractWorld_SC` y los dos `BP_Harp_SC` desde afuera.
- **Estado (2026-11-21, B1)**: 🟢 **guion mínimo construido, colocado en `V6_Attracting` y probado en PIE** dentro de la obra entera (`bAuto`, `Speed` 3), 0 errores de Blueprint. ⬜ Guion completo (B3). ⬜ Visor.
- **Leer antes**: `docs/obra-v6/PLAN-DESARROLLO-V6.md` (las secciones que nombra la API), `docs/obra-v6/GUION-V6.md`, `docs/obra-v6/REGLAS-AGENTES-NOCHE.md`.

## Componentes
- Sin componentes propios previstos (maneja actores de su celda y spawnea el panel). Lista real al construir.

## Variables
- `bAuto` : bool — simula al usuario (prueba de humo y medición sin nadie) · instance-editable; el director lo pasa en `StagePrepare`.
- `bRight` : bool — mano elegida en el Hall (la pasa el director).
- `bInstrReady`, `bStageDone` : bool — salidas del contrato.
- `Partitura` : `BP_PartituraV6_SC` — se carga al arrancar (`DA_Partitura_V6`); ningún tiempo narrativo como número en el grafo.
- `Panel` : `BP_InstrPanel_V6_SC` — spawneado en `StageIntro`, destruido al cerrar.
- `K` = 3 (constante: la etapa de esta celda).

## API (según el plan)
- `StagePrepare(bRight, bAuto)`: recién cargada la celda, bajo el velo: mano, valores de la Partitura que empuja a la mecánica, oculta lo que no debe verse todavía (§1.4).
- `StageIntro()`: instrucciones; abre el panel, dice sus voces, espera el gesto; pone **`bInstrReady`** al confirmarse o al tope `Instr_Tope[K]`.
- `StageBegin()`: práctica; dice la frase que entrega el turno, arranca la mecánica y sus voces intermedias.
- `StageRequestEnd()`: pide a la mecánica que cierre por su camino; **siempre** termina en `bStageDone`.
- `bStageDone` (bool, lo lee el director): la mecánica cerró y su imagen final está quieta.
- `StageOutro()`: las herramientas dejan las manos; deja listos los resultados (`Res*`).
- El guion **nunca** llama al director; el director lo busca con `GetActorOfClass` en un `switch` por K. Las voces de instrucción e intermedias van por `BP_Alma_SC.SayClip` (el guion busca a Alma por clase).
- Mínimo (T24a): línea `l_strike`, voz `V6_41`; `StartDelay` 99999 en la instancia y `StageBegin` lo pone en 0; `StageRequestEnd` → `StageTime` = `PhaseT`; `bStageDone` el de `AW`.
- `StagePrepare`: hang oculto y sin tick.
- `StageIntro`: sube el hang (Z desde −90 cm en `Attr_HangSube`), activa su tick (monta los mandos), panel con la maqueta 6, cuenta 3 notas (`LastPluck`).
- `StageBegin`: `AW.StartDelay` = 0, `V6_42`. Inactividad: `V6_43` a `Attr_AyudaInactivo`; a `Attr_FraseSola`, `AW.bDebugNotes` = true hasta la primera nota del usuario.
- `StageRequestEnd`: si `AW.Phase` = 1 → `AW.StageTime` = `AW.PhaseT`. Coda: `V6_45` a `Attr_Voz45A`; a `EndHold − Attr_HangSeVa`: `AddTickPrerequisiteActor(hang)`, `AW.AwCodaHang()` una vez y `AW.AwDismantle(t)` cada cuadro.
- `StageOutro`: `Harp.Release()` (función nueva de T24b, única excepción a la regla de no tocar assets compartidos); resultados `ResNotesV`, `ResNotesPh`, `ResNotesVel` (de `EvV`, `EvPh`, `EvVel`).
- `Corte_Espera` 45 ≥ `EndHold` 36: la coda aprobada no se acorta.

## Grafos
- **Event Tick**: el guion de la etapa (pasos del panel, ayudas a `Instr_AyudaA[K]`, topes, voces intermedias). Lista real al construir.

## Hecho cuando (criterio del plan)
- Simulate con `bAuto`: el hang sube, 3 notas, 95 s, coda, desarme, manos de vuelta; `V6 CELL V6_Attracting` y MSAA de vuelta a 4 al descargar (`r.MSAACount` en el log). Serie de 5 capturas de la salida del hang.

## Plan B
- Si las teclas pelean con el tick del hang: el hang entero se hunde 90 cm en 2,4 s con `SFX_V6_HangLeave` y se oculta.

## Fuentes a cosechar
- `BP_AttractWorld_SC.md`, `BP_Harp_SC` (respaldo en `_Deprecated/respaldo-v6-2026-11-21/`).

## Construido (b1, 2026-11-21)
- Fuentes: `VR_Test/Saved/ClaudeScripts/ObraV6/src/b1/` (`spec_b1.py`, `b1_dsl.py`, `dsl/BP_StageAttracting_V6_SC/`). Actor `BP_StageAttracting_V6_SC_C_0` en `V6_Attracting` (en el origen; no tiene componentes).
- Variables (23): `bAutoSim`, `bRightUse`, `bInstrReady`, `bStageDone`, `VoInstr`, `TitleKey`, `LineKey`, `Steps`, `bGiveOut`, `Partitura`, `Ph`, `PT`, `T`, `VoEndT`, `bSaid`, `bHandsOn`, `Alma`, `Tool`, `Panel`, `AW`, `Hang`, `bHangHold`, `bPrereq`. Más `TitleS`/`LineS` (string, del parche 07b/07c, sin uso en b1: los usa la B3).
- 🔴 `TitleKey`/`LineKey` son **string** (no name): `PanelOpen(TitleKey, Steps)` y `PanelLine(LineKey)` del panel de T13 piden string. `PanelClose(GiveOut)` sin la b.
- Funciones (20): `StagePrepare`, `StageIntro`, `StageBegin`, `StageRequestEnd`, `StageOutro`, `SAtTick`, `SAtFind`, `SAtSay`, `SAtSayAlma`, `SAtPanelUp`, `SAtPanelDown`, `SAtHandsBack`, `SAtPrep`, `SAtIntroMech`, `SAtBeginMech`, `SAtEndMech`, `SAtOutroMech`, `SAtMech`, `SAtHold`, `SAtHideCtrls`.
- Prueba B1: Prepare (hang oculto y sin tick) → Intro (panel ATTRACTING + `l_strike`) → Begin (`StartDelay` 0) → RequestEnd → ⚠ `bStageDone` **no llegó**: el director cerró por `Corte_Espera` (15 s reales con `Speed` 3). Outro oculta los mandos del hang (sin `Release` hasta T24b).

## Done ✅
- 2026-11-21: guion mínimo (T2xa) construido y probado (ver arriba).

## TODO / next
- Construir según la tarea T24a (mínimo); T24b (completo); al terminar, actualizar este tracker (componentes y variables reales, funciones, trampas) y su entrada en `_INDEX.md` (T43).

## Open questions / risks
- Trampa conocida del DSL: quita los guiones bajos de las filas de la Partitura (`Instr_Tope` se lee `GetInstrTope`).

## Session log
- 2026-11-21: esqueleto creado desde el plan (P5, pista paralela, sin Unreal). Nada construido.
- 2026-11-21 (noche, agente Unreal): construido con los jobs 01/04/07, colocado, probado en la corrida B1. Informe: `VR_Test/Saved/ClaudeScripts/ObraV6/out/informe_T14_B1.md`.

## B3 (2026-11-21)
- Grafos de `b3_dsl.py` (T24b: hang que sube, 3 notas, coda, `Harp.Release` en Outro). Compila limpio y corre en la prueba completa con 0 errores.

- Fase C: `SAtAutoNotes` (al empezar `SAtIntroMech`): con `bAutoSim`, el mundo toca desde las instrucciones (`StartDelay` 0 + `bDebugNotes`). La instruccion cierra por 3 notas, pero rapido; solo pasa en las pruebas automaticas.

## CORRECCIONES-1, resto (2026-11-21, agente Unreal)
- **Attracting (7)**:
  - `SAtCodaC1` y `SAtRiseC1` reemplazan a `SAtCoda`/`SAtRise`;
  - `TP_sc3_melody` colocado 90 cm al frente de `v6_start`, a la altura de `EyePos` − 5 (+1 actor);
  - `HangLeaveSpan` 5,8 medido en el mundo;
  - `Attr_HangSeVa` 1,5.
- **Revisión**: `TP_sc3_melody` movido a 120 cm al frente de `v6_start`, a la altura de `EyePos`. En `-game`, la salida del hang dura 1,49 s.

## Cierre CORR1 (2026-11-21, agente Unreal): coda y prueba de cabeza
- PIE `DebugStage` 3, `bAuto` (`src/corr1/pie_attr_coda.py`, `out/pie_attr_coda.json`): la casa de los cometas (EyePos + HangOff) llega a `sc3_melody` en `HomeBlend` 1,5 s y queda a 0,0 cm; `sc3_melody` está 120 cm al frente del ojo, a su altura. El hang se va a los 9,9 s de coda.
- Prueba de cabeza (cámara colgada de un TargetPoint en EyePos, ±40° y ±20 cm): `sc3_melody`, la casa de los cometas y el hang no cambian su pose de mundo.
