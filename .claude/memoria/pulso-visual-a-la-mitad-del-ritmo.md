---
name: pulso-visual-a-la-mitad-del-ritmo
description: "Regla de la obra para lo que late con el corazón: UN solo pulso suave (y un solo empuje), nunca doble. 🔄 2026-09-30: el pulso visual ya NO va a la mitad, va con CADA sonido del latido (BeatDivider 1)"
metadata:
  node_type: memory
  type: project
  originSessionId: c446011a-16db-437f-98d9-ae5398d95d85
  modified: 2026-09-30T04:04:02.572Z
---

🔄 **Cambio del 2026-09-30 (Beltrán, audio de las 04:30, vía Narrativa):** la ameba central *"tira el pulso al océano uno por medio… tiene que ir con cada sonido"*. **El pulso visual sale con CADA latido que suena**: `BP_HeartScape_SC.BeatDivider` = 1. La regla vieja de ir "a la mitad del ritmo cardíaco" (2026-09-27, `BeatDivider` 2) quedó **superada**. Si alguna vez se quisiera volver a dividir, se divide en UN solo lugar (la membrana), nunca en el manager y en la membrana a la vez.

**Lo que sigue vigente:** cada latido visual es **UN solo pulso suave** (y, si hay movimiento, **un solo empuje**). Nada de "lub-dub" doble ni de ataques rápidos. Palabras de Beltrán, 2026-09-27: *"un solo pulso, no doble… un solo push"*, *"con un poco de filtro, que no cambie de un microsegundo a otro"*.

**Why:** la obra es contemplativa. Con doble golpe o con saltos de un cuadro el latido se lee como un "chispazo" nervioso. Y si el pulso visual no coincide con el sonido, se lee como un error, no como calma.

**How to apply:**
- La división (si la hay) va en el **actor**, no en el shader, con antirrebote (< 0,3 s se descarta).
- El demo del actor (`bDemo`) mete latidos propios sin sonido: en una etapa conectada al manager tiene que estar en **false**.
- Curva probada: `g(x) = x²·e^(2(1−x))`, con `x = t/τ`. τ ≈ 0,45 s para el tamaño y ≈ 0,5 s para un empuje. Se suman el latido actual y los 2 anteriores para que nada salte al latir.
- Implementación de referencia: `BP_HeartScape_SC.OnHeartBeat` + preludio de `scripts/hlsl/HeartHeightVS.hlsl` (ver su tracker).

Relacionado: [[estado-2026-09-27-membrana-del-latido]] · [[chispazo-de-un-cuadro-es-orden-de-escritura]]
