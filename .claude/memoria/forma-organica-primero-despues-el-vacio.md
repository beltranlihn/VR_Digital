---
name: forma-organica-primero-despues-el-vacio
description: "Modelado de objetos de la obra: primero la forma orgánica completa y lisa, después los vacíos para botones; nunca partir de una malla con agujeros y taparlos"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 72beca7e-73b3-47b5-8cd9-7c914adbd15d
  modified: 2026-09-29T21:00:32.993Z
---

Beltrán, 2026-09-29, tras 3 intentos fallidos con el mando de Quest (remallar el oficial, SDF a mano, fundir sus paneles): *"Meta lo construyó, la forma quedó súper orgánica, y después le agregaron botones. Nosotros estábamos haciendo lo contrario, tratar de tapar un hoyo. Es mejor crear una forma que se vea muy orgánica y después se le hace un vacío para el botón. La forma es lo que a la vista hace que se sienta bien."* También pidió un "approach muy claro" antes de modelar, y que la forma se CALCULE con datos (planos, modelos, medidas), no a ojo.

**Why:** tapar agujeros o fundir piezas de un modelo ajeno siempre dejó juntas, escalones y parches visibles. La SDF con primitivas adivinadas no se parecía ("un primo feo"). Lo que funcionó: superficie de subdivisión cuyos puntos de control se calculan ajustándolos a las medidas del modelo oficial.

**How to apply:**
- Ante un objeto "como el de X": primero una superficie lisa ajustada a los datos de referencia, excluyendo botones, juntas y bordes de pieza. Después, recién ahí, los vacíos y las piezas móviles.
- Proponer el método en 3-4 líneas antes de ejecutar, con una verificación numérica (desvío en mm) y siluetas.
- Receta en `blender-3d/assets/quest-controller.md` y gotcha §29.

Relacionado: [[estado-2026-09-29-mando-quest]] · [[referencias-externas-se-leen]]
