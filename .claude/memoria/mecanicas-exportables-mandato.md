---
name: mecanicas-exportables-mandato
description: "Mandato de Beltrán (2026-09-03): las mecánicas de Soul Charger (dibujo, respiración, latido) deben ser sistemas EXPORTABLES a otras experiencias y anclables a cualquier pawn; y la regla que salió de eso — una mecánica portable no es dueña del input"
metadata: 
  node_type: memory
  type: feedback
  originSessionId: 23cf0f4c-da35-4ef8-ac4d-63ee9a9afc07
  modified: 2026-09-04T20:20:40.208Z
---

Pedido explícito de Beltrán, textual: *"La idea de las mecánicas de cada etapa de Soul Charger es que las podamos utilizar en futuras experiencias. Debemos tener muy claro cómo traspasarlas. Es simple: sistema de dibujo anclable a distintos pawn y experiencia. Sistema de breath, lo mismo. Sistema de heart, lo mismo. Si no logramos armar sistemas que sean exportables, es trabajo perdido el del último mes."*

**Why:** salió después de una jornada entera (2026-09-03) intentando montar el dibujo de Surrounding en un nivel de prueba con otro pawn. **Ningún fallo fue de la mecánica**: `BP_DrawCanvas` no falló una sola vez. Todos los fallos fueron del *enchufe* — valores que no llegaron a las instancias, acciones de input mal elegidas, orden de `BeginPlay` vs. PlayerController, y un pin mal cableado en `EnableInput`. O sea: lo que no es portable hoy es el montaje, no el mecanismo.

**How to apply — el contrato de tres capas** (aplica igual a dibujo, respiración y latido):

1. **Motor**: recibe datos, produce el efecto. No sabe de manos, input ni etapas. `BP_DrawCanvas` ya es esto (solo necesita viajar con su material, sus MI y su MPC, y estar en transform identidad).
2. **Herramienta/driver**: filtro, calma, ciclo de vida, dueño del motor. ✅ **EXTRAÍDA el 2026-09-04 como `BPC_DrawTool`** (ActorComponent en `Stages/Movement/`) moviendo el código probado, no reescribiéndolo — **no volver a extraerla**. Para Breath y Heart la capa sigue enterrada en `BP_Sensor_Soul`. Ver [[estado-2026-09-04-mecanicas-portables]].
3. **Etapa**: práctica, metas, disolución, firma, avisos al director. **No debe viajar.**

🔴 **La regla dura, pagada con la jornada entera: una mecánica portable NUNCA es dueña del input.** Expone verbos (`Press()` / `Release()` / `SetTip(componente)`) y el que la hospeda decide con qué gatillo los llama. El input es lo más específico de cada experiencia: este proyecto tiene 9 IMC, dos bautizados con el nombre de una acción que no mapean, y las teclas XR no llegan al buffer clásico del PlayerController. Cero assets de input dentro del módulo.

🔴 Y **el módulo se inicializa tarde a propósito**: reintenta hasta tener lo que necesita en vez de asumir que el mundo ya está armado (el `BeginPlay` de un actor del nivel corre **antes** de que exista el PlayerController).

Ver [[estado-2026-09-03-rig-dibujo]] para el estado del banco de pruebas y el plan de 5 pasos.
