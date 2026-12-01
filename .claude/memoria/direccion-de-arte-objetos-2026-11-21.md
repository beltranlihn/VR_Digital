---
name: direccion-de-arte-objetos-2026-11-21
description: "2026-11-21: crisis de arte de Beltrán; lo 3D se siente mesh genérico de VR; todo objeto debe ir por la vía de Alma (mate, azul claro, wellness, producto high end); refs Six N. Five + Above&Below Quantum Lens; primero los sensores (BioStones)"
metadata:
  node_type: memory
  type: project
  originSessionId: 13762307-9df3-421c-8a78-38782b479a3a
  modified: 2026-11-21T22:05:57.514Z
---

Beltrán (2026-11-21) siente que **lo que sí es elegante** es esto:
- Alma con su shader mate azul claro;
- el metaball de Breath;
- el mar de Heart.

**Lo que no lo es** (se siente "mesh genérico de videojuego VR"):
- el centro del Hall;
- el anillo;
- cómo se presentan las etapas en la instrucción del Hall;
- los mandos y sensores (los de Breath y Heart, "muy perkin").

Quiere ir **todo por la vía de Alma**: minimal, wellness, mate blanquecino o azul claro, geometría orgánica con detalles finos de **producto high end** ("ensamblado casi por Apple"), optimizado para Quest.

Referencias que dio (las dos leídas el 11-21):
- **Six N. Five** (sixnfive.com, Ezequiel Pini): piedra y cerámica mate, monolitos sobre plintos, luz suave, pasteles.
- **Studio Above&Below, Quantum Lens**: objetos que flotan sobre una membrana con ondas, degradé de azul cobalto a blanco lavanda, disco de luz detrás (muy Turrell).

Primer paso: los sensores, en Blender (tracker `blender-3d/assets/bio-stones.md`). Cuatro vueltas el 11-21:
- v1: corazón figurativo → rechazada;
- v2: piedra lisa → "parece un mouse de Apple; desde arriba es blanco y liso";
- v3: disco con tapa → muy cerca del "sombrero";
- **v4 "piedra en capas" APROBADA** ("se ve bastante bien"): un solo guijarro, juntas inclinadas como estratos (agarre azul grisáceo / cuerpo blanco / contacto azul pálido), cinta de luz en la hendidura del agarre, centro saliente. Le sumó **ondas de energía** suaves que salen de la cara de contacto: anillos con la forma de la lente, sin pulso.
- Próximo paso con él: llevarla a Quest y Unreal (malla baja + normal map, `matte.js`).

**Why:** él decide mirando ([[beltran-autora-mirando]]). La vara ahora es Alma: un objeto que no llegue a ese nivel desentona.
**How to apply:** cada objeto 3D que se rehaga va con el lenguaje de los sensores aprobados:
- piedra mate + base que flota + luz de Alma;
- material = modelo mate de Alma (`matte.js`).

Pendientes de la misma lista, en este orden si él no dice otro: centro del Hall, anillo, presentación de etapas, mandos. Para presentar las etapas sirve la membrana con ondas de Quantum Lens. Relacionado: [[alma-lab-webgpu]].
