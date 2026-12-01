---
name: idea-frosted-glass-quest
description: "IDEA guardada (2026-09-29): cómo hacer vidrio esmerilado en Quest sin blur de pantalla — lechosidad por profundidad + fondo desenfocado analítico/cubemap + grano/Fresnel; para las puertas circulares del espacio-portal"
metadata:
  node_type: memory
  type: project
  originSessionId: 72beca7e-73b3-47b5-8cd9-7c914adbd15d
  modified: 2026-09-29T10:50:55.009Z
---

Beltrán pidió investigar un material frosted glass que corra en Quest y **guardarlo como idea** para el modelo del espacio circular con dos puertas corredizas de vidrio esmerilado (planos en el Escritorio: Planta/Corte/Elevacionl/Puerta.pdf).

Conclusión de la investigación:
- ❌ Blur real de la escena: el proyecto tiene `r.MobileHDR=False` (sin copia de SceneColor para translúcidos; la distorsión móvil no afecta translúcidos), y un blur de 9-16 muestras por ojo mata el presupuesto fill-rate. SceneCapture + blur = otro render por cuadro. Descartado.
- ✅ La receta propuesta, un solo material translúcido unlit:
  1. **Lechosidad por profundidad** (DepthFade / SceneDepth, ya probado en `M_FogVeil_SC`/`M_CloudPlane_SC`): lo pegado al vidrio nítido, lo lejano se funde en leche. Sirve con objetos que se mueven.
  2. **Fondo desenfocado analítico** (el entorno es procedural: evaluar una versión de baja frecuencia en la dirección refractada) **o cubemap capturado leído en mip alto**.
  3. Grano con dither estático (no titila con MSAA), Fresnel que blanquea bordes, tinte lechoso, normal con ruido.

**Why:** Beltrán respondió "Perfecto. Guárdalo como idea porque crearemos un modelo".
**How to apply:** al modelar el espacio-portal (o cualquier vidrio de la obra), partir de esta receta; mantener la superficie translúcida ajustada a la silueta (costo = overdraw). Ver [[estado-2026-09-27-anillo-carga]] para el flujo Blender headless → Unreal.
