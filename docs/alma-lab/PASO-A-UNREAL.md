# Alma Lab → Unreal: plan de traducción (2026-11-21)

Objetivo: el nivel `/Game/SoulCharger/AlmaLab/Maps/Test_AlmaLab` (fondo negro, se empaqueta solo) con la Alma de la
propuesta **A · Membrane** y el preset **TestAlma** (`web/alma-lab/presets/TestAlma.json`), igual que en el WebGPU.
Todo lo nuevo vive en `/Game/SoulCharger/AlmaLab/`. `BP_Alma_SC` y `M_Alma` no se tocan.
Fuentes de los shaders y generadores: `tools/alma_lab/unreal/`.

## 1. Qué va dónde

| Parte del web | En Unreal |
|---|---|
| `shapeAt()` rama `m == 1` + `place()` | **WPO**, Custom `AlmaWPO` (vertex) → `Transform Vector Local→World` → World Position Offset |
| `vs_body`: normal con 2 vecinos | Custom `AlmaNrm` (vertex): `shapeAt` en `p`, `p+t1·e`, `p+t2·e` (e = 0,012), `place()` de los tres, producto cruz. Sale `(n local, voice)` → `Transform` → `VertexInterpolator` |
| `fs_body` | Custom `AlmaPS` (píxel) → Emissive. Unlit · **Opaque** · una cara |
| `particle()` modo 4 + `fs_mote` | malla de 700 quads con WPO analítico (el mismo patrón que `BP_AlmaAura_SC`), material translúcido aparte |
| `audio.js` | rasgos **precalculados por clip** (rms + 3 bandas a 60 Hz) + seguidores y sílabas en el BP |
| `anim.js` | el BP: curvas de `x = t/duración` + resortes del estiramiento y de la gota |

**Vertex (WPO):** cuerpo (`waves6` ×2 + warp de 3 senos), excitación (6 senos, solo si `excite > 0`), los 8 anillos,
hinchazón de la cara que te mira (`frontBulge`), hinchazón del cuerpo (`bodySwell`) y temblor con los agudos (`shiver`).
Después `place()`: estiramiento con volumen constante, gota (`lag`) y aplanado.

**Normales:** las mismas 3 evaluaciones de `vs_body`. No hay pin `Normal` (unlit): la normal viaja por un
`VertexInterpolator` y el Custom de píxel la usa. Para que un solo interpolador alcance (float4 = normal + voz), el
píxel reconstruye `dv.x` y `front` desde la posición: `d = |P − centro| / R − 1` deshaciendo el estiramiento, y
`front = max(dot(dir, Vdir), 0)²`. Así cada Custom del vertex se evalúa una sola vez (gotcha 454: WPO y cada
interpolador se compilan aparte; un Custom conectado a dos salidas corre dos veces).

**Píxel:** luz envuelta (`wrap`) → rampa de 3 colores (`cShadow → cMid → cLight`) → banda de terminador → cavidades y
bultos → relleno cielo/suelo → brillo satinado → luz interior de la voz (más en la cara que te mira y en los anillos) →
borde interpolado (nunca sumado) → blanco de nacimiento (`lift`) → dither R2 de 1/255 en espacio de pantalla.

**Lo que el BP le pasa al material cada cuadro** (parámetros vector, todo en espacio LOCAL del cuerpo):
- `Clock` (reloj real, para el temblor) y `ShapeT` (el tiempo integrado: `shapeSpeed·(1 + speedBoost·env)`, más el empuje de los efectos);
- `Audio` = (env, low, mid, high), ya multiplicados por `react`;
- `Vdir` = dirección hacia el **centro de la cabeza** (la cámara del pawn, no cada ojo) · `Vup`;
- `Stretch` (dir, k) · `Lag` (dir, amt) · `Anim` (excite, flatten, lift);
- anillos: `RipO0..7` = (origen xyz ya normalizado, frente = edad·`rippleSpeed`) y `RipA0/RipA1` = las 8 amplitudes ya
  multiplicadas por `str·react·e^(−edad·rippleDecay)·(1 − smoothstep(2,3, π, frente))`. Lo constante por anillo se
  calcula una vez en el BP, no 10.000 veces en la GPU.

## 2. Optimización para Quest
- **Opaco + unlit + una cara**: cero translucidez en el cuerpo (la Alma actual es translúcida y por eso no se ven los volúmenes).
- Precisión `Full_MaterialExpressionOnly` (el vertex necesita fp32 para las diferencias finitas de la normal; los
  relojes pasan de 3 min).
- **Ningún bucle con tope variable** (gotcha 399: en el Adreno se ve en un ojo): los 8 anillos van con `[unroll]` y tope
  fijo 8; un anillo apagado tiene amplitud 0 y se salta por rama uniforme; un vértice a más de 3 anchos del frente se
  salta (contribución < 0,01 %).
- `acos` aproximado (polinomio de 3 términos + `sqrt`, error < 0,0007 rad) en vez del `acos` exacto.
- Agentes (escuchar / pensar) y signo de voz: fuera (no están en el preset), no se compilan.
- **Costo estimado** (en instrucciones de ALU): `shapeAt` ≈ 25 trascendentes + ~110 de ALU con los 8 anillos
  (~45 en reposo). Vertex: WPO 1× + normal 3× ≈ **600 por vértice hablando**, ~200 en reposo. Píxel ≈ **55**.
  Con 10.242 vértices y el binning de la GPU por tiles, la estimación (escalada desde la medición de `M_HeartScape_SC`)
  es **~0,6 ms en reposo y ~2 ms con 8 anillos**. El resto de la escena es negro, 700 motas y 5 botones → se espera
  **72 fps con margen**. Plan B si no da: malla nivel 4 (`SM_AlmaSphere`, 4× menos vértices) solo mientras habla no se
  puede; se cambia la malla entera y se pierde suavidad en los anillos.

## 3. Malla
`SM_AlmaLabSphere_SC`: icoesfera nivel 5 (10.242 vértices, 20.480 triángulos), radio 50, normales suaves, un UV
constante (sin costuras, sin vértices partidos). Generada con Blender headless (`gen_almalab_meshes.py`). `SM_AlmaSphere`
es nivel 4 y no alcanza para los anillos. Bounds Scale 1,6 (el WPO saca la forma de su caja).

## 4. Partículas (700, puntos suaves, Flow)
**Ni Niagara GPU ni CPU**: una malla estática de 700 quads (`SM_AlmaLabMotes_SC`, UV0 = esquina, UV1 = índice exacto) y
un material **translúcido unlit** que calcula `particle()` modo 4 en el vertex con la misma fórmula y los mismos
hashes del web, y se orienta a la cabeza. Es el patrón de `BP_AlmaAura_SC`: sin simulación, sin estado, una draw call.
Fill rate: motas de 0,85 cm a ~2 m = unos 10-20 px cada una → ~15.000 px translúcidos por ojo, despreciable.
Plan B: menos motas (`moteCount` recorta por índice en el vertex) o más chicas (`moteSize`).

## 5. Audio
- El proyecto no tiene Synesthesia ni ningún plugin de análisis, y no se agrega ninguno.
- El envelope follower del `AudioComponent` (lo que usa `BP_Alma_SC`) da solo el volumen. Además se apaga en PIE sin foco.
- **Elegido: rasgos precalculados por clip**, con el mismo algoritmo de `audio.js`:
  - `tools/alma_lab/unreal/precalc_voz.py` lee el wav;
  - calcula el RMS de 2048 muestras a 48 kHz y las bandas de 80-300, 300-2000 y 2000-8000 Hz (FFT de 2048 con ventana Blackman, dB → `(dB + 78)/46`);
  - lo hace a 60 Hz y lo guarda en arreglos del BP;
  - en el visor no corre nada de análisis.
- El BP hace lo de `audio.js` cada cuadro:
  - `1−e^(−gain·√rms)`;
  - los seguidores con `attack`/`release`;
  - las sílabas con dos seguidores (rápido 8/60 ms, lento 160/300 ms), con `onsetThresh` y `onsetGap`;
  - cada sílaba suelta un anillo (hasta 8, desde un origen al azar cerca de la cara);
  - el empuje de los efectos (`sfxDrive`) con el RMS de los efectos.
- No depende de nada que pueda fallar en el APK: son números y un reloj desde el `Play` del clip.

## 6. Animaciones (Bloom 2,2 s · Exhale 1,8 s · Glide 2,4 s)
- Cada curva es una función de `x = t/duración`, escrita en el BP igual que en `anim.js`:
  - Bloom: `spring(x, 0,36, 10,5)`, excitación `2,4·(1−x)²`, blanco `0,55·(1−x)³`, presencia `smooth(0, 0,55, x)`;
  - Exhale: sube 12 % y cae con `easeInCubic`;
  - Glide: `easeInOutCubic`.
- El estiramiento y la gota salen de la velocidad, con el resorte de `springFreq`/`springDamp` (Euler semi-implícito, como el web).
- **Todas las perillas son variables instance-editable del BP, con el nombre exacto del preset**:
  - `shapeAmp`, `rippleAmp`, `cLight`, `stretchGain`, `inDur`, `attack`…;
  - el BP las empuja al material en el Construction Script y en `BeginPlay`, así se ven en el viewport del editor.
- Puntos de viaje: los 6 del web (`front`, `left`, `right`, `high`, `close`, `side`) relativos al asiento, en un arreglo editable.

## 7. Botones (los del proyecto, no un sistema nuevo)
- **Botones:** `BP_ShareButton_SC` con `bStay` y una placa propia por botón (`TopShare` = un MI con su textura de texto). El texto se genera con `gen_text.py` de la demo.
- **Láser:** `BP_SeqRig_SC` en modo resultados (`ResultsBeam`).
- **El clic:** el mismo `Pick` del menú BDW: hover = `BeamHitActor`, clic = cambió `ResPressN`.
- **Las cinco acciones:**
  - SPEAK: voz V6, cicla `V6_01..03`;
  - STOP: fundido de 0,25 s;
  - APPEAR y DISAPPEAR;
  - MOVE: siguiente punto.
- **Sonidos:** cada acción con su sonido de `Recursos/Audio/Alma/SFX/` (`Alma_In_Bloom_t1`, `Alma_Out_Exhale_t1`, `Alma_Move_Glide_t1`), con los volúmenes del preset.

## 8. Lo que quedó construido (2026-11-21)
- **Valores**: los del export de Beltrán (`presets/alma-lab-settings_Beltran_2026-11-21.json`, `P[1]` + `G` + `S`, voz `V6_03`) y
  los de matte.js desde `presets/TestAlma.json`:
  - `rough` 0,9 · `normalSoft` 0,3 · `shadowLift` 0,2 · `velvet` 1 · `grain` 0,035 · `grainScale` 170;
  - `sheen` queda en 0,1, lo que guardó Beltrán. Mesh 3D sugiere 0: se decide en el visor.
- **Fondo negro puro.** Alma no lee nada de la escena: cuerpo opaco y motas autónomas.
- **matte.js** sin tocar las entradas de los Custom:
  - `normalSoft` se aplica en el vertex (la normal se mezcla con la de la esfera antes del interpolador);
  - Oren-Nayar, sombra levantada, grano fijo que se apaga con la distancia y borde de terciopelo van en el píxel;
  - sus perillas viajan en componentes libres de `DynB`, `Audio` y `Vdir`.
- **Capturas**:
  - `caps/lado_a_lado.jpg`: web contra PIE, en reposo, voz, Exhale, Bloom y Glide;
  - `caps/pie_estados.jpg`: los 8 momentos de la demo automática;
  - `caps/editor_idle.jpg`: el viewport del editor.
- **Costo** (las estadísticas del editor no se leen por MCP; cuenta sobre el HLSL):
  - `shapeAt` ≈ 25 trascendentes + ~110 de ALU con 8 anillos activos (en reposo ~45);
  - vertex: WPO 1× + normal 3× → ~600 por vértice hablando, ~200 en reposo, × 10.593 vértices;
  - píxel: ~85 (Oren-Nayar suma 2 `acos`, `sin` y `tan`);
  - motas: 2.800 vértices, ~60 cada uno; píxel ~8, translúcido.
  - Se esperan 72 fps; hay que confirmarlo en el visor con `VrApi FPS=`.

## 9. Cambiar una voz (o sumar las 86 de la obra)
1. `python tools/alma_lab/unreal/precalc_voz.py <wav o carpeta>`. Los 6 clips del laboratorio siempre van; un wav fuera de `Content/` usa el asset con su nombre en `AlmaLab/Audio/`.
2. En el editor (Claude por el MCP): correr `tools/alma_lab/unreal/cargar_rasgos_mcp.py` con `execute_tool_script` y poner el clip nuevo en la perilla `vo` de `BP_AlmaLab_SC`.

## 10. Probar sin visor
- En la instancia de `BP_AlmaLabPanel_SC`, `bDemo` = true: la demo aprieta sola los cinco botones (`DemoTimes`, `DemoActs`).
- Saca fotos de la vista del jugador en `DemoShots` (`HighResShot` → `Saved/Screenshots/WindowsEditor/`).
- El log marca cada paso con `ALMALAB: boton N` y `ALMALAB: foto N`.
- Dejar `bDemo` en false antes de empaquetar.

## 11. Motas sobre el contorno (2026-11-21, pedido de Beltrán)
- La cáscara ya no es una esfera: cada mota usa el mismo `shapeAt` + `place` del cuerpo en su dirección.
  - Por eso se estira con el viaje y se mueve con los anillos de la voz.
  - El radio del flujo multiplica el contorno deformado.
- El material de las motas recibe los mismos parámetros que el cuerpo, con los mismos nombres. El BP los empuja a los dos componentes.
- Comparación antes y después: `caps/motas_contorno.jpg`.
