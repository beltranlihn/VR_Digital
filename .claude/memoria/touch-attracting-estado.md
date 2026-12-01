---
name: touch-attracting-estado
description: "Stage Touch \"Attracting\" — al 2026-08-05 queda solo R6 (SaveGame + cierre) y R8 (audio real + Android); todo lo demás probado en visor"
metadata: 
  node_type: memory
  type: project
  originSessionId: 5b390e6d-55f9-4d72-b47a-f5a4b1f23bd8
  modified: 2026-08-05T16:47:11.038Z
---

**Stage Touch = "Attracting"** (secuenciador musical). Lo arrancó Nico; desde el 2026-08-03 lo sigue Beltrán.

**Al 2026-08-05 falta solo R6 y R8.** Todo lo demás está **probado en visor**:
- **Fases 0-7** (apuntar, hover con sonido, far-grab, posar, swap, secuenciador sobre Quartz sin drift).
- **R1-R3**: interpolación unificada, sacar burbujas a mano, y **dos sensores por contacto — uno por mano** que encienden el beam de esa mano.
- **El beam Niagara** por fin se ve (ver [[debugging-instrumento-sin-validar]] para la autopsia del día perdido).
- **R5 — botón FINISH MELODY**: siempre presente bajo la mesa, se activa creciendo con los 5 slots llenos, crece más al hover, y se confirma con **hold de 3 s**. Al confirmar destruye las esferas sueltas y se esconde.
- **R7 — instrucciones**: 4 páginas world-space, nivel arranca en negro → fade → panel. La página 1 exige **los dos sensores**; el resto avanza con gatillo sostenido, y **hay que soltar entre páginas**. Mientras corren, agarrar está bloqueado (`bGrabEnabled`).
- **20 burbujas** en arco de ±95° (eran 6) y **los slots pulsan en escala** marcando el playhead, desde que arranca la experiencia.

**Arquitectura que quedó (lo no obvio):**
- 🔴 **El beam vive en `BP_TouchSensor`, no en `BP_AimBeam`.** Como el sensor se attachea a la mano, **el START del beam sale solo de la transform del componente** — no hay que escribir ningún parámetro de inicio. Solo se mapea el **END** (`Beam_End`, tipo Position, sin prefijo `User.`). `User.Beam_Starts` del asset es un parámetro muerto y **no importa**.
- **`BP_HandPointer` traza, `BP_TouchSensor` dibuja**: el pointer hace el `LineTraceByChannel` y publica `HitLocation`; el sensor lo escribe en el Niagara.
- **Composición sin tocar Blueprints**: las burbujas nacen de `TargetPoint` con tag `BubbleSpawn`; agregar o mover puntos cambia cuántas y dónde. Igual el nº de páginas de instrucciones = largo del array `PageTexts` (instance-editable).
- **`bExperienceStarted` del Director** es el enganche para todo lo que deba arrancar al terminar las instrucciones.
- ⚠ **El MCP no puede** crear el custom event con la firma del metrónomo (`add_event` no hace parámetros tipados) → lo hace Beltrán a mano desde el pin del `Subscribe`.

**Pendiente:** **R6** (`SG_Melody` + SaveGame + vuelta final + fade + reinicio; el array de 5 ClipID hay que crearlo **en el editor**) y **R8** (audio real: `MS_BubbleVoice`, `MS_Pad`, `PlayQuantized`, codecs, fix del `.ini` de Android). Además: **las 20 burbujas comparten un solo `PreviewSound`** que encima apunta a `Calibration/Audio/Pad` — se resuelve en R8. Y falta registrar `L_Touch` en MapsToCook, arte/textos definitivos de las páginas (**en inglés**) y material emisivo para botón y slots.

Detalle vivo en el repo: `docs/historia/stages/touch-attracting.md` (fases R1-R8) y `.claude/skills/unreal-vr/blueprints/BP_*.md`.
