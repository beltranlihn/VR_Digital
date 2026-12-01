---
name: estado-2026-09-29-hall-portal
description: "Hall de entrada (pabellón-portal circular con óculo y 2 puertas de vidrio esmerilado en bolsillo negro): modelado headless, luz horneada en UV, nivel Test_Hall en Mechanics/Hall; explorando estética con Beltrán; sin visor ni commit"
metadata:
  node_type: memory
  type: project
  originSessionId: 72beca7e-73b3-47b5-8cd9-7c914adbd15d
  modified: 2026-09-29T12:34:46.514Z
---

**2026-09-29 — sesión "Mesh 3D".** Beltrán pasó planos (Escritorio: Planta/Corte/Elevacionl/Puerta.pdf) y refes de ChatGPT; pidió modelarlo en Blender, llevarlo a un nivel nuevo y "explorar la estética".

- Hecho: `/Game/SoulCharger/Mechanics/Hall/` → `SM_HallShell_SC` (+pieles negras), `SM_HallDoorLeaf_R/L_SC` (pivote en el eje, abrir = girar Z), materiales Interior (luz horneada en UV2/UV3 + granito procedural), Exterior negro, Glass (DepthFade), Sky; nivel **`Test_Hall`** (GameMode BP_XRGameMode, BP_LightShaft_SC como haz del óculo). Todo guardado. **Sin commitear, sin visor.**
- Fuente: `blender-3d/scripts/gen_hall_portal.py` + `render_hall.py` + `bake_export_hall.py`; tracker `blender-3d/assets/hall-portal.md`.
- Correcciones de Beltrán que definen el diseño: puerta = **círculo completo** (no cortado por el piso); afuera **negro**; las hojas **no se ven** al abrir → **piel negra con agujero** (idea suya).
- Tomé el editor con aviso a Breath/Secuencer/Drawing/Mind/Heart/Narrativa (Mind pidió no tocar Test_Fluid/BP_FluidMedium_SC/BP_LovingCell_SC). **Al terminar: avisarles que lo suelto.**

- Rondas 2-3 (misma tarde): hendiduras en placas (shader), 5 baldosas de etapa (`SM_HallTiles_SC`), marco de luz exterior, vidrio cálido desde adentro, polvo `NS_HallDust_SC`, haz en cono, cielo de una cara, y **encendido `BP_HallLights_SC` + `MPC_Hall_SC`** (`LightsOn/Off`, `DoorColor` para la transición de etapa). Beltrán: "se ve súper bien". Detalle en el tracker.

**Why:** es la arquitectura del hall de entrada de la obra (guion V4).
**How to apply:** leer el tracker antes de retocar; reimportar = borrar asset + import + reasignar al actor `StaticMeshActor_1` de Test_Hall. Ver [[idea-frosted-glass-quest]], [[estado-2026-09-27-anillo-carga]], [[editor-compartido-avisar-y-tomar-prioridad]].
