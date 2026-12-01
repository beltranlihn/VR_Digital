---
name: paso-a-unreal-manual-con-boton
description: "Regla de Beltrán (10-02): el editor web nunca pasa nada a Unreal solo; con el botón Send to Unreal, revisión y vuelta atrás"
metadata:
  type: feedback
---

"El paso a Unreal no debe ser automático. Debe ser con un botón, por si rompo algo para que no se muera" (Beltrán, 2026-10-02, sobre Veation VR Studio).

**Why:** un cambio de tiempos mal puesto puede romper la obra en el APK. Tiene que haber un momento consciente para mandarlo y una salida si sale mal.

**How to apply:**
- Proponer = queda en espera en la partitura (`score.propuestas`). Solo el botón **Send to Unreal** escribe `obra/unreal/partitura_propuesta.json`, y antes pasa por una tarjeta que bloquea lo que rompería algo.
- Del lado Unreal, aplicar solo cuando se pide: respaldo antes, smoke después, y restaurar si falla (`estado: enviada → aplicando → aplicada | rechazada`).
- Esto vale para cualquier puente nuevo web → Unreal: nunca vigilar carpetas ni aplicar al guardar.

Relacionado: [[editor-obra-estado-2026-10-01]], [[editor-compartido-avisar-y-tomar-prioridad]].
