---
name: botones-siempre-con-animacion
description: "Regla de Beltrán (09-30): toda interacción con un botón se anima (el timbre se hunde apretado, el gatillo del mando se aprieta)"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 4e6c96c4-8fb5-4b5e-a4f1-3786731604db
  modified: 2026-09-30T15:57:05.698Z
---

Cada vez que el usuario interactúa con un botón, **la interacción se ve**:
- el **timbre (bell) del Hall se hunde mientras está apretado** y vuelve al soltar;
- el **mando** (motion controller) muestra su **gatillo apretándose** con el valor real del trigger;
- lo mismo para SAVE, SHARE / DON'T SHARE y cualquier botón nuevo: hover, se hunde al presionar, confirma.

**Why:** en VR, un botón sin respuesta visual se siente roto aunque el evento haya llegado. El cuerpo del usuario tiene que ver que lo que hace mueve algo.

**How to apply:** ningún botón se da por terminado sin su animación de presión (tiempos por variables, ver [[tiempos-por-timeline-no-por-sonido]]). El gatillo del mando va en el modelo del mando de la obra ([[estado-2026-09-29-mando-quest]]).
