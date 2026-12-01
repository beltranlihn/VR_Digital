---
name: input-vr-receta
description: En Soul Charger el trigger SOLO funciona con IA_Shoot_Right/Left del XRFramework — inventar una IA propia no dispara nunca
metadata: 
  node_type: memory
  type: project
  originSessionId: 762af0de-ebc6-4dc0-be4b-a2749a94a879
  modified: 2026-08-03T15:20:26.275Z
---

🔴 **Para el trigger en Soul Charger, usar SIEMPRE `/Game/XRFramework/Input/Actions/IA_Shoot_{Right,Left}`.** Es la única acción que se entrega de verdad, y **la recibe un actor suelto del nivel** sin nada especial. Patrón probado en visor (`BP_BrushTool` de Movement): `Triggered` → prende un bool, `Completed` → lo apaga, y el Tick actúa mientras el bool esté prendido. ⚠ `Triggered` dispara **cada frame**, así que el handler tiene que ser idempotente.

**Inventar una IA/IMC propios NO funciona.** Probado el 2026-08-03 en Touch con `IA_Attract_*` + `IMC_Touch`: contexto registrado (`HasMappingContext`=true), acciones resueltas, `EnableInput` correcto, `DefaultInputComponentClass` correcto — **y el evento no disparó nunca**. Horas perdidas.

⚠ **No diagnostiques mirando los `Mappings` de los IMC:** `IMC_Default` e `IMC_Weapon_*` leen **vacíos** acá y también en el proyecto original donde todo anda. Las teclas llegan por los default mapping contexts de UE 5.6+ (config, no asset).

Detalle vivo en el repo: `.claude/skills/unreal-vr/references/assets-existentes.md`. Ver [[soul-charger-declarado-no-aplicado]].
