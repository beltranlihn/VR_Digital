---
name: estado-2026-11-04-attracting-hang
description: "2026-11-04: arranca la reconstrucción de Attracting: del secuenciador a un instrumento (el hang). Nivel nuevo Test_AttractingHang = entorno de Test_Sequencer + BP_Harp_SC en modo hang; sin Alma; PIE ok; falta visor; sin commit"
metadata:
  node_type: memory
  type: project
  originSessionId: 19632669-b127-498d-90fd-5311c999f42d
  modified: 2026-11-05T16:03:56.573Z
---

Beltrán (2026-11-04): *"Vamos a intentar reconstruir Attracting… cambiar la mecánica de attracting desde el sequencer hacia un instrumento"*. El primer paso fue juntar el entorno de Attracting con el hang de Test_Harp en un nivel nuevo, todavía sin Alma: *"exploraremos la mecánica primero"*.

- **Nivel:** `/Game/SoulCharger/Mechanics/Harp/Maps/Test_AttractingHang`, duplicado de `Test_Sequencer`. Se le sacaron 10 actores: secuenciador, rig, gusano con sus 8 slots, OrbDirector, SaveMelody, StageRunner, Alma, GhostPlayer, PerfSwitch y el ancla `seq_final_attracting`.
- **Quedan 15 actores:** el salar `GAL_12_ChladniFloor`, el Ganzfeld oculto, el PlayerStart y los 4 TargetPoints `sc3_*`.
- **El hang:** `Hang` (`BP_Harp_SC_C_0`), a +33/0/+76 del PlayerStart, con los 7 valores de instancia de Test_Harp. Detalle en la ficha `BP_Harp_SC.md`.
- **Verificado en PIE:** `fails=0`, encuentra los dos mandos, 0 `Accessed None`. Test_Harp se guardó antes de salir, con permiso de Beltrán.
- `Test_Sequencer` sigue intacto: es la celda de la Obra.
- **Haces apagados:** a Beltrán no le gustan los "espermatozoides". Quedan apagados con `bShowOrbs` false (en el CDO y en la instancia) y el código sigue entero.
- **Mecánica nueva, mismo día (boceto de Beltrán):** una protoameba a 6,5 m (`Amoeba`, `BP_ProtoSoul_SC` con `Size` 0,6, despierta y sin hover). Cada nota del hang abre un chorro de partículas finas que sale de un punto de la ameba, se acerca suave y se abre en una burbuja alrededor del usuario, sin chocarlo. El chorro queda constante; hay hasta 16.
  - Lo maneja `BP_AttractStreams_SC` (`AttractStreams`): todo el movimiento va en el material `M_AttractMote_SC` (Custom Primitive Data, sin Niagara) y se ve en el editor sin Play.
  - Verificado en PIE con notas automáticas (`bDebugNotes`) y con capturas.
  - Partículas translúcidas (las aditivas se lavaban sobre el salar), de 0,45 cm con un mínimo aparente.
  - Ficha: `BP_AttractStreams_SC.md`. Fuente: `scripts/attract/`.
- **Los chorros no convencieron** (*"muy sucio"*), tampoco las órbitas ni el amanecer. Beltrán pidió partir de mecánicas VR agradables y después darles narrativa. Investigué Ragnarock, Notes on Blindness, SPHERES, Tónandi, Fujii, Luna, Tetris Effect y Rez.
- **Llamada y respuesta (`BP_AttractCall_SC`, `AttractCall`):** cada golpe lanza una onda sobre el espejo hasta la ameba lejana (24 m). La ameba brilla, se acerca un paso y devuelve otra onda. Al alcanzarte suena su voz y vibra el mando; mientras más cerca, más rápido contesta. La etapa termina cuando llega (2,3 m).
  - La voz es `AmoebaVoice`, una 2.ª `BP_Harp_SC` oculta y sin Tick, una octava arriba (gotcha 635).
  - PIE con notas automáticas: 51 respuestas en ~75 s hasta `bStageDone`, sin errores.
  - Los chorros quedaron apagados (`MaxStreams` 0). Ficha: `BP_AttractCall_SC.md`.
- **11-05, el abrazo final:** al llegar, la ameba sigue hasta el ojo y crece (radio de 60 a 180 cm). La membrana ámbar de dos caras (`M_AttractShell_SC`) se enciende cuando el ojo queda adentro. `bStageDone` se marca al completar el abrazo (6 s). Vista previa en el editor con `bPreviewEmbrace`. Verificado en PIE y con capturas.
- **Pendiente:** ⬜ visor · ⬜ el salar está quieto porque busca `BP_Sequencer_SC` (se podría enganchar al hang) · ⬜ sin commit.

**Why:** Attracting deja de ser un secuenciador. La mecánica nueva se explora en este nivel antes de sumar a Alma y el contrato de etapa.
**How to apply:** el trabajo de Attracting-instrumento se hace en `Test_AttractingHang`, no en `Test_Sequencer`. Antes de tocar el hang, leer su ficha. Relacionado: [[estado-2026-10-27-arpa]], [[estado-2026-09-30-attracting-obra]], [[no-cambiar-de-nivel-para-editar-bp]].
