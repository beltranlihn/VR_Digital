---
name: estado-2026-09-25-7a-nueve-pinceles-y-paleta
description: Los 9 pinceles que eligió Beltrán construidos con sus materiales y texturas reales, auditados contra Tilt Brush, más una paleta por proximidad — sin probar en visor
metadata:
  type: project
---

Beltrán eligió 9 de la versión de Quest: OilPaint, WetPaint, TaperedMarker_Flat, "Pinhead Flat" (→ **`DoubleTaperedFlat`, sin confirmar**), Light, CelVinyl, Petal, Spikes, SoftHighlighter. **Los 9 usan `Stretch` UV.**

🔑 **El desbloqueo:** los shaders y texturas de pincel **no están en `open-brush`** — viven en el paquete `com.icosa.open-brush-unity-tools` (rama `upm`), clonado en `Projects/ob-tools`. Y el mapa pincel→material→shader ya resuelto está en `open-brush/Assets/Generated/ShaderWarmup/open-brush-brush-variant-inventory.json` (865 entradas).

**Construido:** 4 materiales maestros agrupados **por modo de mezcla** (`M_TB_Additive`, `M_TB_Masked`, `M_TB_Solid`, `M_TB_Paint`) + 3 instancias + `M_TB_Icon`; 8 texturas y 9 iconos importados; `PickAtlasRow()` (OilPaint/WetPaint tienen atlas de 4 filas, elegida al azar por trazo — sin modulo en el DSL: `i - (i/n)*n`); y **`BP_TBPalette`**: un solo ProceduralMesh de 9 secciones en rejilla 3×3, **selección por proximidad de la punta** (sin botones, no pelea con el gatillo).

**Auditoría:** coinciden `PressureSizeRange.x`, `TileRate`, `PressureOpacityRange`, `UVStyle`, `TextureAtlasV`, modo de mezcla y textura en los 9. Se corrigieron 3 desviaciones (Light opacidad 0.5; atlas 4 en los dos de pintura).

🟢 **CERRADO: el generador de TUBO está portado.** `EmitPassTube()` (106 nodos) + `ShapeCurve()` + `EmitDispatch()`. **Petal** = 5 lados, modificador `Petal` (`curve = |sin(t·π)|` + empuje `t^3 · 1.5 · presión`); **Spikes** = tubo **triangular** (3 lados), modificador `Taper` (`curve = 1.1·(1−t)`). 🔑 `t = distancia/total` **es exactamente nuestro `K_U`** cuando `UVStyle = Stretch`, y `NormalizeU` ya corre antes de emitir — encajó solo.

🔴 **Bucles PLANOS, nunca anidados**: el parser del DSL no garantiza un `for` dentro de otro. Se recorre `k in range(n*N)` y se despeja `i = k/N`, `j = k − i*N`. Cierre del anillo sin módulo: `j2 = select(j == N−1, 0, j+1)`. Las 7 cintas ponen `TubeSides = 0` explícito para que un preset no contamine al siguiente.

⚠ Del tubo faltan: tapas (Spikes las tiene; su taper lleva el radio a 0 al final, así que la visible sería la del arranque), aristas duras (TB duplica vértices por cara; acá anillo compartido, invisible siendo Unlit) y el devanado de triángulos sin verificar (no se nota con two-sided).

✅ `DoubleTaperedFlat` confirmado por Beltrán como el "Pinhead Flat", y verificado: su shadergraph **no tiene taper** y usa el prefab compartido de `FlatGeometryBrush` — **su afinado doble sale de la presión, igual que el nuestro**.
🟡 Menores documentadas con su razón: OilPaint/WetPaint son Lit en TB y acá Unlit con relieve falso (**nuestras "normales" son la dirección de ensanchamiento, no normales de superficie**); falta `SizeVariance` y `BackfaceHueShift` de WetPaint; Spikes debería ser single-sided *cuando exista el tubo*.

⬜ **Nada probado en visor.** Detalle completo en `blueprints/BP_TBStroke.md`. Relacionado: [[estado-2026-09-25-4a-pincel-tiltbrush]], [[script-que-falla-borra-el-nivel]].
