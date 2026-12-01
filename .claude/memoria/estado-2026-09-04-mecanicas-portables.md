---
name: estado-2026-09-04-mecanicas-portables
description: "2026-09-04: escrito docs/MECANICAS-PORTABLES.md (canónico) Y ejecutados los pasos 1-2 del plan — BPC_DrawTool extraído (dibujo portable, verificado en PIE) y BP_BrushPalette desatada del pawn; falta VISOR y el paso 3 (Breath)"
metadata: 
  node_type: memory
  type: project
  originSessionId: f48255ee-2562-4720-b374-0cd23d4fd6a8
  modified: 2026-09-04T20:20:25.419Z
---

Beltrán pidió (2026-09-04) el "trabajo quirúrgico": revisar todas las mecánicas y dejar claro cómo se empaqueta cada una para traerlas a un nivel/proyecto nuevo de forma instantánea. Es la página de arquitectura que [[arquitectura-manager-control]] mandaba escribir.

**Lo entregado: `docs/MECANICAS-PORTABLES.md`** (canónico en el repo, con punteros desde `CLAUDE.md` §7.b y `assets-existentes.md`). Contiene: contrato de 3 capas + Manager/Control, matriz de dependencias MEDIDA (`AssetTools.get_dependencies` con Unreal abierto), 7 trampas universales del transplante, 9 fichas de empaque (BioHub, Dibujo, Botones×2 linajes, Panel, Beam, Attracting, Breath, Heart, Hubs) y el plan de extracción en 7 pasos.

**Hallazgos duros de la auditoría de dependencias (medidos, no opinados):**
- `BP_Sensor_Soul` = el nudo 🔴: referencia a `BP_VRPawn_SC` Y `BP_Director_Story` (más ProtoSoul, BioHub, el cluster Attracting, paleta, canvas). Migrarlo arrastra la obra entera.
- `BP_ControllerRig` = el modelo 🟢: cero pawn, cero director (solo IA_Shoot + IMC + canvas + meshes).
- `BP_BioHub`, `BP_HapticHub`, `BP_AudioHub` = portables ya.
- ⚠ **`BP_InstructionsPanel_SC` referencia `BP_Director_Movement`** — contradice el diseño ("el panel no conoce directores"); resto por podar (paso 6 del plan).
- `BP_DrawCanvas` referencia los dos hubs (acople blando) + materiales de `/Game/Drawing/`.
- `BP_Bell` 🔴 (llama OpenDoors + GotoNext); la variante portable es `BP_InstrButton_SC`.

**Regla que quedó en el doc y no perder:** el criterio de "listo" = la ficha se ejecuta en un nivel virgen sin abrir trackers, y `get_dependencies` del Manager no lista ni pawn ni director. Cada extracción re-mide su fila.

## Paso 1 del plan EJECUTADO el mismo día: `BPC_DrawTool`
Se construyó el componente **`/Game/SoulCharger/Stages/Movement/BPC_DrawTool`** (ActorComponent): la capa MANAGER del dibujo, con el One-Euro y la calma **copiados literalmente del CDO probado de `BP_Sensor_Soul`** (MinCutoff 1 · Beta 0.007 · DCutoff 1 · VMax 120 · TurnMax 200 · SpeedTau 0.15 · CalmTauDown 0.12 · CalmTauUp 0.6). API: `Setup(Tip,Hand,Right,Width,Color,Mat,HapAmp)` · `Press()` · `Release()`, más `ToolTick` por su propio Tick. **No es dueño del input** (el mandato).

**`BP_ControllerRig` migrado como primer consumidor** por cirugía: `InitDraw` ahora llama `DrawTool.Setup(...)` en vez de spawnear el canvas; `DrawPress`/`DrawRelease` solo rutean el gatillo; se borraron `DrawTick`/`DrawHaptic`/`DrawHapOff`/`DrawEdge`/`DrawMaybeRelease` y las variables `CanvasRef`/`bDrawHeld`/`bWasDrawHap`. Ambos BPs compilan con `warnings_as_errors` y se guardaron.

✅ **Verificado en PIE** leyendo los valores efectivos de las instancias vivas: `TipRef` = el Marker de cada rig, `CanvasRef` = un canvas por herramienta, config completa, `RIGDRAW INIT` ×2, cero errores del componente. Y se cerró la deuda de la calma con **`FindHandMC(Right)`** en el rig (`FindHand` → `GetAttachParent` → cast a MotionControllerComponent, **sin castear al pawn**): en PIE resolvió `MotionControllerLeftGrip` / `RightGrip` según la mano. 💡 **El truco reusable: las manos son hijas de su Grip**, así que el mismo contrato de anclaje sirve para conseguir la señal.

🔴 **Falta el VISOR** — es lo único que valida el trazo. Y la trampa viva: los 2 rigs de `/Game/TestMeshes` tienen **`bCanDraw=false` en la instancia** (§212) — Beltrán tiene que ponerlo en true antes de probar (no lo toqué: regla de no pisar valores de instancia).

## Paso 2 también EJECUTADO: la paleta desatada del pawn
`BP_BrushPalette.AcquireControllers` **ya no castea a `BP_VRPawn_SC`**: resuelve con `PalGrip(Right)` → `PalHand(Right)` → `GetAttachParent` → cast a MotionControllerComponent (clon del `FindHandMC` del rig). 🔴 **Verificado por medición: `get_dependencies` de la paleta YA NO LISTA el pawn.** ⚠ Gotcha nuevo que casi cuesta una cacería: **`get_dependencies` no se actualiza al compilar, hay que GUARDAR** — el pawn seguía apareciendo hasta el `save_assets`.
⬜ La paleta no está colocada en TestMeshes (la spawnea el sensor), así que no se pudo ejercitar en PIE.
📌 La lógica del resolvedor está ahora en **3 lugares** (rig ×2, paleta ×2) → debe colapsar en `Core/Pawn/BPFL_XRHands`, **a crear A MANO** (ver abajo).

## 🛑 A mitad de sesión el MCP se BLOQUEÓ (resuelto por Beltrán)
Al intentar el paso 2 (crear `Core/Pawn/BPFL_XRHands`, una **BlueprintFunctionLibrary**), la llamada `BlueprintTools.create` **nunca devolvió** (timeout de 300 s) y desde ahí **todas** las llamadas MCP timeoutean. Diagnóstico hecho: el proceso `UnrealEditor` sigue **vivo y Responding=True**, memoria estable (2,93→2,97 GB), el **puerto 8000 acepta TCP** pero el endpoint **no responde HTTP** (probado con `Invoke-WebRequest -TimeoutSec 6`). Firma compatible con un **diálogo modal abierto** en el editor. **No se creó ningún asset** (la carpeta `Core/Pawn/` no tiene `BPFL*`) y **no se perdió trabajo**: `BPC_DrawTool.uasset` y `BP_ControllerRig.uasset` están guardados en disco.
✅ **Se destrabó cuando Beltrán cerró el aviso en el editor** — era efectivamente un diálogo modal. El sondeo HTTP barato lo confirmó: pasó de *timeout* a *400 Bad Request* (o sea, respondiendo). 🔴 **`create` de `BlueprintFunctionLibrary` por MCP NO se volvió a intentar** — decisión consciente de no repetir la llamada que colgó el editor con Beltrán esperando; la library se hará a mano.
⚠ El `save_assets []` (lista vacía = guarda todo lo sucio, que es lo que la skill pide antes de cada `StartPIE`) también persistió `BP_Sensor_Soul` y `BP_DrawCanvas`, que estaban dirty en el editor sin que yo los editara.

## Dónde retomar
1. 🔴 **VISOR del dibujo** — es lo único que valida el trazo del componente. Antes: poner **`bCanDraw=true`** en las 2 instancias de rig de TestMeshes.
2. Crear **`Core/Pawn/BPFL_XRHands` A MANO** y colapsar ahí las 3 copias del resolvedor.
3. **Paso 3 del plan: `Breath_Manager`** — ofrecido a Beltrán y **no arrancado a propósito**: toca `BP_Sensor_Soul`, el BP más frágil y el que corre la obra entera. Esperar su visto bueno.
4. Deuda del componente: todavía **no lee la paleta** (color/ancho/material fijos por `Setup`).

Trackers: `blueprints/BPC_DrawTool.md` (nuevo) + `BP_ControllerRig.md` ("Refactor 2026-09-04") + `BP_BrushPalette.md` ("Desatada del pawn") + fila en `_INDEX.md`. Gotchas nuevos en el repo: el cuelgue del MCP con su receta de diagnóstico y el `get_dependencies` que exige guardar. **Nada commiteado** (hay .uasset de jornadas previas también pendientes).

Ver [[mecanicas-exportables-mandato]] y [[estado-2026-09-03-rig-dibujo]].
