# BP_StageHall_V6_SC — Soul Charger V6 · tracker

- **refPath**: `/Game/SoulCharger/ObraV6/Blueprints/BP_StageHall_V6_SC.BP_StageHall_V6_SC` · **parent**: Actor · **en nivel**: sí: `V6_Hall`
- **Propósito**: el guion del Hall: **observa** el paso de `BP_HallDirector_SC` (no lo modifica) y agrega las pistas, los paneles de la mano y del alma y el nacimiento del alma del usuario.
- **Estado (2026-11-21, B1)**: 🟢 **guion mínimo construido, colocado en `V6_Hall` y probado en PIE** dentro de la obra entera (`bAuto`, `Speed` 3), 0 errores de Blueprint. ⬜ Guion completo (B3). ⬜ Visor.
- **Leer antes**: `docs/obra-v6/PLAN-DESARROLLO-V6.md` (las secciones que nombra la API), `docs/obra-v6/GUION-V6.md`, `docs/obra-v6/REGLAS-AGENTES-NOCHE.md`.

## Componentes
- Sin componentes propios previstos (maneja actores de su celda y spawnea el panel). Lista real al construir.

## Variables
- `bAuto` : bool — simula al usuario (prueba de humo y medición sin nadie) · instance-editable; el director lo pasa en `StagePrepare`.
- `bRight` : bool — mano elegida en el Hall (la pasa el director).
- `bInstrReady`, `bStageDone` : bool — salidas del contrato.
- `Partitura` : `BP_PartituraV6_SC` — se carga al arrancar (`DA_Partitura_V6`); ningún tiempo narrativo como número en el grafo.
- `Panel` : `BP_InstrPanel_V6_SC` — spawneado en `StageIntro`, destruido al cerrar.

## API (según el plan)
- El Hall lo maneja el director por `FlowHall` y sale con `bHallDone` del `BP_HallDirector_SC`; este guion no usa el contrato de etapa completo.
- Observa el paso del director del Hall: paso 6 → pista `h_bell` (*Touch the bell and hold*); paso 12 → panel 1 (`t_hand`, `l_hand`) + ayuda `V6_04h`; mano elegida → `UserTool.ShowMando(bRight)` + `ToSensor` + `SeqRig.Pulse` 0,12 s después + `SFX_V6_HandChosen`; paso 14 → panel 2 (`t_soul`, `l_soul`, etiquetas `e_point`, `e_trigger`); alma elegida → `Soul.Born`; pasos 17–22 → `Soul.Blink(k)`; `bHudBorn` → `Soul.GoHud`.
- Valores de instancia de `BP_HallDirector_SC` en la copia (T20b): `IntroHold` 10 · `JourneyTime` 20 · `BellHold` 1,5 · `FW_Bell` 12 · `FW_Tool` 15 · `FW_Choose` 20 · `EnterTime` 6 · `PaceReturnDark` 0 · `ReturnTime` 6; voces reemplazadas sin cambiar el largo del arreglo (lista en T20b).

## Grafos
- **Event Tick**: el guion de la etapa (pasos del panel, ayudas a `Instr_AyudaA[K]`, topes, voces intermedias). Lista real al construir.

## Hecho cuando (criterio del plan)
- PIE con `bAuto`: el Hall completo en ≤ 2:15, marcas en orden, capturas de los dos paneles y del alma con su anillo y las baldosas.

## Plan B
- Si el Hall no admite algún valor por instancia, se deja el del original y se anota (no se toca el grafo de `BP_HallDirector_SC`).

## Fuentes a cosechar
- `BP_HallDirector_SC` (solo lectura de sus pasos), maqueta 1 del panel.

## Construido (b1, 2026-11-21)
- Fuentes: `VR_Test/Saved/ClaudeScripts/ObraV6/src/b1/` (`spec_b1.py`, `b1_dsl.py`, `dsl/BP_StageHall_V6_SC/`). Actor `BP_StageHall_V6_SC_C_0` en `V6_Hall` (en el origen; no tiene componentes).
- Variables (26): `bAutoSim`, `bRightUse`, `bInstrReady`, `bStageDone`, `VoInstr`, `TitleKey`, `LineKey`, `Steps`, `bGiveOut`, `Partitura`, `Ph`, `PT`, `T`, `VoEndT`, `bSaid`, `bHandsOn`, `Alma`, `Tool`, `Panel`, `HD`, `Soul`, `SensorColor`, `SensorTag`, `bHandDone`, `bBornDone`, `bHudDone`. Más `TitleS`/`LineS` (string, del parche 07b/07c, sin uso en b1: los usa la B3).
- 🔴 `TitleKey`/`LineKey` son **string** (no name): `PanelOpen(TitleKey, Steps)` y `PanelLine(LineKey)` del panel de T13 piden string. `PanelClose(GiveOut)` sin la b.
- Funciones (21): `StagePrepare`, `StageIntro`, `StageBegin`, `StageRequestEnd`, `StageOutro`, `SHaTick`, `SHaFind`, `SHaSay`, `SHaSayAlma`, `SHaPanelUp`, `SHaPanelDown`, `SHaHandsBack`, `SHaPrep`, `SHaIntroMech`, `SHaBeginMech`, `SHaEndMech`, `SHaOutroMech`, `SHaMech`, `SHaHand`, `SHaBorn`, `SHaGoHud`.
- Prueba B1: observó el Hall entero en auto: `mano elegida: el mando es el sensor` (paso 13), `nace el alma` (`SOUL6 Born`), `el alma va al HUD`. Solo recibe `StagePrepare`.

## Done ✅
- 2026-11-21: guion mínimo (T2xa) construido y probado (ver arriba).

## TODO / next
- Construir según la tarea T20a (mínimo); T20b (completo); al terminar, actualizar este tracker (componentes y variables reales, funciones, trampas) y su entrada en `_INDEX.md` (T43).

## Open questions / risks
- Trampa conocida del DSL: quita los guiones bajos de las filas de la Partitura (`Instr_Tope` se lee `GetInstrTope`).

## Session log
- 2026-11-21: esqueleto creado desde el plan (P5, pista paralela, sin Unreal). Nada construido.
- 2026-11-21 (noche, agente Unreal): construido con los jobs 01/04/07, colocado, probado en la corrida B1. Informe: `VR_Test/Saved/ClaudeScripts/ObraV6/out/informe_T14_B1.md`.

## B3 (2026-11-21)
- Guion completo de `b3_etapas.py` (T20b), escrito sobre b1. Compila limpio y corre en la prueba completa (bAuto, Speed 3) con 0 errores. Con Speed 3, las instrucciones terminan por `Instr_Tope`: falta medirlas a Speed 1 y en el visor.
- V6_Hall: 9 valores de instancia de `BP_HallDirector_SC_C_0` y 17 de los 21 `VO` reemplazados por nombre. Quedan de la Obra `VO_01d`, `VO_01h`, `VO_03h` y `VO_04b`, que no estaban en el mapa.

## CORRECCIONES-1, resto (2026-11-21, agente Unreal)
- **Hall (4)**: `SHaRing` después de `SHaMech`; `SHaBorn` puenteado. El alma nace con `BornObra` en la posición de la elegida (distancia a `hall_soul_present` < `RingNearCm`).

## Cierre CORR1 (2026-11-21, agente Unreal): anillo del Hall
- Causa del anillo más grande y más bajo: `RingForce` 17 disparaba `BornObra` con la elegida todavía en vuelo (PIE: en (-231, 0, 104) contra el TP en (0, 0, 180)), más cerca del usuario y más abajo.
- Arreglo: `RingForce` 17 → 19 en la instancia de `V6_Hall`. Ahora nace por `RingNear` al llegar: `SOUL6 BornObra S=3,636` (la Obra: 3,667). Lado a lado en `-game`, misma cámara: mismo tamaño y misma altura (`caps/CORR1_obra_ring_1.png` / `CORR1_v6_ring_1.png`). `HallRingFit` queda en 1,0.
