---
name: estado-2026-09-21-nivel-definitivo-v3
description: El nivel definitivo L_SoulCharger_V3 corre de punta a punta en PIE; las 5 etapas en el mismo sitio con la esfera de color. Falta visor.
metadata: 
  node_type: memory
  type: project
  originSessionId: 53aa8c1f-63bd-4e4f-b578-8d83fc4547e4
  modified: 2026-09-21T12:57:17.218Z
---

**El nivel de trabajo pasó a `/Game/SoulCharger/MapsV3/L_SoulCharger_V3`** (2026-09-21, construido de noche mientras Beltrán dormía). Fusiona la narrativa de `MapsV2` con la estética de `TestMeshes`.

Lo que lo define: el pawn **solo avanza hasta la parada de Entering** (world x ≈ 1152) y las 5 etapas pasan ahí mismo; el cilindro de sala lo reemplaza **una esfera de color** (`BP_Ganzfeld_SC` + `M_GanzSolid_SC`) que vira de etapa en etapa — **sin puertas ni fundido a negro** entre etapas. Recepción conserva su mesh.

🟢 **Verificado por log en PIE, corrida completa desde el arranque real**: menú → caminata → timbre → Hall → `ExitToStage` → las 5 etapas encadenadas. Pawn medido en (1151,0,115), esfera azul visible, cero `Accessed None`. Commits `2407b3d` → `2350f8a`.

⬜ **Nada probado en visor**: los 5 colores, `FadeTime` (3 s), el GROUP de Loving, el pulso de Attracting y el **costo real en device** de las etapas 3 y 4 son todos juicio suyo.

**Dos reglas nuevas que salieron de acá:**
- 🔴 **Una estación se apaga en TRES canales: visibilidad, Tick y COLISIÓN.** Al juntar las 5 etapas en el mismo sitio, lo oculto de una estorba a la otra — el plano de las ondas bloqueaba el beam de Attracting estando invisible. Ver [[verificar-estado-estable-no-spawn]].
- 🔴 Los directores son **compartidos**: cualquier cirugía para V3 necesita repliegue para que `MapsV2` siga corriendo (`ExitHall`/`GoShell` ramifican por `IsValid(ShellRef)`).

Canónico en el repo: `docs/historia/PLAN-NIVEL-DEFINITIVO-2026-09-21.md` y el tracker `BP_StageShell_SC.md`.

**Actualización (2026-09-21, mañana):** tras el crash de la noche, revisado y re-testeado. Pasada completa con el robot (rutina 7) y el **título de etapa** (`BP_StageTitle_SC`): los 5 títulos salen en el mismo frame que el viraje, cero errores en 2716 líneas. El **repliegue de V2** se probó por primera vez y funciona. Commit `63b910b`.

**Actualización (2026-09-21, tarde) — revisión de Beltrán en el editor:**
- ✅ Attracting: el metaball pasó a **modo LINE (4)**, con una gota por slot en fila detrás de los slots. Tiene proxy recortado (`ProxyTrim`) y sigue a la fila en el cierre (`FollowRow`). Verificado en PIE.
- ✅ Colores: **`PreviewStage`** en `Director_Shell` pinta la esfera en vivo en el viewport; editás `TopColors`/`BotColors` y se ve al instante.
- ✅ `DebugStartRoom` 0-5 probados en PIE, sin errores.
- ⬜ **La esfera de Breath, los interiores de Breath/Heart y el Niagara de Mind vienen de los 5 sublevels de V2**, que siguen enganchados a V3 en el editor por el duplicado. En juego no cargan. **Se sacan solo desde el panel Levels**, y se le pidió a Beltrán. Al retomar: preguntar si lo hizo; si no, recordárselo antes de cualquier captura del editor.
- 🔴 **No usar computer-use `open_application` con Unreal**: abrió un SEGUNDO editor (Beltrán: *"¿por qué estás abriendo otro editor?"*). En el monitor 2 los clics caen corridos. Para un paso de UI, pedírselo a él.

🔴 **Lección:** una sesión cortada (crash, timeout) **deja flags de test prendidas** — esa vez quedaron `bAutoDemo` de la esfera en true (habría peleado con el director), `StepTimes` acortados y `bFakeSignal` en true. **Al retomar después de un corte, auditar los flags ANTES de testear** y no creerle al último resumen. Ver [[no-tocar-flags-debug-del-director]].

**Actualización (2026-09-21, tarde 2) — grabación de Breath:** 🔴 quedaron TEMPORALES para grabar: panel+botón de Entering con `bHiddenInGame` en sus componentes, y **`bFakeSignal = true`** en el BioHub de V3. Revertir antes de un build o de usar el Muse (tabla en `docs/historia/PLAN-NIVEL-DEFINITIVO-2026-09-21.md`, sección "preparado para GRABAR").
🔴 **Lección cara del día:** V3 perdió autoría de visor porque se colocaron actores nuevos con valores de CDO en vez de copiar las instancias de V2 (aro, paneles, botones, slots; el `PanelTag` roto dejaba el botón sin panel). Al traer actores de otro nivel, **diffear instancia contra instancia** antes de darlo por hecho. Y mientras Beltrán prueba en VR, **no lanzar PIE sin avisar** (le cortó uno a los 6 s).
