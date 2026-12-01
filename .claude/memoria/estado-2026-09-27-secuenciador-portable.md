---
name: estado-2026-09-27-secuenciador-portable
description: "2026-09-27: el secuenciador pasa a mecanica PORTABLE — BP_SeqRig_SC (sensor propio de la etapa, mano dominante + boton anclado) y cluster desatado del sensor/director/panel; faltan save data y replay"
metadata:
  node_type: memory
  type: project
  originSessionId: 7da94bc3-eb24-4d52-87d3-8670b6f92aec
  modified: 2026-09-28T23:40:48.045Z
---

Plan: `docs/historia/PLAN-SECUENCIADOR-PORTABLE.md` (estado al dia ahi). Checkpoint antes del refactor: commit `f2d7060`.

**Decisiones de Beltran:** cierre = **replay desde la data** (actor nuevo que reconstruye la melodia en el transform de un TargetPoint, reusable en otras etapas) · **con gusano** · el rig **trae sus propias mallas de mando** · **mano dominante** (`SetHandedness`, lo define otra etapa): solo ella tiene laser e interactua; la otra lleva el **boton Save Melody anclado**, que se presiona con el laser sosteniendo el gatillo hasta que carga.

✅ Fase 1: `Mechanics/Sequencer/BP_SeqRig_SC` — encuentra los mandos por `MotionSource`, input propio (`IMC_Weapon_*` + `IA_Shoot_*`), puntero Quest copiado del sensor. Verificado en PIE por efecto. Tracker `blueprints/BP_SeqRig_SC.md`.
✅ Fase 2: esfera, boton y secuenciador sin `BP_Sensor_Soul` / `BP_Director_Story` / `BP_InstructionsPanel_SC` (medido con `get_dependencies`). Secuenciador con dispatchers `OnMelodyFinished`/`OnIntroShown`/`OnIntroFinished`.
🔴 El reinstanciado se comio `GAL_12_Sequencer` al fallar un compile (gotcha 402); recuperado con `load_level` a OpenWorld y vuelta (el nivel estaba guardado). **No guardar el nivel con un actor faltante.**
🔑 Descubierto: **llamar a una funcion PROPIA con arg posicional manda el primero al pin `self`** — es la causa real del "literal bool que se pierde". Siempre `:param valor`.
⬜ Visor de Fases 1-2 · Fase 3 (`SG_Melody_SC`) · Fase 4 (replay con gusano) · Fase 5 (nivel virgen con `BP_XRPawn`) · Fase 6 (obra) · podar `BP_SlotChain_SC`/`BP_Anchor` · el sensor sigue colocado en `Test_Sequencer` sin uso (preguntar) · sin commitear desde `f2d7060`.

**Tarde:** cierre hecho sobre la mesa real (se va → reaparece en el TP con transform completo → dos pasadas → sale → `OnStageFinished`), verificado en PIE forzando `Phase`=5; posiciones calculadas = PIE al decimo. `GrabSpeed` 2,0 · `GrowDist` 160 · `TraceDistance` 2500 (domo a 976 cm). ⚠ Falta `DirectionalLight_0` en `Test_Sequencer` (no lo toque yo: preguntar). ⬜ data guardada + replay para otras etapas · visor.

**2026-09-29 noche — contrato TOUR** (orden de Narrativa, la orquestadora; ver [[narrativa-orquestador-manda]]):
- Qué es: `BP_Sequencer_SC.TourWake()/TourSleep()` + `BP_SeqRig_SC.RigWake/RigSleep`. Con un actor de tag `"TOUR"` en el mundo, la etapa nace dormida.
- Verificado en PIE: sin TOUR funciona igual que antes; con TOUR probé el dormido inicial, wake y sleep. Detalle en los trackers.
- Flag de prueba: `DebugTourCmd` (1 wake / 2 sleep).
- ⚠ Wake → Sleep → Wake re-siembra las esferas.
- Guardado; nivel en 25 actores.
- ⬜ La sombra del gusano y la luz del sol en las esferas están preparadas pero NO aplicadas: se hacen con Beltrán mirando.

**Noche — consolidacion:** los 8 slots son `ChildActorComponent`s de `BP_BlobChain_SC` (el paquete de la mesa = gusano + slot; mover/rotar/escalar `GAL_12_BlobChain` los lleva, centros en espacio local). 🔴 el CS **no corre en play** para los ChildActors → `AdoptSlots` en BeginPlay los numera y borra duplicados. `Teleport` ahora mueve SOLO el gusano. Esfera de intro + `IntroTP` borrados; mandos: solo el de la mano dominante; boton en la cara plana del mando; manos ocultas con `SetHiddenInGame` (el pawn les re-prende `SetVisibility`). Marcadores de slot invisibles en editor y juego. `Phase` devuelto a no-editable; todo guardado, 24 actores. ⬜ visor · sin commitear desde `f2d7060`.
