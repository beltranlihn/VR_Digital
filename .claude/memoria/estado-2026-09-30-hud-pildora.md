---
name: estado-2026-09-30-hud-pildora
description: "HUD nuevo aprobado por Beltrán: píldora 5:1 (marco + base translúcida + marco del EEG), ameba que late a la izq., EEG al centro, anillo con el alma a la der.; encargado a Mesh 3D"
metadata:
  node_type: memory
  type: project
  originSessionId: 4e6c96c4-8fb5-4b5e-a4f1-3786731604db
  modified: 2026-09-30T02:11:29.750Z
---

Decidido con Beltrán el 2026-09-30, mirando bocetos (el último, "v4", en el chat de Narrativa):
- Un solo CONTENEDOR ("así flotando no me tinca"): píldora horizontal ~5:1, **marco** de la familia + **base translúcida** + **segundo marco para el EEG**.
- Izquierda: **ameba que late** (rosada, se infla con WPO a la mitad del ritmo). Centro: **EEG alto**, "que se note la ondulación". Derecha: **anillo SM_ChargeRing_SC con el alma** (celeste).
- ❌ Descartado: la luz del latido viajando por el gráfico hasta el alma ("la onda ya se mueve por el EEG; con que pulse está bien").
- El EEG **NO se rehace**: es el `OnPaint`/`DrawLines` del widget de `BP_SoulHUD_SC` alimentado por OSC (`StepGraph`, 8 Hz, 48 muestras). La píldora deja una **ventana 4:1 vacía** (como `GraphArea` 320×80) donde se monta el widget achicado; la barra de carga y el punto blanco salen.
- Medidas encargadas: 25 × 5 × 1,2 cm, a 55 cm, ~30° bajo el horizonte; ventana EEG ~12 × 3 cm; nido del anillo Ø ext. ~4,5 cm; ameba ~3,5 cm (hasta 1,2×).
- 🔴 **El pulso es una HERMANA de tu alma** (Beltrán, 09-30, reemplaza a la ameba rosada): misma malla y material que la ameba del alma, más grande (~30 mm) y latiendo a la izquierda; se ancla cuando el alma llega al HUD por primera vez. `SM_HUDPulse_SC` queda sin uso.
- Cargas: el alma se TELETRANSPORTA (aviso con temblor + háptico → pum → silencio → pum girando con la aparición del anillo), el borde del HUD se enciende dando la vuelta antes de soltarla, halo del color de la etapa por FUERA del anillo, sin la luz que viajaba. Aprobado en la web v35.
- Encargo enviado a **Mesh 3D** (SM_HUDFrame_SC, SM_HUDGlass_SC, SM_HUDPulse_SC; Blender primero, render para aprobar, GLB para el prototipo web). - ✅ Mesh 3D entregó v1 (256 × 56 × 12 mm, ficha `blender-3d/assets/hud.md`, GLB en `modelos/SM_HUD_SC.glb`); ✅ montado en el prototipo web v29 (`installHud` en world.js, `HUD_RING_S` 0,115). Falta: OK de Beltrán al render, materiales + widget del EEG en Unreal.

- ✅ Unreal (09-30, `Test_Hall`): `BP_SoulHUD3D_SC` con perillas HudScale/HudCurve/FrameOpacity/GlassOpacity, entrada de Mesh 3D a los 3 s (`SyncEntrance`), y `BP_ChargeTest_SC` + `ChargeTarget` (carga a los 9,5 s, ChargeTime 4). Probado en PIE; ⬜ visor. Sonidos placeholder; el halo casi no se ve con el óculo claro del Hall; el borde es destello entero, no la vuelta.

Ver [[ojo-con-tanto-agente]] (así se iteró: dibujos directos, no workflow) y [[prototipo-web-sigue-a-unreal]].
