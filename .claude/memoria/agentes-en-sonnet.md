---
name: agentes-en-sonnet
description: "Modelo de los agentes: 10-07 Sonnet (sin tokens); desde 2026-10-20 noche Opus 5.5 con esfuerzo MEDIO (Beltrán corrigió el max)"
metadata:
  node_type: memory
  type: feedback
  originSessionId: c5fe4ce1-f688-4688-b3d0-60d97942b228
  modified: 2026-10-07T18:19:04.076Z
---

Cuando lance subagentes o un workflow, cada `agent()` lleva `model: 'sonnet'` (y el Agent tool, `model: "sonnet"`). Yo dirijo: diseño, armo los prompts, reviso los informes y decido; el trabajo pesado lo hacen ellos en Sonnet.

**Why:** Beltrán se queda sin tokens si los agentes heredan Opus. Lo pidió explícitamente el 2026-10-07, al relanzar el workflow 2 del editor web.

**How to apply:** antes de lanzar cualquier agente, poner el modelo explícito en Sonnet. Si un workflow ya está corriendo con otro modelo, detenerlo y relanzarlo con Sonnet. Si hay tarea a medias, restaurar primero el último punto de control. Relacionado: [[no-lanzar-agentes-en-paralelo]], [[ojo-con-tanto-agente]].

**Actualización 2026-10-20 (noche):** Beltrán: *"Se me acaban de reestablecer los créditos. Así que si mandas agentes puedes hacerlo en Opus 5.5 en max"*. Minutos después corrigió: *"Mándalos en Opus 5.5 en esfuerzo medio mejor"*. Mientras no diga lo contrario, los agentes van con `model: "opus"` y `effort: "medium"`. Si vuelve a avisar que se queda sin créditos, volver a Sonnet. Sigue valiendo no saturar el editor: un solo agente que toque Unreal a la vez (el editor es uno).

**2026-11-21 (Soul Charger V6):** el plan y el orquestador van con `model: "fable"` y `effort: "high"`; el desarrollo con `model: "opus"` y `effort: "high"`. Lo pidió Beltrán para esa tarea ([[soul-charger-v6-reconstruccion]]).
