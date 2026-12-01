# Neuron Lab: la neurona de Mind en WebGPU

Laboratorio en tiempo real de la neurona v3 "líquida" (prototipo offline: `tools/neurona_mind/`, `docs/neurona-mind/`).

**Desde el 23-11 el lab es la versión vigente.** Tiene los brazos repartidos por toda la esfera, que deambulan por ella, y la ameba gira despacio sobre un eje que también cambia (`ARMD`, `Drift`, `Tumble` en `neuron.js`). La v3 en Python todavía tiene los brazos en un anillo frente a la cámara: Beltrán la vio "plana, como una estrella".
Animación infinita, con la actividad en una perilla o con una señal aleatoria suave, como la que llegará del sensor.

- Abrir en Chrome o Edge: `http://localhost:8769/web/neurona-lab/` (servidor `alma-lab` del `.claude/launch.json`) o
  `http://localhost:8771/web/neurona-lab/` (servidor `neurona-lab`, si el 8769 está ocupado).
- **Activity:** *Random signal* (cada 2 a 6,5 s elige un valor nuevo al azar) o *Manual* (la perilla, o los botones low…high).
  *Smoothing* = el resorte que suaviza la señal (crítico, en segundos).
- **Tempo:** la velocidad de todo el movimiento de la forma (curl, gotas, brazos). Se integra, así que cambiarla no da saltos.
- **Show pieces:** colorea cada pieza de la malla (5 gotas del cuerpo, 7 brazos, 7 puntas).
- Teclas: Espacio pausa · R señal aleatoria · 1–5 actividad · P piezas. Arrastrar = orbitar · rueda = zoom · doble clic = vista inicial.
- **Cost** mide este PC, no el Quest. Sirve para comparar versiones entre sí; el Quest se mide con un APK.

## Cómo está armado (igual que en Unreal)
| | Lab | Unreal |
|---|---|---|
| **Esqueleto**: 89 primitivas por cuadro (5 gotas del cuerpo; 7 brazos de 8 tramos ahusados; cuello, punta y 2 satélites por brazo) | `neuron.js`, en la CPU (0,2–0,5 ms) | una pasada a un Render Target chico (89 × 8 texels RGBA32F): un material calcula cada primitiva en su texel a partir de `Activity` y `ShapeClock`. El BP solo escribe esos 2 escalares |
| **Malla**: 27.544 vértices, una sola, 1 draw | `buildMesh()`: icoesferas L4/L3 y tubos de 16 × 40; por vértice va (dirección o u/ángulo, pieza) | un Static Mesh generado por script, con la pieza y los datos en UV. `BoundsScale` grande, porque el WPO mueve los vértices |
| **Vertex shader**: descarte previo → proyección a la superficie (10 trazos + 2 Newton) → recorte a la celda de su pieza (10 bisecciones) → normal + grosor | `shaders.js`, `vs()` | el Custom del **World Position Offset** (lee el RT con `Load`); la normal y el grosor pasan al PS por Vertex Interpolators |
| **Pixel shader**: mate unlit; el color sigue al grosor (violeta profundo / lila-rosado), luz suave + borde de terciopelo | `fs()` | **Emissive**, Unlit, Opaque, MSAA |
| **Señal**: resorte crítico sobre la actividad; el reloj de la forma integra el Tempo | `main.js` | el BP (Tick): `Activity` = resorte sobre `EEGIn`; `ShapeClock += dt · Tempo` |

Claves del método (se aprendieron en el prototipo, ver `docs/neurona-mind/LEEME.md`):
- **Unión por grupos**: cada brazo se une consigo mismo casi sin suavidad y después, entero, al cuerpo con suavidad grande.
  El smooth-min secuencial de Breath dejaba pliegues duros que viajaban y hacían tiritar la luz.
- **Propiedad por "eje fino"**: para decidir qué pieza dibuja cada trozo, el brazo cuenta como un eje fino que nace en la
  superficie del cuerpo. El cuerpo dibuja la membrana y el tubo el brazo.
- **Anillo del tubo** enmarcado contra una referencia propia de cada brazo (contra un eje fijo del mundo giraba de golpe).

## Sombreado (23-11)
- **Two colours** (por defecto) es el sombreado del metaball de Breath, literal:
  `lerp(ColorShadow, ColorLight, saturate(dot(n, L) · 0,5 + 0,5)) · Brightness`. Usa dos selectores de color, brillo y la dirección y
  altura de la luz. El botón *Breath* vuelve a los valores de la instancia de Test_Breath: Light (0,917, 0,887, 1,0), Shadow
  (0,053, 0,062, 0,292), Brightness 1,12, L (0,42, −0,57, 0,71). En ese modo las partículas toman el color de luz.
- **Thickness** es el sombreado anterior: el color sigue al grosor, más un borde de terciopelo.
- Unreal: los dos colores, el brillo y la luz son parámetros de la instancia de material, como en `M_BreathBlob_SC`.

## Partículas de contorno (23-11)
Polvo fino que dibuja el borde de la ameba y se deforma con ella (sección *Contour particles*).
- Son 4.000 quads como máximo; cada uno nace de un vértice al azar de la malla y hace **la misma proyección** del vertex shader
  (`surface()`), así que siempre está sobre la piel. Se desliza lento sobre ella (la dirección o el u/ángulo del vértice derivan)
  y flota un poco afuera, según la normal (*Distance*).
- Solo se ven donde la piel queda de canto respecto a la cámara (intensidad × (1 − |n·v|)²): dibujan el contorno. Titilan (*Twinkle*).
- Son **translúcidas** (alfa premultiplicado, no aditivas): motas lila claro con borde gaussiano y opacidad 0,35. Prueban profundidad sin escribirla y no tienen textura.
- Unreal: una malla de quads con todo en el WPO, como `BP_AlmaAura_SC`. Mismo Custom que la neurona más el billboard; material
  translúcido. Costo: 4 vértices por partícula, cada uno con la proyección completa (2.000 partículas ≈ 8.000 vértices más,
  ~30 % del VS de la neurona). Si pesa, se bajan a ~800.
- *Save image* guarda el cuadro en PNG.

## Anillos de luz en los brazos y en sus raíces (23-11, resuelto)
Cada brazo son 8 tramos y en cada junta la normal del campo se quiebra (lado interno del doblez). Lo mismo pasa en las raíces, y el
sombreado lo mostraba como bandas o anillos concéntricos, sobre todo con un brazo que apunta a la cámara.
- Primer arreglo (solo brazos, a lo largo del brazo): había que apagarlo cerca de la costura para no hacer un escalón con el cuerpo,
  y por eso quedaban anillos en la raíz.
- **Arreglo vigente:** en TODAS las piezas, la normal se promedia con 4 muestras alrededor del punto, en el plano tangente
  (radio `blurR` 0,10). Es la misma función a los dos lados de la costura, así que no hay escalón. En formas lisas (esferas, tubos)
  las muestras son simétricas y la normal no se mueve: solo borra quiebres. Interruptor *Smooth normals*.
- Costo: 4 evaluaciones del campo más por vértice. En este PC fue de ~0,74 a ~0,96 ms (medición ruidosa); en Quest sin medir. Si
  pesa, se puede dejar solo en los vértices de los brazos.
- Antes/después: `docs/neurona-mind/lab_raices_antes_despues.png`.
El sombreado es **unlit**: la "luz" es una dirección fija dentro del material, como en el metaball de Breath. No hay luces en la escena.

## Astillas claras en las costuras (23-11, resuelto en lo medido)
- **Causa:** un vértice que cae en la celda de otra pieza se recorta a la frontera, un poco DENTRO del cuerpo, y su normal se calcula
  en ese punto interior. Los triángulos de la costura que lo usan asomaban con la luz equivocada (astilla clara o escalón).
- **Arreglo (`seamFix`):** si el vértice recortado quedó cerca de la piel (a menos de `seamReach` = 0,06), 3 pasos de Newton lo
  devuelven a la superficie por el gradiente. Así su normal es la verdadera. Los vértices hondos quedan adentro: si se empujan
  (rango 0,25) aparecen astillas nuevas.
- **Medido** con un diagnóstico (`S.diag = true` en la consola: pinta de rojo donde la normal del sombreado se aparta más de 25° de
  la real), en 72 vistas: 1.392 píxeles sin el arreglo, 736 con 0,06 (−47 %), 934 con 0,03, 178 con 0,1 (pero con astillas nuevas a
  la vista). Visual: `docs/neurona-mind/lab_costuras_antes_despues.png` (6 pares sin/con el arreglo).
- Ganchos de prueba en la consola: `__S` (ajustes), `__cam`, `__setT = t` (salta el reloj de la forma), `__capNext = cb` (captura).

## El túnel (23-11, v1) — `tunnel.js`
Vista *Seat (VR)*, la de inicio: sentado en el centro del túnel; arrastrar = girar la cabeza, rueda = campo de visión. La ameba flota
2,3 m adelante, a escala real (0,14). *Orbit the neuron* vuelve a la vista de la ameba sola.
- **Malla fija:** 166 anillos × 128 alrededor del eje X (21.248 vértices), de −7 a +34 m, más densos cerca del asiento.
- **VS:** cada vértice sale del eje hacia afuera (sphere tracing, 28 pasos + 2 Newton) hasta la pared. La pared es un cilindro
  (radio que respira despacio) unido con suavidad a esferas grandes puestas en una grilla ángulo × profundidad (12 × 1,3 m). Cada
  vértice mira solo sus 9 celdas vecinas; cada celda tiene su tamaño, profundidad y fase por hash, así que no se ve el patrón.
- **El avance:** la grilla se desliza hacia ti (`Flow`, integrado). El tubo nunca se mueve; la deformación viene a tu encuentro.
- **PS unlit:** dos colores por una dirección fija (desde arriba), pliegues hacia el color de sombra (oclusión barata: una
  evaluación del campo un poco adelante de la pared), cáusticas muy suaves que viajan con el flujo, y niebla clara que esconde y
  hace brillar el fondo. Cierra del todo antes de los extremos del tubo, adelante y atrás.
- **Actividad** (`Reacts to activity`): el túnel se abre (+22 % de radio), las burbujas se achican y se suavizan, se aclara y el avance
  se acelera un poco (+35 %).
- **Límite del método:** la pared es un relieve visto desde el eje. Donde una burbuja tiene un costado que mira hacia atrás, el rayo
  no lo alcanza y se forma una "cortina" estirada. Se nota poco con suavidad alta.
- **Costo en el PC:** túnel ~0,2 ms de GPU. Quest sin medir.
- Captura: `docs/neurona-mind/lab_tunel_v1.png` (actividad baja, alta, mirada de costado).
- Siguiente: burbujas sueltas que flotan hacia ti y se funden con la pared (metaball de verdad), mareo (probar velocidades en visor).

## Túnel v2 "líquido" (23-11, tras: "más líquido metaball; la cáustica no va; mate, que se noten los sombreados, luz en las divisiones")
- **Dos grillas de esferas:** grandes (celda 1,5 m) y chicas (`Small bubbles`, 0,5 de escala). Los tamaños varían mucho (hash²) y
  algunas se meten hasta quedar como bolas casi sueltas. Ninguna se acerca al eje a menos de la mitad del radio: las cercanas
  quedan alrededor, no en la cara. Se unen con smooth-min (metaball; las chicas con menos suavidad). 18 esferas por evaluación.
- **Sin cáusticas.**
- **Sombreado mate:** Lambert con un envolvente corto, desde el núcleo luminoso del fondo (más un poco desde el eje). Cada burbuja
  tiene su lado de luz lavanda y su sombra pervinca.
- **Luz en las divisiones:** las uniones estrechas entre burbujas (y sus bordes) se encienden con un color claro y cálido
  (`Joint light`), en lugar de oscurecerse.
- Malla: 176 alrededor, más densa cerca del asiento. Captura: `docs/neurona-mind/lab_tunel_v2.png`.
- Pendiente: algunos bordes deshilachados o estirados en siluetas de burbujas grandes cercanas (límite del relieve radial).

## Túnel v3 (23-11, tras: "se ve como unas esferas nomás; gotas que casi se desprenden; sombras más notorias; normales rarísimas; morphing elegante")
- **Límite de fondo encontrado (probado):** una malla de una sola capa no puede dibujar el lugar donde una forma tapa a otra.
  Con rayos desde el eje salen cortinas; con rayos desde el asiento, dientes en todas las siluetas. Las dos variantes se probaron.
  Lo que sí funciona es lo de la ameba: cada pieza proyectada desde su propio centro.
- **La pared:** rayos desde el eje, con burbujas grandes (dos grillas) colocadas con la **regla de no-sobresalir**
  (`rc ≥ sqrt((R0−0,12)² + rs²)`): vista desde el eje, ninguna se tapa a sí misma, así que el relieve no tiene saltos. Aun así
  entran hasta ~0,9 m.
- **Morphing:** cada burbuja deriva (ángulo y profundidad) y respira a su propio ritmo lento (`Morphing`).
- **Gotas (16, malla propia, icoesfera L4):** salen de la pared hacia el centro, estiran un cuello (esfera del cuello + unión
  suave), casi se sueltan y vuelven. Unas quedan "sentadas" como bolas sueltas. Propiedad como en la ameba: la gota solo dibuja
  lo que está más cerca de ella que de la pared, más un margen k. Se dibuja un pelo más atrás (depth bias), así que donde su
  piel y la de la pared coinciden gana la pared, sin flecos. En Unreal: empujar sus vértices ~2 mm/m lejos de la cámara en el WPO.
- **Normales exactas:** diferencias finitas tetraédricas (4 evaluaciones), en la pared y en las gotas.
- **Sombras:** Lambert casi sin envolvente y sombra más profunda.
- Captura: `docs/neurona-mind/lab_tunel_v3.png`.
- Pendiente: algún borde pelusiento o rasgado chico; medir costo (pared ~31k vértices + gotas 16 × 2.562).

## Túnel v4: normales (23-11, tras "el metaball se ve hermoso, pero el entorno tiene unas normales paupérrimas")
- **Causa:** la luz se calculaba por vértice y se interpolaba sobre triángulos largos y estirados (los flancos empinados de cada
  burbuja, vistos desde el eje, reciben pocos vértices). Salían vetas, manchas corridas y líneas brillantes en los pliegues.
- **Arreglo:** normal y pliegues **por píxel**, desde el campo, como en el metaball de Breath (*Per-pixel normals*, encendido). La
  pared ya devolvía su gradiente analítico; se completó con la derivada de las ondulaciones del radio. Las gotas usan
  `dropFieldG` (gradiente de pared + cuello + gota).
- **Siluetas:** la tangente de la regla de no-sobresalir queda 6 cm detrás de la pared, con flancos más suaves, k 0,36 y 256 vértices
  alrededor.
- **Gotas:** dibujan toda su piel (con el rayo limitado a 3,2·r + k) y la propiedad se decide **por píxel** en `fs_d` (corte
  liso, no en serrucho). Tamaños de 0,18 a 0,45 m. Se dibujan un pelo más atrás (depth bias).
- **Errores de WebGPU visibles:** `uncapturederror` → mensaje en pantalla. Un bind group incompleto invalidaba el command
  buffer y la imagen quedaba negra, sin aviso.
- **Costo en el PC:** túnel ~2,6–3,2 ms de GPU con normales por píxel (dos evaluaciones del campo por píxel: 18 esferas + cilindro).
  **En Quest no entra así.** Hay que medir y optimizar: normal por píxel sí, pliegues por vértice; menos esferas en el PS
  (solo la grilla grande); o por píxel solo cerca y por vértice lejos.
- Capturas: `lab_tunel_normales_vertice_vs_pixel.png` (izquierda por vértice, derecha por píxel) y `lab_tunel_v4_normales.png`.

## Riesgos para Quest (sin medir)
- **Costo**: 89 primitivas y 27,5k vértices × 2 ojos; cada vértice evalúa ~5–15 primitivas unas 25 veces. La v2, más chica, se estimó
  en 1,0–1,7 veces el VS del metaball de Breath (2,85–3,2 ms medidos). La v3 hay que medirla en el APK.
- **El arreglo `sel[48]` del VS**: en GPU móviles, un arreglo indexado dinámicamente puede caer a memoria lenta. Alternativa:
  máscara de bits (3 × uint) y recorrer las 89 con un `if`.
- **Primer paso en Unreal**: nivel de prueba aparte, la malla + el RT + el material, lado a lado con la ameba actual. APK de
  medición solo con orden.

## Tunnel v5 — the Blender tunnel (2026-11-23, default)
The realtime field tunnel (tunnel.js) is kept as "Field (old)". The default is now the tunnel **built in Blender the Breath way**
(`tools/tunel_mind/gen_tunel.py`): an offline metaball mesh (152,561 vertices, 304k triangles) with **4 baked poses** of the same
topology. `step=export` writes `data/tunel.bin` (13.4 MB, ignored by git): per vertex 4 × position (float32x3) + 4 × (normal,
cavity) (snorm8x4) = 64 bytes. `tunnel2.js` loads it and blends the poses in the **vertex shader** with a wave
`u = (x + phase) / wavelength`: the deformation travels toward the viewer while the mesh stays still (the same thing will be a
WPO material in Unreal, with the poses in UV channels or a texture).
- Look: unlit, dark. `mix(shade, lit, pow(dot(n,L), contrast))`, where L = light from the core of the tunnel (toward the axis)
  plus a side light at an angle. Crevices (baked cavity) go into shadow. Exponential fog; it also closes both ends of the mesh.
- The black "holes" are not holes: the mesh only has the two openings at the ends. They are metaball pores that go into the wall,
  in shadow.
- Cost on the PC: **0.28 ms** for the tunnel pass (the field tunnel took ~3 ms).
- Panel: wave speed and wavelength, morph in place, fog, shadow contrast, crevice shadow, brightness, light from the core, side
  light angle, colours. Activity speeds up the wave a little, brightens it and thins the fog.

### v5.1 — it moves, and the silhouettes are smooth
- **It did not look animated:** the 4 baked poses differ by only 12 cm (median, max 45 cm) and the cycle took 31 s. Now there is a
  **Deformation** gain in the vertex shader, `p = mean + (blend - mean) × gain`, default 2.2× (activity adds up to +30 %). The
  wave runs at 0.9 m/s with a 10 m wavelength. In Unreal it is the same line in the WPO.
- **Faceted silhouettes:** the mesh is regenerated at `res=0.065` with weighted reduction (`tverts=210000`). Edges are 6.3 cm from
  −3 to 12 m (before: 9 cm everywhere) and ~10 cm toward the back (fog). 209,732 vertices / 419k triangles, 18.5 MB.
  **0.42 ms** on the PC. The previous binary is kept in `tools/tunel_mind/out/tunel_lr.bin`.

## Clearing — the Mind environment v2 (2026-11-23, the new default) — `scape.js`
Architecture A of `docs/neurona-mind/ESTUDIO-ENTORNO-V2.md` ("claro de masas por capas"), chosen by Beltrán. The two tunnels are
untouched and still selectable (*Blender (poses)*, *Field (old)*). The neuron and its particles are exactly as approved; they are
drawn on top of the environment, where the lab already put them (2.3 m ahead, scale 0.14).

**What it is.** Not a tube: separate, closed metaball masses in depth layers around a clear corridor, so that dark masses overlap
each other and stand against a lighter haze (the thing a single-skin tunnel cannot do).
- **Meshes** come from Blender, headless: `tools/tunel_mind_v2/gen_scape.py` writes one binary per layer to `data/claro_<layer>.bin`
  (`*.bin` is ignored by git; regenerate with the command below). Layers, drawn near to far: `near` (the frame), `nearback` (behind
  the seat), `mid`, `floor` (rolling mounds), `drops` (bulbs on curved stalks), `far` (the wall ahead), `shell` (far layer at the
  sides, above and behind). **82,386 vertices / 150,325 triangles** in total; no surface closer than 2.75 m to the seat.
- **Adaptive density:** target edge `e = sqrt(0.0028 · R · d)` (R = local radius, d = distance to the seat: half a Quest pixel of
  silhouette error), coarser behind the seat. Positions and **normals come from the exact metaball field** (Blender's field
  evaluated in numpy; every vertex is projected onto the isosurface and takes the gradient as its normal).
- **Per vertex** (what will be vertex colour and UVs in Unreal): R shadow of the back light between masses, G contact occlusion,
  B thinness, A swell mask; radius for the swell amplitude, wavelength of the layer, phase; and for the drops, the height along the
  stalk. 36 bytes per vertex.
- **Vertex shader = the WPO:** a two-octave swell along the normal whose phase runs along `x + advance`, so the bulges **travel
  toward you** over a mesh that never moves; the normal follows analytically (the gradient of the swell). A slow coherent sway of
  everything and the stalks of the drops bending. Amplitude ≤ ~10 % of the radius; the wavelength is constant per layer (a
  wavelength that changed from vertex to vertex crumpled the joints between lobes).
- **Pixel shader, unlit, one formula:** positional wrap light placed *behind the neuron* with a distance falloff (bright around the
  clearing, dark around the seat) → 3-tone ramp (the hue turns from blue to pink) → wide soft rim only on the side of the light →
  fake translucency of thin parts → fog by distance plus a low haze in the valleys, both toward the haze colour of the view
  direction. The same haze function paints the sky (one full-screen triangle): no seam. Static dither against banding.
- **Motes:** light, translucent quads on a treadmill toward the viewer. They are a stand-in for the approved Mind motes
  (`BP_FluidMedium_SC`), which is what goes to Unreal.
- **Activity** changes only: the advance speed (integrated, never a jump), the brightness of the clearing and the fog thickness.
  Never an amplitude (the "it changes seed" lesson of the Breath terrain).

**Panel** (*Environment → Clearing*), the director knobs of section 4.5 of the study: 1 Colour · 2 Light · 3 Haze · 4 Motion ·
5 Advance · 6 Activity · 7 Motes. Double click a slider to reset it; *Reset clearing* restores everything. The composition (seed,
counts, sizes, the opening of the clearing) belongs to the generator: change it there and regenerate.

**Cost on this PC (not the Quest):** environment pass **0.20–0.24 ms** of GPU at 1672 × 941 (timestamp query), 82,386 vertices.

```
"C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python tools/tunel_mind_v2/gen_scape.py -- web/neurona-lab/data seed=5
```
(about 4–7 minutes; `fast=1` = a coarse preview in ~1 minute to judge a composition; `q=0.9` = finer mesh; `layers=near,mid` =
only those layers; stats in `tools/tunel_mind_v2/out/scape_stats.json`.)

**Captures:** `docs/neurona-mind/claro_v1_hoja_referencia.png` (reference · study proof · the lab), `claro_v1_hoja_miradas.png`
(front, left, right, up, down, back), `claro_v1_hoja_movimiento_actividad.png` (two frames 4 s apart; low and high activity).

**Measured against the reference** (`tools/tunel_mind_v2/analizar_ref.py`, front view at 58° vertical field): hue from dark to light
252° → 285° (reference 248° → 284°; old tunnel 254° → 257°); luminance centre / edge 155 / 67 (reference 126 / 68; old tunnel 54 / 63);
darkest 0.2 % `#1B1735` (reference `#201F3D`). Two frames 4 s apart differ in 51 % of the pixels; the advance runs at 0.27 m/s at
activity 0.10 and 0.63 m/s at 0.90.

**Known gaps:** at the seat's field of view the clearing is still narrower and the frame heavier than the reference (a matter of
composition: the opening angles of the two frame rings in `layout()`); two layers are two meshes, so where they touch there is a hard line (the generator keeps them apart, but the swell
can bring them together); the baked shadow does not follow the *Light* knobs; small balls behind the seat are coarser; no free
drops that merge and let go yet (phase 2 of the study: the neuron's method); the motes are a stand-in; nothing measured on the Quest.
In Unreal the triangle winding has to be checked (the lab draws both faces).
