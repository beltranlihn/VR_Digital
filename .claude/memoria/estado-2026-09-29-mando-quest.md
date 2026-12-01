---
name: estado-2026-09-29-mando-quest
description: "Mando de la obra (Touch Plus sin botones, cuerpo negro/tapa gris-blanca, gatillo móvil): forma APROBADA, FBX listos, falta Unreal (material, BP_QuestCtrl_SC, prueba) e integración a rigs"
metadata:
  node_type: memory
  type: project
  originSessionId: 72beca7e-73b3-47b5-8cd9-7c914adbd15d
  modified: 2026-09-29T21:00:41.358Z
---

2026-09-29, sesión "Mesh 3D". Beltrán aprobó la forma (*"Fff ahí sí. Se ve hermoso"*).

**Hecho:**
- La forma es una superficie de subdivisión calculada sobre el Touch Plus oficial: desvío 0,02 mm, izquierdo = espejo (mediana 0,18 mm contra el izquierdo oficial).
- FBX en `VR_Test/Saved/ClaudeScripts/QuestController/`: `SM_QuestCtrl_{Body,Trigger}_{R,L}_SC.fbx` y `QuestCtrl_SC.blend`.
- Tamaño: cuerpo 15,3k tris, gatillo 2,4k.
- Tapa por `UV1.x` (mm sobre la línea de la tapa). Gatillo con origen en su bisagra; eje y sentido en `qc_trigger_hinge.json`.
- HLSL del material: `unreal-vr/scripts/hlsl/QuestCtrlShadePS.hlsl`.
- Receta completa: `blender-3d/assets/quest-controller.md`.
- Narrativa ya lo integra en el prototipo web desde el `.blend`.

**En Unreal (hecho, mismo día):** `/Game/SoulCharger/Mechanics/QuestController/` con 4 mallas, `M_QuestCtrl_SC` + 2 MI, `BP_QuestCtrl_SC` y `Test_QuestCtrl`. Verificado con capturas en un nivel sin luces. **PressSign −1**. Drawing lo integra al dibujo.

**Sensor de respiración y latido** (`SM_BioSensor_SC`, reemplaza al mando en esas etapas):
- **APROBADO** v6 (2026-09-30, "Super").
- Forma del boceto de Beltrán: borde, cinta de luz en hendidura, loma y botón salientes con un círculo de luz en la punta; atrás, media esfera grafito con un aro de luz en hendidura.
- Tamaño: Ø 19 cm.
- Aros animados: nacen y se desvanecen en ciclo, se juntan al alejarse.
- Receta en `blender-3d/assets/bio-sensor.md`.
- Turno de editor pedido a Narrativa (después de Drawing). Plan: carpeta `BioSensor/`, MIs sobre los maestros de la paleta, `M_BioSensorWaves_SC` (HLSL v2), `BP_BioSensor_SC` visual y `Test_BioSensor`.

**Timbre y SAVE MELODY (2026-09-30), misma familia que el sensor:**
- Timbre: `blender-3d/assets/bell.md`, v3 enviada (slider transparente, aro sube al apretar).
- SAVE MELODY: `blender-3d/assets/save-melody.md`, v2 enviada.
  - 15 × 6 cm; el texto se enciende con el hover; el slider da la vuelta al perímetro (pedido explícito).
  - Pregunta abierta: al completar, ¿SAVED o solo destello?

**Aparición "luz primero" (2026-09-30), APROBADA:** paleta, timbre, SAVE, sensor y anillo.
- El anillo va sin trazo: Beltrán dijo que no tiene aro de luz.
- Receta en `blender-3d/assets/aparicion-luz.md`; scripts `anim_luz_objects.py` y `anim_palette_luz.py`.
- El sensor ahora son dos mallas: `SM_BioSensor_Button_SC` separado del cuerpo.
- Beltrán pidió "luego mándalos a Unreal": turno de editor pedido a Narrativa (después de Drawing).

**HUD 3D v1 (encargo de Narrativa):** `assets/hud.md`, render enviado; falta el OK y no se importa todavía.

**Pendiente:**
1. Importar el sensor (aprobado, "Super"), después el timbre y el SAVE MELODY cuando tengan OK (material por partes + luz + BP pasivo). Pasarle a Narrativa los `.blend` aprobados.
2. Color del gatillo apretado (Beltrán).
3. Visor.
4. **No tocar los rigs** (`BP_ControllerRig`, `BP_BreathRig_SC`, `BP_SeqRig_SC`, `BP_TBDirector_NC`) sin pedido. Para integrarlo: mismo marco que `/Game/NeuralCanvas/Mesh/Controller`. Los rigs con `/Game/ControllerR|L` usan otro marco.
5. Commit: solo si Beltrán lo pide.

Relacionado: [[forma-organica-primero-despues-el-vacio]] · [[editor-compartido-avisar-y-tomar-prioridad]] · [[prototipo-web-sigue-a-unreal]]
