# Attracting · análisis y tres mundos nuevos (D, E, F)

2026-11-17 · revisión de dirección de arte, shader móvil y jurado. Solo lectura: no se tocó Unreal ni ningún archivo del proyecto fuera de este informe.
Fuentes leídas: `CLAUDE.md`, guion V5 §7.0-7.5 y §8, las capturas de `AttractWorlds/` y `AttractWorlds/ref/`, y los trackers de `BP_AttractWorld_SC`, `BP_Harp_SC`, `BP_BreathValley_SC`, `BP_BreathBlob_SC`, `BP_HeartScape_SC`, `BP_DrawSea_SC`, `BP_ChladniFloor_SC`, `BP_FluidMedium_SC`, `BP_AttractCall_SC` y `materials-vr.md`.

---

## 1. Diagnóstico

### 1.1 La gramática común de lo que sí es hermoso

Lo que comparten Breath, Heart, Draw y Mind, medido en sus trackers y visto en las capturas:

| # | Regla | Evidencia |
|---|---|---|
| G1 | **Una sola familia de color por etapa.** Cielo, suelo y bruma son el mismo tono en 2-3 valores. El color de la etapa no está pintado en un objeto: **es el aire**. | Breath: lila `#8B9DD0` → `#D9CFE8`. Heart: `#EBD5CF` → `#C4747A`. Draw: `#34443E` → `#5F7B70`. Mind: `#24202B` → `#3A3340` |
| G2 | **La bruma es el dibujante.** La niebla lleva todo al color del cielo; el horizonte no es una línea, es una banda de luz. La profundidad se lee por capas de valor, no por contorno. | Valle: niebla por distancia + altura. Draw: `FogStart` 500, borra el horizonte. Heart: banda clara en el horizonte |
| G3 | **Dos escalas y nada en el medio.** Un campo enorme y calmo (cientos de metros) + un único cuerpo íntimo a 1-6 m (metaball, esfera, célula). Nunca objetos medianos y contables. | Valle: colinas a 90-520 m; metaball a 3,8 m. Heart: esfera a 6 m |
| G4 | **Proporción ancha y baja.** Los relieves miden 10-30 veces más de ancho que de alto. Nada apunta hacia arriba. | Colinas del valle; oleaje de Draw de 22 cm sobre 4-26 m de largo |
| G5 | **Mate, leído por la luz.** La forma se entiende por una luz envolvente sobre una normal analítica. Sin líneas de cresta, sin contornos emisivos, sin brillo especular. | Heart: "la ola se lee por la luz sobre la geometría, no por un degradado según la altura" |
| G6 | **Lento y continuo; el evento es UN pulso.** Períodos de 30-220 s en lo ambiental. La respuesta a un evento es una sola curva suave que viaja (la de Heart: `x²·e^(2(1−x))`). | Valle 31-46 s; haces de Mind 50-220 s; Heart: un pulso por latido |
| G7 | **Irregularidad orgánica.** Nada equiespaciado ni simétrico perfecto: las colinas de Heart cambian de lugar en cada latido; warp en todo. | `Hills`, `Warp`, `Organic` |
| G8 | **Pocos elementos.** 6 gotas, 1 célula con 5 núcleos, 8 haces. Lo contable no pasa de una mano y media. | — |
| G9 | **Centro calmo.** Alrededor del usuario el suelo está quieto; el acontecimiento ocurre al frente y lejos, con el horizonte a la altura de los ojos. | Valle: piso 0 hasta 15 m; Draw `CalmR` 600; Chladni `Calm` 160 |
| G10 | **Vive solo.** Sin interacción ya respira. La interacción modula algo vivo, no enciende algo muerto. | Draw sin Tick, todo en `View.GameTime` |

### 1.2 Por qué las tres versiones fallan

**El problema de raíz es anterior a las tres:** el salar base (`hang_base_s.png`) es el entorno más débil de los cinco. Es un degradado durazno sin relieve visible, sin capas, sin cuerpo cercano, y no figura en la lista de lo que al director le parece hermoso. Las tres versiones **agregaron un gráfico encima de un escenario inerte**. Sin capas ni bruma no hay escala, y lo agregado se lee como interfaz, no como mundo. Los mundos nuevos tienen que **ser** el entorno, no decorarlo.

**A · Cordillera (`ridge_pair3.png`)**
- **Mapeo literal = gráfico de barras.** Una cuerda, un pico, en su azimut, con ancho fijo (`PeakW` 2,8°). Es un ecualizador. Rompe G7 y G8: 17 picos equiespaciados en tres filas que repiten el mismo festón.
- **Proporción invertida (G4).** Picos tan altos como anchos: conos, no lomas. Leen "picos de datos".
- **Sombreado facetado.** La normal por `ddx/ddy` sobre una malla polar comprimida a un arco deja triángulos largos visibles como vetas verticales. Las etapas buenas usan normal analítica interpolada.
- **Línea de cresta blanca.** Un contorno emisivo es dibujo vectorial; rompe G5.
- **Franja flotante.** La banda tiene borde inferior visible sobre el piso: no nace del suelo, está pegada al horizonte. La niebla no la integra (mismo valor que el fondo, G2).
- **El sol** es una elipse crema de borde duro con un reflejo rectangular: recorte de papel.
- **El instrumento tapa el mundo.** Las 17 cuerdas grises gruesas cruzan toda la vista como barrotes.

**B · El sol (`sun_b_s.png`)**
- **Anillos concéntricos = diana, logotipo, arcoíris.** Nueve bandas de ancho parecido, perfectamente circulares, que alternan rosa, gris y naranja. La alternancia de tonos rompe G1; la geometría perfecta, G7.
- **Plano.** Está pintado en la cáscara del cielo y el piso lo corta con una línea recta. El suelo no recibe su luz ni lo refleja: es una calcomanía detrás del horizonte.
- **No hay materia.** Turrell haría UN disco sin anillos. Aquí la carga se muestra como un indicador de progreso radial.

**C · La espiral (`spiral_pair2.png`)**
- **Objetos contables a escala media.** ~25-96 perlas de 8 cm a 3 m: exactamente el rango que G3 prohíbe. Se cuentan, por lo tanto son "bolitas".
- **Dos tonos salpicados** (amarillo y rosa) = confeti. Cada perla con su borde y su grumo: ruido visual.
- **Un eje de 1 píxel** blanco en el centro: se lee como gizmo del editor.
- **El mundo no cambia.** El fondo en t = 0 y al final es idéntico. Se acumula por conteo, no por transformación del aire.

**Los siete modos de falla** (los uso como lista de control en §3):
F1 mapeo literal nota → objeto · F2 líneas y bordes duros · F3 series contables y equiespaciadas · F4 entorno inerte con un agregado encima · F5 sin bruma ni capas · F6 más de una familia de tono · F7 nada vive si no se toca.

**Dos notas de dirección que valen para cualquier versión:**
- Usar el **hang** (`InstrumentType` 1), no el arpa: el hang queda bajo la línea de mirada y no tapa.
- El color por nota del instrumento recorre 150° de tono (coral → lavanda, `NoteHueRange` −150). Dentro de Attracting conviene cerrarlo a la familia ámbar (unos 35°), o el propio instrumento rompe G1.

### 1.3 Dónde cae Attracting en el arco

Orden: Entering (azul claro, valle) → Recognizing (rosa claro, membrana) → Loving (violeta **oscuro**, sumergido) → **Attracting (ámbar)** → Surrounding (verde **oscuro**, mar).

- Viene de lo oscuro y sumergido, y Alma dice que ahora se activa el cuerpo. Attracting es **salir a la superficie y que amanezca**.
- Los vecinos ya usaron tierra (valle), membrana, agua profunda y superficie de mar. A Attracting le queda **el aire y la luz**. Otro océano entre Heart y Draw sería redundante; por eso descarté una "marea cimática" pese a ser lo más fácil de construir.
- Arco de luminancia propuesto: **empieza en penumbra ciruela (hereda de Loving) y termina en campo ámbar pleno**. Lo que el usuario construye es, literalmente, la luz. Además da contraste antes del verde oscuro de Surrounding.

---

## 2. Referencias (investigadas) y el principio que tomo de cada una

| Referencia | Principio extraído | URL |
|---|---|---|
| **Bloom** (Eno / Chilvers) | El toque deja un patrón que **se repite y se desvanece**; si no se toca, la pieza sigue sola. El eco de 8 s del esqueleto ya lo hace en sonido: falta que el mundo también lo repita. | https://scalar.usc.edu/works/bloom-hd-app-preservation/brian-eno-and-peter-chilvers |
| **Chromasonic Field** | Luz y sonido son **la misma señal**; el espacio son velos translúcidos repetidos, cada uno con una fuente de luz y un sonido. Base directa de la propuesta E. | https://blooloop.com/immersive/news/chromasonic-field-immersive-wellness-experience-los-angeles |
| **James Turrell**, Ganzfeld / Breathing Light | La luz como materia: en sus palabras, "light can hold a volume, and have a surface". Sin profundidad ni horizonte, el color ocupa el aire. Es el final de las tres propuestas. | https://www.technologyreview.com/2014/04/19/112003/enlightened-spaces/ · https://www.lacma.org/art/exhibition/james-turrell-breathing-light |
| **Olafur Eliasson**, Beauty / The weather project | Un fenómeno atmosférico reducido a dos componentes (bruma + una luz), y lo que se ve depende de dónde está el espectador. | https://theartstory.org/amp/artist/eliasson-olafur/artworks/ |
| **Tónandi** (Sigur Rós × Magic Leap) | Los sonidos **ya están en el espacio, visibles y esperando**: es la frase de Alma en §7.4. Pocas criaturas suaves, no un sistema de partículas. | https://www.magicleap.com/experiences/tonandi · https://floodmagazine.com/52543/a-visit-to-tonandi-sigur-ross-virtual-world/ |
| **SoundSelf** (Robin Arnott) | El lazo de trance: la respuesta es inmediata y sostenida, y sigue al tono mientras dura, no solo al ataque. | https://gdcvault.com/play/1024156/Designing-a-Trance-Meditation-and |
| **Rez / Area X** (Mizuguchi) | Cada acción devuelve a la vez sonido, luz y vibración sincronizados; la sinestesia es la mecánica. | https://www.vice.com/en/article/rez-designer-tetsuya-mizuguchi-wants-to-make-magic |
| **Lumen** (Framestore) | "Donde pongo la atención, algo bueno le pasa al entorno", y el crecimiento es procedural: no hay dos sesiones iguales. | https://framestore.com/work/lumen |
| **Panoramical** (Ramallo / Kanaga) | El paisaje **es** el instrumento: cada control mueve a la vez imagen y música, sin meta. | https://panoramical.pages.dev/about/ |
| **Cosmic Sugar** (D. Lobser) | Controles mínimos, espacio de posibilidades hondo; el mando como atractor. | https://vrscout.com/news/relaxing-vr-art-game-cosmic-sugar-lets-you-sculpt-light/amp |
| **Tarik Barri**, Versum | La unión de sonido e imagen tiene que ser emocional, no solo técnica (no basta con sincronizar). | https://clotmag.com/computing-art/tarik-barri |
| **Ryoichi Kurokawa** | Naturaleza capturada y reconstruida; componer luz y sonido para "diseñar el tiempo". | https://www.seditionart.com/magazine/interview-ryoichi-kurokawa-synesthetic-experience |
| **Refik Anadol**, crítica a Unsupervised | **Antirreferencia.** El fluido que se mueve sin causa se lee como salvapantallas. Todo movimiento debe tener una causa que el usuario reconozca como suya. | https://www.e-flux.com/criticism/527236/refik-anadol-s-unsupervised |
| **Aurora**, estructura de cortina | Una lámina delgada vista de canto: brilla más **donde se pliega** en la línea de visión. Es la receta óptica de E. | https://cse.ssl.berkeley.edu/artemis/mission-aurora-explain.html |
| **Ondas de Faraday / cimática** | La frecuencia decide la simetría y la finura del patrón; dos frecuencias a la vez lo vuelven complejo. Graves = pliegues anchos; agudos = finos; un acorde = interferencia. | https://www.physics.utoronto.ca/~nonlin/faraday.html · https://leonardo.info/reviews_archive/apr2007/water_harle.html |
| **Bioluminiscencia de dinoflagelados** | Respuesta al toque en 15-22 ms, subida de ~10 ms, apagado en 200-400 ms. Es la envolvente del destello: ataque inmediato, cola corta, sin estrobo. | https://www.frontiersin.org/articles/10.3389/fmars.2023.1299602/full |
| **Dunas que cantan** | Un paisaje que emite una nota grave (70-105 Hz) cuando se mueve: el terreno como cuerpo resonante. | https://thesis.library.caltech.edu/5891/ |

No encontré documentación fiable de cómo se usaban las manos en Tónandi ni del detalle de Bloom: Open Space; no apoyo nada en eso.

---

## 3. Tres propuestas nuevas

### Lo que comparten (esqueleto de `BP_AttractWorld_SC`, un `Mode` nuevo por propuesta)

- **Se reutiliza tal cual:** `AwSense`, `AwNote`, `Charge`/`Shown` con resorte, `Flash`, `Drift` con piso autoral, el eco de 8 s con la voz oculta, el bordón por `Progress`, las fases y la coda.
- **El hang como brújula.** Cada voz tiene un azimut de mundo `AZ[i]` que sale del ángulo real de su pad en el hang (`PadLoc`), comprimido a un arco frontal de ±105°. El ding va al centro. Como las notas suben en zigzag del pad cercano al lejano, **el tono queda ligado a la profundidad**: graves = cerca, a los lados, ancho; agudos = lejos, al frente, fino. Golpear a la izquierda enciende la izquierda del mundo. No se explica: se descubre.
- **Lo que empuja el Blueprint por cuadro** (salida `RGBA` de cada VectorParameter, como ya se aprendió):
  - `Sh0`, `Sh1` = `Shown[0..7]` · `Sh2` = (`Shown[8]`, `Progress`, `Coda`, fase del bucle 0-1).
  - `Fl0`, `Fl1`, `Fl2.x` = `Flash[i]` (ya decae en el BP; el eco entra con `EchoFlash`).
  - `Fa0`, `Fa1`, `Fa2.x` = **edad** en segundos desde el último toque (tope 8). Edad y no tiempo absoluto: las entradas de un Custom van en media precisión en el Quest.
  - `Az0`, `Az1`, `Az2.x` = azimuts, una vez en el arranque.
- **Respuesta en ≤ 100 ms:** `AwSense` corre por cuadro y el parámetro llega en el mismo cuadro (14-28 ms). La envolvente visual del destello es `(1 − e^(−edad/0,03)) · e^(−edad/τ)`: llega al 95 % en 90 ms y no hace estrobo.
- **Materiales:** unlit, opacos, `MFPM_Full_MaterialExpressionOnly`, dither de ±0,5/255 al final (los degradados oscuros y amplios bandean en 8 bits), compresión suave de luminancia `c/(1 + c·Knee)` para no quemar a blanco.
- **Final común:** en la coda el eco repite toda la melodía mientras el mundo responde solo, y después la luz **viene al usuario** hasta ser un campo ámbar total (Ganzfeld) durante `EndHold`. Ese es el gesto de Attracting: lo que se llamó, llega.

**Paleta común** (familia ámbar, tono 15-42°; aproximada, se ajusta en visor):

| Momento | Cenit | Horizonte | Suelo | Luz |
|---|---|---|---|---|
| t = 0 (hereda de Loving `#24202B`) | `#2A2030` | `#5A3A3C` | `#33262B` | brasa `#B4553A` |
| mitad | `#4B3440` | `#E0935A` | `#5A3B36` | ámbar `#F2A65A`; graves `#E07A3F`; agudos `#F7D7A6` |
| coda / Ganzfeld | `#F0A860` | `#F9D9A8` | `#F4B56E` | crema `#FBE7C6` |

Sale hacia Surrounding por el velo verde (`#5F7B70`).

---

### D · «Contraluz» — un mar de bruma que amanece donde se toca

**Premisa.** Todo ya está ahí, esperando sin luz, como dice Alma. El usuario está sentado en la orilla de un mar de bruma que apenas se distingue de la noche. Cada nota abre un **pozo de luz detrás de la bruma**, en la dirección del pad que tocó, y la luz traza un camino sobre el suelo mojado hasta sus pies. No se atraen objetos: se atrae el amanecer, y cada cual arma el suyo.

**Qué se ve**
- **t = 0.** Penumbra ciruela. Tres capas de lomas de bruma, bajas y anchas, casi del mismo valor. Una línea de brasa muy tenue en el horizonte. Las lomas ruedan despacio (períodos de 60-120 s). El suelo cercano es un espejo oscuro y quieto.
- **Cada nota (inmediato).** Detrás de la capa que le toca a esa voz se enciende un resplandor ancho (20-35°). Las lomas que quedan delante se recortan a contraluz y las de atrás se bañan. En el espejo, el reflejo del pozo se alarga hacia el usuario y un brillo lo recorre **desde el horizonte hasta el hang** en ~1,2 s. Decae en 3 s a su carga.
- **Acumulado.** Cada pozo conserva su luz (`Shown[i]`) y las lomas de su sector crecen hasta un 60 % (multiplican el relieve que ya hay, no levantan un pico). Quien tocó graves tiene un amanecer cercano y profundo a los lados; quien tocó agudos, uno lejano y pálido al frente. El eco vuelve a encender los pozos más tenues: relámpagos de calor que repiten la melodía.
- **Mitad.** 4-6 pozos encendidos a profundidades distintas; las capas se separan por color (cerca marrón ámbar, lejos crema); varios caminos de luz convergen en el usuario.
- **Coda.** El hang se oculta. La melodía se repite como una cadena de resplandores. La niebla avanza (`FogStart` de 300 m a 0 en 8 s) y todo se disuelve en ámbar.

**Dónde.** Suelo plano y calmo hasta 25 m. Capas de bruma a 60-140 m (6 m de alto), 180-320 m (18 m) y 380-600 m (45 m): cada una asoma 3,5-5° sobre la anterior. Horizonte a la altura de los ojos. Los caminos de luz caen en la mitad inferior del campo visual, que es donde mira quien toca.

**Receta**
- **Malla:** `SM_BreathValleyV2_SC` (disco polar, 21.601 vértices, 640 m) con **material nuevo** `M_AttractContraluz_SC`; no se toca el de Breath. Cielo: `/Engine/BasicShapes/Sphere` × 2000 con el mismo material y `Part` 1, `bTreatAsBackgroundForOcclusion`. Se oculta el salar.
- **VS (WPO + gradiente analítico al píxel, patrón de `DrawSea`):**
```
m    = smoothstep(40m, 150m, r)                          // centro calmo
h    = Σ_{j=1..4} A_j · sin(dot(p.xy, K_j) + W_j·T + φ_j)  // largos 150-400 m, períodos 60-120 s
lift = 1 + 0.6 · Σ_i Sh[i] · exp(-(wrap(az - AZ[i]) / 0.6)²)   // ventana ±35°, ancha
z    = m · band(r) · (0.5 + 0.5·h) · Hcapa(r) · lift
grad = derivada analítica de z → VertexInterpolator
```
- **PS:**
```
float3 Wells(float3 d){ float3 c = 0;
  for (i = 0..8){ float3 L = dir(AZ[i], EL[i]);            // elevación 1-5° según capa
    float lobe = exp((saturate(dot(d,L)) - 1) * K[i]);     // K 6 (graves) … 18 (agudos)
    c += WCol[i] * lobe * (Sh[i]*Glow + Fl[i]*FlashGain); }
  return c; }
float3 Air(float3 d){ return lerp(HorCol, ZenCol, pow(saturate(d.z*3 + 0.1), SkyPow))
                              * (0.35 + 0.65*Prog) + Wells(d); }
// suelo
surf  = lerp(ShadowCol, LitCol, pow(dot(N, Lsoft)*0.5 + 0.5, Wrap));     // mate
R     = reflect(V, N); R.z = abs(R.z);
surf += Air(R) * Wet * pow(1 - saturate(dot(-V, N)), 3);                 // camino de luz
surf += Σ_i Fl[i] * WCol[i] * gauss(r - (Rfar - Fa[i]*SheenSpd), SheenW) * win_i(az);  // brillo que viene
f     = 1 - exp(-max(dist - FogStart, 0) * FogDens);
out   = lerp(surf, Air(V), f);                                           // Part 1 (cielo): out = Air(V)
```
- **Costo estimado:** VS trivial (4 senos + 9 ventanas en 21.600 vértices). PS de suelo ~150 instrucciones (18 `exp`), cielo ~70. Cero translucidez, una pasada por píxel. Espero menos de 4 ms de GPU; entra con holgura en 72 Hz.
- **Riesgo principal:** que se lea como "amanecer sobre cerros" de aplicación de bienestar, y que se parezca en composición a Entering (llano + lomas lejanas). Lo separan la clave baja, el contraluz, las lomas que ruedan y que no hay disco de sol. Segundo riesgo: destellos demasiado bruscos en penumbra (limitar `FlashGain`).

**Cómo evita cada falla.** F1: la nota no crea geometría, enciende aire; ventanas de 35° que se solapan. F2: ni una línea; las siluetas salen de la niebla. F3: nada contable; 9 pozos anchos que se funden. F4: el mundo entero cambia de valor. F5: es bruma y capas por definición. F6: una familia. F7: las lomas ruedan sin que nadie toque.

---

### E · «Velos» — cortinas de luz que resuenan sobre un espejo

**Premisa.** El aire tiene telas. Tres velos de luz ámbar descansan plegados sobre el horizonte, y debajo hay un espejo de agua. Cada nota es un soplo: el velo se levanta donde se tocó, se pliega y la ondulación corre por la tela mientras la nota dura. Lo que se atrae es la tela misma, que sube, rodea y al final se cierra sobre el usuario como una cúpula. El mundo es el instrumento a otra escala: una membrana que vibra.

**Qué se ve**
- **t = 0.** Penumbra ciruela arriba y abajo: el espejo duplica el cielo y el usuario flota entre los dos. En el horizonte, una banda tenue de 3° de alto: los velos dormidos, con un pliegue lento.
- **Cada nota (inmediato).** En el azimut del pad, el borde superior del velo de su registro sube 6-10° con arranque inmediato. Nace un pliegue (una arista más clara, donde hay más tela en la línea de visión) y un pulso de brillo corre por el velo hacia los dos lados a ~40°/s. La ondulación del pliegue dura lo que la nota (T60 del hang, ~3 s) y es más lenta en graves que en agudos. El espejo lo devuelve duplicado y un anillo suave sale del pie del hang.
- **Acumulado.** Cada voz deja altura y pliegue permanentes en su zona. **Graves = velo del fondo**, alto, de pliegues anchos y lentos, terracota. **Medios = velo central**, ámbar. **Agudos = velo delantero**, bajo, de pliegue fino, crema. Un acorde es una interferencia de pliegues. La forma final de los tres velos es el registro de lo que se tocó.
- **Mitad.** Velos a 15°, 28° y 40° de altura con siluetas anchas y distintas; el espejo lleno de luz invertida.
- **Coda.** La melodía vuelve como pliegues que recorren los velos. Los bordes se arquean hasta el cenit y se cierran: una capilla de luz. Después, ámbar uniforme.

**Dónde.** Alrededor, con la energía en ±110° al frente. Los velos están "en el infinito" (sin paralaje); la referencia espacial la da el espejo, 120 cm bajo los ojos, con centro calmo de 6 m.

**Receta**
- **Mallas:** `SM_GanzShell` × 180 para el cielo y `SM_HeartMembraneLite_SC` plana para el espejo, las dos con **el mismo material** `M_AttractVelos_SC` (`Part` 0 espejo, 1 cielo). Como el cielo es analítico, **el reflejo es exacto y gratis**: el suelo evalúa la misma función con la dirección reflejada.
- **PS (núcleo):**
```
float Veil(float az, float el, int k){            // k: 0 fondo (voces 0-2), 1 medio (3-5), 2 frente (6-8)
  float u = az, du = 1, Hn = 0, run = 0;
  for (i en las 3 voces del velo k){
    float w  = exp(-pow(wrap(az - AZ[i]) / 0.9, 2));          // ventana ±50°
    float a  = (Sh[i]*FoldAmp + Fl[i]*FoldKick) * w;
    float ph = M[i]*az + Spd[i]*T + Ph[k];                    // M 2-3 graves … 9-14 agudos
    u  += a * sin(ph) / M[i];
    du += a * cos(ph);
    Hn += w * (Sh[i]*Hgain + Fl[i]*Hkick);
    run += Fl[i] * exp(-pow((abs(wrap(az - AZ[i])) - Fa[i]*RunSpd) / RunW, 2));
  }
  float dens = 1.0 / (0.35 + abs(du));                        // pliegue = más luz
  float H    = H0[k] + Hn + Hprog[k]*Prog + 0.02*sin(2*u + 0.1*T);
  H          = lerp(H, 1.7, Coda*Coda);                       // cierre de cúpula
  float x    = el / H;
  float body = exp(-x*Fall) * smoothstep(1.0, 0.55, x);       // base luminosa, borde alto difuso
  return body * (dens*Gain + run*RunGain);
}
float3 Sky(float3 d){
  float az = atan2(d.y, d.x), el = asin(d.z);                 // costura de atan2 detrás del usuario
  float3 c = lerp(HorCol, ZenCol, pow(saturate(el*2), SkyPow)) * (0.3 + 0.7*Prog);
  for (k = 0..2) c += VeilCol[k] * Veil(az, el, k);
  return c; }
// espejo: N = normal de anillos suaves (ranuras de onda de Heart, amplitud 0,3 cm) + oleaje mínimo
R = reflect(V, N); R.z = abs(R.z);
out = lerp(FloorCol, Sky(R) * MirrorGain, Fresnel(V, N));
```
- **Costo estimado:** por píxel 9 ventanas + 9 pares seno-coseno + 3 perfiles + 9 pulsos: ~40 funciones trascendentes, una sola evaluación (cada píxel es cielo o espejo). Estimo 2-3,5 ms de GPU. Si se pasa, los sumatorios por azimut bajan al vértice de la cáscara. Cero translucidez.
- **Riesgo principal:** dos. (1) Que parezca fondo pintado, sin materia, o una aurora de catálogo: lo evitan el color (ámbar, seda a contraluz, no verde), que no hay rayos verticales y, sobre todo, el espejo. (2) La función de pliegue es sensible: `1/|du|` mal acotada da líneas duras (cae en F2) y bordes de altura angostos dan una línea de horizonte de visualizador (cae en F1). **Mitigación obligatoria:** portar la función a numpy y renderizar láminas equirrectangulares de t = 0, mitad y coda **antes** de abrir Unreal, como se hizo con el valle y el salar.

**Cómo evita cada falla.** F1: las voces excitan modos de pliegue en ventanas de 50°, no posiciones. F2: borde alto difuso; el pliegue se acota con el 0,35. F3: tres velos continuos. F4: cielo y suelo son el fenómeno. F5: base luminosa en el horizonte = la banda de Heart. F6: 18-40° de tono. F7: los pliegues derivan solos.

---

### F · «Astro» — nueve gotas que se juntan en un cuerpo de luz

**Premisa.** La lectura más directa de Attracting: lo disperso viene y se une. Nueve gotas de luz flotan separadas sobre el espejo, una por cada voz del hang. Cada nota llama a la suya: la gota late, crece y se acerca a las demás hasta fundirse con ese cuello blando de los metaballs de Entering. Al final hay un solo cuerpo, y ese cuerpo es el sol del lugar: el usuario armó el astro que lo ilumina. Retoma el metaball de la etapa 1 con la lógica invertida (allá la respiración junta y separa; acá lo tocado se queda junto).

**Qué se ve**
- **t = 0.** Penumbra. Nueve gotas mate de ~25 cm de radio en un arco suelto a 9-14 m, bajas sobre el espejo, con un charco de luz tenue debajo de cada una. Derivan como las gotas de Breath.
- **Cada nota (inmediato).** Su gota se hincha un 30 % con un rebote, tiembla a la frecuencia visible de la nota (4-13 Hz, la `NoteVibHz` del hang), se aclara y da un paso hacia el punto de reunión. Un anillo nace en el espejo debajo. Al entrar en rango, se tiende el puente con la vecina.
- **Acumulado.** El radio de cada lóbulo es su carga: el cuerpo final tiene la forma del histograma de lo tocado. El cielo y el espejo se aclaran con `Progress` porque el cuerpo es la fuente de luz (degradado centrado en él y un camino de luz en el suelo hasta el usuario).
- **Mitad.** Un racimo de 4-6 lóbulos fundidos y 3-4 satélites que orbitan lento.
- **Coda.** El cuerpo, de ~1,8 m de radio, repite la melodía latiendo lóbulo por lóbulo; sube, se aclara y su luz ocupa todo.

**Dónde.** Al frente, a 10-12 m, centro a unos 8° sobre el horizonte. No más cerca: el proxy del raymarch es de una cara y a menos de ~2,5 m la cámara entra en él.

**Receta**
- **Cuerpo:** duplicar `M_BreathBlob_SC` → `M_AttractAstro_SC` (mismo raymarch, misma cobertura de borde `EdgeAA`, mismo sombreado mate claro/sombra con `ColorLight` `#FBE3C0` y `ColorShadow` `#8A4A3A`). Cambia el origen de los centros: en vez del camino curl, 9 vectores `C0..C8` (xyz local, w = radio) que el Blueprint calcula y empuja por cuadro:
```
// BP, por voz:  pos_i = lerp(Home_i, Gather + Lobe_i * Rbody, ease(Shown[i])) + deriva
//               rad_i = R0 + Rgain*Shown[i] + Rkick*Fl[i]*rebote(Fa[i])
// Custom:
float d = 1e9; for (i = 0..8) d = smin(d, length(p - C[i].xyz) - C[i].w, Smooth);
// march acotado a la esfera envolvente, 48 pasos como tope, normal por gradiente; salida float4(nrm, cov)
```
  Proxy: `/Engine/BasicShapes/Sphere`, escalada a la extensión del racimo (la cuenta de `ApplyProxy`).
- **Entorno:** el mismo espejo y cielo analítico de E sin velos, con un término de luz centrado en el cuerpo y su reflejo alargado; anillos en las ranuras de onda de Heart.
- **Costo estimado:** el metaball de Entering cuesta 7 ms llenando ~65° de la vista. Aquí, a 10-12 m, el racimo abierto ocupa ~33° y el cuerpo final ~18°: estimo 2,5-5 ms con 9 esferas por paso, más ~1,5 ms de entorno. Es el más caro de los tres y el único con translucidez.
- **Riesgo principal:** es **un objeto, no un mundo**. Quien toca mira hacia abajo, al hang, y un cuerpo de 18° a 10 m pide mirada directa: mundo e instrumento compiten. Además reutiliza el protagonista de la etapa 1, y en t = 0 las nueve gotas rozan la falla F3 (las salva ser pocas, grandes, mate y que se funden).

**Cómo evita cada falla.** F1: parcial; una voz = una gota es literal, pero el resultado es una forma única, no una serie. F2: sin líneas. F3: 9 que terminan en 1. F4: parcial; el entorno cambia solo en luz. F5: bruma del cielo analítico. F6: una familia. F7: deriva y respiración propias.

---

## 4. Recomendación

**Orden: 1.º E «Velos» · 2.º D «Contraluz» · 3.º F «Astro».**

- **La que llevaría a un festival: E «Velos».**
  - Es la única que **no repite nada** de la obra: las otras etapas ya son tierra, membrana, agua honda y mar; esta es aire y luz sobre un espejo.
  - Es la más **musical**: el velo vibra mientras la nota suena, con el pliegue más lento en graves y más fino en agudos. El usuario ve su sonido, no un indicador de que sonó.
  - Es la más Turrell: planos de luz, ningún objeto, y un final de arquitectura (la cúpula que se cierra) que se recuerda.
  - Responde donde mira quien toca: el espejo ocupa la mitad inferior de la vista.
  - Su debilidad es de ejecución, no de idea: si el pliegue sale mal, cae en las fallas de B (bandas planas). Necesita la prueba en numpy y 2-3 pasadas en visor.

- **La que más probablemente se ve bien al primer intento con un material hecho por script: D «Contraluz».**
  - Es la gramática que el proyecto ya domina (lomas anchas + niebla hacia el color del cielo), con malla existente y una matemática tolerante: lóbulos gaussianos anchos sumados a la niebla casi no pueden verse mal.
  - Es la más barata y la única con profundidad real por capas, que en el visor rinde más que cualquier cielo pintado.
  - Su techo es más bajo: es un amanecer, y recuerda en composición a Entering.

- **F «Astro»** es la más querible y la lectura más clara del guion, pero es un protagonista sin mundo, la más cara y compite con el instrumento por la mirada. Si después se extraña un cuerpo cercano, el astro puede entrar como fuente de luz de D o de E, en una segunda vuelta y no en la primera.

**Camino sugerido:** construir D primero (un día, deja resueltos el cielo analítico, el empaquetado de voces, la brújula del hang y el final en Ganzfeld, que E reutiliza enteros) y montar E sobre esa base con la función de velos ya probada fuera de Unreal. Si solo hay tiempo para una y sin visor: D.

**Pendiente que ninguna propuesta resuelve y hay que decidir aparte:** el guion §7.4 todavía describe el secuenciador (beam, esferas, SAVE, "this is your melody"). Las tres conservan la coda con la melodía repetida, así que `VO_28` sigue valiendo; `VO_27` y la demostración `GHOST_ATTRACT` hay que reescribirlas para el hang.
