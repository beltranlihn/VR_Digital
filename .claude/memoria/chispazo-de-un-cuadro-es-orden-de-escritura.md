---
name: chispazo-de-un-cuadro-es-orden-de-escritura
description: "Si Beltrán ve que algo 'cambia de un frame a otro y vuelve' y en el viewport se ve bien, buscar un cuadro doble por parámetros escritos en distinto orden; simular el modo vivo cuadro a cuadro antes de retocar curvas"
metadata:
  node_type: memory
  type: feedback
  originSessionId: c446011a-16db-437f-98d9-ae5398d95d85
  modified: 2026-09-27T21:27:23.420Z
---

**Síntoma → causa (2026-09-27, membrana del latido v5):** Beltrán en visor: *"la ameba central pulsa rapidísimo, como si cambiara de tamaño de un frame a otro y volviera… un chispazo"*. Yo lo había leído como "la curva es muy rápida" y había retocado envolventes. La causa principal era otra: **un cuadro doble**. `StepField` empujaba `Beat` (latido viejo) y después `TriggerHeartbeat` escribía `PrevBeat` = ese mismo latido viejo, en el mismo cuadro → durante 1 cuadro el shader contaba dos veces el latido anterior (+1,3 cm de radio, +3,6 cm de altura, y vuelta). **El viewport del editor no lo mostraba** (el preview usa un solo reloj). Lo encontró una simulación Python del modo vivo a 72 fps, no la lectura del código.

**Why:** "de un frame a otro y vuelve" describe literalmente un pico de UN cuadro, y eso casi nunca es la forma de una curva: es un estado inconsistente durante un cuadro (dos escritores, orden de Tick, un parámetro que llega un cuadro tarde). Retocar la curva no lo arregla y hace perder un viaje al visor.

**How to apply:**
- Ante "de un frame a otro", "chispazo", "parpadeo que vuelve": primero buscar **parámetros que describen el mismo instante y que escriben funciones distintas** (o actores distintos con su propio Tick). Regla: los escribe UNA función, en el mismo cuadro, juntos (idealmente un solo `float4`). Gotcha 465.
- Si el editor se ve bien y el visor no, sospechar de lo que solo existe en modo vivo (`Live = 1`, BeginPlay, orden de Tick) y **simular cuadro a cuadro el modo vivo** (con jitter de DT) antes de tocar nada. Un workflow de 3 auditores con simulación encontró en ~20 min 5 causas que yo no había visto (también los glitches de las esferas).
- Verificar el arreglo en **PIE**, no en el viewport.

Relacionado: [[verificar-estado-estable-no-spawn]] · [[medir-a-la-segunda-hipotesis]] · [[pulso-visual-a-la-mitad-del-ritmo]] · [[estado-2026-09-27-membrana-del-latido]]
