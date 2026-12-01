---
name: estado-2026-09-24-3a-dibujo-neural-canvas
description: "El dibujo de Neural Canvas extraído como paquete portable y afinado en visor — componente, rig, nivel de prueba y estética del trazo; NADA commiteado y el proyecto no tiene git"
metadata:
  node_type: memory
  type: project
  originSessionId: fcd33757-7487-4097-a5d2-26c86f53db0d
  modified: 2026-09-24T14:48:05.018Z
---

Jornada entera (2026-09-24, tarde/noche) en **Neural Canvas** (`TiltBrush.uproject`), no en Soul Charger. Objetivo: traer su sistema de dibujo —que ya funcionaba bien— a un paquete portable para migrarlo a Soul Charger.

## Lo construido, todo validado EN VISOR por Beltrán
- **`BPC_DrawTool_NC`** (ActorComponent, `/Game/Drawing/BP/`) — la mecánica entera fuera de cualquier pawn. `get_dependencies` lo confirma: solo `BP_Stroke`, `BP_PincelSelect`, `IA_Shoot_Right`, `IMC_Weapon_Right`. API `Setup / Press / Release / SetBrush / SetColor / EnableDraw / ShowControllers`.
- **`BP_HandRig_NC`** — el rig de manos empacado (mandos + punta + ancla de paleta), con la jerarquía del `VRPawn` **replicada exacta**. Opcional vía `bSpawnHandRig`.
- **`BP_DrawPawn_Solo`** — pawn de cámara + componente y nada más; su grafo entero es una línea. Es la prueba de que el paquete se autoinstala.
- **`L_DrawTest`** (`/Game/Drawing/Maps/`) — nivel limpio de prueba, duplicado de `VRTemplateMap` y despojado.
- **Estética del trazo**, toda aprobada: vaivén tipo vegetación con rampa al soltar, degradado mate de dos colores viajando a lo largo, ancho por velocidad de entrada, y el taper afinado (`Divide`, `TaperFrac`, `TipOffset`).

Beltrán: *"Excelente"*, *"me gusta mucho"*.

## 🔴 Estado de guardado — IMPORTANTE
- Todo **guardado en disco**, nada commiteado.
- 🔴 **Neural Canvas NO está bajo control de versiones** (no es repo git). Backup manual previo: `Neural Canvas\_BACKUP_Content_2026-09-24\` (312 archivos, 421,8 MB).
- El repo de Soul Charger tiene el tracker **`blueprints/BPC_DrawTool_NC.md`** con todo el detalle técnico (sin commitear tampoco).

## El segundo MCP
`unreal-canvas` → `localhost:8001` (registrado a nivel usuario). 🔴 **El puerto 8001 no es el default y no sobrevive al reinicio del editor** si se levantó por consola: hay que dejarlo en *Project Settings → Plugins → Model Context Protocol* de TiltBrush. Si el editor arranca sin él, Claude hay que reiniciarlo después de levantarlo.

## Pendientes
- ⬜ Migrate a Soul Charger. Receta acordada: `bSpawnHandRig=true`, `bShowControllers=false`, y en Surrounding llamar `ShowControllers(true)` + `EnableDraw(true)`.
- ⬜ Medir fill-rate en device: el trazo es translúcido con WPO, y Soul Charger es fill-rate bound.
- ⬜ Commitear el tracker en el repo.

Ver [[dibujo-nc-trampas-material-y-plantilla]] para las cuatro trampas que costaron la mayor parte de la jornada.
