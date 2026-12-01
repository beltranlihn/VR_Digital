# Plan: Entorno Elegante = el valle de Breath, elevado (2026-11-22)

> Para el agente (Opus) que construye con el MCP `unreal`. Este documento es análisis y plan: **no se tocó Unreal para escribirlo**.
> Lo que sí se hizo fuera de Unreal: se midieron las 6 referencias, se compilaron los 4 borradores de shader (dxc, fxc y
> glslc → SPIR-V, el camino del Quest) junto a los 3 de Breath para comparar, y se dibujó un boceto numérico del modelo de forma
> (`tools/entorno_elegante/boceto_modelo.py`, imágenes en `boceto/`).
> Reglas del proyecto que siguen valiendo enteras: `CLAUDE.md` §4 y §7, `docs/REGLAS-DE-ORO.md`, y el tracker
> `.claude/skills/unreal-vr/blueprints/BP_EntornoLomas_SC.md` (lo que falló ayer).

**Pedido de Beltrán (2026-11-22).** Sobre la prueba SixNFive: "no funciona nada". Prueba nueva, en otro nivel: tomar el entorno
de Breath y elevarlo en elegancia y profesionalismo. Lomas, sombras, bordes y formas increíblemente elegantes, orgánicas y
surreales, con un detalle magnífico que invite a la relajación; que no se sienta videojuego. Siluetas hermosas y no todas
iguales. Aunque sea monocromo, que las siluetas, las líneas y las sombras logren algo bello, detallado y vasto. Empezar
**sin fog**. Una malla en la que nunca se vean polígonos, óptima para Quest. Mirar bien las referencias.

---

## 0. Resumen de decisiones

| Tema | Breath hoy | Entorno Elegante | Por qué |
|---|---|---|---|
| Forma | Suma de 4 senos con umbral: lomas redondas, todas parientes | **Cadena polar de crestas y valles**, autorada en espacio de pantalla (azimut × elevación vista desde el asiento), con perfil asimétrico y filo que nace y se disuelve | Las referencias son líneas largas con filo, no bultos. Autorar la silueta es autorar lo que se ve |
| Dónde se calcula la forma | En el vértice, cada cuadro: 234 + 368 = **602** instrucciones por vértice (fxc) | **Horneada en la malla** (numpy). En el vértice quedan 27 + 70 = **97** | La forma puede ser tan rica como se quiera sin costo. "Todo horneado" es la regla del target |
| Malla | Disco polar parejo de 21-41 mil vértices; la cresta cae entre dos anillos (error de silueta p99 3,2 px según su propio generador) | **Polar conforme**: los anillos pasan por las crestas. ~98 mil vértices, 1 draw call, ordenada de cerca a lejos | El polígono se ve en el contorno. Si hay una fila de vértices sobre cada cresta, el contorno es exacto |
| Normal | Gradiente analítico por vértice, luz por píxel | Igual: normal **analítica horneada** (16 bits) y luz por píxel | Es lo que hace lindo a Breath; no se toca |
| Sombra propia | Ninguna (la niebla separa las capas) | **Sombra larga y blanda + oclusión del cielo + "metido"** (oscurecer cada capa justo encima de la silueta de la de adelante), horneados por vértice | Sin niebla, las capas se separan con sombra. Es lo que hacen las 6 referencias |
| Líneas | Ninguna | Filo de cresta (geometría), línea de luz y línea de grieta (por vértice), estratos opcionales (por píxel) | "Las referencias muestran líneas y formas que se pueden lograr" |
| Micrograno | Ninguno | Textura con mips, dos escalas, ±2-3 % | Materialidad (fieltro, nieve) sin centelleo |
| Niebla | La mitad de la imagen | **Apagada** (`AerialAmt` 0). Queda la perilla | Pedido expreso |
| Cerca del asiento | Llano exacto de 0 a 45 m | Relieve desde los pies: una hondonada a 4 m y tres crestas dentro de los 25 m | Más allá de ~30 m no hay estéreo. Fue la causa n.º 1 de "aburrido en VR" |
| Movimiento | Oleaje y respiración recalculados en el vértice | Respiración por cresta (los vértices suben y bajan rígidos: **cero temblor de facetas**) + oleaje solo de luz | Lo que se mueve es la malla misma, no una función muestreada por una grilla quieta |
| Blueprints | `BP_BreathValley_SC` (sombra del metaball, capa viva, 36 perillas) | **BP nuevo y mínimo** (`BP_EntornoElegante_SC`); no se duplica el de Breath | Memoria *variante por duplicado = basura de variables*. Los originales de Breath no se tocan |

Orden: **E0** modelo y boceto fuera de Unreal → **E1** malla + luz + cielo en Unreal, **captura para Beltrán** → E2 grano,
líneas y paletas → E3 movimiento → E4 **VR Preview con Beltrán** → E5 composiciones B y C → E6 APK solo cuando él lo pida.

---

## 1. Lectura de las referencias

Medido sobre los jpg (luminancia sRGB 0-1; `p02`/`p50`/`p98` = color al percentil 2, 50 y 98 de luminancia):

| Ref | Luminancia p1 / p50 / p99 | p02 → p50 → p98 | Cielo arriba | Grano (rms) |
|---|---|---|---|---|
| `24cbea` láminas gris frío | 0,47 / 0,79 / 0,97 | `#78858E` → `#C2CCD1` → `#F6F7F7` | `#E8ECED` | 0,011 |
| `357dd0` nieve pastel | 0,71 / 0,89 / 0,94 | `#B3B5D4` → `#F7DFDA` → `#F7EDE8` | `#EDECEF` | 0,005 |
| `5ec8e7` beige mínimo | 0,61 / 0,80 / 0,96 | `#AC9F95` → `#D7CABE` → `#FBF2E6` | `#E9DED2` | 0,004 |
| `aa4545` dunas al atardecer | 0,47 / 0,81 / 0,92 | `#8F7C76` → `#DBCDBE` → `#F6E7D4` | `#E1D9CD` | 0,004 |
| `db51f6` seda azul | 0,57 / 0,81 / 1,00 | `#6D9FBF` → `#BCD3E3` → `#FCFEFE` | `#E3F2FC` | 0,005 |
| `f66029` cerámica blanca | 0,45 / 0,81 / 0,98 | `#647684` → `#C6D0D4` → `#F9FAF8` | `#E4EAEA` | 0,007 |

Dos datos que mandan sobre todo lo demás: **la mediana es 0,80 en cinco de las seis** (0,89 en la más clara: clave alta) y
**lo más oscuro nunca baja de 0,45** (no hay negro: la sombra es un gris con color). En valores sRGB el contraste total es
de 2:1, y con eso alcanza porque los bordes son nítidos.

### 1.1 `24cbea`: láminas apiladas
- **Perfil:** capas de un material con espesor (fieltro, espuma) con el canto redondeado. La cara que mira al espectador es
  empinada y el canto de arriba es un labio que sobresale apenas. No es una duna: es un escalón con el borde boleado.
- **Ritmo:** una sola curva en S grande, de abajo a la izquierda hacia arriba a la derecha, y 6-7 curvas que la acompañan. No
  son paralelas: **se pellizcan a la izquierda y se abren a la derecha**. Ese pellizco y abanico es la mitad de la elegancia.
- **Sombras:** bajo cada labio hay una línea oscura fina (la grieta) y enseguida un degradado que se aclara hacia abajo. La
  capa de atrás se oscurece justo donde la de adelante la tapa.
- **Bordes y líneas:** línea de luz de 1-2 px en el canto, línea oscura de 1-2 px en la grieta. Las líneas nacen y mueren:
  ninguna cruza la imagen entera con la misma fuerza.
- **Microtextura:** grano fino, isótropo, de 1-2 px, visible sobre todo en la capa media; es la más granulada de las seis.
- **Paleta:** blanco a gris azulado, un solo tono. El primer plano está fuera de foco (masa grande y blanda abajo).
- **Espacio negativo:** el 40 % de arriba a la izquierda es cielo liso.

### 1.2 `357dd0`: nieve pastel
- **Perfil:** dunas bajas. Cada una sube suave y tiene una **cresta que es una línea** (no una cima redonda): de un lado luz
  rosada, del otro sombra lavanda. La cresta corre en diagonal y se curva.
- **Ritmo:** una masa grande abajo a la izquierda (25 % del cuadro), 4-5 crestas medias, una franja finísima en el horizonte.
- **Sombras:** el terminador es muy blando; la sombra es **del color complementario** (fría contra luz cálida), no más oscura
  sino de otro tono. Diferencia de valor mínima (0,75 a 0,94).
- **Microtextura:** grano de nieve solo en el primer plano; se apaga con la distancia.
- **Paleta:** análoga rosa → lavanda → celeste, y el cielo durazno → crema. Horizonte a media altura: 50 % de cielo.

### 1.3 `5ec8e7`: beige mínimo
- **Perfil:** tres o cuatro formas grandes que se solapan, como papel recortado. Arcos largos y asimétricos; una sube hacia la
  derecha y se sale del cuadro.
- **Sombras:** cada forma es **clara en el canto y se oscurece hacia su base**, donde se mete detrás de la de adelante. Es
  perspectiva por valor **sin niebla**: la separación entre capas la hace una sombra de contacto, no el aire.
- **Bordes:** nítidos donde una forma tapa a otra; adentro, solo degradado. Cero líneas interiores.
- **Paleta:** un solo gris cálido. Viñeta leve.
- **Espacio negativo:** más del 55 %. Es la referencia de cuánto vacío aguanta la composición.

### 1.4 `aa4545`: dunas al atardecer
- **Perfil:** duna real: barlovento suave, cresta de filo, cara de deslizamiento. La cresta serpentea alejándose: es una
  **línea que lleva el ojo hacia el fondo**.
- **Sombras:** una cara iluminada y otra en sombra malva, partidas por la cresta. Bruma en las bases (acá se reemplaza por el
  metido: se empieza sin niebla).
- **Bordes:** el filo se ilumina del lado del resplandor.
- **Paleta:** arena y durazno, sombra malva. Cielo gris lila arriba, resplandor durazno bajo a la derecha.
- **Espacio negativo:** horizonte bajo, al 35-40 % desde abajo.

### 1.5 `db51f6`: seda azul (la más detallada)
- **Perfil:** tela. Pliegues con **filo que empieza nítido y se pierde en la superficie**; a la izquierda, una ola con labio
  que casi rompe (voladizo). Las líneas de los pliegues convergen hacia un punto, como tela tirada.
- **Ritmo:** tres escalas claras: una masa enorme arriba a la derecha, pliegues medianos, líneas finas.
- **Sombras:** **la sombra gana saturación** (azul profundo en los pliegues) en vez de ensuciarse. Brillo ancho de satén en lo
  que mira a la luz, que viene de atrás y arriba a la izquierda (contraluz).
- **Paleta:** blanco → celeste → azul medio. El cielo, de blanco a celeste con un resplandor.

### 1.6 `f66029`: cerámica blanca
- **Perfil:** crestas en S con **filo de cuchillo que nace del plano, se afila y vuelve a disolverse**. Es la firma de toda la
  serie y lo que Breath no tiene.
- **Sombras:** charcos de sombra blanda en las concavidades, con penumbra larga. Lo lejano es más claro y con menos contraste.
- **Bordes:** un lado del filo claro, el otro en sombra: la línea la dibuja el encuentro, no un trazo.
- **Paleta:** blanco y gris neutro con un punto de frío. Luz rasante desde arriba a la derecha.

### 1.7 Las ocho reglas que salen de las seis
1. **Pocas líneas, largas.** Cada silueta es una sola curva cuya curvatura cambia despacio. Nunca un bulto simétrico (el domo).
2. **Las crestas son filos, no cimas.** La superficie se quiebra a lo largo de una línea: luz de un lado, sombra del otro.
3. **El filo nace y muere.** Nítido en el medio, disuelto en las puntas. Ninguna línea tiene la misma fuerza de punta a punta.
4. **Las capas se separan con sombra, no con niebla.** Cada capa es clara arriba y oscura donde se mete detrás de la de adelante.
5. **La sombra tiene color.** Nunca gris sucio ni negro: fría, o más saturada. Todo en clave alta (0,45 a 0,98, mediana 0,80).
6. **Tres escalas y nada en el medio.** Masas grandes (2-4), crestas y pliegues (5-9), y lo fino (líneas, grano). **Sin ruido
   de frecuencia media**: entre línea y línea la superficie es perfectamente lisa. El terreno "con bultitos" es lo que se lee
   como videojuego.
7. **Las curvas se pellizcan y se abren.** Las capas no son paralelas: se juntan en un lado y se separan en el otro.
8. **Mucho vacío.** Cielo liso, 40-55 % de la imagen, con un solo resplandor.

### 1.8 Contra esto, qué falló ayer y qué le falta a Breath
- **SixNFive v1/v2** (`caps/V_final_P1.png`): domos (viola 1 y 2), facetas en el contorno, rizaduras rectas y parejas (viola 6),
  bancos de bruma haciendo el trabajo de la sombra (viola 4), y un llano enorme sin nada.
- **Breath** (`caps/V1_breath_original.png`): cumple 1 a medias, 5 y 8. No tiene filos (2, 3), ni sombra propia (4), ni
  pellizcos (7), y el 55 % inferior de la vista es un llano vacío: todo lo que pasa está a más de 90 m.

---

## 2. Qué se conserva y qué se eleva del valle de Breath

El análisis de por qué Breath es orgánico ya está hecho en `docs/entorno-lomas/PLAN-V2.md` §1.2 (seis razones). No se rehace:
se usa como lista.

| Razón de Breath (PLAN-V2 §1.2) | Acá |
|---|---|
| 1. Una sola superficie continua desde los pies | **Se conserva.** Una malla, sin objetos apoyados ni bases a la vista |
| 2. Rampas quínticas, llanos y collados | **Se conserva** en los valles (perfil con pendiente y curvatura 0 en el pie). **Se eleva**: la cima deja de ser quíntica y pasa a tener filo regulable |
| 3. Tres bandas por distancia | **Se eleva** a 10 capas, de 6 a 640 m, en progresión geométrica |
| 4. Altura y pendiente por vértice, luz por píxel | **Se conserva** tal cual. Attracting V3 probó por la negativa que el color por vértice se ve "horrible": acá por vértice va solo lo que es suave (sombra, oclusión), y la luz se arma por píxel |
| 5. La niebla es la mitad de la imagen | **Se reemplaza** por sombra horneada. Queda como perilla apagada |
| 6. Todo se mueve, lento y en capas | **Se conserva** la idea y el oleaje que es solo luz; **se eleva** el mecanismo (§6) |

Además se copian tal cual, porque ya andan en el Quest:
- el tramado estático contra el banding (`DitherAmt` 1,5; hash de `ValleyPS`);
- el brillo rasante de tope plano `exp(-(N·V/SheenW)^4)`;
- el cielo analítico con resplandor (la parte `Part 1` de `ValleyPS`, sin la luna);
- la esfera de cielo × 2000 con `bTreatAsBackgroundForOcclusion`;
- el reloj `View.GameTime` leído dentro del Custom y las fases reducidas con `frac` antes del seno;
- el banco `PerfMode` (1 vértices baratos, 2 píxeles baratos, 3 los dos);
- `MFPM_Full_MaterialExpressionOnly`, sin lazos ni arreglos, un Custom por salida.

Lo que **no** se trae: la sombra del metaball, la capa viva de la respiración, la luna, las 36 perillas de un campo que ya no
existe. Por eso el BP es nuevo.

---

## 3. Geometría sin polígonos visibles

### 3.1 Dónde se ve un polígono
Solo en dos lugares:
1. **En el contorno**: la silueta de una cresta contra el cielo o contra la capa de atrás es una poligonal.
2. **En un quiebre de sombreado**: si la normal o la sombra cambian más rápido que la malla, aparece la celda.

Adentro de un triángulo no se ve nada mientras la normal sea la analítica interpolada y la luz se calcule por píxel.

Criterios (Quest 3, ~25 px por grado en el centro):

| Qué | Tope | De dónde sale |
|---|---|---|
| Error de la silueta (malla contra función continua) | p99 ≤ 0,3 px | El generador de Breath midió p99 3,2 px con 144 sectores, y Beltrán lo vio: "la punta se ve geométrica" |
| Giro de la poligonal por vértice | ≤ 2,5° | Con MSAA 4x, un quiebre menor no se distingue de una curva |
| Paso de la silueta | ≤ 0,45° (11 px) adelante, ≤ 0,85° atrás | — |
| Penumbra de la sombra horneada | ≥ 2,5 celdas | Si es más angosta, la sombra dibuja dientes (se vio en el boceto, §5.5) |

En Breath el error no venía de los sectores sino del **paso radial**: la cresta cae entre dos anillos y la malla la corta
(lo dice su generador: "el error de la silueta lo pone el paso radial"). Y como el oleaje mueve la función debajo de una
grilla quieta, el corte además tiembla (0,9 px/s). Subir la densidad a 41 mil y a 68 mil vértices lo achica pero no lo
elimina, y a 68 mil dio 47 fps.

### 3.2 Tres arquitecturas

| | A. Campo de alturas en el vértice (Breath) | B. Láminas sueltas (cintas con perfil) | **C. Cadena polar conforme, horneada** |
|---|---|---|---|
| Silueta | La cresta cae entre anillos: sierra en un filo, salvo cimas redondas de radio ≥ 2 celdas | Exacta: la cresta es una fila de vértices | **Exacta**: un anillo pasa por cada cresta |
| Filos, labios, láminas apiladas | No: sin filo, sin voladizo | Sí, todo | Filos sí; escalón con labio sí; voladizo como experimento (§7, E5) |
| Una sola superficie | Sí | No: hay bases que esconder, uniones y riesgo de parpadeo de profundidad donde una cinta muere sobre el suelo. Es el corte duro que Beltrán rechazó ayer | **Sí** |
| Costo en el vértice | 602 instr. × vértice × 2 ojos (+ el binning) | Bajo | **97 instr.** |
| Sombra propia | Imposible sin otra evaluación del campo | Horneable | **Horneada** |
| Perillas de forma en vivo | Sí | No | No (ver riesgos): altura global y giro sí |
| Draw calls | 1 | 1 si se funden en una malla | **1** |

**Se elige C.** Es la superficie única de Breath con la exactitud de contorno de las cintas. La idea que la hace posible:
**las capas de una composición por siluetas son anillos concéntricos alrededor del asiento.** Cada cresta es una curva
`R(az)` que da la vuelta; si no se cruzan (y se construyen para que no se crucen), la topología es la misma del disco de
Breath (anillos × sectores), solo que el radio de cada anillo depende del azimut y abraza a su cresta. No hace falta
triangulación con restricciones ni mallas pegadas.

B queda como recurso: si en E5 se quiere un labio con voladizo real en una capa héroe, se hace desplazando en planta los
anillos de esa cresta dentro de la misma malla (C lo permite: está horneada y es paramétrica), no con una cinta aparte.

### 3.3 El modelo de forma (lo que evalúa numpy)

Todo en coordenadas polares del asiento: `az` (0 = frente, positivo a la izquierda) y `r`. Ojo en `(0, 0, 120 cm)`.

**Pistas.** `n` = 10 crestas, de cerca a lejos. Para cada pista `i` y cada azimut:

```
C_i(az)    = Σ_{j ≤ i} G_j · (1 + a_j · sk(kg_j·az + pg_j, 0.6))                acumulado, siempre creciente
ln R_i(az) = ln R_0 + ln(R_far / R_0) · (C_i − C_0) / (C_n − C_0)               radio de la cresta, en planta
e_i(az)    = e0_i + amp_i · sk(k_i·az + ph_i, 0.6) + Σ alto · oleada(az; centro, ancho, sesgo)
                                                                                elevación de la cresta vista desde el ojo, grados
Zc_i(az)   = 120 + R_i · tan(e_i)                                               altura de la cresta
sk(x, s)   = sin(x + s·sin(x))                                                  seno sesgado: sube lento y cae rápido
oleada     = quíntica que sube de −1 a p y baja de p a 1 (x = distancia al centro / medio ancho); C2, vale 0 afuera
```

- `G_j > 0` y `a_j < 1` ⇒ **cada cresta queda más lejos que la anterior por construcción**, la pista 0 en `R_0` (600 cm) y
  la última en `R_far` (640 m, un círculo: es el anillo del horizonte). 🔴 Nunca ordenar con un `max()`: el primer boceto lo
  hacía y cada punto donde el `max` cambia de rama es un quiebre en planta que se ve como un pliegue en abanico (§5.5). 🔴 Y
  siempre normalizado: sin dividir por `C_n`, tres pellizcos con la misma fase mandaron la última pista a 3,5 km.
- `a_j` es el **pellizco y abanico** (regla 7): las capas se juntan en un azimut y se separan en otro. Con las fases `pg`
  parecidas en pistas seguidas, las crestas quedan oblicuas (hasta ~50°) y llevan el ojo hacia el fondo.
- `e_i` es **la silueta, dibujada directamente en la vista**: una base, una ondulación lenta y **una o dos oleadas locales**
  por pista (centro, ancho de 60° a 140°, alto de 3° a 14°, sesgo). Las oleadas son las lomas. El sesgo `p` hace que suban
  lento y caigan rápido, o al revés: ninguna es simétrica (regla 1).
- 🔴 Las oleadas de pistas vecinas van en azimuts distintos, para que **las siluetas se crucen en la vista**: donde una
  cresta cercana sube por encima de las lejanas, las tapa en diagonal. Sin eso, anillos concéntricos = franjas horizontales
  (§5.5).

**Valles.** Entre la cresta `i` y la `i+1` hay un valle en `Rv_i = R_i + f_i·(R_{i+1} − R_i)` con altura
`Zv_i = smin(Zc_i, Zc_{i+1}) − dep_i`. `f_i` corre el fondo del valle hacia un lado: es la asimetría del perfil.

🔴 `smin(a, b) = (a + b − √((a − b)² + w²)) / 2` es un mínimo **suave** (`w` = 0,6·`dep`). **En la función de altura no puede
haber `min`, `max`, `abs` ni `clamp` sobre cantidades que dependen del azimut**: cada uno es un quiebre, y un quiebre en azimut
se ve como una arista vertical que cruza toda una cara. Pasó dos veces en el boceto (el orden de los radios y la altura del
valle), y una tercera en un canal horneado (el metido, que saltaba). Todo lo que une dos casos se une con una rampa suave;
los canales horneados pueden tener máximos y mínimos, pero no saltos.

**Perfil.** De un valle (t = 0) a una cresta (t = 1), de cada lado:

```
K_m(t) = t³ · ((4 − m) + (m − 3)·t)        K(0) = K'(0) = K''(0) = 0 ;  K(1) = 1 ;  K'(1) = m
```

- En el pie es plano con pendiente y curvatura 0 (como las quínticas de Breath): ningún valle "arranca" con un quiebre.
- `m` es la pendiente con que llega a la cresta: **0 = cima redonda, 3 = cuerno** (cóncavo hasta arriba). Con `m > 0` de los
  dos lados, la cresta es un filo de verdad.
- `m` depende del azimut: `mw_i(az) = mw0_i · (0,15 + 0,85·sh)` y `ml_i(az) = ml0_i · (0,3 + 0,7·sh)`, con
  `sh = (0,5 + 0,5·sin(az + sp_i))²`. **El filo nace y se disuelve** a lo largo de cada cresta (regla 3), y cada pista lo
  tiene en otro lado.
- Barlovento (la cara que mira al asiento) usa `mw`; sotavento (la de atrás) usa `ml`.
- `f` decide cuál de las dos caras es la larga. Con `f` ≈ 0,45-0,55 al asiento le llega una cara larga y suave que termina en
  filo (duna). Con `f` ≈ 0,8 el valle queda pegado a la cresta siguiente: la cara que mira al asiento es corta y empinada, y
  la cresta se ve como un canto (lámina).

**Asiento.** Meseta plana de radio 160 cm en z = 0 (piso real bajo los pies), que baja con una quíntica a una hondonada y
vuelve a subir a la cresta 0. El fondo de la hondonada está al 62 % del camino entre la meseta y la cresta 0 (a 4,3 m), y
queda `HOLLOW` (22 cm) por debajo de la cresta 0 o del piso, lo que esté más bajo (mínimo suave): unos 40 cm bajo el
asiento al frente. Medido sobre el modelo de A: **18,8° de pendiente máxima a menos de 5 m, en cualquier azimut**. La primera
versión del boceto (cresta 0 a 4,6 m y más baja) daba 40° a los pies: es sentarse en un pedestal. Aserción: **pendiente
≤ 20° a menos de 5 m del asiento**. B y C, sin afinar, dan 27-28°: necesitan el mismo ajuste en su pista 0 antes de usarse. Detrás de la última cresta la superficie cae 30 m y
queda oculta (el borde de la malla no se ve, como `FarBack` en Breath).

La función completa, ya probada, está en `tools/entorno_elegante/boceto_modelo.py` (`comp`, `nodes`, `height`).

### 3.4 La malla polar conforme

**Sectores** (`S` = 640): paso de 0,45° en los 200° de adelante y 0,82° en los 160° de atrás, con transición suave (el paso
es una función continua del azimut, no un salto).

**Anillos** (153): el radio de cada anillo depende del azimut. Por tramo:

| Tramo | Anillos | Dónde |
|---|---|---|
| Meseta del asiento | 3 | r = 35, 80, 160 cm (+ el vértice del centro) |
| Hondonada (baja y sube a la cresta 0) | 14 | 6 de bajada, 8 de subida, apretados hacia la cresta |
| Cada cresta (× 10) | 4 | `R − w`, `R − ε`, `R + ε`, `R + w` |
| Cada sotavento (× 9) | 3 | apretados hacia la cresta: `t = 1 − (j/4)^1,6` |
| Cada barlovento (× 9) | 9, 9, 9, 8, 7, 7, 6, 5, 5 | apretados hacia la cresta: es la parte que se ve |
| Detrás de la última cresta | 4 | caída oculta |

- `ε = max(0,5 cm, 0,00035·r)`: medio píxel. Las dos filas de la cresta llevan la normal de cada lado, así el filo se
  resuelve en un píxel sin sierra. Donde `m ≈ 0` (cima redonda) las dos normales coinciden y no hay filo.
- `w = 0,0012·r` (1,7 px): las filas vecinas. Entre `R ± ε` y `R ± w` vive la línea de luz (§3.5, canal A).
- Los anillos del barlovento se concentran arriba porque desde el asiento solo se ve la parte alta de cada cara (lo de abajo
  lo tapa la cresta de adelante).

**Cuentas:**

| Malla | Sectores | Anillos | Vértices | Triángulos |
|---|---|---|---|---|
| `SM_ElegA_SC` (la puesta) | 640 | 153 | **97.921** | **195.200** |
| `SM_ElegA_M_SC` | 448 | 153 | 68.545 | 136.640 |
| `SM_ElegA_L_SC` | 320 | 128 | 40.961 | 81.600 |

Se generan las tres con el mismo script para poder comparar en el visor. La L tiene los vértices de Attracting V4.

**Orden del índice:** anillo por anillo desde el centro. Como el espectador no se mueve, eso es **de cerca a lejos**: el
early-Z descarta lo tapado. Material de **una cara**: en un terreno visto desde el asiento, la cara que da la espalda es
exactamente la que queda detrás de una cresta, así que el culling ahorra relleno gratis.

**Nada oculto se borra.** La malla es la superficie entera; lo único que depende del asiento es dónde hay más vértices. Si
el usuario se para o mueve la cabeza 30 cm, no aparece ningún agujero.

**Sin LOD** (una sola, la densidad ya está repartida para este punto de vista), sin colisión, sin sombra, sin Nanite.
Los bounds salen bien solos porque la malla ya no es plana (se suma un 15 % en Z por la respiración).

### 3.5 Lo que se hornea en cada vértice

| Canal | Contenido | Lo usa |
|---|---|---|
| Posición | La forma final (cm) | — |
| Normal | **Analítica** (derivadas del modelo en doble precisión, no de la malla) | PS |
| Color R | `Sun`: visibilidad del sol, 0-1, con penumbra que se abre con la distancia al oclusor | PS |
| Color G | `Occ`: cuánto cielo ve el punto (horizonte en 8 direcciones) | PS |
| Color B | `Tuck`: el **metido** (abajo) | PS |
| Color A | `Line`: 0,5 neutro; 1 = línea de luz (en las filas `R ± ε`, pesada por el filo `sh`); 0 = línea de grieta (pie de una cara empinada) | PS |
| UV0 | `(Str, StrMask)`: coordenada de estratos (entero = una línea) y su máscara | PS |
| UV1 | `(Dz, Ph)`: cuánto sube el vértice cuando su cresta crece 1 (cm) y la fase de su cresta (vueltas) | VS |
| UV2 | `(Mv, Tone)`: peso del movimiento (0 cerca del asiento) y tono de la capa (±1) | VS |

**El metido (`Tuck`)** es la sombra de contacto de `5ec8e7` y `24cbea`, y es lo que reemplaza a la niebla. Para cada azimut
se recorre `r` hacia afuera con `E(r)` = elevación del punto vista desde el ojo y `M(r)` = el máximo anterior (el horizonte):

```
visible        ⇔ E ≥ M
cresta j        = cada punto visible de adelante donde empieza un tramo oculto; E_j = su elevación (la silueta de esa capa)
g_j (hondura)   = lo más hondo que el terreno se hunde bajo el horizonte, máx(M − E), ENTRE la cresta j y el punto
término_j       = S(g_j / 1,2°) · (1 − S((E − E_j) / 3°))        S = smoothstep
Tuck            = 1 − máx_j término_j
```

- Lo que asoma apenas sobre la silueta de adelante sale oscuro y se aclara en 3° hacia arriba.
- 🔴 El peso por hondura es obligatorio y tiene que ser **el acumulado entre la cresta y el punto**, no el del último tramo
  oculto. Las dos versiones anteriores del boceto dieron escalones verticales en la imagen: sin el peso, un tramo oculto que
  recién nace enciende de golpe todo el metido de la capa de atrás; con el peso por tramo, salta cuando dos tramos se funden.
  Así definido es continuo en azimut (implementación de referencia: `metido()` en `boceto_modelo.py`).
- En lo oculto, además, `Tuck ≤ 1 − S(hondura local / 1,2°)`: si la respiración baja una cresta y destapa algo, aparece
  oscuro, que es lo coherente.
- Vale porque el asiento es fijo. Si el ojo sube 10 cm, a 15 m la franja se corre 0,4°: no se nota. Para alguien de pie, a
  10 m se corre 3°: la sombra queda algo corrida, sin romperse nada.

**`Sun`:** 64 muestras a lo largo del sol en planta, de 20 cm a `0,5·r + 150 m`; por muestra
`clamp((z + s·tan(el) − H(p + s·d)) / (s·pen) + 0,5)` con `pen` de 0,06 a 0,16; se toma el mínimo. Sombras largas (el sol
está a 13-30°) y siempre blandas.

**`Dz`** = `K(t) · (Zc_i − (Zv_{i−1} + Zv_i)/2)`: vale 0 en los valles y lo máximo en la cresta, con la misma `K` del
perfil. Así una cresta sube y baja entera sin arrastrar a las vecinas, y las fases distintas de dos crestas nunca chocan
(en el valle entre ambas el desplazamiento es 0).

### 3.6 Las técnicas de silueta, una por una

| Técnica | Veredicto |
|---|---|
| Geometría densa solo cerca de la silueta | **Sí**: son las 4 filas de cada cresta y el barlovento apretado hacia arriba |
| Perfil analítico en el vértice | **No hace falta**: el perfil es exacto en la malla horneada. En el vértice solo queda mover |
| Teselación adaptada a la curvatura, horneada | **Sí**: es el reparto de anillos de §3.4 |
| Malla concéntrica al espectador | **Sí**, y más: los anillos siguen las crestas |
| Silueta desde el píxel (alfa o `clip` con alpha-to-coverage) | **No.** Un material enmascarado rompe el early-Z en una GPU por tiles y el terreno llena la vista. El A2C de UE 5.8 móvil cuantiza a 4 niveles con el primero en 25 % (gotcha 486), que no es mejor que el MSAA de un borde real. Y el MSAA ya alisa gratis un borde de geometría |
| Normal desde `ddx`/`ddy` | **No.** Da bloques de 2 × 2 y facetas (visto en Attracting). Siempre la analítica |
| Normal map | **No.** Para llegar a la resolución de la malla haría falta una textura polar enorme; por vértice es exacto |

### 3.7 Presupuesto de geometría

- **Tope: 110 mil vértices, 220 mil triángulos, 1 draw call** para el terreno + 1 el cielo (+ 1-2 de polvo si se agrega).
- Meta recomienda 1,3-1,8 millones de triángulos por cuadro en Quest 3: se usa el 12 %.
- Trabajo de vértice: 97.921 × 97 = **9,5 M** de instrucciones por vista. Attracting V4, que corrió a 72 fps: 41.281 × 602 =
  **24,9 M**. Es decir, **2,4 veces más vértices y 2,6 veces menos trabajo**. La membrana de Heart, que costaba 5,4 ms, eran 79
  mil vértices con 8 ondas trigonométricas ejecutadas dos veces (gotcha 454).
- Triángulos angostos: entre las 4 filas de cada cresta hay 3 tiras de 0,5 a 1,7 px de ancho por ~11 px de largo. Son
  3 × 640 × 2 × 10 = 38 mil triángulos finos (malla M: 27 mil). Es lo primero que se mira si el binning pesa.

### 3.8 Cómo se generan

**numpy fuera de Unreal + Blender en segundo plano solo como escritor de FBX.** Es el camino que el proyecto ya usa
(`gen_breath_valley.py`, `gen_attract_valley_mesh.py`): `blender.exe --background --factory-startup --python …`. No se usa el
MCP de Blender ni la sesión de Blender de Beltrán. Python dentro de Unreal no conviene: armar 200 mil triángulos por la API
de `MeshDescription` es lento y no expone bien las normales propias.

Archivos (en `tools/entorno_elegante/`):

| Archivo | Qué hace |
|---|---|
| `boceto_modelo.py` | **Ya existe.** El modelo (`comp`, `nodes`, `height`) y un dibujo desde el asiento. Punto de partida de E0 |
| `eleg_model.py` | El modelo limpio, importable (sale de `boceto_modelo.py`), más `anillos()`, `sectores()` y los horneados |
| `comp_A.json`, `comp_B.json`, `comp_C.json` | Las tablas de pistas (§5.2), para no tocar código al componer |
| `gen_eleg_mesh.py` | Corre en Blender: arma la malla con `foreach_set`, normales propias, color, 3 UV; exporta el FBX y lo relee para verificar |
| `eleg_check.py` | Las aserciones (abajo). Sale con 1 si alguna falla |
| `gen_grano.py` | `T_ElegGrano_SC.png` (§4.8) |
| `hlsl/*.hlsl` + `build_codes.py` | Los 4 Custom y su compilación fuera de Unreal (copiar el patrón de `tools/entorno_lomas/build_codes.py`) |

**Aserciones de `eleg_check.py`** (el control antes de importar nada):
1. Orden: en todos los azimuts, cada anillo está más lejos que el anterior (separación mínima > 0,2 cm).
2. Silueta: error de la malla contra el modelo, p99 ≤ 0,3 px y giro ≤ 2,5° en los 200° de adelante.
3. Asiento: pendiente < 1° a menos de 160 cm y ≤ 20° a menos de 5 m.
4. Pendiente máxima ≤ 70° (sin paredes). El boceto de A llega a 71° en la punta de algún filo: bajar `mw` de las pistas
   3 y 4 de 2,4 a 2,2 si salta.
5. Penumbra ≥ 2,5 celdas en `Sun` (si no, ensanchar `pen`).
6. Canales: `Line` vale 0,5 ± 1/255 fuera de las filas de cresta y de grieta; `Dz` = 0 en los valles.
7. Movimiento: con `MorphAmt` 0,10, ninguna silueta pasa de 0,3°/s.
8. Vértices ≤ 110.000.
9. Continuidad en azimut: entre dos sectores vecinos, ningún canal horneado ni la normal saltan más que 4 veces la mediana
   de los saltos de su anillo (caza los `min`/`max` que queden en el modelo).
10. Control positivo: mover una cresta 1 m a mano hace fallar la 2, y cambiar un `smin` por `min` hace fallar la 9.

**Importación a Unreal** (ajustes que no pueden quedar por defecto):
- normales: **importar** (no recalcular); `bUseHighPrecisionTangentBasis` **true** (con 8 bits la normal escalona un
  degradado casi blanco);
- `bUseFullPrecisionUVs` **true** (`Dz` llega a 7.000 cm; en media precisión pierde centímetros);
- color de vértice: **reemplazar**;
- **no** quitar triángulos degenerados (las filas `R ± ε` están a milímetros);
- sin UV de lightmap, sin colisión, sin LOD automáticos;
- 🔴 el diálogo de advertencias del importador es modal y cuelga el MCP (gotcha 303): seguir la receta con que se importó
  `SM_AttractValleyM_SC`.
- 🔴 **Control del color de vértice:** el importador puede pasar el color por sRGB. `gen_eleg_mesh.py` deja `Line` en 0,5 en
  casi toda la malla: si con `RimAmt` 1 y `CreaseAmt` 1 el terreno entero cambia de tono, el 0,5 no llegó como 0,5.
  Corregir en el script (exportar ya compensado), no en el material.

---

## 4. Shader

### 4.1 Principios
- **Opaco, unlit, una cara.** Luz analítica: una dirección de sol, sin luces del motor (regla de la obra: cero luces).
- **Todo lo caro está horneado.** El píxel solo combina: normal × sol, tres canales de sombra, una rampa de color.
- **Nunca sumar color, solo interpolar** (materials-vr §3): con una base casi blanca, sumar quema.
- **La sombra no oscurece: cambia de color** (regla 5). La rampa pasa por un color medio más saturado.
- **Sin niebla.** `AerialAmt` 0 y detrás de una rama: no cuesta mientras esté apagada.

### 4.2 Materiales y cableado

`M_ElegTerreno_SC` (+ `MI_ElegTerreno_SC`): Surface, Unlit, Opaque, **Two Sided false**,
`MFPM_Full_MaterialExpressionOnly`.

| Nodo | Entra a |
|---|---|
| `TexCoord[1]`, `TexCoord[2]`, parámetros → Custom **`ElegWPO`** (float3) | World Position Offset (directo: el actor no se inclina; el desplazamiento es solo Z) |
| `LocalPosition` (clase `MaterialExpressionPreSkinnedPosition`, gotcha 569), `TexCoord[1]`, `TexCoord[2]`, parámetros → Custom **`ElegVS`** (float4) | `VertexInterpolator` → `VI0` del PS |
| `Append(LocalPosition.xy, TexCoord[0])` (float4) | `VertexInterpolator` → `LPS` del PS |
| `VertexColor` (RGBA), `VertexNormalWS`, `CameraVector`, `Distance(AbsoluteWorldPosition, CameraPosition)`, `TextureObject(T_ElegGrano_SC)`, parámetros → Custom **`ElegPS`** (float3) | Emissive Color |

`M_ElegCielo_SC` (+ MI): Unlit, Opaque, Two Sided true, misma precisión. `CameraVector` + parámetros → Custom
**`ElegSkyPS`** → Emissive. Va en la esfera del motor a escala 2000 con `bTreatAsBackgroundForOcclusion` (igual que Breath).
Es un material aparte (no una rama `Part` como en Breath): el terreno no carga con los registros del cielo (lección de Attracting V4: un shader se paga por sus registros, no por la
rama que corre).

Recordatorios al cablear: los `VectorParameter` entran por el pin **RGB** (gotcha 646); los arreglos `inputs` del Custom
se vacían y después se cargan, en dos llamadas (gotcha 453); un Custom por salida (el WPO y el interpolador se compilan aparte, gotcha 454);
`recompile` y leer el log solo después.

### 4.3 Borradores HLSL

Los cuatro compilan sin avisos con dxc (SM6, `-WX`), fxc (SM5) y glslc → SPIR-V Vulkan 1.1 (validado con spirv-val).

**`ElegWPO`** (vértice → WPO). Entradas: `DzPh` float2, `MvTone` float2, `MorphAmt`, `MorphSpeed`, `TimeOfs`,
`ReliefScale`, `PerfMode`.
```hlsl
float pm = floor(PerfMode + 0.5);
if (pm == 1.0 || pm == 3.0) { return float3(0.0, 0.0, 0.0); }
float Tt = View.GameTime + TimeOfs;
float a = 6.2831853 * frac(MorphSpeed * Tt / 47.0 + DzPh.y);
float b = 6.2831853 * frac(MorphSpeed * Tt / 71.0 - 1.7 * DzPh.y + 0.31);
float m = MorphAmt * MvTone.x * (0.65 * sin(a) + 0.35 * sin(b));
return float3(0.0, 0.0, DzPh.x * (ReliefScale * (1.0 + m) - 1.0));
```

**`ElegVS`** (vértice → interpolador float4 = factor de pendiente, oleaje de luz x/y, tono). Entradas: `LP` float3, `DzPh`,
`MvTone`, `MorphAmt`, `MorphSpeed`, `TimeOfs`, `ReliefScale`, `SwellSlope`, `SwellScale`, `SwellSpeed`, `SwellNear`,
`SwellFull`, `PerfMode`.
```hlsl
float pm = floor(PerfMode + 0.5);
if (pm == 1.0 || pm == 3.0) { return float4(1.0, 0.0, 0.0, MvTone.y); }
float Tt = View.GameTime + TimeOfs;
float a = 6.2831853 * frac(MorphSpeed * Tt / 47.0 + DzPh.y);
float b = 6.2831853 * frac(MorphSpeed * Tt / 71.0 - 1.7 * DzPh.y + 0.31);
float m = MorphAmt * MvTone.x * (0.65 * sin(a) + 0.35 * sin(b));
float kN = ReliefScale * (1.0 + m);
float r = sqrt(LP.x * LP.x + LP.y * LP.y);
float tv = saturate((r - SwellNear) / max(SwellFull - SwellNear, 1.0));
float Av = SwellSlope * tv * tv * tv * (tv * (6.0 * tv - 15.0) + 10.0);
float iq = 1.0 / max(SwellScale, 0.05);
float c0 = cos(6.2831853 * frac(( 0.93969262 * LP.x + 0.34202014 * LP.y) * iq / 3800.0 + 0.00 - frac(SwellSpeed * Tt / 42.0)));
float c1 = cos(6.2831853 * frac((-0.99619470 * LP.x + 0.08715574 * LP.y) * iq / 6100.0 + 0.37 - frac(SwellSpeed * Tt / 31.0)));
float c2 = cos(6.2831853 * frac((-0.25881905 * LP.x - 0.96592583 * LP.y) * iq / 9700.0 + 0.73 - frac(SwellSpeed * Tt / 53.0)));
float sx = Av * (0.50 * c0 * 0.93969262 - 0.30 * c1 * 0.99619470 - 0.20 * c2 * 0.25881905);
float sy = Av * (0.50 * c0 * 0.34202014 + 0.30 * c1 * 0.08715574 - 0.20 * c2 * 0.96592583);
return float4(kN, sx, sy, MvTone.y);
```

**`ElegPS`** (píxel → Emissive). Entradas: `VC` float4, `Nw` float3, `VI0` float4, `LPS` float4, `CamV` float3, `Dist`,
`LightDir` float3, `PerfMode`, `Wrap`, `TermSoft`, `ShadowAmt`, `OccAmt`, `TuckAmt`, `DeepAmt`, `ColLit`, `ColMid`,
`ColShadow`, `ColDeep`, `ColRim`, `ColSheen`, `SkyHorizon` (float3), `RimAmt`, `CreaseAmt`, `Sheen`, `SheenW`, `SheenBack`,
`GrainTile`, `GrainAmt`, `GrainFar`, `GrainMidRatio`, `GrainMidAmt`, `StrataN`, `StrataAmt`, `ToneAmt`, `AerialAmt`,
`AerialDist`, `Exposure`, `DitherAmt`, `GT` (textura).
```hlsl
float pm = floor(PerfMode + 0.5);
// tramado estatico (el de ValleyPS)
float3 p3 = frac(float3(Parameters.SvPosition.xyx) * 0.1031);
p3 += dot(p3, p3.yzx + 33.33);
float dith = DitherAmt * (frac((p3.x + p3.y) * p3.z) - 0.5) / 255.0;
if (pm >= 2.0) { return ColLit * Exposure + dith; }
// normal horneada, con la respiracion (VI0.x escala la pendiente) y el oleaje de luz (VI0.yz)
float3 N = normalize(float3(Nw.xy * VI0.x - Nw.z * VI0.yz, Nw.z));
float3 V = normalize(CamV);
// grano: dos escalas de la misma textura, en la posicion SIN desplazar (gotcha 285)
float2 guv = LPS.xy / max(GrainTile, 1.0);
float g = GrainAmt * saturate(1.0 - Dist / max(GrainFar, 1.0)) * (Texture2DSample(GT, GTSampler, guv).r - 0.5);
g += GrainMidAmt * (Texture2DSample(GT, GTSampler, guv * GrainMidRatio + 0.37).g - 0.5);
// estratos: relieve falso de canto de lamina (luz arriba, sombra abajo), con ancho en pixeles y fundido si se juntan
float sxx = LPS.z * StrataN;
float fw = max(abs(ddx(sxx)) + abs(ddy(sxx)), 1e-5);
float emb = 0.0;
[branch]
if (StrataAmt * LPS.w > 0.002)
{
  float px = (frac(sxx) - 0.5) / fw;
  emb = StrataAmt * LPS.w * saturate(0.2 / fw - 1.0) * clamp(px, -1.0, 1.0) * saturate(2.5 - abs(px));
}
// luz: wrap + terminador blando, por la sombra larga horneada
float d = saturate((dot(N, LightDir) + Wrap) / (1.0 + Wrap));
d = lerp(d, d * d * (3.0 - 2.0 * d), TermSoft);
float amb = lerp(1.0, VC.g, OccAmt) * lerp(1.0, VC.b, TuckAmt);
float k = d * lerp(1.0, VC.r, ShadowAmt) + ToneAmt * VI0.w + emb;
k = saturate(k + g * (0.4 + 0.6 * k));
// rampa de tres colores (Bezier): la sombra pasa por un medio mas saturado
float3 col = lerp(lerp(ColShadow, ColMid, k), lerp(ColMid, ColLit, k), k);
// oclusion y metido: hacia el color profundo, mas en la sombra que en la luz
col = lerp(col, ColDeep, saturate(DeepAmt * (1.0 - amb) * (1.0 - 0.6 * k)));
// lineas horneadas: 0.5 neutro, arriba luz, abajo grieta
float ln = VC.a * 2.0 - 1.0;
col = lerp(col, ColRim, saturate(RimAmt * ln));
col = lerp(col, ColDeep, saturate(-CreaseAmt * ln));
// brillo rasante de tope plano (el de Breath), mas fuerte mirando hacia la luz
float xs = saturate(dot(N, V)) / max(SheenW, 0.05);
float x2 = xs * xs;
float fwd = saturate(0.5 - 0.5 * dot(V, LightDir));
col = lerp(col, ColSheen, saturate(Sheen * exp(-x2 * x2) * lerp(SheenBack, 1.0, fwd) * VC.g));
// aire: apagado al inicio
[branch]
if (AerialAmt > 0.001)
{
  col = lerp(col, SkyHorizon, AerialAmt * (1.0 - exp(-Dist / max(AerialDist, 1.0))));
}
return col * Exposure + dith;
```

**`ElegSkyPS`** (píxel del cielo). Entradas: `CamV`, `SkyZenith`, `SkyHorizon`, `SkyGlow`, `GlowDir` (float3), `SkyGradTop`,
`GlowPow`, `GlowHeight`, `GlowAmt`, `Exposure`, `DitherAmt`, `PerfMode`.
```hlsl
float3 p3 = frac(float3(Parameters.SvPosition.xyx) * 0.1031);
p3 += dot(p3, p3.yzx + 33.33);
float dith = DitherAmt * (frac((p3.x + p3.y) * p3.z) - 0.5) / 255.0;
if (floor(PerfMode + 0.5) >= 2.0) { return SkyHorizon * Exposure + dith; }
float3 dv = -normalize(CamV);
float t = saturate(dv.z / max(SkyGradTop, 0.01));
float3 sky = lerp(SkyHorizon, SkyZenith, t * t * (3.0 - 2.0 * t));
float2 hz = dv.xy * rsqrt(max(dot(dv.xy, dv.xy), 1e-8));
float2 gh = GlowDir.xy * rsqrt(max(dot(GlowDir.xy, GlowDir.xy), 1e-8));
float gaz = pow(saturate(0.5 + 0.5 * dot(hz, gh)), max(GlowPow, 0.1));
float ge = saturate(abs(dv.z - GlowDir.z) / max(GlowHeight, 0.001));
sky = lerp(sky, SkyGlow, saturate(GlowAmt * gaz * (1.0 - ge * ge * (3.0 - 2.0 * ge))));
return sky * Exposure + dith;
```

### 4.4 Cuenta de instrucciones (medida, no estimada)

fxc SM5, "instruction slots", con el mismo envoltorio para todos. Es la cota estática (suma las dos ramas de cada `if`).

| Custom | Etapa | Instrucciones | Muestras | Breath, misma medida |
|---|---|---|---|---|
| `ElegWPO` | vértice | **27** | 0 | `ValleyHeightVS` 234 |
| `ElegVS` | vértice | **70** | 0 | `ValleyGradVS` 368 |
| `ElegPS` | píxel | **127** | 2 | `ValleyPS` 214 (suelo + cielo + luna en un Custom) |
| `ElegSkyPS` | píxel | **53** | 0 | (adentro de `ValleyPS`) |

Con estratos y aire apagados, el píxel ejecuta unas 105. Falta sumar lo que el motor agrega alrededor de cada Custom (igual
que en Breath) y medir en el Quest: la cuenta ordena, no reemplaza al banco.

### 4.5 Qué va dónde

| Horneado (costo 0) | Vértice | Píxel |
|---|---|---|
| Forma, perfil, filo | Respiración (2 senos) | Normalizar la normal |
| Normal analítica | Oleaje de luz (3 cosenos) | Luz wrap y terminador |
| Sombra larga y blanda | | Rampa de 3 colores |
| Oclusión del cielo | | Mezcla de oclusión y metido |
| Metido | | Líneas (2 `lerp`) |
| Líneas de luz y de grieta | | Brillo rasante (1 `exp`) |
| Coordenada de estratos | | Grano (2 muestras) |
| | | Estratos (rama; `ddx`/`ddy` solo para el ancho de la línea, nunca para la normal) |
| | | Tramado |

### 4.6 Parámetros y valores de partida

| Grupo | Parámetro | Partida | Nota |
|---|---|---|---|
| Luz | `LightDir` | de la composición | Lo empuja el BP ya unitario, en mundo |
| | `Wrap` | 0,35 | Breath usa 0,3 |
| | `TermSoft` | 1 | 0 = terminador lineal |
| Sombra | `ShadowAmt` | 0,85 | Sombra larga horneada |
| | `OccAmt` | 0,7 | Oclusión del cielo |
| | `TuckAmt` | 0,85 | **La perilla que separa las capas** |
| | `DeepAmt` | 0,9 | Cuánto tira al color profundo |
| Líneas | `RimAmt` | 0,55 | Línea de luz en el filo |
| | `CreaseAmt` | 0,5 | Línea de grieta |
| | `StrataAmt`, `StrataN` | 0 y 3 | Solo composición B (0,06) |
| Brillo | `Sheen`, `SheenW`, `SheenBack` | 0,10 · 0,3 · 0,35 | Breath: 0,28. Acá menos: la luz ya dibuja |
| Grano | `GrainTile` | 250 cm | Textura de 512: 5 mm por texel |
| | `GrainAmt`, `GrainFar` | 0,05 · 1.800 cm | ±2,5 % cerca |
| | `GrainMidRatio`, `GrainMidAmt` | 0,117 · 0,02 | Baldosa de 21 m: moteado medio |
| Tono | `ToneAmt` | 0,04 | Paso de valor por capa |
| Aire | `AerialAmt`, `AerialDist` | **0** · 60.000 cm | Para cuando se quiera probar con aire |
| Salida | `Exposure` | 1 | Ver riesgo de brillo (§8) |
| | `DitherAmt` | 1,5 | Como Breath |
| Cielo | `SkyGradTop` | 0,75 | |
| | `GlowPow`, `GlowHeight`, `GlowAmt` | 3 · 0,5 · 0,8 | `GlowDir` = azimut del sol, elevación 3° |
| Movimiento | ver §6 | | |
| Banco | `PerfMode` | 0 | |

### 4.7 Paletas (sRGB; pasar a lineal con la fórmula sRGB antes de cargarlas, sin tonemapper lo escrito es lo que se ve)

| | `ColLit` | `ColMid` | `ColShadow` | `ColDeep` | `ColRim` | `SkyZenith` | `SkyHorizon` | `SkyGlow` | Sale de |
|---|---|---|---|---|---|---|---|---|---|
| **P1 Porcelana** (la primera) | `#F4F6F6` | `#D2DAE0` | `#A9B6C1` | `#7F8E9C` | `#FFFFFF` | `#DCE3E8` | `#F2F4F5` | `#FFFFFF` | `24cbea`, `f66029` |
| **P2 Arena** | `#F5ECE0` | `#DCCFC1` | `#B8A89D` | `#978883` | `#FFF9F0` | `#DDD5CC` | `#F1E7DA` | `#FBE9D2` | `5ec8e7`, `aa4545` |
| **P3 Alba** | `#FBE6E4` | `#E7D6EA` | `#C2C6EA` | `#A3AEDD` | `#FFF4EC` | `#F0EEF0` | `#FAD9C6` | `#FFEBCF` | `357dd0` |
| **P4 Seda** | `#F6FBFE` | `#BDDCF2` | `#8FBCE2` | `#6C9FCB` | `#FFFFFF` | `#CFE6FA` | `#EEF7FD` | `#FFFFFF` | `db51f6` |

`ColSheen` = `ColRim`. En las cuatro, `ColMid` es más saturado que el punto medio entre `ColLit` y `ColShadow`: es lo que
hace que la sombra "gane color". P1 y P2 son monocromas; P3 es la única con sombra complementaria.

### 4.8 La textura de grano

`T_ElegGrano_SC`: 512 × 512, dos canales, **con mips**, sin sRGB, filtrado trilineal.
- R = grano fino, G = moteado medio (otra semilla). Ruido blanco **pasado por un pasa altos** (sin manchas grandes: lo que
  se lee como suciedad son las frecuencias bajas) y repetible sin costura (se filtra con FFT).
- **Los mips son el antialiasing.** El ruido blanco pierde la mitad del contraste en cada mip: a 10 m ya está en el mip 1, a
  40 m en el 3 (un octavo). Se apaga solo con la distancia, sin centelleo. `GrainFar` lo termina de apagar.
- 🔴 Verificar el filtro: `TEXTUREGROUP_World` venía con `MipFilter=point` y se corrigió en el perfil del Quest (memoria
  *quest-nitidez-antialiasing*). Usar ese grupo y confirmar que el mip es lineal; si no, el grano "nada" al mover la cabeza.
- El grano modula **la luz** (`k`), no el color: en la sombra pesa menos (0,4) que en la luz (1,0).
- Sin brillo especular puntual: los destellos son lo que centellea en VR. Nada de `pow` altos sobre el grano.

---

## 5. Composición desde el asiento

### 5.1 Lo que tiene que haber en la vista
- **Algo a menos de 25 m.** La hondonada frente al asiento (fondo a 4,3 m, unos 40 cm más abajo), la cresta 0 a 6 m, la
  cresta 1 a 10-12 m y la 2 a 14-22 m. Son las únicas con estéreo y paralaje fuertes; sus filos cruzan la mitad baja de
  la vista.
- **El plano medio, que es el escenario:** crestas 3 a 5, de 28 a 110 m, con siluetas entre −2° y +12°. Acá están las dos
  lomas héroe.
- **El fondo:** crestas 6 a 9, de 145 a 640 m, capas finas apiladas entre +6° y +10°, que asoman en las muescas.
- **Línea de horizonte:** el terreno llega en promedio a +8°; el pico más alto, a +12,7°. Con la mirada horizontal, el cielo
  ocupa el 37-40 % de la columna central (medido en el boceto) y más hacia los lados bajos.
- **Detrás (los 160° de atrás):** las mismas capas, más calmas. Con el sol adelante, atrás la luz es frontal y plana: es la
  zona de descanso de la vuelta entera.

### 5.2 Composición A, "Dunas de porcelana" (la primera)

Cara suave hacia el asiento, cresta de filo que nace y se disuelve, crestas oblicuas que llevan el ojo. Es Breath elevado:
la misma calma, con línea. Referencias: `f66029`, `aa4545`, `357dd0`.

`R_0` = 600 cm, `R_far` = 640 m, `HOLLOW` = 22 cm. Sol: azimut 40°, elevación 18° (contraluz de tres cuartos: las caras que miran al asiento quedan en media
sombra, los filos se encienden, las crestas tiran sombras largas hacia el espectador).

| Pista | `e0` | Ondulación (`amp`, `k`, `ph`) | Oleadas (centro°, ancho°, alto°, sesgo) | `G` | `a` | `kg` | `pg` | `mw` | `ml` | `f` | `dep` (m) | `sp` |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | −12,0 | 0,6 · 1 · 0,6 | (55, 110, 4,5, 0,3) | — | — | — | — | 1,6 | 0,6 | 0,55 | 0,35 | 0,3 |
| 1 | −12,5 | 1,2 · 1 · 2,5 | (−38, 100, 7,5, −0,35) · (150, 120, 4, 0,2) | 0,52 | 0,45 | 1 | 1,2 | 2,0 | 1,0 | 0,55 | 0,7 | 2,0 |
| 2 | −6,5 | 1,2 · 2 · 4,4 | (42, 110, 8,5, 0,4) · (−120, 90, 5, −0,2) | 0,55 | 0,50 | 2 | 0,4 | 2,2 | 1,4 | 0,50 | 1,2 | 4,0 |
| 3 | −1,5 | 1,0 · 1 · 0,2 | (−52, 120, 11,5, −0,45) · (110, 100, 6, 0,3) | 0,56 | 0,45 | 1 | 3,0 | 2,4 | 1,8 | 0,45 | 2,2 | 0,9 |
| 4 | 2,2 | 1,0 · 1 · 3,4 | (18, 95, 9,5, 0,35) · (−150, 110, 6, −0,3) | 0,56 | 0,50 | 2 | 5,0 | 2,4 | 2,0 | 0,45 | 3,5 | 3,1 |
| 5 | 4,8 | 0,8 · 2 · 1,6 | (−12, 70, 6,5, −0,3) · (88, 90, 5,5, 0,4) | 0,56 | 0,40 | 1 | 2,0 | 2,2 | 2,0 | 0,50 | 6 | 5,3 |
| 6 | 6,6 | 0,8 · 1 · 5,3 | (58, 80, 4,2, 0,3) · (−82, 70, 3,8, −0,4) | 0,56 | 0,40 | 2 | 0,9 | 2,0 | 2,0 | 0,50 | 10 | 1,5 |
| 7 | 7,6 | 1,2 · 2 · 2,9 | (−25, 60, 2,6, 0,2) | 0,54 | 0,30 | 1 | 4,1 | 1,6 | 2,0 | 0,50 | 16 | 3,7 |
| 8 | 8,1 | 0,9 · 3 · 0,8 | — | 0,54 | 0,25 | 2 | 2,6 | 1,4 | 2,0 | 0,50 | 24 | 0,2 |
| 9 | 7,6 | 0,5 · 2 · 4,0 | — | 0,46 | 0,10 | 1 | 0 | 1,0 | 1,0 | 0,50 | 30 | 2,2 |

Cómo se lee: la pista 3 es la **loma héroe de la derecha** (sube hasta +10° a 52° a la derecha del frente; cae rápido hacia
la derecha), la 4 es la **héroe del centro izquierda** (+11,7° a 18° a la izquierda). La 1 y la 2 son las dos diagonales del
primer plano, una hacia cada lado: se cruzan abajo, cerca del centro. De la 6 en adelante son las capas finas del fondo, que
asoman en las muescas entre las héroes.

Radios de las crestas que salen de esa tabla (m), para ver el pellizco y el abanico:

| Azimut | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---|---|---|---|---|---|---|---|---|---|
| Frente (0°) | 6 | 12 | 22 | 36 | 47 | 86 | 171 | 258 | 427 | 640 |
| Izquierda (+70°) | 6 | 11 | 19 | 28 | 64 | 109 | 183 | 265 | 393 | 640 |
| Derecha (−65°) | 6 | 10 | 14 | 28 | 50 | 104 | 145 | 244 | 433 | 640 |

Al frente la 3 y la 4 casi se tocan (36 y 47 m) y la 5 se abre (86 m); a la izquierda el pellizco es entre la 2 y la 3.

### 5.3 Las otras dos, como alternativas (una perilla `Composition` cambia la malla)

| | **B "Láminas"** | **C "Seda"** |
|---|---|---|
| Referencias | `24cbea`, `5ec8e7` | `db51f6` |
| Idea | La cara empinada **mira al asiento**: se ven cantos apilados, curvas en S que se pellizcan y se abren. Papel y fieltro | Grandes masas barridas cuyos pliegues **convergen hacia un punto** a la derecha; una ola grande a 11-20 m. Tela |
| Pistas | 9, con el pellizco fuerte y casi en fase (`a` 0,6, `pg` de 1,0 a 3,0): las capas se juntan a la derecha y se abren a la izquierda | 9, con el pellizco más fuerte y **en fase** (`a` 0,65, `pg` 0,9): crestas muy oblicuas que convergen |
| Perfil | `mw` 0,5 · `ml` 2,7 · `f` 0,80 (el valle pegado a la cresta siguiente: escalón) | `mw` 2,6-2,8 (cuernos) · `ml` 0,8-2,0 |
| Siluetas | **La misma oleada grande en todas** (ancho 140°, sesgo 0,5), con el centro corrido 10° por capa y el alto de 7° a 11°: la curva en S de `24cbea` repetida y desplazada | Oleadas de 10° a 14° con sesgo 0,55-0,6, corridas 12° por capa |
| Sol | Azimut 25°, elevación 30°: más alto y blando; el trabajo lo hace el metido (`TuckAmt` 1) | Azimut 150°, elevación 13°: contraluz rasante, filos encendidos, sombra saturada |
| Paleta de partida | P1 o P2 | P4 |
| Extras | `StrataAmt` 0,06 (cantos falsos entre los reales), `CreaseAmt` 0,8 | `Sheen` 0,22 (satén). Candidata al labio con voladizo (E5) |
| Riesgo | Capas parejas se leen como pana. La primera versión, con 12 capas iguales, salió rayada: por eso son 9 y cada una con otro alto | La más lejana de Breath: puede pasarse de dramática |

Las tablas completas de las tres están en `boceto_modelo.py` (`COMPS`). B y C están **sin afinar**: son el punto de partida
para E5, no una composición cerrada.

Además, tres perillas de composición que **sí** son en vivo: `Yaw` del actor (elegir qué queda al frente), `ReliefScale`
(0,75-1,25: todo más bajo o más alto; la sombra horneada lo tolera en ese rango) y la paleta.

### 5.4 Bocetos del modelo

`boceto/` (dibujados por `boceto_modelo.py`; **no son Unreal**: son el control de composición, perfil, sombra larga y
metido antes de construir):

| Imagen | Qué es | A qué referencia se acerca |
|---|---|---|
| `boceto/A_P1_frente.png` | A, Porcelana, al frente | `f66029`, `24cbea` |
| `boceto/A_P1_izq.png` | A, Porcelana, 70° a la izquierda | `f66029` |
| `boceto/A_P3_der.png` | A, Alba, 65° a la derecha | `357dd0` |
| `boceto/B_P2_frente.png` | B, Arena, al frente | `aa4545`, `5ec8e7` |
| `boceto/C_P4_frente.png` | C, Seda, al frente | `db51f6` |

![A, Porcelana, frente](boceto/A_P1_frente.png)
![A, Alba, derecha](boceto/A_P3_der.png)
![B, Arena, frente](boceto/B_P2_frente.png)
![C, Seda, frente](boceto/C_P4_frente.png)

Campo de 100° × 68°, sin grano, sin estratos, sin niebla, sin movimiento. Cada imagen tarda unos 4 minutos. Se dibujaron
con la pista 0 un poco más baja (`e0` −14°, `HOLLOW` 30 cm) que la tabla de §5.2, corregida después para cumplir la
aserción de pendiente a los pies: cambia solo el borde inferior de la imagen.

Lo que **ya se ve**: siluetas con filo y sin facetas, capas que se cruzan en diagonal, cada capa oscura donde se mete
detrás de la de adelante y clara arriba, sombra con color, y las tres familias de referencia con el mismo modelo cambiando
solo la tabla, el sol y la paleta.

Lo que **es del dibujo y no del diseño**: los dientes finos en algunas caras en sombra (un rayo por columna y muestreo
discreto de la sombra) y las líneas de luz a trazos (más angostas que el paso del dibujo).

Lo que **falta y hay que mirar en E1**:
- En A con P1, la masa cercana de la izquierda queda en una media sombra pareja y pesa demasiado (la mediana de la imagen
  está por debajo del 0,80 de las referencias). Probar el sol a 22-24° de elevación o a 55° de azimut, o `Wrap` 0,45.
- El primer plano (de la meseta a la cresta 1) es liso: ahí el grano y el oleaje de luz tienen que hacer su trabajo.
- B todavía se lee como dunas, no como láminas: le faltan los cantos (líneas de grieta y estratos) y más pendiente en la
  cara que mira al asiento.
- C no tiene el labio de la ola ni el brillo de satén.

### 5.5 Lo que el boceto ya enseñó (cuatro vueltas)
1. **Siluetas que varían ±1,5° = Breath otra vez.** Todo el relieve quedó aplastado en una franja de 2° sobre el horizonte y
   la mitad baja era una hondonada lisa.
2. **Anillos con una ondulación pareja = franjas horizontales.** Con ±4° repartidos en toda la vuelta, las siluetas quedan
   casi paralelas al horizonte: un anfiteatro. Lo que lo arregló fueron las **oleadas locales** (60°-140° de ancho, hasta
   14° de alto) en azimuts distintos por pista: las siluetas se cruzan y aparecen las diagonales. Es la decisión de
   composición más importante del plan.
3. **Doce capas iguales = pana.** Pocas y distintas (regla 1).
4. **El orden con `max()` dibuja pliegues en abanico**, y sin normalizar el radio la última pista se va de la escena (§3.3).
5. **El metido tiene que ser continuo en azimut** (§3.5): dos definiciones por tramos dieron escalones verticales.
6. **Una sombra con la penumbra más angosta que la celda hace dientes.** De ahí la aserción 5 y la penumbra mínima.
7. **Con el sol de costado no hay sombra.** Las crestas dan la vuelta al asiento: un sol a 90° del frente corre a lo largo
   de ellas. Tiene que venir de adelante (contraluz de tres cuartos) para que las crestas tiren sombra hacia el espectador.
   Consecuencia: la vista cambia con el giro (dramática hacia el sol, calma de espaldas), y eso es bueno.

---

## 6. Movimiento suave

Tres capas, de más a menos visible. Ninguna mueve nada a menos de 6 m del asiento.

| Capa | Qué hace | Amplitud | Período | Dónde |
|---|---|---|---|---|
| **Respiración de las crestas** | Cada cresta sube y baja entera, con su fase. Los valles no se mueven | `MorphAmt` 0,10 (±10 % del relieve de esa cresta) | 47 s y 71 s mezclados (0,65 / 0,35); `MorphSpeed` 1 | Vértice (WPO). Peso `Mv`: 0 hasta 6 m, pleno desde 25 m |
| **Oleaje de luz** | Tres ondas largas inclinan la normal: bandas de luz que viajan por las caras. La geometría no se mueve (es el `SwellShade` de Breath) | `SwellSlope` 0,035 (2° de inclinación) | 42, 31 y 53 s; longitudes 38, 61 y 97 m | Vértice → píxel. Entra de `SwellNear` 150 cm a `SwellFull` 800 cm |
| **Luz que respira** (opcional, E3) | `TuckAmt` y `GlowAmt` ±8 % | — | ~60 s | El BP empuja el parámetro: 0 por píxel |

Velocidades (con `MorphAmt` 0,10 y `MorphSpeed` 1, pico = 0,118 × desplazamiento máximo por segundo):

| Cresta | Distancia | Relieve | Sube y baja | Velocidad angular pico |
|---|---|---|---|---|
| 3 | 30 m | 6 m | ±0,6 m | 0,13°/s |
| 5 | 75 m | 14 m | ±1,4 m | 0,13°/s |
| 8 | 400 m | 60 m | ±6 m | 0,10°/s |

Tope de confort de la spec de Breath: 0,5°/s. Queda margen para `MorphSpeed` 2 (0,27°/s) si "no se nota": Beltrán ya pidió
dos veces en Breath que el movimiento se note, así que **la primera pasada en el visor va con `MorphSpeed` 1,5**.

Por qué es mejor que en Breath: allá la función se movía debajo de una grilla quieta (la cresta saltaba de anillo en
anillo: temblor de facetas). Acá **se mueven los vértices**, con la fila de la cresta siempre sobre la cresta. La sombra
horneada no acompaña el ±10 %: se acepta (y `Tuck` está definido también en lo oculto, §3.5).

Reglas: el tiempo es `View.GameTime` + `TimeOfs` dentro del Custom (fp32, sin período; gotchas 185 y 382); las fases van con
`frac` antes del seno; **no cambiar `MorphSpeed` ni `SwellSpeed` con el visor puesto** (la fase salta): para acelerar en
vivo se integra `TimeOfs` desde el BP, como `StepSwell` en Breath.

Polvo: no en el arranque. Las motas de Breath brillan contra un cielo medio; sobre un fondo casi blanco no se ven. Si
después se quiere, es una **copia** de `BP_ValleyLife_SC` (como `BP_LomaLife_SC`), con motas más oscuras que el fondo.

---

## 7. Plan de construcción (para el agente con el MCP)

### 7.0 Reglas
- Nivel: **`/Game/SoulCharger/EntornoElegante/Maps/Test_EntornoElegante`**. Todo lo nuevo va en
  `/Game/SoulCharger/EntornoElegante/` (`Blueprints/ Materials/ Meshes/ Textures/ Maps/`). **No se toca nada de Breath, de
  Attracting ni de EntornoLomas.**
- **El nivel ya existe** (`B0-INVENTARIO.md`, hecho mientras se escribía este plan): es un duplicado de `Test_Breath` sin la
  mecánica, con el valle de Breath copiado como línea de base (`Elegante_Valle`, `Elegante_Cielo`, `Elegante_Vida`,
  `Elegante_Rig`) y capturas en `caps/B0_*.png`. **No se borra nada de eso**: al colocar el terreno nuevo, la línea de
  base se **oculta** y queda para el lado a lado (B0 contra E1 es la comparación que le importa a Beltrán: "el que ya
  existe va por buen camino").
- Altura: el valle de B0 está en z −90,4 (como en `Test_Breath`: el ojo queda a 2,1 m del llano). El terreno nuevo va en
  **z = 0**: la meseta es el piso bajo los pies y el modelo está horneado para un ojo a 1,2 m (`EYE`). Si Beltrán prefiere
  la vista alta de Breath, es un parámetro del horneado, no un corrimiento del actor (el metido y el reparto de anillos
  dependen de él).
- 🔴 `is_dirty` antes de cada `load_level`; si el nivel abierto es el de Beltrán y está sucio, preguntar. No cambiar de
  nivel para editar un BP con su nivel abierto.
- Contar actores antes y después de cada tanda. Scripts idempotentes (el plugin los corre dos veces, gotcha 489).
- Nunca traer un volcado grande del MCP: a un archivo y Grep.
- **No empaquetar ni instalar sin la orden de Beltrán.** Mandar las capturas al teléfono en cada hito.
- Color: juzgar con *Preview Rendering Level → Android Vulkan*. La VR Preview por Link no sirve para juzgar color
  (materials-vr), sí para escala, profundidad, movimiento y bordes.
- Tracker nuevo `blueprints/BP_EntornoElegante_SC.md` + entrada en `_INDEX.md`. Fuentes en `tools/entorno_elegante/`.
  Capturas en `docs/entorno-breath-elegante/caps/`.

### 7.1 Assets

| Asset | Qué |
|---|---|
| `Meshes/SM_ElegA_SC`, `_M_`, `_L_` | Las tres densidades de la composición A |
| `Textures/T_ElegGrano_SC` | El grano |
| `Materials/M_ElegTerreno_SC` + `MI_ElegTerreno_SC` | §4 |
| `Materials/M_ElegCielo_SC` + `MI_ElegCielo_SC` | §4 |
| `Blueprints/BP_EntornoElegante_SC` | Componentes `Ground` (malla) y `Sky` (esfera × 2000, fondo para la oclusión). Perillas instance-editable y `ApplyLook` en el Construction Script (el patrón de `BP_BreathValley_SC`, copiando su **configuración**: sin colisión, sin sombra, escala 1). Tick: nada en E1 |
| `Maps/Test_EntornoElegante` (ya existe) | Asiento en el origen; el terreno nuevo en (0, 0, 0) sin rotar; la línea de base de B0, oculta |

Perillas del BP (categorías sin espacios, gotcha 466): `1-Composicion` (`Composition`, `Density`, `Yaw`, `ReliefScale`) ·
`2-Luz` (`SunAzOfs`, `Wrap`, `ShadowAmt`, `OccAmt`, `TuckAmt`, `DeepAmt`) · `3-Lineas` (`RimAmt`, `CreaseAmt`, `StrataAmt`) ·
`4-Color` (`Palette` + los 8 colores, `Exposure`) · `5-Grano` · `6-Cielo` · `7-Movimiento` (`MorphAmt`, `SwellSlope`, `bMove`)
· `8-Aire` (`AerialAmt`) · `9-Medicion` (`PerfMode`, `MsaaStage`).

`LightDir` = el sol con que se horneó esa malla (lo informa `gen_eleg_mesh.py`) girado por el `Yaw` del actor y por
`SunAzOfs` (±20°: la luz gira, la sombra horneada no; más que eso, volver a hornear).

### 7.2 Hitos

| Hito | Qué se hace | Cómo se verifica | Entrega |
|---|---|---|---|
| **E0** Modelo (sin Unreal) | `eleg_model.py` desde `boceto_modelo.py`; `anillos()` y `sectores()`; horneados; `eleg_check.py`; `gen_grano.py`; `build_codes.py` con los 4 Custom | Las 10 aserciones en verde. Panorama de 360° del modelo y un recorte al frente junto a las referencias | Hoja de composición A (y B, C en chico) |
| **E1** La primera imagen en Unreal | FBX de A (densa) → `SM_ElegA_SC`; `M_ElegCielo_SC`; `M_ElegTerreno_SC` completo pero con **solo** luz, sombra, oclusión, metido, línea de luz y tramado encendidos (grano, estratos, brillo y movimiento en 0; la textura de grano ya cableada); BP mínimo; colocado en el nivel que ya existe | Captura desde el ojo (0, 0, 120), frente, izquierda, derecha y atrás, P1. Hoja **lado a lado con las 6 referencias**. La misma vista de B0 al lado. Recorte × 2 de una silueta cercana y una lejana: sin facetas. Control del color de vértice (§3.8), mirando cada canal con un material de depuración aparte (`VertexColor` → Emissive), no con una rama en el material de la obra | 🔴 **Captura para Beltrán. Se espera su veredicto antes de seguir** |
| **E2** Materia y paleta | Grano; línea de grieta; brillo; las 4 paletas; perillas | Recorte × 2 del primer plano con y sin grano; hoja de las 4 paletas; `DitherAmt` 0 contra 1,5 en el cielo (control del tramado) | Capturas |
| **E3** Movimiento | `ElegWPO` y `ElegVS` activos | Control: con `MorphAmt` 0 y `SwellSlope` 0, dos capturas seguidas idénticas byte a byte; con movimiento, time-lapse de 10 cuadros cada 4,6 s (gotcha 480). El asiento y la hondonada: 0 % de cambio | GIF |
| **E4** VR Preview | Beltrán se pone el visor | Lista de §7.3 | Sus notas → ajustes |
| **E5** Según su devolución | Composiciones B y C; estratos; labio con voladizo en una capa héroe; polvo; `AerialAmt` | Hoja por composición | Capturas y otra pasada |
| **E6** Solo si lo ordena | Variante `entornoelegante` en `empaquetar_obra.py` (calcada de `entornolomas`: `com.almadigital.entornoelegante`, solo este nivel, `quest=True`) → `instalar_quest.ps1 -Variante entornoelegante` | Banco: control `t.MaxFPS 30`, dos pasadas de línea de base, `PerfMode` 0/1/2/3 (píxeles = m0 − m2, vértices = m2 − m3), mallas densa / M / L, MSAA 4x / 2x | Tabla de ms |

E1 es deliberadamente corto: **forma, luz y sombra, nada más**. Si la silueta, la sombra y el metido no convencen en gris
liso, ni el grano ni el color lo van a arreglar (memoria *forma orgánica primero*).

### 7.3 Qué mirar en el visor (E4)
1. ¿Se ve algún polígono? Mirar los filos cercanos moviendo la cabeza despacio, y las siluetas contra el cielo.
2. ¿Hay profundidad? La hondonada y las crestas 0 y 1 tienen que sentirse cerca; el fondo, enorme.
3. ¿Las capas se separan sin niebla? Si se pegan: `TuckAmt` y `DeepAmt` antes que `AerialAmt`.
4. ¿El blanco encandila? `Exposure` 0,9 o P2.
5. ¿El grano centellea al mover la cabeza? `GrainAmt`, y revisar el filtro de mips.
6. ¿Las líneas de luz titilan lejos? `RimAmt`.
7. ¿Bandas en el cielo o en las caras lisas? `DitherAmt`.
8. ¿Se nota el movimiento? ¿Marea? `MorphSpeed` (reiniciando), `MorphAmt`.
9. Altura: ¿incomoda la hondonada delante de los pies? Baja unos 40 cm en 2,7 m (19° como máximo); `HOLLOW` se puede llevar a 10 cm.

---

## 8. Riesgos y recortes

Meta: **el entorno ≤ 6 ms** de GPU. Sobre el piso de 3,7 ms de una escena vacía (Alma Lab), eso es `App` ≤ 9,7 ms; a 72 Hz
hay 13,9.

Estimado (cuentas, **sin medir**):

| Pieza | Cobertura | Estimado |
|---|---|---|
| Terreno, píxel (127 instr., 2 muestras, MSAA 4x) | 50-55 % | 1,5-2,6 ms |
| Cielo, píxel (53 instr.) | 45-50 % | 0,4-0,7 ms |
| Vértices (98 mil × 97, dos vistas y binning) | — | 0,3-0,8 ms |
| MSAA en más bordes que Breath | — | 0,2-0,5 ms |
| **Total** | | **2,4-4,6 ms** |

Referencia: `Test_Breath`, con un píxel más caro (niebla integrada, 3 `exp`) y un vértice 6 veces más caro por vértice,
corre a 72 fps.

**Qué recortar primero si no entra** (de menos a más visible, midiendo cada uno):
1. `MsaaStage` 2 (MSAA 2x mientras vive el nivel; vuelve a 4x en `EndPlay`, no antes: lección de Attracting V4).
2. Malla M (68 mil vértices).
3. Moteado medio fuera (switch estático: una muestra menos; no una rama, que no puede llevar una muestra adentro).
4. Brillo rasante fuera (un `exp`).
5. Estratos fuera del material (switch estático).
6. Malla L (41 mil).
7. Grano fuera.

| Riesgo | Qué hacer |
|---|---|
| **Nada de esto está medido en el Quest** | El APK lo decide Beltrán. El banco `PerfMode` está desde E1 para que medir sea un comando |
| La forma no se ajusta con perillas en vivo (está horneada) | Es el precio de la silueta exacta y la sombra. Mitigación: cambiar una tabla y regenerar son minutos; `Yaw`, `ReliefScale`, luz, sombras, líneas y color sí son en vivo. Decírselo a Beltrán en E1 |
| Una escena casi blanca encandila y delata las imperfecciones del panel | `Exposure` como perilla; P2 y P3 son medio punto más bajas. Juzgar en E4, no en el monitor |
| Bandas: degradados amplios en clave alta, a 8 bits | Tramado de 1,5 LSB desde E1 (control con 0); normal de 16 bits |
| El importador recalcula normales, suelda las filas de cresta o pasa el color por sRGB | Ajustes de §3.8 y sus dos controles. Verificar con un recorte × 2 del filo: tiene que medir ~1 px |
| El metido depende de la altura del ojo | Franja de 3° de ancho; a más de 10 m el corrimiento es < 1° para un usuario sentado. De pie se corre, no se rompe |
| Las líneas de 1,7 px titilan | Están hechas como rampa entre dos filas de vértices (no como un corte): dan gradiente, no aliasing. Si igual titilan lejos, `w` más ancho en las pistas 6-9 o `RimAmt` por distancia |
| Triángulos finos en las crestas cargan el binning | Malla M, o `w` de 2,5 px |
| La composición "da la vuelta" (anillos): puede leerse como un cráter | Los pellizcos (`a`), el sesgo y las amplitudes distintas por pista lo rompen; el filo no es continuo en ninguna pista. Mirar el panorama de 360° en E0 |
| Sin estéreo más allá de 30 m, sigue pudiendo sentirse "cuadro" | Por eso las pistas 0-2. Si falta, acercar `R_0` a 450 cm (cuidando la pendiente a los pies) |
| Demasiado contraluz (caras oscuras al frente) | `SunAzOfs`, `Wrap` 0,5, o volver a hornear con elevación 24° |
| Repetir el error de ayer: construir mucho antes de que él lo vea | E1 es una malla y un material. Se le muestra y se espera |

---

## 9. Resumen
- **Qué hace elegantes a las referencias:** pocas líneas largas; crestas que son filos que nacen y se disuelven; capas que se
  separan con sombra de contacto y no con niebla; sombra con color en clave alta (0,45-0,98); tres escalas sin ruido medio;
  curvas que se pellizcan y se abren; mucho cielo.
- **Geometría:** una sola malla polar cuyos anillos pasan por las crestas (cadena de crestas y valles autorada como siluetas
  vistas desde el asiento), horneada con numpy. ~98 mil vértices, 1 draw call, de cerca a lejos, una cara.
- **Shader:** opaco y unlit. Normal analítica, sombra larga, oclusión, metido y líneas **horneados por vértice**; el píxel
  (127 instrucciones, 2 muestras) arma la luz con una rampa de tres colores, grano con mips y tramado. El vértice solo mueve
  (97 instrucciones contra 602 de Breath).
- **Orden:** modelo y aserciones → una malla y un material en Unreal → captura para Beltrán → materia y color → movimiento →
  VR Preview → alternativas → APK cuando él lo pida.
