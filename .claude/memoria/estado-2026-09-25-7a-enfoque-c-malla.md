---
name: estado-2026-09-25-7a-enfoque-c-malla
description: "Enfoque C arrancado en carpeta y assets NUEVOS: el tubo de gotas por desplazamiento de vertices ya tiene la forma de la cadena real, con biseccion del mismo smin. Falta el sombreado"
metadata:
  node_type: memory
  type: project
  originSessionId: 7da94bc3-eb24-4d52-87d3-8670b6f92aec
  modified: 2026-09-25T23:17:43.327Z
---

# Estado 2026-09-25 (7a): el enfoque C tiene FORMA

Continua [[estado-2026-09-25-6a-poda-a4-y-modo8]], que cerro con **`Steps` descartado con datos**
(ni a la mitad entra: 15,78 contra 13,90) → hay que cambiar de tecnica.

## El encuadre lo puso Beltran, y es el correcto
*"No quiero perder todo el trabajo realizado, asi que crearia un nuevo nivel y un nuevo blueprint
para probar la estetica"*. Carpeta nueva **`Content/SoulCharger/Core/AttractingC/`**, assets nuevos,
y lo existente **se coloca** para comparar sin modificarlo. La estacion actual funciona y esta
aprobada: si la de malla no gana, se toma la vieja tal como esta.
Plan completo: `docs/historia/PLAN-ENFOQUE-C-MALLA.md`.

## Lo construido
- **`SM_BlobTube_SC`** — el lienzo: tubo RECTO unitario, 96 anillos x 20 lados (2.037 verts),
  generado con Blender headless. Script **versionado en el repo**: `scripts/gen_blob_tube.py`
  (el del proxy se habia perdido en un scratchpad). 🔴 **A proposito no tiene forma propia**: asi la
  malla sirve para cualquier recorrido, hay UNA sola definicion de la forma (el material), y el
  espejado en Y del FBX deja de importar.
- **`M_BlobMesh_SC`** — unlit, translucido, una cara, `MFPM_Full_MaterialExpressionOnly`. Un Custom
  de **27 entradas** que corre **por vertice** y da la forma entera (arco, radios, respiracion,
  flotar) desde los mismos `C0..C7`/`Rad0..2` que el BP ya empuja hoy. 26 parametros expuestos.
- **`BlobTubeTest`** — un StaticMeshActor en `TestMeshes`, 180 uu al lado de la cadena, solo para
  fotos. ⬜ Preguntar antes de sacarlo.

## 🔴 LA LECCION DE MODELADO: el smin INVENTA superficie donde no hay esfera
Dos versiones del perfil murieron antes de la que anda:
1. **Smooth-max de secciones circulares** (`sqrt(Rj^2 - dz^2)`) → el tubo salio **partido en
   pedazos**. Causa: con `BlobRadius` **7,3** y slots separados **17,8**, las esferas de esta cadena
   **NO SE TOCAN**. Toda su continuidad la crea el `smin` con `Smooth` **15,2** (mas del DOBLE del
   radio): el smooth-min crea superficie en el vacio entre gotas, y un metodo por secciones da cero
   justo ahi.
2. Y antes, el mismo smooth-max **acumulaba**: cuando dos terminos valen igual el blend suma `k/4`,
   y mas alla de la ultima gota todos valen 0, asi que sumaba ocho veces → puntas infladas.
✅ **Lo que anda: biseccion de 10 pasos por vertice sobre el MISMO smin y la MISMA k.** La silueta
coincide por construccion, no por parecido. ~100 raices cuadradas por vertice x 2.037 verts, contra
288 iteraciones por pixel de pantalla completa.

## Estado visual
🟢 Forma **validada a ojo contra la cadena real** (foto con las dos juntas): tubo continuo que
ondula de una gota a la otra y sigue el arco de los slots. Es lo que Beltran pidio
(*"la misma forma ovalada que van ondulando entre uno y otro"*).
⬜ **El color es un placeholder plano**: la normal disponible es la del tubo base, no la de la
superficie desplazada. Falta la normal analitica y el degradado `ColorLow`/`ColorHigh` — ahi se
juega el parecido estetico.

## Valores REALES de la cadena (leidos de la instancia, no del CDO)
`BlobRadius` 7,299 · `Smooth` 15,244 · `SizeVariation` 0,185 · `EndBoost` 0,497 ·
`SwellAmount` 0,180 · `SwellSpeed` 0,126 · `SwellWaves` 0,953 · `MinScale` 0,856 ·
`FloatAmount` 1,234 · `FloatSpeed` 0,6 · `FloatAlong` 0,35 · `ChainTransparency` 0,156.
Slots en LOCAL: arco de ±62,4 en Y con panza +19,1 en X, z = −20. El radio por gota es
`BlobRadius`; la variacion la pone el shader (`SizeVariation` + `EndBoost` + swell) — por eso
R_max ~13,6.

## Lo que sigue
1. Normal analitica + degradado real (el parecido estetico se juega aca).
2. `BP_BlobChain_SC` que empuje los mismos parametros.
3. Nivel propio con las dos versiones **a la misma distancia** (en la foto actual la real esta mas
   cerca de la camara y parece mas gruesa).
4. Medir. Presupuesto a respetar: **< 5,88 ms**.
