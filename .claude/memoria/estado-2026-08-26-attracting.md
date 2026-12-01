---
name: estado-2026-08-26-attracting
description: La etapa Attracting limpia quedó FUNCIONANDO validada en visor por Beltrán (iteración en vivo); todo sin commitear; detalle canónico en blueprints/BP_Sequencer_SC.md
metadata: 
  node_type: memory
  type: project
  originSessionId: bf3d1343-1d7e-4122-bcac-8b888175e277
  modified: 2026-08-26T16:18:49.509Z
---

Jornada 2026-08-26 (completa): **la etapa Attracting de la versión limpia quedó FUNCIONANDO, validada EN VISOR por Beltrán** iterando en vivo (él probaba con las gafas, yo leía el log y corregía — método que él pidió y que resultó mucho más rápido que teorizar). Todo en disco, **sin commitear** (rama `core/esqueleto`). El detalle completo y canónico vive en el repo: `blueprints/BP_Sequencer_SC.md` (8 pasadas + cierre de jornada), trackers de [[BP_Director_Story]]/BP_Sensor_Soul/BP_InstructionsPanel_SC, `gotchas.md` §231-§241, `assets-existentes.md`.

Qué quedó: secuenciador de 8 pasos alineado al pad por construcción, 20 esferas (una por clip del módulo; sistema de MÓDULOS `ModuleIndex`/`ClipsPerModule`/`ModulePads`), **beam Niagara `LineTrace` en las DOS manos** (decisión de Beltrán: nunca mesh; termina en la esfera agarrada), grab+háptico por mano, **snap magnético** con zona visible/editable (`SnapZone`+`ZoneRadius` por slot, `SnapSpeed` 16), colores de estado (`ColorFree`/`ColorActive`), intro que enseña la mecánica completa (VO→2 s→aparece todo; colocar activa el botón y GUARDAR termina), SAVE MELODY = fin de interacción (beams fuera, mesa viaja a `TP_seq_final_attracting`, 2 pasadas, cierre al director), clips `M1S10v3`/`M1S18v2` (viejos eliminados).

**Las tres lecciones caras del día (canónicas en gotchas):**
- §231/§231b: TODO el `execute_tool_script` es UNA transacción; una excepción de Python no atrapada (formateo `%`, `.get()` que el sandbox no soporta) dispara un Undo que revierte el lote Y puede comerse un actor ajeno del nivel (se comió `Director_Story` y `Sensor_Soul`; ambos repuestos con valores verificados). Tras un script fallido: diff de actores contra HEAD.
- §239/§54: la saga de los colisionadores fantasma — viñeta, proto ameba+anillos, visualizadores de mandos y el definitivo **el WidgetComponent del HUD** cortaban los beams. TODO lo pegado al pawn/cámara debe nacer `NoCollision`. El diagnóstico que cerró en una pasada: print con flanco del NOMBRE del hit (`BEAM corto contra: SoulHUD_SC` ×cientos en el log de Beltrán).
- §240/§241: un componente agregado a un BP con instancias colocadas llega a la instancia con props PELADAS (StaticMesh/Asset None — mordió 2×); y `Deactivate` de un Niagara de vida infinita deja el efecto congelado → acompañar con `SetVisibility`.

**Pendientes**: apagar los prints de diagnóstico (`ORB:`, `BEAM corto`, `SEQ:`) cuando Beltrán apruebe definitivo · guarda anti-doble-grab · arte (materiales `MI_Attract*` son placeholder) · AmbientClip de la parada de Attracting en [[BP_Director_Music]] (el pad manda) · Módulo 2 (pegar clips+pad y subir `ModuleIndex`) · Quartz si el drift pad↔playhead se oye · commitear el hito (preguntarle a Beltrán las flags: `DebugStartRoom` quedó en 4, `bAutoTest` false).
