---
name: revisar-siempre-contra-tiltbrush
description: "Beltran pidio explicitamente revisar cada pincel contra la fuente de Tilt Brush antes de tocarlo; es la contra-medida a mi falla recurrente de inventar"
metadata:
  type: feedback
---

Beltran, 2026-09-26, textual: **"Procura revisar siempre desde lo que tiene tiltbrush"**.

**Por que:** es la tercera vez que una invencion mia causa un bug en el visor (el troceado
del trazo, el gate de presion, el `0.5` colado en el empuje del petalo). El repo de Open Brush
esta clonado local y tiene TODO: descriptores `.asset`, prefabs, shaders `.hlsl`/`.shadergraph`
y las 72 texturas. No hay excusa para deducir un valor que se puede leer.

**Como aplicarlo** — ante cualquier sintoma de un pincel, antes de tocar nada:
1. `Brushes/Basic/<Pincel>/<Pincel>.asset` → tamanos, rangos de presion, opacidad, TileRate.
2. Su `m_BrushPrefab` → **que generador usa** (TubeBrush, QuadStripBrushStretchUV,
   FlatGeometryBrush...). Un pincel con el generador equivocado no se arregla con numeros.
3. Su `m_Material` → en `ob-tools/Runtime/Shaders/<familia>/`. **La carpeta dice el modelo de
   iluminacion**: `1_UnlitCommon`, `2_UnlitSpecials`, `4_DiffuseSpecials` (= LIT), `6_StandardSpecials`.
4. El `.shader`/`.hlsl` → la formula literal y el **blend mode**.

**Y la trampa que aparecio haciendolo:** una constante suya puede vivir en un espacio numerico
que nosotros no tenemos. `Gain 180` era fiel (`2*exp(0.45*10)`) pero es HDR con bloom; con
`r.MobileHDR=False` clipea todo a blanco. Fiel al valor != fiel al resultado.
Relacionado: [[open-brush-repo-local-y-hallazgos]], [[estado-2026-09-26-rig-autoinstalable]],
[[sonda-de-ejecucion-no-es-sonda-de-efecto]].
