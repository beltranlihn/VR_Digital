---
name: estado-2026-09-30-hall-director
description: "BP_HallDirector_SC (Inicio + Hall + Regreso) + BP_HallFog_SC: T1 y T2 hechos y probados en PIE la noche del 09-30 (sesión 'Inicio y Hall de acceso'); falta visor, hints VO y el sensor que viaja a la mano"
metadata:
  node_type: memory
  type: project
  originSessionId: 38f16213-db1c-4774-ae3a-52e766f53867
  modified: 2026-09-30T09:52:10.914Z
---

**2026-09-30 noche (director: Narrativa).** `BP_HallDirector_SC` en `Mechanics/Hall`, instancia en el origen de `Test_Hall` (celda 0 de `L_SoulCharger_Obra`). API `HallIntro`/`HallReturn`/`HallExit` → `bHallDone`/`bReturnDone`/`bExitDone`, más `bHudBorn` (paso 24; el Hall NO toca el HUD), `ChosenSoul` (el actor es `Souls[ChosenSoul]`), `bRightHanded`, `LeadActor` (lo asigna la Obra), `StopExit` (dónde quedan los créditos). Las 3 pasaron en PIE, 0 Accessed None. Sin visor. Sin commit (solo si Beltrán lo pide).

- T1: `M_Hall_Tile_SC` (+Lift, +TileGlow), `M_Hall_Interior_SC` (HallGroovesPS v6, junta −1,7 cm), hojas Movable + `hall_leaf`, baldosas `hall_tiles`, TargetPoints de Alma, `Alma_HallTest` (TestOnly), 21 VO.
- T2: `BP_HallFog_SC` + `M_HallFog_SC` (azul noche casi negro, `FogOn/FogOff`, nace apagada); 5 almas `HallSoul_0..4` con los colores de Beltrán de V3 y `Size` 0,15 (decisión mía para que queden al alcance: avisarle a Beltrán), `HallSoulPicker`, `TP_hall_soul_present`; `LeadActor` según el contrato.
- **Tarde 09-30 (inicio tras el visor):**
  - 12 s quieto con la niebla, caminata sin pasos, niebla a negro en 12 s.
  - La arquitectura se oculta y aparece cuando la niebla está en 0: `BP_HallAmbience_SC` + tag `hall_arch`.
  - Pasos solo desde el paso 4.
  - Motas del espacio `NS_SpaceDust_SC` (siempre encendidas, sin MPC).
  - `AutoOnDelay` −1.
  - PIE en la Obra: OK.
- **Noche 09-30 (T4, probado en PIE):**
  - agilidad y 25 variables de ritmo en el panel;
  - ensayo `TestFromStep` 6 + `TP_hall_pawn`;
  - timbre que se hunde 1 cm;
  - puerta Oeste por el LeadActor;
  - ameba elegida al centro (0,0,160) a escala 0,3;
  - onda de líneas con control positivo OK;
  - orbe del mando (`BP_SensorOrb_SC`).
- **Pendiente:** mini-turno del cortafuegos de elección (picker.Souls = director.Souls antes de ForceChoose; `dsl_txt/HallTickPick.txt`); categorías del panel; visor; hints VO_01h/03h; el sensor se pega en un cuadro (tiene que viajar 0,2 s); visor.

**Why:** Narrativa arma la obra final esa noche; el Hall es su celda 0.
**How to apply:** antes de tocarlo, leer `unreal-vr/blueprints/BP_HallDirector_SC.md`. Grafos existentes: cirugía, o "borrar los nodos salvo la entrada + escribir en vacío". Nunca `add/remove_function_graph` ni variables nuevas con la instancia colocada (gotcha §402). Ver [[estado-2026-09-29-hall-portal]], [[editor-compartido-avisar-y-tomar-prioridad]], [[valores-de-test-son-finales]].
