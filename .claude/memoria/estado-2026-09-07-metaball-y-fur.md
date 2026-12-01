---
name: estado-2026-09-07-metaball-y-fur
description: "2026-09-07: la estación 7 de metaballs quedó APROBADA por Beltrán ('se ve bien'); el campo de fur de la estación 10 se construyó entero, no le gustó y se SACÓ del nivel — quedan sus assets huérfanos en disco. Nada commiteado."
metadata: 
  node_type: memory
  type: project
  originSessionId: f48255ee-2562-4720-b374-0cd23d4fd6a8
  modified: 2026-09-07T13:24:41.513Z
---

Jornada larga en la galería de `/Game/TestMeshes` (rama `core/esqueleto`, **nada commiteado**).

## 🟢 Lo que quedó y Beltrán aprobó: los metaballs (estación 7)
`M_MetaBlob_SC` + `BP_MetaBlob_SC` reemplazan los 3 orbes de Nico. Raymarch SDF con smooth-min en un `MaterialExpressionCustom`, unlit/translúcido. Veredicto suyo: **"Super. Se ve bien"**. Perillas que pidió y quedaron: **`SizeVariation`** (radio por blob con tabla fija de factores, determinista) y **`BlobCount`** (1–16; las 16 posiciones en orden de bit-reversal sobre una espiral de Fibonacci, así **cualquier prefijo queda repartido en las 3 direcciones**).
Costo por píxel ≈ `Steps × BlobCount` evaluaciones + `4 × BlobCount` para la normal; ~288 con los valores puestos. **Sin medir en device.** Para bajar costo el orden es `Steps` → tamaño en pantalla → `BlobCount` (al revés se pierde justo la perilla que da el efecto).

## 🔴 Lo que se descartó: el campo de fur (estación 10)
Se construyó completo — material con campo de curl analítico, malla de hebra paramétrica por OBJ, BP con siembra por ISM — y **Beltrán lo rechazó**: *"No me gusta nada como está. Se ve una superficie plana con meshes curvados."* Ver [[entorno-organico-ondular-la-superficie]], que es la lección de fondo.
✅ **La estación se SACÓ del nivel** (los 3 actores: campo, anchor y cascarón; 71 → 68 actores, fila `GAL_10` fuera del director, nivel guardado). Él arranca otra textura en limpio.
⚠ **Quedan assets HUÉRFANOS sin trackear en disco** (`git status` los muestra como `??`): `BP_GrassField_SC`, `M_FurField_SC`, `M_GrassBlade_SC`, `SM_FurHair_SC`, `SM_FurStrand_SC`, `SM_FurStrand2_SC`. Nadie los referencia. ✅ **BORRADOS el 2026-09-16 a pedido de Beltran** (junto con un `Content/Hang.uasset` suelto), verificado que nada los referenciaba. Antes de eso (es justo lo que le molesta, ver [[variante-por-duplicado-deja-basura]]).

## 🔴 El costo real de la jornada: TRES cuelgues del editor
Todo lo técnico quedó **canónico en el repo**, `references/gotchas.md` §300-305. Lo esencial para no repetirlo:
- **Un `set_properties` con N perillas sobre un actor con Construction Script pesado corre N Construction Scripts enteros.** 21 perillas × 34.000 instancias = 18 min congelado. La receta: `Count` al mínimo → escribir todo → `Count` al final.
- **`AddInstance` singular en bucle es inviable**; va array de Transforms + **`AddInstances`** una sola vez (34.000 instancias pasaron a 3,3 s).
- **El diálogo de warnings del import de malla es MODAL y bloquea el MCP.**
- 💡 **Cómo distinguir los dos cuelgues sin adivinar:** memoria PLANA + CPU subiendo = está trabajando; memoria SUBIENDO sin parar = no converge, reiniciar. Se midió con PowerShell (`Responding`, `WorkingSet64`, `CPU`) y acertó las tres veces.

## Lecciones de proceso de esta jornada
1. 🔴 **Iteré demasiado sin mostrarle.** Él es el juez y me lo dijo con el reloj: *"está tomando mucho tiempo"*. Con un efecto de look, **una pasada suya vale más que tres hipótesis mías** ([[iterar-en-vivo-con-beltran-en-visor]]) — mandar la captura temprano y seguido, no al final de una cadena larga.
2. **Verificar la orientación de UV antes de construir encima** — el bug que él cazó a ojo ("el noise mueve la base") era la V invertida en el import (§302). El grafo compilaba y corría perfecto.
3. Generar mallas como **OBJ de texto e importarlas** funciona bien y evita Blender para tiras/hebras (§305).
