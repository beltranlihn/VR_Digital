---
name: movimiento-frenada-fisica-no-exponencial
description: "Para movimientos que llegan a un punto, Beltran quiere frenada fisica (v ~ sqrt(distancia)) que termina, nunca un cap exponencial asintotico"
metadata: 
  node_type: memory
  type: feedback
  originSessionId: 80758b37-668a-4c25-9ef4-a17da5065d94
  modified: 2026-08-25T16:29:23.844Z
---

Al disenar una "llegada suave" de cualquier movimiento (el ascensor de Recognizing, y en general): **un cap exponencial (`v = restante/tau`) se siente como no llegar nunca** — Beltran lo rechazo en visor: *"el tiempo cuando estoy cada vez mas cerca se hace eterno"*. El perfil correcto es la **frenada fisica: `v = K*sqrt(restante)`** (desaceleracion constante, tiempo de llegada finito) mas un piso de velocidad generoso (~35 cm/s, no 5) que cierre el ultimo tramo en ~1 s.

**Why:** dos iteraciones de visor en el mismo dia; la exponencial parecia razonable en el papel y fallo en el cuerpo.
**How to apply:** ante cualquier interpolacion de llegada (movimiento, escala, luz) que el usuario va a SENTIR en el tiempo, elegir el perfil que termina; dejar la pendiente como knob de instancia. Ejemplo vivo: `ElvStep` en [[estado-2026-08-25-recognizing]].
