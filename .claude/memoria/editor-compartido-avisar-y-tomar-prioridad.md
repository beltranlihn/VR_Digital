---
name: editor-compartido-avisar-y-tomar-prioridad
description: "El editor de Unreal es UNO para todas las sesiones: la cola la lleva Narrativa (desde 2026-09-29); se pide el turno a Narrativa y se le avisa al soltarlo"
metadata:
  type: feedback
---
Beltrán (2026-09-28): *"Si tú vas a trabajar en el level, toma prioridad y avísale a los otros agentes que lo vas a estar usando antes de soltarlo."*
Actualización 2026-09-29 (Beltrán, vía Secuencer: *"avísale al agente director para que no nos enredemos"*): en poco rato pidieron prioridad seis sesiones, dos casi juntas sobre la misma paleta, y el editor se colgó (19:31). Desde entonces **la cola del editor la lleva Narrativa**.

**Why:** varias sesiones comparten el MISMO editor; una carga de nivel, un PIE o un guardado de otra sesión en medio de una tanda rompe trabajo o deja niveles sucios.

**How to apply:**
1. **Pedir el turno a Narrativa** (SendMessage a "Narrativa y guion actualizado"): qué nivel, qué assets, cuánto tiempo aproximado. No tomar el editor sin su OK.
2. **Pedido directo de Beltrán:** igual se avisa a Narrativa primero; Narrativa lo pone adelante y le pide al que tiene el editor que guarde (rutas explícitas) y suelte.
3. **Al soltar:** avisar a Narrativa qué nivel queda abierto, guardado y sin PIE. Narrativa le pasa el turno al siguiente.
4. Si algo quedó sin guardar al pasar el turno, se pregunta a su dueño; nunca se descarta.

**Para que no se cuelgue (crash del 2026-09-29 19:30):** fue `MaterialInstanceTools.set_parent` sobre un MI con una MID viva, justo después de un `recompile` (assert `UniformExpressionCache ... GetRenderingThreadShaderMap`).
5. Antes de cambiar el padre o recompilar un material que usa una MID viva: sin PIE, guardar con rutas explícitas, y hacerlo sin actores del nivel que lo usen (o en un nivel vacío).
6. Una llamada MCP a la vez; nunca `recompile` + `set_parent` seguidos sobre lo mismo.
7. **Un solo UnrealEditor abierto.** Si se cae, lo reabre SOLO el que tiene el turno, y avisa a Narrativa antes de seguir. (Tras ese crash quedaron dos abiertos: uno trabado en "Unable to Check Out From Revision Control!" y otro con el MCP en el puerto 8000.)

Relacionado: [[narrativa-orquestador-manda]] · [[no-tocar-el-world-sin-permiso]] · [[script-que-falla-borra-el-nivel]].
