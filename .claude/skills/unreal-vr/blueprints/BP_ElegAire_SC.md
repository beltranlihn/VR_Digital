# BP_ElegAire_SC — el aliento visible del Entorno Elegante (puntitos de Breath + estelas)

- **Ruta:** `/Game/SoulCharger/EntornoElegante/Blueprints/BP_ElegAire_SC`.
- **Colocado en:** `Test_EntornoElegante`, como `Elegante_Aire` en (0, 0, 120), sin rotar (= los ojos).
- **Nació:** 2026-11-22 (E8) como **copia de [[BP_BreathAir_SC]]**. Leer ese tracker: la lógica (AirStep, PushAir, montaje en la cámara del rig, confort) es la misma, byte a byte.
- **Assets copiados** (los originales de Breath no se tocan):
  - `M_ElegAire_SC` + `MI_ElegAire_SC`: el MI trae los ajustes de Beltrán del 09-29.
  - `SM_ElegAire_SC`: los mismos 2048 quads.
- **Notas:** `docs/entorno-breath-elegante/E8-ALIENTO.md`.

## Qué cambió respecto de Breath

### Material
- **VS** (`ElegAireVS`, fuente `tools/entorno_elegante/hlsl/ElegAireVS.hlsl`): la trayectoria pasó a un `struct EALib` (`PIn`/`POut`/`Curl`).
- **Estelas en la misma malla:**
  - Una fracción de los quads (hash de las semillas < `Trail.x`) se dibuja como trazo, entre `P(s − ds)` y `P(s)`, con `ds = Trail.z · InRate|OutRate`. El largo es proporcional a la velocidad; si se sostiene el aire, el largo es 0.
  - Al exhalar, las estelas llevan rizo (`Trail2.x`, con fase = `Tout` integrado).
  - Al inhalar se afinan (`Trail2.w`).
  - `DotAmount` apaga puntitos sobrantes.
- **Parámetros nuevos:** `Trail` = (TrailAmount, DotAmount, TrailLength s, TrailWidth cm) y `Trail2` = (PlumeCurl, TrailAlpha, CurlScale, TrailThin). Grupo `8 - Estelas`.
- **PS** (`ElegAirePS`): `AirV.w` = corriente + 2·estela. La estela tiene cabeza nítida, cola gaussiana y borde gaussiano.
- **Instrucciones** (fxc SM5): VS 444 (Breath 261), PS 32.

### BP
- **`ApplyAliento`** (al final del CS y en BeginPlay): empuja `Trail`, `Trail2`, `InColor` ← `TintInhale` y `OutColor` ← `TintExhale`.
- **`ApplyPreviewRate`** (CS, después de `ApplyAliento`): con `PreviewBreath` ≠ 0, `AirE.zw` = `PreviewRate`. Así la vista previa del editor muestra estelas; sin eso la cinta está quieta y miden 0.

## Perillas `D-Aliento` (instance-editable)

| Perilla | Valor |
|---|---|
| `DotAmount` | 1 |
| `TrailAmount` | 0,35 |
| `TrailLength` | 0,5 s |
| `TrailWidth` | 0,18 cm |
| `PlumeCurl` | 2,5 cm |
| `CurlScale` | 12 cm |
| `TrailAlpha` | 0,9 |
| `TrailThin` | 0,6 |
| `TintInhale` | (1,9; 2,0; 2,2) |
| `TintExhale` | (2,2; 1,95; 1,7) |

- Los tintes van por encima de 1 a propósito: sobre el aire claro del entorno, un blanco a 1 no se distingue. Con 2 se satura a blanco.
- **`B-Prueba`:** `PreviewRate` 0,25 (solo editor).
- Las perillas de Breath siguen en `A-Aliento` y en el MI.

## Trampas pagadas (E8)
1. **`SceneTools.add_to_scene_from_asset` usa `location`, NO `translation`.** Con `translation` el actor nace en (0, 0, 0) sin error: el aire quedó a la altura del piso y no se veía.
   - Al rig del E7 le pasó lo mismo: está en (0, 0, 0). No importa, se monta en las manos.
2. **Vista previa del editor del aire:** `CaptureViewport` con `captureTransform` dibuja desde esa pose, pero el material calcula `CamL` con la cámara del viewport.
   - Antes de capturar hay que hacer `SetCameraTransform` con la MISMA pose. Si no, el confort (elevación, cercanía) lo apaga todo.
3. **Captura en PIE:** `CaptureViewport` en PIE dibuja el mundo del EDITOR, no el de PIE. `CaptureEditorImage` sí ve el PIE, pero a baja resolución.
