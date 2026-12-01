# Estudio: el entorno de Mind v2 — del "túnel" al "claro de masas"

> 2026-11-23 · Estudio de diseño y técnica. **Nada construido en Unreal ni en el laboratorio web**; solo análisis y una prueba
> offline en archivos nuevos (`tools/tunel_mind_v2/`, `docs/neurona-mind/estudio_v2_*.png`).
> Referencia nueva: [`ref_entorno_v2.webp`](ref_entorno_v2.webp). La neurona está aprobada y **no se rediseña**.
> Todas las cifras de costo en Quest de este documento que no digan "medido" son **estimaciones** y hay que medirlas en el visor.

## 0. Resumen para decidir

1. **Por qué el túnel actual se ve mal no es un problema de ajuste: es de estructura.** Un tubo de una sola piel no tiene
   siluetas contra la bruma (todo píxel es pared), tiene su punto más oscuro justo detrás de la neurona y repite burbujas del
   mismo tamaño en una grilla. La referencia es lo contrario: **masas sueltas, grandes, que se tapan unas a otras**, con
   bruma entre ellas y la luz detrás.
2. **Recomendación: arquitectura A, "claro de masas por capas".** Masas cerradas e independientes generadas offline en
   Blender (el método de Breath), en 5 capas de profundidad, opacas, con un material unlit de una sola fórmula
   (luz envolvente posicional + rampa de 3 tonos + borde rasante + translucidez falsa + niebla hacia el color de la bruma).
   El movimiento es un oleaje analítico en el VS cuya fase **viaja hacia el espectador**, más gotas y motas que derivan:
   la malla no avanza, el avance lo cuenta lo que fluye.
3. **Prueba hecha** (sección 5): la misma fórmula, sin luces ni rebotes, sobre 121 mil vértices generados por reglas, ya da
   el lenguaje de la referencia. Medido contra ella con la misma herramienta: el matiz gira de azul a rosa (255° → 279°;
   referencia 248° → 284°; túnel actual 254° → 257°) y el centro es más claro que los bordes (127 contra 82; referencia 126
   contra 68; túnel actual 54 contra 63, al revés). Lo que **no** alcanza todavía está dicho en 5.3.
4. **Costo estimado en Quest del entorno solo: 3,2–5,5 ms** (≈ 90–110 mil vértices, ≈ 200 mil triángulos, opaco, una pasada).
   Con la base (2,2 ms medidos), la neurona (≈ 2–3 ms, sin medir) y las motas (0,8–2 ms medidos en Breath) la etapa queda en
   **≈ 9–13 ms de 13,9**. Entra, pero justo: hay que medir pronto y por capas, con el banco que ya existe.
5. **Orden de trabajo propuesto:** laboratorio web primero (modo nuevo, sin tocar lo aprobado) → veredicto de Beltrán con
   fotos → nivel de prueba aparte en Unreal → APK de medición solo con su orden.

---

## 1. La referencia, mirada con lupa

![referencia](ref_entorno_v2.webp)

### 1.1 Composición
- **No es un tubo: es un claro.** La cámara está dentro de un hueco irregular. Las masas cercanas ocupan los **bordes** del
  cuadro (izquierda hasta ~30 % del ancho, derecha desde ~75 %, techo y suelo ~20 % de la altura cada uno) y dejan libre el
  centro, donde está la neurona.
- **Las masas se tapan entre sí.** A la izquierda se cuentan al menos tres planos: una masa grande y oscura en primer
  término, detrás una esfera con cuello, y detrás la pared lejana ya disuelta en bruma. Cada plano tiene **su propia
  silueta**, y cada silueta tiene su borde claro. Esa superposición es lo que da la profundidad.
- **Hay un vacío luminoso detrás de la neurona** (el punto más claro de la imagen, suavizada, cae casi en el centro, un poco a
  la izquierda de la neurona) y una columna más clara que sube hacia el centro del techo. La neurona se recorta contra eso.
- **El suelo son lomas blandas** que se alejan, con bruma rosada en los valles. El techo son masas colgantes unidas por
  puentes y membranas finas (arriba a la izquierda).
- **Encuadre natural:** la luminancia media baja del centro al borde (126 → 120 → 107 → 91 → 68 sobre 255, por anillos).
  Es una viñeta hecha con geometría, no con un filtro.

### 1.2 Jerarquía de escala (lo que más le falta al túnel actual)
| Nivel | En la imagen | Tamaño aparente | Lectura en metros (propuesta) |
|---|---|---|---|
| Masas del marco | izquierda, derecha, suelo, techo | 30–45 % de la altura | lóbulos de 1–2,8 m de radio a 4–8 m |
| Masas medias | esferas con cuello detrás del marco | 12–20 % | 0,7–1,9 m de radio a 6–20 m |
| Pared lejana | formas disueltas en la bruma | grandes, casi sin contraste | 2–10 m de radio a 16–60 m |
| Gotas con tallo | bolitas sobre tallos finos, al fondo | 3–6 % | bulbo de 13–35 cm, tallo de 0,7–2 m |
| Detalle fino | cuellos, puentes, membranas, un moteado apenas visible | < 2 % | cuellos de 5–10 cm |

Cuatro órdenes de tamaño. El túnel actual tiene uno y medio (burbujas de 0,85–1,55 m y su copia a la mitad).

### 1.3 Sombreado
- **Mate, sin brillo especular.** Ningún punto de luz.
- **La luz viene de atrás** (del claro). Por eso la cara que mira a la cámara es la más oscura (azul violáceo) y el borde que
  da al claro es el más claro (rosa lavanda). Es contraluz.
- **Terminador muy blando:** la transición sombra → luz ocupa buena parte de cada esfera. Es luz envolvente (wrap) alta, o
  dispersión interna.
- **Borde claro ancho y selectivo:** no es una línea de contorno; es un degradado que ocupa ~20–30 % del radio y solo aparece
  en los bordes que miran hacia la luz. Los bordes que dan a la periferia quedan oscuros.
- **Translucidez en lo delgado:** los bulbos chicos y los cuellos se ven más rosados y claros que las masas grandes.
- **Oscurecimiento de contacto:** los pliegues donde dos lóbulos se funden bajan de tono, sin llegar a negro.
- **Nunca hay negro.** El 0,2 % más oscuro de la imagen promedia `#201F3D`.

### 1.4 Paleta (medida con `tools/tunel_mind_v2/analizar_ref.py`, 8 grupos por k-means)
| Hex | % de la imagen | Matiz | Saturación | Valor | Dónde |
|---|---|---|---|---|---|
| `#2C2749` | 9 % | 248° | 0,46 | 0,28 | núcleo en sombra de las masas cercanas |
| `#383057` | 12 % | 252° | 0,45 | 0,34 | sombra |
| `#463964` | 13 % | 258° | 0,43 | 0,39 | medios tonos cercanos |
| `#544472` | 15 % | 262° | 0,40 | 0,45 | masas medias |
| `#63507E` | 18 % | 264° | 0,37 | 0,49 | bruma media |
| `#705C8B` | 16 % | 266° | 0,34 | 0,55 | bruma |
| `#856B9A` | 11 % | 273° | 0,31 | 0,60 | bruma clara, luces |
| `#A081AC` | 7 % | 284° | 0,25 | 0,67 | bordes, el claro |

Extremos: más oscuro `#201F3D`, más claro `#C3A8D0` (bordes rosados). **Dos reglas salen de la tabla:**
1. **El matiz gira con la luz:** de azul violáceo (248°) en sombra a rosa violáceo (284°) en luz. No es un solo color más
   claro o más oscuro.
2. **La saturación baja al aclarar** (0,46 → 0,25). Las luces son pastel; las sombras, profundas.

### 1.5 Niebla
- **Por distancia, hacia un color claro** (no hacia oscuro). Lo lejano pierde contraste y converge a `#705C8B`–`#856B9A`.
- **El color de la bruma depende de hacia dónde se mira:** más clara y rosada hacia el claro, más oscura y azul hacia la
  periferia. Por eso el fondo no es plano.
- **Hay al menos cuatro escalones de valor por profundidad:** marco (V ≈ 0,3) → medias (0,45) → lejanas (0,5–0,55) → claro
  (0,65). Eso es "fog para profundidad".
- Un velo bajo, rosado, en los valles del suelo.

### 1.6 Qué se movería (la imagen es fija; es lectura mía)
Respiración lenta de las masas, cuellos que se estiran, gotas que cabecean sobre su tallo, bruma y motas que derivan. Nada
rápido, nada rígido.

### 1.7 Contraste, punto por punto, con el laboratorio actual
Capturas comparadas: [`lab_tunel_blender_v2_fino.png`](lab_tunel_blender_v2_fino.png) y
[`lab_tunel_blender_oscuro_hoja.png`](lab_tunel_blender_oscuro_hoja.png). Las cifras salen de la misma herramienta.

| Aspecto | Referencia | Túnel actual | Consecuencia |
|---|---|---|---|
| Estructura | masas sueltas en capas, con aire entre ellas | una sola piel que forra un cilindro de 2,4 m | no hay siluetas contra la bruma; se lee como tubería |
| Dónde está lo más claro | en el centro, detrás de la neurona | **lo más oscuro está en el centro** (`#0F0B1F`) | la neurona flota sobre un hoyo negro |
| Luminancia centro / borde | 126 / 68 (centro 1,85× más claro) | 54 / 63 (centro 0,86×) | el encuadre está invertido |
| Matiz | gira 248° → 284° | 254° → 257° (un solo matiz) | monocromo: se ve "plástico morado" |
| Saturación | baja al aclarar (0,46 → 0,25) | casi constante (0,63 → 0,45) | las luces no son pastel |
| Negro mínimo | `#201F3D` (V 0,24) | `#0E091D` (V 0,11) | los poros se leen como agujeros |
| Jerarquía de tamaño | 4 órdenes | 1,5 | "papel mural de burbujas" |
| Fondo del túnel | bruma lisa con 3–4 formas grandes | decenas de burbujitas iguales convergiendo | ruido justo donde la neurona necesita calma |
| Terminador | blando (luz envolvente) | Lambert con gamma 2,0, sin envolvente (`tunnel2.js`) | sombras duras, formas recortadas |
| Borde claro | ancho, rosado, del lado de la luz | no hay | las formas no se despegan |
| Niebla | hacia claro, con color según la mirada | hacia oscuro, uniforme | la distancia se apaga en vez de abrirse |
| Energía de detalle (pasa-alto σ 8) | 6,2 | 7,9, siendo más oscuro | más "grano" de forma, menos suavidad |
| Movimiento | (se espera lento y amplio) | poses que difieren 12 cm, estiradas ×2,2 | o no se ve, o deforma |
| Neurona | del mismo material del mundo, separada por valor y bruma | blanca sobre negro | parece pegada encima |

**Diagnóstico.** El de la tarea era correcto (grilla regular, sin jerarquía, sin encuadre, un solo matiz, niebla uniforme,
movimiento débil) y se agrega lo que lo explica todo: **un tubo de una piel no puede tener capas.** Aunque se le mejore el
sombreado, seguirá sin tener una masa oscura delante de una bruma clara, que es la imagen que pide la referencia.

---

## 2. Lo que enseñan Breath, el metaball y Heart

### 2.1 El modelo de sombreado que ya funcionó (todo unlit, a Emissive, sin tonemapper)
| De dónde | Fórmula | Archivo |
|---|---|---|
| Heart y Valley | luz envolvente: `wrap = saturate((dot(N, L) + Wrap) / (1 + Wrap))`, `col = lerp(ColShadow, ColLit, lerp(ShadeFloor, 1, wrap))` | `.claude/skills/unreal-vr/scripts/hlsl/HeartScapePS.hlsl`, `ValleyPS.hlsl` |
| Entorno elegante | rampa de **3 tonos**: `lerp(lerp(ColShadow, ColMid, k), lerp(ColMid, ColLit, k), k)`; terminador suavizado con `TermSoft` | `tools/entorno_elegante/hlsl/ElegPS.hlsl` |
| Valley v2 | brillo rasante con **lóbulo de tope plano** `exp(-(N·V / SheenW)^4)`, que **se apaga con la niebla**. El `pow(1 - N·V)` dejaba una línea en el horizonte del suelo | `ValleyPS.hlsl` |
| Heart (esferas) | núcleo y borde por `N·V`: `lerp(col, RimColor, Rim * pow(1 - ndv, 2.5))` | `HeartScapePS.hlsl` |
| Heart | **luz puntual falsa** (la esfera ilumina las crestas cercanas): dirección `normalize(posLuz - P)` y atenuación suave | `HeartScapePS.hlsl` |
| Los tres | **niebla hacia el color del cielo en la dirección de la mirada**: `lerp(col, sky(dv), fog)`. No hay costura entre suelo y cielo | los tres PS |
| Valley | niebla por distancia **más** niebla de altura integrada en el rayo | `ValleyPS.hlsl` |
| Los tres | `Dist` = distancia **real** a la cámara (la profundidad de vista "nadaba" al girar la cabeza) | comentarios de `HeartScapePS.hlsl` |
| Los tres | **dither estático** contra el banding (Quest no tiene TAA y son 8 bits); material en `MFPM_Full` | los tres PS |
| Entorno elegante | datos **horneados por vértice**: `VC.r` sombra, `VC.g` oclusión, `VC.b` recogido, `VC.a` línea de cresta | `ElegPS.hlsl`, `tools/entorno_elegante/eleg_model.py` |
| Metaball de Breath | dos colores por `dot(N, L) * 0,5 + 0,5`, con la normal girando despacio: el degradado "se pasea" | `tools/metaball_opt/hlsl/BlobMeshPS_Opt2.hlsl` |

Todo esto se aplica tal cual. **Lo único nuevo que pide la referencia** es que la luz esté *detrás* y sea *posicional* (para
que el borde claro caiga del lado del claro), y la translucidez de lo delgado.

### 2.2 Costos medidos en el Quest 3 (72 Hz, ms de App crudos salvo nota)
| Qué | ms | Fuente |
|---|---|---|
| Nivel vacío | **2,2** | `docs/metaball-optimizado/medicion_quest_palancas.txt` ("ninguno") |
| Solo cielo (esfera + base) | **3,2** | `medicion_quest_entorno_elegante.txt` |
| Terreno elegante, 126 mil vértices (VS de 3 poses con 6 lecturas de textura; PS ~120–160 instrucciones; media pantalla) | 4,5–5,8 a 456 MHz | memoria `entorno-breath-elegante` |
| El mismo en 9 sectores con densidad por azimut | **2,7** de frente / 3,1 atrás | `docs/entorno-breath-elegante/E9-VELOCIDAD-Y-TERRENO.md` |
| Metaball de malla, 61 mil vértices con VS pesado | **2,85–3,2** | `medicion_quest_palancas.txt` |
| El mismo con 15 mil vértices | **1,5** | ídem (`MB_L4`) |
| Metaball por raymarch | 7,0 | ídem |
| Membrana de Heart, 78,8 mil vértices, 8 ondas con trigonometría | **vértices ≈ 5,4**, píxeles ≈ 2 | `blueprints/BP_HeartScape_SC.md`, gotcha 454 |
| Heart completo (32,6 mil vértices + esferas + cielo) | App ≈ 10,4–10,9, 72–73 fps | ídem |
| Entorno elegante completo con metaball y motas | 10,6–10,9 (≈ 12,7–13 a 456 MHz) | `medicion_quest_entorno_elegante.txt` |

Lecciones de costo:
- **En Quest un VS pesado sobre malla densa cuesta más que los píxeles** (gotcha 454). El costo va con vértices × complejidad
  del VS × 2 ojos. Un VS liviano sobre 100 mil vértices es otra cosa que la proyección sobre un campo.
- **Las lecturas de textura en el VS son caras** (las poses del terreno): mejor datos por vértice (UV, color).
- **Sectores con bounds ajustados** para que el frustum descarte, y **densidad según dónde se mira** (el frente intacto,
  atrás 1/4): −21 % de frente y −40 % atrás, sin cambio visible.
- **El estimado del metaball salió 8 veces corto.** Aquel no tenía ancla; los de este estudio se apoyan en las mediciones de
  arriba, pero igual se miden antes de prometer.
- El banco existe: patrón `PerfMode` + `BP_ElegTerrPerf_SC` / `BP_MBPerf2_SC` y `tools/entorno_elegante/medir_terrperf.sh`.

### 2.3 Cómo se logró el movimiento
- **Poses horneadas con la misma topología**, fundidas en el VS (terreno: A/B/C con periodos 113/157/203 s más un campo por
  azimut, para que "se sienta siempre nuevo").
- **Fase integrada en el Blueprint, nunca tiempo × velocidad.** Cuando la respiración cambiaba la *amplitud*, cada
  respiración traía un paisaje distinto ("como que cambiara de seed… intensísimo"). Regla que quedó: **la señal del usuario
  modula la velocidad, no la forma.**
- **La malla se queda; viaja la deformación** (la onda de crestas del terreno; la decisión del propio Beltrán para Mind).
- **"La instancia anima sola" en el editor** (reloj de preview con `Live` = 0), para que él ajuste mirando.
- **El metaball de malla** (cada vértice se desliza a la isosuperficie en el VS) es lo único que da uniones y
  desprendimientos reales, y es caro: sirve para pocas piezas protagonistas, no para un entorno.

### 2.4 Lo que Beltrán aprobó y rechazó (y cómo aplica aquí)
| Regla (memoria `entorno-elegante-lecciones`, `direccion-de-arte-objetos`) | Aplicación en Mind |
|---|---|
| Polvo y partículas **siempre claros y translúcidos** | las motas de Mind ya aprobadas, portadas tal cual; nada oscuro flotando |
| **Nada de velos ni rayas** (se leyeron como sombras "horribles") | la bruma es analítica, por píxel; **cero láminas translúcidas** |
| **Nada de anillos cerrados alrededor del asiento** (labio de cráter) | un tubo *es* un anillo cerrado. Las masas del marco van a distancias distintas, con huecos |
| Escala: "estar al centro de un lugar re grande" | el claro se abre con la distancia; pared lejana a 16–60 m |
| Un efecto nuevo se tiene que **ver a simple vista desde todas las direcciones** | el oleaje se verifica sin multiplicar, en 4 direcciones y hacia arriba |
| "Sentirse siempre nuevo" | periodos inconmensurables; nada que suba y baje en el mismo lugar |
| Portar lo que ya le gusta | motas de `BP_FluidMedium_SC`; el sombreado de dos colores de la neurona |
| Mate, sin brillo, "producto high end" | sin especular; borde ancho y suave, nunca una línea de contorno |
| "Lo más hermoso es cuando se unen y desprenden" (metaball) | unas pocas "gotas vivas" con el método de la neurona (fase 2) |
| De los intentos del túnel: una malla de una capa no dibuja lo que tapa a qué | masas **cerradas y separadas**: la oclusión la hace el z-buffer |
| De los intentos del túnel: la luz "desde el eje" lava todo | la luz va **adelante y detrás de la neurona**, no en el eje junto al asiento |
| De V6: cosas pegadas a la cámara | ninguna superficie a menos de 1,9 m del ojo |

---

## 3. Arquitecturas candidatas

Convención: ojo en el origen, mira a +X. La neurona flota a 6–10 m, en el eje. En *La corriente* las amebitas llegan por ese
mismo corredor, así que el corredor central tiene que quedar libre en las tres.

### A. Claro de masas por capas (recomendada)
**Qué es.** Masas cerradas e independientes, generadas offline con metaballs de Blender, repartidas en capas de profundidad
con reglas (corredor libre, distancias distintas, huecos). Opacas. Un material unlit. La malla no se traslada.

| Capa | Qué | Distancia | Para qué |
|---|---|---|---|
| Marco A | 9 masas de 1,0–1,6 m con 2–3 lóbulos y bolas con cuello | 3,8–5 m; borde interior a 29–38° del eje | enmarcar; da el paralaje de cabeza y el estéreo |
| Marco B | 10 masas de 1,4–2,3 m | 5,6–8,2 m; borde interior a 19–27° | siluetas que se solapan con el marco A |
| Detrás del asiento | 9 masas de 1,6–2,8 m, malla gruesa | 4,5–8 m | cerrar la esfera si gira la cabeza |
| Suelo | 13 lomas de 3,5–7 m (solo se ven las cimas) | cimas 1,4–3 m bajo el ojo | horizonte blando, valles con bruma |
| Medias | 22 masas de 0,75–1,85 m con cuellos | 6,5–20 m, fuera del corredor | escalones de valor en la bruma |
| Lejanas | 30 masas de 2–10 m | 16–60 m; el corredor se abre | la pared del fondo y el claro |
| Gotas | 16–20 bulbos sobre tallo curvo | 8–30 m, cerca de las paredes | la escala chica; cabecean |
| Cielo | esfera con la bruma analítica | infinito | el claro luminoso; horizonte que no se mueve |

- **Look que alcanza:** el de la prueba (sección 5), con margen para subir: siluetas en capas, contraluz, bruma con color.
- **Movimiento:** oleaje analítico en el VS (2 octavas de senos a lo largo de la normal, con la normal corregida por su
  gradiente analítico, como `HeartGradVS`/`ValleyGradVS`); balanceo rígido lento por masa (pivote en un UV); tallos que se
  doblan (desplazamiento ∝ altura²); todo con fases integradas.
- **Avance sin túnel eterno:**
  1. la fase del oleaje es función de `x + Advance`: **los bultos recorren las masas hacia el espectador**;
  2. motas (las aprobadas) y gotas sueltas en **cinta sin fin**: `x = X0 + frac((x0 + Advance·k) / L)·L`; nacen dentro de la
     niebla, pasan por fuera de un radio de respeto y mueren detrás;
  3. las amebitas de *La corriente* ya llegan por el corredor: suman al mismo flujo;
  4. la actividad modula `AdvanceSpeed` (0,25–0,6 m/s), nunca la amplitud.
- **Por qué no marea (hipótesis a probar en el visor):** lo que llena la periferia (las masas grandes y el claro) no se
  traslada; solo fluye lo chico y la deformación. El marco de reposo es estable.
- **Costo estimado:** ≈ 100 mil vértices, ≈ 200 mil triángulos, 10–20 draw calls. VS liviano sin texturas; PS de ~45–60
  instrucciones a pantalla completa, sobrepintado 1,2–1,5×. **3,2–5,5 ms** (desglose en 4.6).
- **Riesgos:** (1) el costo de píxel a pantalla completa; (2) intersecciones entre masas de capas distintas dejan un filo
  duro: se evita con bandas de distancia; (3) el oleaje analítico puede verse "de gelatina" si la amplitud pasa de ~15 % del
  radio; (4) mareo: sin probar.
- **En Unreal:** mallas estáticas por capa y sector, con normales del campo y color por vértice; material `Unlit`, opaco,
  Custom VS (WPO + interpoladores) y Custom PS; `Part` 0 masas / 1 cielo; un Blueprint con las perillas en el actor
  (patrón `BP_HeartScape_SC`: Construction Script → MIDs). Sin LODs: el asiento es fijo, la densidad por distancia ya va
  horneada en la malla.

### B. Caverna de una piel, recompuesta (evolución de lo actual)
**Qué es.** Mantener `tools/tunel_mind/gen_tunel.py` (piel interior de un campo de metaballs + poses), pero con la
disposición por reglas de A en vez de la grilla, y con el sombreado nuevo.

- **Look:** mejora mucho frente a hoy (jerarquía, paleta, contraluz, bruma). **Tope:** sigue sin haber aire entre capas. No
  hay masa oscura delante de bruma clara, salvo donde la piel hace un saliente; no hay paralaje entre capas al mover la
  cabeza; las gotas con tallo y los cuellos finos se pierden o se cierran al sacar la piel interior.
- **Movimiento:** solo poses (2–4) con la misma topología. Ya se vio: difieren 12 cm, y estirarlas deforma.
- **Costo:** similar o mayor. La piel actual tiene 210 mil vértices / 419 mil triángulos y no se descarta por sectores salvo
  cortándola (como E9).
- **Riesgos:** los "poros" de la piel (hoyos oscuros), ya observados; un cambio de composición obliga a regenerar todo y a
  reajustar las poses.
- **Cuándo elegirla:** si se quisiera una sensación de *encierro* (garganta, vena). No es lo que muestra la referencia.

### C. Cinta de segmentos (el mundo sí avanza)
**Qué es.** 3–4 segmentos del claro de A (12–15 m cada uno) que **se trasladan** hacia el espectador y se reciclan al fondo,
dentro de la niebla.

- **Look:** el mismo de A, con el avance más fuerte posible (paralaje real de todo).
- **Costo:** mayor: no se puede bajar densidad atrás ni lejos (todo llega a estar cerca), ni fijar sectores. Estimo 1,5–2× los
  vértices de A.
- **Riesgos:** (1) **mareo** de una persona sentada con masas de 2 m pasando a 2 m, todo el campo visual en movimiento; (2)
  las costuras entre segmentos; (3) nada puede acercarse a menos de 1,9 m, así que el recorrido es un pasillo, o sea, otra
  vez un túnel; (4) contradice la decisión ya tomada ("la malla queda fija y la deformación viaja").
- **Cuándo elegirla:** solo si, probada A en el visor, el avance no se siente. Y aun entonces, primero una versión intermedia:
  trasladar **solo** la capa media, despacio.

### Variante opcional para A o B: fondo pintado
La pared lejana (30 masas, ~15 mil vértices) se puede reemplazar por su silueta **dentro de la función de la bruma** (dos o
tres lóbulos de ruido de baja frecuencia en la dirección de la mirada). Ahorra vértices y draw calls; pierde el estéreo, que
a más de 20 m es despreciable. Lo dejaría como palanca de optimización, no como punto de partida. **No** propongo tarjetas
con texturas horneadas: son translúcidas o enmascaradas (sobrepintado), sus degradados suaves se rompen con ASTC, y no se
deforman.

### Comparación
| | A. Claro por capas | B. Piel recompuesta | C. Cinta |
|---|---|---|---|
| Siluetas contra la bruma (la clave de la referencia) | sí | casi no | sí |
| Jerarquía de 4 tamaños | sí | 3 (se pierden tallos) | sí |
| Paralaje y estéreo entre capas | sí | no | sí |
| Movimiento orgánico | oleaje + balanceo + tallos; gotas vivas opcionales | poses | lo de A + traslación |
| Sensación de avance | flujo de lo chico + deformación viajera | deformación viajera | real |
| Riesgo de mareo | bajo (por probar) | bajo | alto |
| Vértices estimados | ~100 mil | 150–210 mil | 150–200 mil |
| Descarte por frustum | por sector y capa | hay que cortar la piel | no |
| Ajustar la composición | regenerar una capa | regenerar todo + poses | regenerar segmentos |

---

## 4. Recomendación y plan

**Construir A.** Guardar B como referencia de lo que no alcanzó y C como reserva si el avance no convence.

### 4.1 La fórmula (borrador del Custom PS; la misma que usa la prueba)
```hlsl
// MindScapePS (borrador). Unlit -> Emissive. Part 0 = masas, 1 = cielo.
// Interpoladores desde el VS: Nw (normal ya corregida por el oleaje), Lp (direccion a la luz), VC (R sombra entre masas,
// G oclusion de contacto, B delgadez). Dist = distancia REAL a la camara. CamV = hacia la camara.
float3 V  = normalize(CamV);
float3 dv = -V;
// --- bruma en la direccion de la mirada: es el cielo Y el color al que tiende la niebla (sin costura)
float3 ds   = normalize(dv * float3(1.0, 1.0, GlowStretch));          // resplandor estirado en vertical
float  core = pow(saturate(dot(ds, GlowDirS)), GlowPow);
float  wide = saturate(0.5 + 0.5 * dot(dv, GlowDir)); wide *= wide;
float3 hz   = lerp(lerp(HazeDark, HazeFar, wide), HazeGlow, saturate(GlowAmt * core));
if (Part > 0.5) { return hz + dith; }
// --- luz envolvente posicional (la luz esta DETRAS de la neurona) + rampa de 3 tonos
float3 N   = normalize(Nw);
float3 L   = normalize(Lp);
float  ndl = dot(N, L);
float  w   = saturate((ndl + Wrap) / (1.0 + Wrap));
w = w * w * (3.0 - 2.0 * w);                                           // terminador blando
w *= lerp(1.0, VC.r, ShadowAmt);
float up = 0.5 + 0.5 * N.z;
float k  = saturate((w + AmbTop * up + AmbBot * (1.0 - up)) * lerp(1.0, VC.g, OccAmt));
float3 col = lerp(lerp(ColShadow, ColMid, k), lerp(ColMid, ColLit, k), k);   // el matiz gira: azul -> violeta -> rosa
// --- borde ancho y suave, solo del lado de la luz
float ndv = saturate(dot(N, V));
float tow = saturate(0.5 + 0.5 * ndl);
float rim = pow(1.0 - ndv, RimPow) * tow * tow * (0.45 + 0.55 * VC.g);
col = lerp(col, ColRim, saturate(RimAmt * rim));
// --- translucidez falsa: lo delgado se enciende cuando se mira hacia la luz
float back = saturate(dot(dv, L));
col = lerp(col, ColSSS, saturate(SSSAmt * back * back * VC.b));
// --- niebla por distancia hacia la bruma de esa direccion
float fog = FogMax * (1.0 - exp(-max(Dist - FogStart, 0.0) / FogDist));
return lerp(col, hz, fog) + dith;
```
Valores de partida (los de la prueba, sRGB): `ColShadow #1D1A3A`, `ColMid #43366A`, `ColLit #7E6499`, `ColRim #C4A2CC`,
`ColSSS #B98DB6`, `HazeDark #262247`, `HazeFar #5A4B80`, `HazeGlow #A688B0`; `Wrap 0,75`, `AmbTop 0,10`, `AmbBot 0,07`,
`OccAmt 0,9`, `ShadowAmt 0,35`, `RimPow 2,6`, `RimAmt 1,0`, `SSSAmt 0,5`; `FogStart 3,5 m`, `FogDist 26 m`, `FogMax 0,95`;
luz en (16; 0,8; 2,0) m; resplandor hacia (0,985; 0,075; 0,155), `GlowPow 9`, `GlowAmt 0,9`, `GlowStretch 0,45`.

**Para abaratar el píxel** (decidir midiendo): `hz`, `fog` y `Lp` son de baja frecuencia y la malla es densa, así que se
pueden calcular **en el VS** e interpolar. El PS queda en normalizar, envolvente, rampa, borde, translucidez y un `lerp`:
~40–50 instrucciones, un solo `pow`.

**La neurona dentro de esta atmósfera** (sin rediseñarla): su material necesita el mismo `lerp(col, hz, fog)` al final (3–4
instrucciones) para sentarse en la bruma a 6–10 m, y probar sus dos colores ya existentes cerca de `ColShadow`/`ColLit`. En
la referencia la neurona es del material del mundo y se separa por valor, no por ser blanca. Es una perilla, no un cambio de
forma; decide Beltrán mirando.

### 4.2 Datos por vértice (lo que hornea Blender)
| Canal | Dato | Cómo se calcula |
|---|---|---|
| Normal | normal de la malla suavizada (en producción: gradiente del campo) | Taubin + normal de vértice |
| Color R | sombra de la luz del fondo **entre masas** (la propia no se da sombra) | 6 muestras del SDF hacia la luz, suavizada 10 pasadas |
| Color G | oclusión de contacto | 4 muestras del SDF a lo largo de la normal (0,10–1,4 m) |
| Color B | delgadez (radio de la primitiva dueña, con pesos suaves) | `saturate(1 - (r - 0,05) / 0,75)^1,5` |
| Color A | máscara de oleaje (0 en raíces de tallos y uniones entre capas) | pendiente |
| UV1 | pivote de la masa (id o posición) y fase propia | para el balanceo rígido y los tallos |

Todo sale del mismo script que arma la escena: no hay bake de Cycles ni texturas.

### 4.3 El VS (WPO)
```
adv   = Advance (integrado en el BP, m)
d     = Amp · [ sin(k·(x + adv) + 1,3·sin(0,6k·y + f1)) · cos(0,7k·z + f2 + 1,1·sin(0,5k·(x + adv)))
              + 0,5 · sin(1,9k·(x + adv) + 1,3k·y + 2) · sin(1,6k·z − f3) ]      (f1..f3 = fases integradas, lentas)
P'    = P + N · d · VC.a
N'    = normalize(N − gradiente tangencial de d)        (analítico, las derivadas de los senos)
```
Amplitud y longitud de onda por capa (las de la prueba): marco 0,20 m / 4,2 m · medias 0,11 / 4,6 · lejanas 0,40 / 11 ·
suelo 0,22 / 6 · gotas 0,03 / 4,6. Más el balanceo por masa y el doblado de los tallos. Sin lecturas de textura.

**Regla que salió de la prueba:** la longitud de onda tiene que ser **≥ ~3 radios** de la masa y la amplitud **≤ ~10 % del
radio**. En la primera foto a los 4 s, con 2,2 m de longitud de onda sobre masas de 0,75–1,85 m, las masas medias se
**arrugaron** (se veían como coliflor). Con 4,6 m quedan lisas y el cambio se sigue viendo. En producción los dos valores van
por masa (en el UV1), no por capa.

### 4.4 Plan de construcción
| Paso | Qué | Dónde | Criterio para pasar |
|---|---|---|---|
| 0 | Beltrán mira la hoja de la prueba y elige A / B / C | `estudio_v2_hoja_comparacion.png` | su veredicto |
| 1 | Generador de producción: el de la prueba + remallado adaptativo (arista ≈ √(0,0028·R·d), ver 4.6), normales del campo, sectores por azimut, exportación binaria por capa | `tools/tunel_mind_v2/` (nuevo `step=export`) | ≤ 110 mil vértices; 0 caras a < 1,9 m; siluetas lisas a ×2 |
| 2 | **Laboratorio web, modo nuevo "Clearing"**: archivo nuevo (`scape.js`) que carga las capas y porta el PS y el VS de arriba a WGSL; el modo de túnel actual queda intacto. Perillas = las de 4.5 | `web/neurona-lab/` | 4 direcciones + arriba; oleaje visible a simple vista en 5 s; captura con el encuadre de la referencia medida con `analizar_ref.py` |
| 3 | Fotos al teléfono; rondas de ajuste de composición (semilla, corredor, cantidades) y de look | — | "se parece a la referencia" dicho por él |
| 4 | Unreal, nivel aparte `Test_Mind_Scape` (duplicado de `Test_Mind_Drift`, sin tocarlo): mallas, `M_MindScape_SC`, `BP_MindScape_SC` con perillas en el actor y reloj de preview | `/Game/SoulCharger/Mechanics/Mind/Scape/` | PIE sin errores; el actor anima solo en el viewport |
| 5 | Banco de medición por capas (`-MindPerf`, patrón de `BP_ElegTerrPerf_SC`) | ídem | — |
| 6 | APK de medición, **solo con su orden** | variante propia | entorno ≤ 5 ms; etapa completa ≤ 11,5 ms crudos a 72 fps |
| 7 | Fase 2, si la pide: 3–5 "gotas vivas" con el método de la neurona (uniones y desprendimientos reales), ≤ 10 mil vértices | — | ≤ +1 ms |

Lo que **no** se toca: `Test_Mind_Drift`, los plugins `SC_*`, la Obra, la neurona aprobada.

### 4.5 Perillas para el director (en el actor, por categoría, como Heart)
| Categoría | Perillas |
|---|---|
| 1 - Color | `ColShadow`, `ColMid`, `ColLit`, `ColRim`, `ColSSS` |
| 2 - Luz | posición de la luz (distancia, lado, altura), `Wrap`, `AmbTop`, `AmbBot`, `OccAmt`, `ShadowAmt`, `RimAmt`, `RimPow`, `SSSAmt` |
| 3 - Bruma | `HazeDark`, `HazeFar`, `HazeGlow`, `FogStart`, `FogDist`, `FogMax`, `GlowAz`, `GlowEl`, `GlowPow`, `GlowAmt`, `GlowStretch` |
| 4 - Movimiento | `SwellAmt` y `SwellSize` (marco / medias / lejanas), `SwellSpeed`, `SwaySpeed`, `StalkSway` |
| 5 - Avance | `AdvanceSpeed`, `FlowParallax`, radio de respeto de lo que fluye |
| 6 - Actividad | cuánto acelera el avance, cuánto aclara el claro, cuánto adelgaza la niebla (**nunca** la amplitud) |
| 7 - Motas | las de `BP_FluidMedium_SC`, portadas |

La **composición** (semilla, cantidades, radio del corredor, distancias, tamaños) es del generador: se cambia y se regenera
la capa. Si quiere moverla a mano, cada capa es un `.blend` que se puede abrir.

### 4.6 Estimación de costo en Quest (estimado; ancla en las mediciones de 2.2)
**Vértices.** El criterio de faceteado: la flecha de una arista `e` sobre una curva de radio `R` es `e²/8R`; para que mida
menos de medio píxel a distancia `d` (Quest 3 ≈ 25 px/°) hace falta `e < √(0,0028·R·d)`. Ejemplos: lóbulo de 1,5 m a 4 m →
13 cm; masa de 2,3 m a 7 m → 21 cm; bolita con cuello de 0,2 m a 4 m → 4,7 cm; pared de 8 m a 50 m → 1 m. Las masas grandes
y suaves necesitan **pocos** vértices; los gastan los cuellos y las bolitas.

| Capa | Prueba (resolución uniforme) | Producción (adaptativa, estimado) |
|---|---|---|
| Marco (frente) | 25.078 v / 46.358 t | 28–34 mil (más densidad en bolitas y cuellos) |
| Detrás del asiento | 14.315 / 26.444 | 8–10 mil |
| Suelo | 17.198 / 32.992 | 10–14 mil |
| Medias | 23.762 / 43.571 | 20–24 mil |
| Lejanas | 15.541 / 28.025 | 8–12 mil (o 0 con fondo pintado) |
| Gotas | 25.503 / 45.628 (metaball) | 5–7 mil (tubo de 8 lados + icoesfera, ~260 v cada una) |
| Lejanas alrededor (falta en la prueba, ver 5.3) | — | 8–12 mil |
| **Total** | **121.397 v / 223.018 t** | **≈ 90–110 mil v / 180–220 mil t** |

El túnel actual: 209.732 v / 419 mil t. La guía de Meta para Quest 3 es 1,3–1,8 millones de triángulos por cuadro.

**Tiempo.**
| Parte | Estimado | De dónde sale |
|---|---|---|
| Vértices | 1,2–2,1 ms (≈ 60 mil en vista tras el descarte por sectores; 2–3,5 sin descarte) | Heart: 0,069 ms por mil vértices con un VS de 8 ondas; este VS es ~1/3–1/2 de aquel y sin texturas |
| Píxeles | 2–3,4 ms | terreno elegante: ~2,7 ms por media pantalla con ~120 instrucciones; aquí pantalla completa con 45–60 y sobrepintado 1,2–1,5× |
| **Entorno** | **3,2–5,5 ms** | |
| Base | 2,2 ms | medido |
| Neurona + partículas de contorno | 2–3 ms | **sin medir**; por la proporción del metaball (61 mil v → 3 ms; 15 mil → 1,5) con 27,5 mil vértices |
| Motas | 0,8–2 ms | medido en el entorno elegante |
| Amebitas de *La corriente* | 0,5–1 ms | sin medir |
| **Etapa completa** | **≈ 9–13,5 ms de 13,9** | |

Palancas si no entra, en orden: (1) `hz`/`fog`/`Lp` al VS; (2) dibujar de cerca a lejos (componentes por capa; revisar
`r.Mobile.MeshSortingMethod`, que es configuración compartida: coordinar); (3) fondo pintado; (4) menos densidad detrás;
(5) foveated más alto (el contenido es blando); (6) menos motas.

### 4.7 Criterios de éxito
**Contra la referencia** (captura a 80° de campo, medida con `analizar_ref.py`):
| Medida | Referencia | Túnel actual | Prueba | Meta |
|---|---|---|---|---|
| Matiz del grupo más oscuro → más claro | 248° → 284° | 254° → 257° | 255° → 279° | ≤ 252° → ≥ 280° |
| Luminancia centro / borde | 126 / 68 = 1,85 | 54 / 63 = 0,86 | 127 / 82 = 1,55 | ≥ 1,7 |
| 0,2 % más oscuro | `#201F3D` | `#0E091D` | `#292247` | V entre 0,20 y 0,28 |
| 0,2 % más claro | `#C3A8D0` | `#AEADCF` (la neurona) | `#A587B4` | V ≥ 0,75, rosado |
| Energía de detalle σ 2 / 8 / 32 | 2,5 / 6,2 / 12,6 | 3,4 / 7,9 / 15,5 | 2,3 / 5,3 / 10,6 | ±15 % de la referencia |

**A ojo, desde el asiento:** tres planos solapados en cada una de 4 direcciones y hacia arriba; nada a menos de 1,9 m; el
corredor libre a ±20°; ningún anillo cerrado; el oleaje se nota en 5 s sin multiplicar; nada se repite en el mismo lugar.
**En el visor:** 72 fps; etapa completa ≤ 11,5 ms crudos; sin mareo a `AdvanceSpeed` 0,25–0,6 m/s; sin banding en la bruma.
**El criterio que manda:** que Beltrán lo diga mirando.

---

## 5. La prueba

### 5.1 Qué es
`tools/tunel_mind_v2/gen_claro.py`, Blender 5.2 headless con `--factory-startup`:
1. Arma la escena por reglas con una semilla (448 primitivas: bolas y cápsulas; las capas de la tabla de 3.A).
2. Poligoniza cada capa con metaballs de Blender, suaviza (Taubin) y **borra las caras que nunca miran al asiento**.
3. Hornea por vértice sombra, oclusión y delgadez con numpy, desde las mismas primitivas (sin Cycles).
4. Sombrea con un grafo **solo emisivo** que es la fórmula de 4.1, con `Standard` (sin tonemapper), 0 rebotes. Cycles se usa
   solo como rasterizador: **no hay ninguna luz en la escena**. Lo que se ve es lo que daría el material unlit.
5. Con `t=4 tag=_t4` aplica el oleaje de 4.3 (4 s de avance a 0,55 m/s) para ver el movimiento en foto.

```
"C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python tools/tunel_mind_v2/gen_claro.py -- tools/tunel_mind_v2/out docs/neurona-mind seed=5 views=ref,vr
python tools/tunel_mind_v2/hojas.py
python tools/tunel_mind_v2/analizar_ref.py docs/neurona-mind/estudio_v2_prueba.png
```

### 5.2 Resultado
- [`estudio_v2_hoja_comparacion.png`](estudio_v2_hoja_comparacion.png): referencia · túnel actual · prueba · prueba 4 s después.
- [`estudio_v2_hoja_miradas.png`](estudio_v2_hoja_miradas.png): frente, izquierda, derecha, arriba, abajo y atrás, a 100° de campo.
- [`estudio_v2_prueba.png`](estudio_v2_prueba.png): la prueba sola, con el encuadre de la referencia (80°).

![comparación](estudio_v2_hoja_comparacion.png)

Lo que demuestra:
- **El oleaje se ve a simple vista y no arruga** (con la regla de 4.3): entre la foto en t = 0 y la de t = 4 s cambia el
  46 % de los píxeles (más de 6/255), sin multiplicar nada, y las formas siguen siendo lisas.
- Con **una fórmula unlit de ~50 instrucciones** y datos por vértice sale el lenguaje de la referencia: volúmenes mate y
  blandos, núcleo oscuro y borde claro del lado del claro, matiz que gira de azul a rosa, bruma con color, capas que se
  tapan, bolas con cuello y gotas con tallo.
- Con **121 mil vértices sin optimizar** (y la cuenta de 4.6 para bajarlos), contra 210 mil del túnel actual.
- La viñeta natural (centro claro, bordes oscuros) sale de la geometría y la bruma, sin filtro.

### 5.3 Lo que la prueba NO alcanza (dicho sin adornos)
- **La neurona de la prueba es un relleno** hecho con cuatro bolas y cápsulas, solo para ver el encuadre. Es fea y rígida. No
  es la aprobada ni una propuesta.
- **Los bordes no llegan al rosa claro de la referencia** (`#A587B4` contra `#C3A8D0`) y **la periferia queda más clara** (82
  contra 68). Son perillas (`RimAmt`, `ColRim`, `ColShadow`, `FogStart`), no estructura.
- **Faltan las membranas y los puentes finos** entre masas del techo, el **velo rosado bajo en los valles** (niebla de altura,
  como en Valley) y el **moteado fino** de la piel. El último lo dejaría fuera: en Quest, sin TAA, el grano fino titila.
- **La composición es la primera que dio la semilla 5**, con dos rondas de reglas. Es menos elegante que la referencia: las
  masas del marco se parecen demasiado entre sí y el suelo casi no se ve en el encuadre de 80°. Eso se itera en el paso 3.
- **Hay facetas** en varias bolitas con cuello del primer plano y de atrás (resolución uniforme de 12 y 20 cm): lo corrige el
  remallado adaptativo del paso 1.
- **A 100° de campo el claro se ve chico.** En la mirada "Frente" de la hoja de miradas, el marco (bordes interiores a
  19–38° del eje) deja una ventana de ±20–25°: se siente más encerrado que la referencia. Para el visor hay que abrir el
  marco (borde interior del marco A a ~38–50°, del B a ~28–38°). Es un parámetro del generador; se decide en el laboratorio,
  con la vista de asiento.
- **A los costados y atrás falta mundo.** La prueba solo pobló hacia adelante: mirando a 65° se ven masas del marco sobre
  una bruma oscura y plana. Falta una capa lejana **alrededor** (gruesa, barata) para que al girar la cabeza siga habiendo
  profundidad. Suma vértices (estimo 8–12 mil) que la cuenta de 4.6 no incluye.
- **El movimiento solo está en dos fotos.** Que se vea orgánico y que se sienta avance **no está demostrado**: hay que verlo
  en tiempo real en el laboratorio y después en el visor.
- **No hay ninguna medición nueva en el Quest.** Todo el costo es estimado.

---

## 6. Lo incierto y lo que hay que medir en el visor
1. **Costo real del entorno** (3,2–5,5 ms estimados) y, sobre todo, **el de la neurona**, que nunca se midió.
2. **Mareo** con el flujo de motas y gotas y el oleaje viajero, sentado, a 0,25–0,6 m/s.
3. **Banding** de la bruma lila en 8 bits sin TAA: el dither de Heart debería bastar; confirmarlo con MSAA 4×.
4. **Escala percibida en estéreo:** si las masas del marco a 4–5 m se sienten enormes y lejanas o encima. La distancia mínima
   de 1,9 m es un punto de partida.
5. **Si el oleaje analítico alcanza** como "movimiento orgánico" o hacen falta poses horneadas (el pipeline existe en
   `tools/tunel_mind/gen_tunel.py`) o las gotas vivas de la fase 2.
6. **Orden de dibujo** en el renderer móvil: si las masas cercanas se dibujan primero o hay que forzarlo.
7. **Cómo conviven** las amebitas de *La corriente* con las gotas del entorno (que no se confundan: las gotas van pegadas a
   las paredes, fuera del corredor).

## 7. Archivos
| Archivo | Qué es |
|---|---|
| `docs/neurona-mind/ESTUDIO-ENTORNO-V2.md` | este estudio |
| `docs/neurona-mind/estudio_v2_prueba.png` | la prueba, encuadre de la referencia |
| `docs/neurona-mind/estudio_v2_hoja_comparacion.png` | referencia · actual · prueba · prueba a los 4 s |
| `docs/neurona-mind/estudio_v2_hoja_miradas.png` | 6 miradas desde el asiento |
| `tools/tunel_mind_v2/gen_claro.py` | generador y render de la prueba (Blender headless) |
| `tools/tunel_mind_v2/analizar_ref.py` | paleta y estructura de luminancia de una imagen |
| `tools/tunel_mind_v2/hojas.py` | arma las hojas |
| `tools/tunel_mind_v2/out/` | `stats.json`, las 6 miradas sueltas, el cuadro a los 4 s |

## 8. Estado al cierre del 23-11: pasos 1 y 2 del plan hechos (Beltrán eligió la arquitectura A)
- **Paso 1, generador de producción:** `tools/tunel_mind_v2/gen_scape.py` (Blender headless). Remallado adaptativo con la arista
  `√(0,0028·R·d)`, posiciones y normales del campo exacto de las metaballs, datos por vértice de 4.2, un binario por capa en
  `web/neurona-lab/data/claro_<capa>.bin`. **82.386 vértices / 150.325 triángulos** en 7 capas (marco 17.657 · detrás 7.944 ·
  suelo 8.967 · medias 9.826 · lejanas 15.643 · lejanas alrededor 18.067 · gotas 4.282); ninguna superficie a menos de
  **2,75 m** del asiento; 0 triángulos dados vuelta. Lo arreglado de 5.3: claro elíptico para el campo del Quest, capa lejana
  alrededor, bolitas sin facetas, bordes más claros y periferia más oscura.
- **Paso 2, laboratorio:** modo nuevo **Clearing** (por defecto) en `web/neurona-lab/scape.js`; los dos túneles siguen
  intactos y elegibles; la neurona aprobada y sus partículas, sin tocar. Panel con las perillas de 4.5. Pasada del entorno:
  **0,20–0,24 ms** de GPU en este PC a 1672 × 941 (no es el Quest). Detalle en `web/neurona-lab/README.md`.
- **Medido contra la referencia** (misma herramienta, vista de frente): matiz 252° → 285° (referencia 248° → 284°);
  luminancia centro / borde 155 / 67 (126 / 68); 0,2 % más oscuro `#1B1735` (`#201F3D`). Dos cuadros a 4 s difieren en el 51 %
  de los píxeles. El avance va a 0,27 m/s con actividad 0,10 y a 0,63 m/s con 0,90; la actividad no toca ninguna amplitud.
- **Lo que se aprendió al construirlo** (cambia el borrador de 4.3): la longitud de onda del oleaje tiene que ser **constante por
  capa** (si cambia de vértice a vértice, las uniones entre lóbulos se arrugan); la amplitud va acotada también por la longitud
  de onda (≤ 3 %), y su radio se suaviza sobre la malla; los cuellos necesitan ≥ 3 celdas del poligonizador o se estrangulan;
  las bolitas con cuello no deben apuntar al asiento (de frente se ven como un botón claro); dos capas que se tocan dejan un
  filo duro, así que el generador las mantiene separadas.
- **Hojas:** [`claro_v1_hoja_referencia.png`](claro_v1_hoja_referencia.png) · [`claro_v1_hoja_miradas.png`](claro_v1_hoja_miradas.png) ·
  [`claro_v1_hoja_movimiento_actividad.png`](claro_v1_hoja_movimiento_actividad.png) · [`claro_v1_frente.png`](claro_v1_frente.png).
- **Pendiente (paso 3 en adelante, sin empezar):** fotos y rondas con Beltrán. Lo que falta está en la sección *Known gaps* del
  README del laboratorio; lo principal: con el campo del asiento el claro todavía se ve más cerrado y el marco más pesado que
  en la referencia.
