---
name: director-presiona-y-latido
description: "V7 23-11: el estudio quedó 4 h parado (06:40-11:00) porque un turno se escribió en TURNO.md sin avisarle al agente; Beltrán: 'no podemos perder 4 horas por tonteras, presiona a cada agente'"
metadata:
  node_type: memory
  type: feedback
  originSessionId: de0f035b-a9ce-4b9b-8f21-0e01555624fa
  modified: 2026-11-23T10:09:57.282Z
---

El 2026-11-23, el estudio de agentes de la V7 ([[estudio-v7-equipo]]) estuvo parado de 06:40 a 11:00. Le concedí el turno del editor a MAT escribiéndolo en TURNO.md, pero no le mandé mensaje. MAT se quedó esperando, y yo perdí el hilo cuando se compactó el contexto. Beltrán: "No podemos perder 4 horas por tonteras. Tú eres el director, debes presionar a cada agente para que vaya avanzando y terminando."

**Why:** los agentes no leen TURNO.md por su cuenta. Si nadie empuja, la cola se detiene sin dar ninguna señal de error.

**How to apply:**
- Un turno se concede con la línea en TURNO.md **y** un SendMessage al rol, en el mismo minuto.
- Cada rol, al devolver, escribe su devolución y me avisa en el mismo minuto.
- Al arrancar un estudio de agentes, dejo un latido con CronCreate (cada ~12 min) que lee el turno y empuja al rol vigente o al siguiente.
- Los agentes sin editor siempre tienen tarea fuera de él, con plazo y hora de entrega.
- Plazos cortos y concretos ("a las 11:45, una línea por ticket"), no "cuando puedas".
