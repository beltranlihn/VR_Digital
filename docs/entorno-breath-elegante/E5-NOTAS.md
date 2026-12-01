# E5 · Notas: poses que se funden y crestas que viajan (2026-11-22)

El pedido: Beltrán vio E4 en VR Preview ("se ve bastante bien"). Su crítica es que el movimiento es predecible. La loma del frente
es siempre la misma y "se tiene que sentir siempre nuevo". Sigue sin niebla. No se hizo APK ni commit.

## Qué hay ahora
- **Tres poses horneadas**: A = la composición E de E4, más B y C (`tools/entorno_elegante/comps_e5.py`).
  - B y C salen del mismo generador con otras "semillas": oleadas corridas 20-165° en azimut, alturas cambiadas, sesgo invertido,
    otra fase y amplitud del pellizco (crestas a otro radio) y otra fase del filo.
  - La pista 0 (la de los pies) es idéntica en las tres: nada se mueve a menos de 6 m.
- **Misma topología** en las tres: el mismo plan de anillos y los mismos 640 sectores (densidad por la curvatura mayor de las tres).
  El vértice (anillo k, sector s) cumple el mismo papel en cada pose. Por eso la fusión es geométrica: cada cresta se convierte en
  otra y la fila de la cresta sigue siendo la cresta.
- **Cada pose trae su propia luz horneada**: normal, Sun, Occ, Tuck y Line, con `eleg_model.bake` igual que en E4.
- **La fusión va en el VS** (Custom `ElegWPO5` → Transform local→mundo → WPO; Custom `ElegPoseVS` → 2 interpoladores):
  - Los pesos se calculan como `w_i ∝ (1,35 + cos fase_i)²`.
  - Las fases tienen periodos de 113, 157 y 203 s. A eso se suma un campo por azimut (1 y 2 ciclos por vuelta) que gira con
    periodos de 337, 421 y 529 s y de 251, 383 y 467 s. Todos son primos entre sí: en 10 minutos no se repite la combinación.
  - 🔴 Los pesos dependen SOLO del azimut y del tiempo, no de la capa. Con pesos por capa, dos anillos vecinos se mezclaban
    distinto y se cruzaban (medido: −11,6 m). Con pesos por sector, una mezcla convexa de anillos ordenados sigue ordenada
    (separación mínima 1,0 cm en 15 minutos).
  - 🔴 Los pesos cambian con el azimut y eso **inclina** la superficie mezclada a lo largo de la cresta. Promediar las normales
    sola deja la luz despegada (p99 11-27° contra la normal real de la malla mezclada). El VS suma la derivada de los pesos:
    `g_t += Σ dw_i/dθ · (Δz_i − g_r·Δr_i) / r`. Con eso queda en p99 4,2-5,0°, igual que el ruido de la medición
    (pose A pura contra su malla: 4,2°).
- **Crestas que viajan**: una onda de 4 por vuelta corre a lo largo de cada cresta (`TravelAmt` 0,12 = ±12 % del relieve,
  ~53 s por longitud de onda, fase por capa). La envolvente es el relieve horneado (0 en los valles) por `Mv` (0 cerca del asiento).
  - El VS corrige la normal: escala la pendiente radial y suma la pendiente a lo largo de la cresta.
  - Desvío agregado: p99 2,7° (máx 4,1°) con corrección, contra 4,4° sin ella.
  - Tope: el shader recorta `TravelAmt` a 0,25.

## Chequeos (numpy: `e5_build.py`, `e5_iter.py`, `e5_normtest.py`, `e5_speed.py`)
| | A | B | C |
|---|---|---|---|
| Silueta de las crestas, p99 | 0,035 px | 0,031 px | 0,028 px |
| Giro máximo | 2,05° | 1,42° | 1,50° |
| Pendiente máxima | 57,7° | 56,1° | 59,9° |
| Asiento (r < 5 m) | 17,4° | 17,4° | 17,4° |

Mezcla durante 15 minutos, cada 7,5 s:
- anillos nunca cruzados;
- pendiente máxima 55,8°;
- velocidad de silueta máxima 0,8°/s (p95 0,57°/s; antes de suavizar los pesos daba 2,1°/s);
- la silueta del frente cambia en promedio ~1,2° cada 1-2 minutos.

La faceta del horizonte en B da p99 0,077 px. Esos puntos son cruces de dos siluetas (una cresta cercana que tapa a una lejana),
no polígonos.

## Datos y costo
- **Malla `SM_ElegE5_SC`**: 108.161 vértices / 215.680 triángulos (la misma topología que E4) y una UV más: UV6 = el texel de cada
  vértice. Unreal puede reordenar los vértices al importar, así que el índice viaja como dato.
  - Memoria del vertex buffer: ≈ 60 B por vértice ≈ **6,5 MB**.
- **Texturas** (lectura en el VS: vertex texture fetch, ES3.1/Vulkan):
  - `T_ElegPosesPos_SC`: 1024×256 RGBA32F, **4 MB**. Por vértice, B a la izquierda y C a la derecha: Δr, Δz (cm), Nx, Ny.
    Va en float32 porque con fp16 el error en una cresta lejana llega a ~0,2 px. Escrita como EXR de 32 bits por Blender
    (releída: diferencia 0). Nearest, sin mips, never stream, `TC_HDR_F32`.
  - `T_ElegPosesLuz_SC`: 1024×256 RGBA8 lineal, **1 MB**. Sun, Occ, Tuck y Line de B y C. A sigue en UV3/UV4.
  - Por qué no todo en UVs: una pose extra son 8 floats (4 UVs) y el límite de Unreal es 8 UVs; dos poses no entraban.
- **Instrucciones fxc** (cota estática). VS: `ElegWPO5` 90 + `ElegPoseVS` 128 + `ElegVS` 69 = **287 por vértice** (E4: 96;
  Breath: 602). Lecturas de textura en VS: 2 en el WPO y 4 en `ElegPoseVS`. PS sin cambios (`ElegPS` 134). Sin medir en el Quest.

## Perillas (BP_EntornoElegante_SC, 7-Movimiento)
| Perilla | Partida | Qué hace |
|---|---|---|
| `MorphSpeed` | **la de Beltrán (7,7)**, intacta | respiración de las crestas, como antes |
| `PoseBlendSpeed` | 1 | multiplica el reloj de la fusión (2 = el doble de rápido) |
| `PoseMix` | −1 | −1 automático; 0/1/2 = fija A, B o C |
| `TravelAmt` | 0,12 | altura de la onda que viaja por las crestas (tope 0,25) |
| `TravelSpeed` | 1 | velocidad de esa onda |

También quedaron intactos `MorphAmt` 0,233, `Palette` 2 y `DepthAmt` 1,47. Su nivel tenía cambios sin guardar al empezar; se
guardó tal cual antes de tocar el BP.

## Vía de vuelta a E4
Dos pasos:
1. `MI_ElegTerreno_SC` → `set_parent` a `M_ElegTerreno_SC`. El material de E4 no se tocó.
2. En la instancia `EntornoElegante`, `Ground.StaticMesh` = `SM_ElegE2_SC`.

## Capturas
- `caps/E5_hoja_control.png`: el frente con A, B y C fijas y en plena fusión a t = 40, 100 y 160 s.
- `caps/E5_fusion_silueta_x2.png`: recorte ×2 de siluetas en plena fusión. Sin facetas ni sombras despegadas.

## E5b (2026-11-22): la primera línea también cambia, y todo más lejos
Lo que pidió Beltrán en VR Preview:
- "Las lomas de la primera línea se quedan siempre iguales; la ola no las tomó."
- "Las primeras lomas están muy cerca; por lo menos a 10-15 m, que se sienta súper amplio."

**Diagnóstico** (medido en el modelo):
- La cresta 0 era idéntica en A/B/C: Δ elevación 0,00°. La había dejado fija como "la pista de los pies".
- La onda de crestas se apagaba cerca: usaba `Mv`, que vale ~0,1 a 11 m.

**Cambios** (`comps_e5.py`, `hlsl/_pose_w.inc`):
- **Primera cresta a 13,0 m en todo el azimut** y en las tres poses (antes 6 m).
  - Planicie del asiento plana hasta 6 m (antes 1,6), fondo de la hondonada a 10,3 m, segunda cresta a 16,7-23,1 m.
  - Horizonte a 760 m (antes 640): devuelve parte del espaciado entre capas. La caída de atrás termina a 950 m, dentro del cielo
    de 1000 m.
  - Las alturas siguen siendo angulares. La primera línea sube de −12° a −7,5° de base y la segunda +1,5°, para que no se hundan
    al alejarlas. Valles un 25 % menos hondos para que la pendiente siga bajo 60°.
- **B y C tienen otra primera línea**: oleada corrida −90° y −45°, alto ×1,7 y ×0,45, sesgo invertido. El punto alto del frente
  pasa de az 60° (A) a −45° (B) y 0° (C). Cambio de elevación de la cresta 0: hasta 5,8° (B) y 4,3° (C); de la cresta 1: hasta
  10,2° y 8,2°.
- **La onda de crestas llega a la primera línea**: rampa 7 → 13 m en el VS (antes, `Mv` de 6 → 25 m).

**Chequeos:**

| | A | B | C |
|---|---|---|---|
| Silueta de las crestas, p99 | 0,035 px | 0,031 px | 0,028 px |
| Faceta del horizonte, p99 | 0,036 px | 0,089 px* | 0,047 px |
| Pendiente máxima | 58,9° | 56,4° | 57,9° |
| Giro máximo | 2,04° | 1,40° | 1,48° |

\* En B la faceta del horizonte se debe a cruces de siluetas, no a polígonos.

Mezcla durante 15 minutos:
- anillos nunca cruzados (1,0 cm);
- pendiente máxima 57,1°;
- velocidad de silueta máxima 0,8°/s; la primera línea, 0,41°/s;
- normal mezclada contra la real: p99 4,5-5,9° (control 4,5°);
- onda de crestas, desvío p99 5,6° con la corrección.

**Costo:** VS `ElegWPO5` 94 + `ElegPoseVS` 133 + `ElegVS` 69 = 296. Malla `SM_ElegE5b_SC` de 108.161 vértices; texturas
`T_ElegPosesPos5b_SC` (4 MB) y `T_ElegPosesLuz5b_SC` (1 MB). Las de E5 quedan sin uso, no se borraron.

**Perillas:** sin cambios. Los valores de Beltrán siguen intactos.

**Hoja de control:** `caps/E5b_hoja_control.png`.

## E5c (2026-11-22): primera fila en lomas sueltas, todo mucho más grande

El pedido: nada de anillo cerrado (lomas sueltas con pasos, sin un círculo visto desde arriba) y escala monumental (primera fila
a 30-60 m, capas medias de 100 m a 1 km, horizonte a 2-4 km). La planicie del asiento queda sin borde y fija en los primeros 6 m.

**Qué cambió:**
- **Escala** (`comps_e5.py`): asiento de 6 m, horizonte `R_FAR` a 3 km, 12 filas (antes 10), `TONE` con 14 valores.
  - La primera fila está a una distancia que cambia con el azimut (`R0var`), con otra fase en A, B y C.
  - El cielo (`Sky`) pasó de escala 2000 a 10000 (radio de 5 km) en el CDO y en la instancia.
  - `ApplyExtra`: `DepthStart` 2,5 → 2,0 y `DepthEnd` 8,5 → 11,0 (perspectiva tonal repartida en 12 filas).
- **Pasos** (`eleg_model.py`, `comp_at`, `gaps` de `comps_e5.py`): en las filas 1-6 la cresta se aplana hacia la recta que une
  la fila de adelante con la de atrás donde la fila es baja.
  - El peso `G` sale de la elevación de la fila, suavizada 12°, entre dos percentiles medidos en una grilla fija.
  - `G` también se suaviza 10°: así el valle de atrás no salta de surco a recta.
  - En el paso, el valle es la recta y no hay línea de cresta (`Line` × G). El tono no depende de G: el tono solo vive en la
    malla de A y dibujaría cuñas fijas en B y C. Las filas con pasos llevan el tono a la mitad (`TONE_GAP`).
  - Se probaron pasos en las filas 7 y 8: la faceta del horizonte de A subió a 0,175 px, así que se dejaron en las filas 1-6.

**Primera fila, por azimut (mín / máx / media):**

| Pose | Distancia | Lomas | Altura |
|---|---|---|---|
| A | 29,8 / 55,2 / 42,7 m | 4 lomas: 30-31, 43-52, 43-53 y 44-48 m | cima máx 5,8 m (5,6°) |
| B | 29,6 / 58,5 / 42,8 m | 3 lomas | cima máx 6,2 m |
| C | 30,3 / 52,9 / 42,6 m | 4 lomas | cima máx 3,9 m |

- Las lomas ocupan el 33-39 % del azimut; el 61-67 % son pasos.
- Capas: fila 2 a 40-87 m, fila 4 a 108-205 m, fila 6 a 265-457 m, fila 8 a 595-890 m y fila 10 a 1,4-1,7 km.
- Horizonte a 3 km, de 375 a 428 m de alto.

**Cambio en la marca de Beltrán (primera fila):**
- A→B: |ΔR| media 11,6 m y máx 28,5 m; |ΔElev| máx 4,4°; loma y paso se intercambian en el 25 % del azimut.
- A→C: |ΔR| media 10,0 m y máx 22,2 m; |ΔElev| máx 5,1°; loma y paso se intercambian en el 53 % del azimut.

**Chequeos:**

| | A | B | C |
|---|---|---|---|
| Silueta de las crestas, p99 | 0,030 px | 0,030 px | 0,028 px |
| Faceta del horizonte, p99 | 0,066 px* | 0,069 px* | 0,038 px |
| Pendiente máxima | 58,7° | 50,5° | 53,0° |
| Giro máximo | 1,65° | 1,58° | 1,40° |

\* Por cruces de siluetas, igual que en E5b.

Mezcla durante 15 minutos:
- anillos nunca cruzados (2,15 cm);
- pendiente máxima 55,7°;
- velocidad de silueta máxima 0,43°/s;
- normal mezclada por pendientes: p99 3,3-4,5° (control 3,3°);
- onda de crestas, desvío p99 2,1° con la corrección.

**Malla:** `SM_ElegE5c3_SC`, de 126.081 vértices (tope 130.000). Texturas `T_ElegPosesPos5c3_SC` y `T_ElegPosesLuz5c3_SC`.
Bounds extendidos ±250 m en XY y ±200 m en Z.
- `SM_ElegE5c_SC` y `SM_ElegE5c2_SC` (con sus texturas `5c`/`5c2`) son pasos intermedios de esta ronda y quedan sin uso:
  - `5c` es la versión sin pasos;
  - `5c2` tenía el tono atado a G.

**Cenital:** las cuñas oscuras de borde radial son el metido: la zona que el asiento no ve, detrás de cada loma. No es relieve y
solo existe en la vista desde arriba.

**Hojas:** `caps/E5c_hoja_control.png` (frente y cenital de A, B, C y la fusión, con distancias y chequeos) y `caps/E5c_cenital.png`
(cenital a 150 m y a 600 m).

## E5d (2026-11-22): lomas cercanas y medias más altas

El pedido: subir la altura de las lomas cercanas y medias, con las mismas distancias de E5c.

**Qué cambió:**
- **Filas más altas** (`comps_e5.py`): el `e0` de cada fila sube por `E5D_UP`.
  - Filas 1-4: +5,5 / +6,5 / +4,8 / +4,2°.
  - Filas 5-8: +1,0 / +0,8 / +0,6 / +0,4°.
  - Horizonte igual.
  - Un corrimiento de `e0` no mueve los pasos: `G` usa percentiles de la elevación, que se corren igual.
- **La planicie empieza a subir antes:** `RV0_F` de 0,62 a 0,35, a unos 18 m en vez de 28 m.
- **Ladera recta en los pasos** (`eleg_model.kmg`): el perfil `km`, plano arriba y abajo, se mezcla con una recta según `G`.
  - Con lomas altas, en un paso el perfil `km` dejaba una escalera. El borde de cada escalón formaba silueta entre dos anillos:
    la faceta del horizonte de A llegaba a 0,32 px.

**Elevación desde el ojo (mediana de las lomas / cima máxima, en grados):**

| Pose | Fila 1 | Fila 2 | Fila 3 | Fila 4 | Fila 5 | Fila 6 |
|---|---|---|---|---|---|---|
| A | 8,3/11,2 | 8,9/12,6 | 10,1/13,3 | 11,4/14,0 | 9,2/11,6 | 9,0/12,5 |
| B | 9,0/11,9 | 9,4/10,2 | 10,6/12,5 | 9,6/12,6 | 8,8/10,9 | 7,8/10,3 |
| C | 7,3/9,6 | 8,7/11,7 | 10,2/12,9 | 10,3/11,9 | 8,5/12,2 | 7,5/10,4 |

- Filas 7-8: 6,3-7,0° de mediana y 10,3-11,8° de cima.
- Horizonte: 7,6/8,1°, igual que en E5c.

**Faceta del horizonte de E5c** (0,066 px en A y 0,069 px en B): primero se verificó la causa.
- Los 15 sectores de A y los 10 de B por encima de 0,05 px estaban en cruces de dos filas, con un margen menor de 0,3°.
- En 8 de los 15 de A, el máximo de la malla no era una fila de cresta, sino un anillo de ladera.
- Al subir las lomas apareció además la escalera de los pasos, que llevó la faceta de A a 0,32 px.
- Se probó repartir los sectores por la curvatura del horizonte total (`HZ_W`). Las esquinas de los cruces se llevaron los
  sectores: la cresta empeoró a 0,06 px y el horizonte no mejoró, así que quedó apagado.
- La ladera recta en los pasos lo resolvió: faceta p99 de 0,032 / 0,044 / 0,035 px.

**Chequeos:**
- silueta de crestas p99 0,027 / 0,028 / 0,027 px; giro máximo 1,56°;
- pendiente máxima 58,6° en pose y 55,6° en la mezcla;
- anillos nunca cruzados (2,15 cm);
- velocidad de silueta máxima 0,43°/s;
- normal mezclada por pendientes: p99 5,4-6,0°. El control sube de 3,3° a 6,6°: la ladera recta deja quiebres suaves en
  los anillos de los pasos.

**Malla:** `SM_ElegE5d_SC`, de 126.081 vértices. Texturas `T_ElegPosesPos5d_SC` y `T_ElegPosesLuz5d_SC`.

**Hoja:** `caps/E5d_hoja_control.png`.

## E5e (2026-11-22): ondas de viento, sombra de contacto y profundidad por capa

El pedido, después del VR Preview de E5d:
- "se pierde un poco de profundidad, pero va bien";
- "algo mínimo de textura para hacer sentir que estoy parado y que esto se extiende hacia lo lejos".

**Qué cambió:**
- **Ondas de viento en la arena** (`hlsl/ElegPS.hlsl`, procedurales, sin texturas):
  - Período fijo en el mundo (`RippleScale` 0,8 m): a los pies se ven anchas y hacia lo lejos se juntan.
  - Viento `WindDir` 35°, curvado por un campo de baja frecuencia. La fase va en el plano del terreno (LocalPos XY).
  - El BP empuja el viento ya dividido por el período (`PRipple.zw`, en ciclos por cm). Así se ahorran el `sincos` y la división
    en el PS.
  - Antialias analítico: con `fwidth` se apagan cuando el período mide menos de unos 3,5 px; enteras desde unos 5,5 px.
  - Se apagan hacia `RippleFar` (40 m, antes de la primera fila a 30-58 m). No tocan crestas ni siluetas.
  - Medido: ±1,4 % de luminancia (pico a pico, unos 2,8 %) en el suelo cercano.
  - Dos cuadros con la cámara corrida (3 cm y 0,35°), en recorte ×2 con contraste ×10: misma textura, sin moiré.
- **Sombra de contacto:** radial, con la mitad a 2 m y borde gaussiano. −2,8 % en el centro, más en el azul que en el rojo
  (cálida). Perilla `ContactAmt`.
- **Profundidad:**
  - Fila 1 2° más baja (`E5D_UP[0]` de 5,5 a 3,5; mediana de las lomas 5,6-7,4°, cima 7,7-10,0°).
  - `LayerSep` escalona el índice de capa: cada capa es un plano de tono y el cambio queda en el fondo del valle.
  - `DepthStart` de 2,0 a 0,0 en `ApplyExtra`: las capas cercanas también se separan.
- **BP:** 6 perillas en la categoría 8-Textura, empujadas por la función `ApplyTexture` (CS, después de `ApplyPose`) a `PRipple` y
  `PContacto`.

| Perilla | Valor de partida |
|---|---|
| `RippleAmt` | 0,06 |
| `RippleScale` | 0,8 m |
| `RippleFar` | 4000 cm |
| `WindDir` | 35° |
| `ContactAmt` | 0,06 |
| `LayerSep` | 0,5 |

**Costo:** el PS pasa de 134 a 163 slots (fxc SM5), +29:
- ondas: 19, dentro de un branch (con `RippleAmt` en 0 no se ejecutan);
- contacto: 6;
- `LayerSep`: 4.

Es más que el presupuesto de +15-20. Si hace falta, el contacto y `LayerSep` pueden ir al VS y pasar por un interpolador.

**Chequeos de la malla E5e:**
- silueta de crestas p99 0,027 px; faceta del horizonte p99 0,031 / 0,049 / 0,027 px; giro máximo 1,53°;
- pendiente máxima 58,6° en pose y 55,6° en la mezcla;
- anillos nunca cruzados (2,15 cm);
- velocidad de silueta 0,43°/s.

**Assets:** `SM_ElegE5e_SC`, `T_ElegPosesPos5e_SC` y `T_ElegPosesLuz5e_SC`. En `M_ElegTerreno_E5_SC`: `VectorParameter_19`
(`PRipple`) y `VectorParameter_20` (`PContacto`).

**Hoja:** `caps/E5e_hoja_control.png`.

## E5f (2026-11-22): crestas cercanas más bajas, lejanas más altas, y perillas de color

**Alturas** (solo `e0` por fila, en `E5D_UP`; mismas distancias, pasos y forma):
- Filas 1-4: −1,8°. La fila 1 queda en 3,8-5,6° de mediana y 5,9-8,2° de cima; las filas 2-4, en 6,9-9,7° y 8,4-12,2°.
- Filas 5-8: de +1,4 a +2,8°.
- Filas 9-11: de +2,0 a +4,0°.
- Horizonte: +5,5° (de 7,6 a 13,1°). Con +2° quedaba tapado por la fila 11 y se cruzaba con ella.
- El escalonado lejano se ajustó dos veces, por dos causas:
  - la pendiente de A llegaba a 61° en la fila 8;
  - la faceta del horizonte llegaba a 0,052-0,058 px, siempre en cruces de las filas 8-11.

**Chequeos:**
- silueta de crestas p99 0,030 / 0,028 / 0,026 px; faceta del horizonte p99 0,037 / 0,042 / 0,030 px; giro máximo 1,60°;
- pendiente máxima 59,7 / 57,0 / 55,1° en pose y 57,0° en la mezcla;
- anillos nunca cruzados (2,15 cm);
- velocidad de silueta 0,43°/s.

**Malla:** `SM_ElegE5f_SC`, con `T_ElegPosesPos5f_SC` y `T_ElegPosesLuz5f_SC`.

**Perillas de color** (categoría 4-Color):
- `bCustomColors`, más 10 `LinearColor`: `ColLit`, `ColMid`, `ColShadow`, `ColDeep`, `ColRim`, `ColSheen`, `ColFar`, `SkyZenith`,
  `SkyHorizon` y `SkyGlow`.
  - `ColFar` es el `SkyHorizon` del terreno, el tinte de las capas lejanas. Va aparte porque en la paleta 1 no es igual al
    horizonte del cielo.
- La función `ApplyColors` corre en el CS, al final.
  - Con `bCustomColors` en true, empuja las 10 perillas con `SetColorParameterValueOnMaterials` (al terreno y al cielo).
  - Con false, copia en las perillas los colores de la paleta `Palette`, tomados de los arrays `PalCol*` / `PalSky*`
    (Z-Datos, 4 entradas cada uno, leídos de las MI con la herencia ya resuelta).
  - Para recargar una paleta: apagar y prender `bCustomColors`.
- En la instancia, `bCustomColors` está en true con los colores exactos de la paleta 2: la diferencia contra la paleta es 0,0.
- El MCP no tiene herramienta para tooltips de variables ni para funciones CallInEditor, así que no hay tooltips.

**Hoja:** `caps/E5f_hoja_control.png`.
