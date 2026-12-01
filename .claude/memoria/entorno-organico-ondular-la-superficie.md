---
name: entorno-organico-ondular-la-superficie
description: "Criterio de Beltrán (2026-09-07) al rechazar el campo de fur: un entorno orgánico se logra ondulando LA SUPERFICIE, no poblando un plano con elementos curvados; y la gradiente de color tiene que salir del mismo noise que deforma"
metadata: 
  node_type: memory
  type: feedback
  originSessionId: f48255ee-2562-4720-b374-0cd23d4fd6a8
  modified: 2026-09-07T13:25:00.220Z
---

Textual, rechazando el campo de fur después de varias pasadas: *"No me gusta nada como está. **Se ve una superficie plana con meshes curvados.** La idea es armar algo super orgánico, como la textura del océano que hicimos, pero que en vez de un plano sea de fur. Movimiento suave, generativo, con la gradiente asociada al noise."* Lo dibujó: a la izquierda ✗ una **línea recta** con pelos iguales; a la derecha ✓ una **línea ondulada** con mechones de alturas y direcciones distintas.

**Why:** yo había puesto toda la inteligencia en los elementos (curvatura, color y altura por hebra, todo por noise) sobre un **disco plano en z = 0**. Por buenos que fueran los pelos, la silueta seguía siendo una recta y el ojo lee "plano con cosas encima". El órgano que faltaba era el **terreno**.

**How to apply — el orden correcto para cualquier entorno orgánico:**
1. **Primero el relieve.** La superficie que sostiene todo se desplaza con el noise. Sin eso, ningún detalle por elemento lo salva.
2. **Después el elemento**, plantado sobre ese relieve (y agrupado: la altura de los mechones sale del mismo campo, no de random puro — si no, no hay mata, hay alfombra).
3. **Un solo campo para todo.** El mismo noise manda relieve + dirección de peinado + gradiente de color. Truco que hace que calce solo: si el peinado es `curl(Φ)`, entonces **las líneas de flujo SON las curvas de nivel de Φ**, así que colorear por Φ pinta las bandas exactamente a lo largo del peinado. Si el color y el relieve usan campos distintos (o uno deriva con el tiempo y el otro no), se despegan y se nota.

📌 **La referencia interna es el océano**: `M_CloudPlane_SC` / `BP_CloudPlane_SC`. Su tracker guarda la lección hermana: **la altura lleva su propio ruido analítico aparte** (`Noise` GradientALU, `HeightNoiseScale` propio) — reusar el ruido de textura del color en el WPO produce **terrazas y placas**. Ante "quiero algo orgánico como X", **leer primero cómo está hecho X**.

Ver [[estado-2026-09-07-metaball-y-fur]] y [[beltran-autora-mirando]].
