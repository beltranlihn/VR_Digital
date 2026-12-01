# E6 · El polvo del Entorno Elegante (2026-11-22)

El pedido de Beltrán:
- polvo y partículas que no sean "un genérico sprite con puntitos alrededor";
- "motas muy chicas, medias translúcidas, unas un poquito más grandes pero más borrosas";
- inmersivo, pero como acompañamiento.

El polvo hace visibles el viento (la misma `WindDir` de las ondas) y la luz baja.

## Cómo está hecho

Sigue la receta de Breath (`M_ValleyDust_SC`): miles de quads en una malla, una sola llamada de dibujo, todo el movimiento en el
VS y nada de Niagara.

| Pieza | Qué es |
|---|---|
| `SM_ElegPolvo2_SC` | 4728 quads y 18.912 vértices (`tools/entorno_elegante/gen_polvo.py` + `gen_polvo_mesh.py`) |
| `M_ElegPolvo_SC` | Copia de `M_ElegTerreno_E5_SC`: reusa `ElegWPO5` con sus packs y la textura de poses. Agrega `PolvoVS` (`hlsl/PolvoVS.hlsl`) y `PolvoPS` (`hlsl/PolvoPS.hlsl`). AlphaComposite, unlit, two-sided, sin niebla. |
| Componente `Dust` | En `BP_EntornoElegante_SC`. La función `ApplyDust` corre al final del CS. |

`ApplyDust` empuja al componente:
- los mismos packs del terreno: `LightDir`, `PMov`, `PSwell2`, `PPose`, `PSalida`;
- los del polvo: `PDust1`, `PDust2`, `PDust3`;
- los colores `ColSheen` y `SkyGlow` (las perillas de color de E5f).

### Las cuatro capas

| Capa | Cuántos | Dónde | Tamaño | Cómo se ve |
|---|---|---|---|---|
| Motas finísimas | 4000 | Caja de ±5 m, 0,15-3,2 m de alto; se ven de 1 a 5,5 m del ojo | 1-3 mm | Brillo por dispersión hacia adelante (Henyey-Greenstein, g 0,72): se encienden a contraluz |
| Medias | 400 | Caja de ±25 m; se ven de 3 a 25 m | 1-2 cm | A la deriva, un 30 % más rápidas que el viento base |
| Bokeh | 28 | Caja de ±2,3 m, 0,6-2,2 m de alto | 1,6-3 cm | Discos muy blandos, lentos (×0,25). Fundido entre 0,8 y 1,0 m: nunca más cerca de 0,8 m |
| Velos de cresta | 300 | Anclados a vértices de cresta de las filas 1-6, de 30 a 455 m, solo en lomas | — | Ver abajo |

Los velos copian los atributos de su vértice de cresta (Str, Dz/Ph, Mv/Tone y el texel de poses). Con eso, `ElegWPO5` les da el
mismo desplazamiento que al terreno (pose, onda y morph): el velo sigue a su loma.
- Nacen en el filo, se estiran a favor del viento, suben y se deshacen. Cada uno tiene un ciclo de 9-17 s.
- Las ráfagas los avivan. Son el producto de dos senos lentos, con períodos de 53 y 37 s, escalados por `GustRate`.

### Fijo en el mundo
- La posición sale de `LocalPosition` más viento × tiempo más un meandro, envuelta en una caja centrada en el asiento (no en la
  cámara). El borde de la caja tiene un fundido.
- La cámara solo orienta el sprite y decide los fundidos por distancia. Nada sigue a la cabeza.

### Antialias
- Radio mínimo de 1,25 px. `PDust3.z` = píxeles por radián: 0 equivale a Quest 3 (1400); en las capturas del editor se usa 680,
  con la perilla `DustPxPerRad` en 9-Medicion.
- Por debajo de ese tamaño, el alfa baja con la raíz del tamaño. Con el área pura, las motas desaparecían del todo.

## Costo
- Instrucciones (fxc SM5): VS `PolvoVS` 211 + `ElegWPO5` 94 slots por vértice, sobre 18.912 vértices. PS `PolvoPS` 32.
- Overdraw estimado por ojo: unos 120 kpx (motas 6, medias 2, bokeh 10, velos 100), cerca del 2,6 % de la pantalla, en una sola capa.

## Perillas (categoría A-Polvo)

| Perilla | Valor de partida |
|---|---|
| `DustAmtFine` | 0,8 |
| `DustAmtMid` | 0,4 |
| `DustAmtBokeh` | 0,06 |
| `SpindriftAmt` | 0,35 |
| `DustSize` | 1 |
| `WindSpeed` | 40 cm/s |
| `SunGlintAmt` | 1 |
| `GustRate` | 1 |

El viento es `WindDir` (8-Textura).

## Lectura honesta
- Con los valores de partida, en la captura el polvo cambia como mucho 4 niveles de gris.
  - Mirando al sol, el aire ya está casi en blanco y la mota no tiene contra qué brillar.
  - Las medias, a 3-25 m, son de 1-2 px.
- Los recortes de la hoja usan cantidades ×2 a ×5 para mostrar la forma.
- Hay que ajustarlo mirando en el visor.
- Con 400 motas, las medias son las más flojas: si no se notan, subir `DustAmtMid` o la cantidad en `gen_polvo.py`.

**Hoja:** `caps/E6_hoja_polvo.png`.

## E6b (2026-11-22): visible en los 360°

Beltrán en VR Preview: "ni se notan; tienen que estar a todo alrededor mío, siendo parte del environment, no solo al frente".

**Qué cambió:**
- **El brillo no depende del sol.**
  - Brillo de base 0,55 en todas las direcciones. La dispersión hacia el sol suma, con hg recortado a 3.
  - El color de la mota en sombra es `ColSheen × cálido(DustTint) × (1 − 0,75 DustContrast)`: polvo más oscuro y cálido que el aire.
  - Hacia el sol, la mota brilla por encima del cielo y satura un poco.
- **Perillas nuevas** (A-Polvo): `DustContrast` (0,8) y `DustTint` (0,5).
- **Packing:** `PDust3` = (`WindDir` en grados, `DustTint`, px por radián, `DustContrast`). El VS calcula el `sincos` del viento.
  - Cirugía en `ApplyDust`: se borraron los nodos `Cos`/`Sin` y se conectaron los getters.
- **Malla `SM_ElegPolvo3_SC`:**
  - 4000 finas (±5 m);
  - 2500 medias (caja de ±20 m, de 0,2 a 6 m de alto, fundido entre 17 y 20 m);
  - 40 bokeh;
  - 600 velos repartidos parejo en azimut (10-24 por cada tramo de 10°, filas 1-8, hasta 890 m).
  - Son 28.560 vértices.
- **Radio mínimo:** 1,5 px en las finas y 2,5 px en las medias. Velos un 20 % más cortos.
- **Valores de la instancia** (los que subió el coordinador, más el contraste):

| Perilla | Valor |
|---|---|
| `DustAmtFine` | 3 |
| `DustAmtMid` | 2 |
| `DustAmtBokeh` | 0,3 |
| `SpindriftAmt` | 1 |
| `DustSize` | 1,6 |
| `DustContrast` | 0,8 |
| `DustTint` | 0,5 |

- `set_properties` sobre la instancia SÍ vuelve a correr el CS: las capturas cambian con cada valor.

**El sol está en yaw 45.** En la hoja de E6, "al sol" (yaw 135) era en realidad un costado.

**Medido** (píxeles con polvo visible, más de 15 niveles, por vista): al sol 3554, de espaldas 2498, izquierda 2481, derecha 2585,
arriba 2757. En E6 eran casi 0.

**Costo:** VS 218 + 94 slots por vértice; PS 43. Overdraw estimado entre 3 y 4 % por ojo.

**Hoja:** `caps/E6b_hoja_polvo.png`. `SM_ElegPolvo2_SC` queda sin uso.

## E6c (2026-11-22): motas claras y translúcidas, sin velos

Beltrán: "las motas en sombra se ven sucias, hazlas más claras. Esas líneas de sombras en las lomas se ven horribles. Solo
quiero partículas translúcidas moviéndose suave".

**Qué cambió:**
- **Fuera los velos de cresta.** Salieron de la malla (`SM_ElegPolvo4_SC`: 4000 finas, 2500 medias y 40 bokeh, 26.160 vértices).
  - La rama de velos del VS quedó colapsada a área cero.
  - El VS ya no usa `ElegWPO5`: bajó de 218 + 94 a 142 slots.
  - `SpindriftAmt` y `GustRate` ya no actúan.
- **Nada oscurece.** El color es la mezcla de `ColSheen` hacia `SkyGlow`, multiplicada por (1 + `DustContrast` × (0,5 + 0,7 × contraluz)).
  - `DustContrast` ahora es "cuánto más claras que el aire".
  - `DustTint` ahora es el tinte cálido de la luz.
  - El PS bajó a 28 slots.
- **Más blandas y suaves:**
  - alfa máximo 0,6;
  - radio mínimo 2 px en las finas y 3 px en las medias;
  - flotación de 15 cm, con un período de 29 a 46 s;
  - brillo de base 0,6, más hasta 0,3 × `SunGlintAmt` contra el sol (Beltrán lo dejó en 0).

**Perillas finales:**

| Perilla | Valor |
|---|---|
| `DustAmtFine` | 1,5 |
| `DustAmtMid` | 1,2 |
| `DustAmtBokeh` | 0,25 |
| `SpindriftAmt` | 0 |
| `DustSize` | 1,6 |
| `DustContrast` | 0,4 |
| `DustTint` | 0,5 |
| `WindSpeed` | 25 cm/s |
| `SunGlintAmt` | 0 |

**Medido:** píxeles más claros (más de 6 niveles) por vista: 2318 a 3311 en las 5 direcciones. Píxeles más oscuros: 0.

**Costo:** overdraw estimado cerca del 1 % por ojo.

**Hoja:** `caps/E6c_hoja_polvo.png`. `SM_ElegPolvo3_SC` queda sin uso.

## E6d (2026-11-22): las motas de Mind, portadas

Beltrán: "tomaría como referencia el polvo y el dust de la etapa de Mind". Regla: lo que ya anda se porta.

**Fuente.** Son las 3 capas de motas de `BP_FluidMedium_SC`. Las usan `Test_Mind` y también `Test_Mind_Drift` ("La corriente";
en ese nivel solo sacan las amebas).

**Copias.** No se tocó nada de Mind.

| Original | Copia |
|---|---|
| `SM_FluidMotesFar/Mid/Near_SC` | `SM_ElegMotesFar/Mid/Near_SC` (4000 / 2400 / 600 quads) |
| `M_FluidMotes_SC` | `M_ElegMotes_SC` (mismo shader `FluidMotesVS/PS`) |
| `MPC_Fluid_SC` | `MPC_ElegMotes_SC` |

- Los 17 `CollectionParameter` del material copiado apuntan a la MPC copia. Compila limpio.

**En el BP:**
- Componentes `MotesFar`, `MotesMid` y `MotesNear`, con la misma malla, material, sort (−9 / −8 / 50) y `boundsScale` 400 que en Mind.
- `ApplyMotes`, que corre en el CS y en el BeginPlay (en PIE la MPC empieza con sus valores por defecto).
  - `LayerA`/`LayerB` por componente, con los números del `ApplyLayers` de Mind × `MoteSize` / `MoteAlpha`.
  - En la MPC: `Mote` = `ColSheen` × `MoteBright`; `FTop`/`FMid`/`FBot` = `SkyZenith` / `SkyHorizon` / `ColMid`; `DriftVel` hacia `WindDir`.

**Valores de la MPC.**
- Copiados de la instancia de Mind ("Noche perla") con EEG 0,3, el valor del editor: `Flow` 23,9 / 130 / 0 / 0,545, `Phase.z` 0,141,
  `Caus` 0,22 / 38 / 0,35 / 0,08, corriente 2,9 cm/s.
- `Live` 0: el material usa su propio reloj; no hace falta Tick.
- `Head` fijo en (0, 0, 120): el cubo envuelve alrededor del asiento, en el mundo.

**Adaptación a un fondo claro** (en Mind el fondo es oscuro):
- `MoteBright` 2,2 y `MoteAlpha` 1,5;
- distancia de absorción de 30 m (`Absorb.x` 3000, solo en la MPC; en Mind es 695). Con la de Mind, las lejanas se fundían en el aire.

**Medido:** entre 950 y 1475 píxeles más claros (más de 6 niveles) por vista en las 5 direcciones; píxeles más oscuros: 0.

**Lectura honesta:** sobre aire claro las motas se ven más tenues que sobre el agua oscura de Mind.

**El polvo E6c:** el componente `Dust` queda oculto, no borrado.

**Hoja:** `caps/E6d_hoja_motas.png`.

## E6e (2026-11-22): curl suave + motas que llegan a las lomas

**Base:** se respetaron los valores que Beltrán dejó en el nivel (MoteSize 0,67).

**Curl:** usa el `FlowAt` de Mind, que ya estaba en el VS, con perillas propias.
- Valores: CurlAmt 60 cm · CurlScale 70 cm (remolinos de unos 4 m) · CurlSpeed 0,12 rad/s (un ciclo de unos 50 s).
- Antes estaba en 23,9 / 130 / 0,14, es decir, casi pura deriva.
- La corriente hacia WindDir (MoteCurrent) sigue debajo.

**Capa nueva `MotesVFar`:**
- Malla `SM_ElegMotesVFar_SC`, 4000 quads, sort −10.
- Cubo de 400 × 400 × 120 m alrededor del asiento.
- El flag `LayerB.w < -0.5` del VS desordena las semillas y aplica un cubo por eje.
- Aparece desde 15-35 m.

**Tamaño y fade:**
- **Piso de 1,25 px:** el tamaño en mundo crece con la distancia y el alfa baja con la raíz del tamaño, así que no titila.
- **Fade al color del aire:** Absorb = (MoteFarDist, 0,95, 0,6, 4). Con 400 m da un 22 % a 100 m y un 52 % a 300 m.
- **Oclusión:** depth test normal, el relieve las tapa.
- **Clamp del offset:** se subió a 1500 m.

**Medición:** en la franja de lomas hay 717 píxeles de motas (más de 3 niveles), 300 de ellos de la capa muy lejana. El curl cambia unos 1300 px en 4 s.

**Costo:** +4000 quads de puntos de unos 2,5 px, unos 16 k px por ojo (menos del 0,5 % de la pantalla). Mismo shader más unas 6 instrucciones.

**Medición en captura:**
- MPC `StirK.w` = px/rad: 680 en captura, 0 en Quest (= 1400).
- Ya quedó en 0.

**Pendiente:** el VR Preview de Beltrán.

**Hoja:** `caps/E6e_hoja_motas.png`.
