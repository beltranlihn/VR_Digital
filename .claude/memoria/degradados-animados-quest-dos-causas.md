---
name: degradados-animados-quest-dos-causas
description: "Las dos quejas de Beltrán sobre degradados animados en VR son problemas DISTINTOS — el movimiento cortado es fp16, el banding es la cuantización a 8 bits — y cada uno tiene su propia cura"
metadata: 
  node_type: memory
  type: project
  originSessionId: 349b4d49-7d90-4eb8-9ca9-3646ee5ab979
  modified: 2026-08-18T14:21:56.588Z
---

Beltrán arrastraba dos quejas de intentos previos con gradientes animados: *"en el packaging de VR no se ven tan bien"* y *"el movimiento se empieza a ver cortado a medida que avanza la experiencia"*. **Se ven parecido y son dos cosas sin relación.** Investigado el 2026-08-18 con fuentes; lo canónico está en el repo (`references/materials-vr.md`, sección "Degradados animados en Quest" + [[soul-charger-target-quest]]).

🔴 **El movimiento cortado es precisión, no diseño de la animación.** Los shaders móviles corren en **fp16**; `Time` acumula y llega un punto en que el avance entre cuadros es menor que el ulp. En Android se reporta **a los 3 minutos**. Cura: **`floatPrecisionMode = MFPM_Full_MaterialExpressionOnly`** + nodo `Time` con `period` acotado.

🔴 **El banding es la salida a 8 bits.** Cura: **dither** de ~1/255. Y ojo: **`DitherTemporalAA` no sirve en Quest** porque no hay TAA (queda MSAA) — hay que usar uno estático en espacio de pantalla.

💡 **El truco que vale la pena recordar:** frecuencias como **número entero de ciclos dentro del período** de `Time`, y **coprimas** (2/3/5). Enteros ⇒ el reinicio del período es invisible; coprimas ⇒ el patrón no se repite hasta el período completo. Movimiento que parece aleatorio, bucle sin costura, sin ruido y sin textura. Es la evolución del truco de [[alma-arquitectura]] (sumas de senos), ahora también a prueba de precisión.

**Why:** salió de construir `BP_TurrellPanel_SC` + `M_TurrellGradient` (`Core/Light/`), el banco de pruebas del vocabulario de James Turrell — luz que transforma la arquitectura **con un shader en vez de luces en tiempo real**, porque en Quest las luces dinámicas son caras. Tracker completo: `blueprints/BP_TurrellPanel_SC.md`.

**How to apply:** ante *"el degradado se ve mal en el visor"*, **primero preguntar cuál de los dos síntomas es** — se arreglan en lugares distintos y tocar la palanca equivocada no da ninguna señal. Y para cualquier emisivo brillante: **nunca sumar color, sólo interpolar**, más normalización por el canal máximo si hay que dejar subir el brillo sin perder el tono. Relacionado: [[soul-charger-declarado-no-aplicado]].
