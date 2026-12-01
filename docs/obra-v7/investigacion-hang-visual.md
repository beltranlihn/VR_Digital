# Investigación: el visual de la etapa del hang

**Fecha:** 2026-11-24 · **Estado:** estudio, nada construido · **Destino:** Meta Quest 3 standalone, 72 Hz

Lo único fijo: el visitante está sentado, tiene un hang delante, lo toca, y la experiencia es meditativa. Se olvidan el Attracting anterior y los haces de luz.

Qué miré: el boceto `32.png` y las referencias `33` a `42` (abiertas una por una), la captura `r6_twelve.png` del segundo prototipo, y las notas de la casa (mate, Alma Lab, metaball en malla, neurona de Mind, entorno elegante, arbustos, HUD3). Las imágenes `43` a `51` no las abrí: por la descripción que llegó son las mismas referencias reenviadas, así que valen las mismas lecturas. La aclaración del director ("no las tomes literal, me gusta lo orgánico de las formas") cambia el peso del diagnóstico: importa el lenguaje de forma, no el motivo.

---

## 1. Diagnóstico

### 1.1 Qué hace hermosas a las referencias

1. **Una sola piel continua.** No hay "barras" y "nodos": la membrana gruesa, el puente fino y la masa son la misma superficie que cambia de grosor. Las uniones son sillas de montar (curvatura como de película de jabón tensada), nunca un cilindro que entra en otro.
2. **El grosor varía todo el tiempo.** Un puente es más fino en el medio y se ensancha al llegar a la masa (`35`, `39`). En `36` la masa se estira en gotas. Esa variación es lo que el ojo lee como "creció", no "se calculó".
3. **Los vacíos son irregulares y tienen dirección.** Óvalos, lágrimas y riñones de tamaños muy distintos, alargados según un flujo (`41`, `42`). Ningún período, ninguna simetría.
4. **Jerarquía de tres o cuatro escalas.** Masas grandes que enmarcan → puentes → encaje fino dentro de los huecos (`35`) → grano de la superficie (`39`, `42`). Cada escala es ~4 a 6 veces menor que la anterior.
5. **Contrapunto geométrico.** Las perlas perfectas (`33`, `37`, `38`) hacen que lo demás se vea más orgánico. Es exactamente el paso 3 del boceto: esferas anidadas en las bahías.
6. **La profundidad se lee por capas de color.** En `41` lo de adelante es crema y lo de atrás terracota; en `33`, blanco adelante y verde azulado adentro. El fondo del hueco no es "sombra oscura": es **otro color**, casi igual de claro.
7. **Luz ancha y rasante sobre un material con grano.** El grano de arenisca o tela (`39`, `42`) da la escala y la sensación mate; la luz rasante hace una transición larga, sin terminador duro ni brillo puntual.
8. **Paleta corta.** Un cuerpo casi monocromo más un solo acento.

Lo que dejo fuera, por la regla de la casa: el cromo de `34`, lo iridiscente de `37` y `38`, y el brillo satinado de `41`.

### 1.2 Por qué los dos intentos quedaron feos

| Intento | Causa |
|---|---|
| v1, paisaje raymarch de gotas | Especular y halo en el sombreado; brillos quemados; el contraste era de valor (claro contra oscuro) y eso se lee como metal. |
| v2, cáscara de giroide | **Forma:** el giroide es periódico, de grosor uniforme y con huecos del mismo tamaño → "matemático". No hay flujo, ni jerarquía, ni variación de grosor. |
| | **Malla:** surface nets a baja resolución → bordes dentados; el crecimiento por umbral de un mapa corta la malla en escalera. |
| | **Color:** las sombras se van a marrón oscuro (la regla dice que la sombra cambia de color, no de valor); un solo tono plano; las perlas se ven como discos naranjas sin volumen. |
| | **Escala fina:** no hay grano ni detalle cercano, y en VR lo más cercano es lo que más se mira. |
| | **Composición:** la cámara está dentro de una masa sin un "cerca / medio / lejos" pensado. |

La lección ya estaba escrita en la nota de los arbustos: **lo orgánico sale de simular un crecimiento, no de una fórmula**. Los dos intentos fueron fórmulas.

---

## 2. Técnicas investigadas y qué cuestan en Quest 3

### 2.1 Presupuesto de referencia

- Meta recomienda para Quest 3 entre **1,3 y 1,8 millones de triángulos por cuadro** y 200 a 300 draw calls en una aplicación cargada. Es un techo teórico.
- Lo medido en la casa es mucho más estricto: Breath usa 139k vértices y 275k triángulos por ojo y cuesta 10,9 ms, sin margen. El metaball en malla (61k vértices, VS pesado) costó 4,0 ms.
- Los estimados de costo del VS salieron **8 veces cortos** una vez. Cualquier cifra de este documento es una estimación hasta medirla en el visor.
- La etapa actual del hang (V4) gasta ~9 a 11 ms. El visual nuevo **reemplaza** al campo actual; no se suma.

Meta de trabajo para el visual nuevo: **≤ 150k vértices y ≤ 250k triángulos por ojo, todo opaco, 1 material principal, ≤ 15 draw calls, 4 a 5 ms**.

### 2.2 Generación de la forma (todo fuera de línea)

| Técnica | Qué da | Juicio |
|---|---|---|
| **Colonización del espacio** (Runions, 2007) | Una red ramificada que compite por el espacio; con variantes forma lazos cerrados, como la nervadura de una hoja. | La mejor base para la trama: no es periódica y tiene dirección. |
| **Ley de Murray** (r³ del tronco = suma de r³ de las ramas) | Grosores creíbles en toda la red. | Barata y decisiva para que no se vea uniforme. |
| **Relajación elástica de la red** | Los puentes se tensan y quedan curvos y tirantes, como en `35`. | Necesaria: sin esto la red se ve como ramas, no como tejido. |
| **Unión suave de un campo de distancias + flujo de curvatura media** | Las uniones en silla de montar; puentes que se afinan al medio. | Es el paso que da el "filete" de las referencias. El radio de fusión debe ser proporcional al grosor local (uniones chicas finas, grandes gordas). La casa ya usa unión suave por grupos en la neurona de Mind. |
| **Crecimiento diferencial / tela** | Pliegues y rizos reales. | Ya funcionó para la flor. Sirve para masas tipo humo (`38`), no para la trama. |
| **Reacción-difusión sobre una superficie** | Patrones de manchas y laberintos para repartir huecos. | Útil para decidir dónde van los huecos de una membrana; sola se ve "de libro". Hay que estirarla con un campo de flujo. |
| **Voronoi 3D suavizado** | Espuma, hueso. | Mejor que el giroide, pero las celdas tienden a un mismo tamaño. Solo con semillas de densidad muy variable. |
| **Giroide y otras superficies periódicas** | — | Descartado. |

Herramientas: Python con numpy (como `tools/neurona_mind` y `tools/arbusto_attract`) para la red, el campo y la proyección; Blender sin interfaz (`blender -b`, proceso aparte) para remallar, hornear oclusión y normales. En Blender existen además nodos y complementos de celosía tipo hueso con suavizado por campo de distancias, por si conviene comparar.

### 2.3 Malla y animación en el visor

| Método | Costo | Uso |
|---|---|---|
| **Estático horneado** (alta → baja con normales y oclusión) | El más barato. | Todo lo que ya terminó de crecer. |
| **Textura de animación de vértices (VAT)** | 2 a 4 lecturas de textura por vértice mientras interpola. Tamaño = vértices × cuadros clave. | Probada solo en el lab de arbustos (PC). **Nunca medida en el visor**: reserva. |
| **Datos por vértice + fórmula en el VS** (esqueleto, hora de nacimiento, radio) | Sin texturas; unas 60 a 120 instrucciones de VS. | Crecimiento "por hinchado" desde el esqueleto. **La base elegida**: misma clase que el claro de Mind y los objetos. |
| **Mezcla de poses horneadas** | Como el terreno del entorno elegante. | Respiración lenta de una masa. |
| **WPO de senos lentos** | Casi gratis. | La vida de todo. |
| **Metaball en malla calculado en el VS** | 4 ms por 6 gotas. | Solo para una pieza pequeña y protagonista, no para una estructura. |
| **Raymarch** | Descartado (7 ms por un objeto). | — |
| **Niagara** | Sprites translúcidos: caros por relleno. | Solo motas claras, pocas y chicas (las de Mind, ya aprobadas). Las perlas van como mallas instanciadas opacas, no como partículas. |

**Proyección por pieza, horneada (opción de reserva; ver §3).** Cuando dos cuerpos se funden, la topología cambia, y una VAT no puede cambiar de topología. El metaball en malla de la casa ya lo resolvió: cada cuerpo conserva su propia malla y cada vértice se detiene en el borde de su zona; lo que queda adentro de otro no se ve. Aquí se hace lo mismo, pero **calculado fuera de línea** con el campo completo (sin límite de costo) y guardado en la VAT. En el visor solo se interpola. Se obtienen fusiones y anillos que se cierran, con un VS barato.

**Orden de los triángulos desde el asiento.** El visitante no se mueve. Los triángulos de cada malla se pueden ordenar una vez, fuera de línea, del más cercano al más lejano respecto del asiento. Así el descarte por profundidad elimina casi todo el sobredibujo de una estructura con muchas capas, sin pasada previa. Es específico de una obra sentada y vale la pena medirlo.

**Bordes finos.** El visor muestra unos 25 píxeles por grado. Un puente de menos de ~4 píxeles titila aunque haya MSAA ×4. Regla: grosor mínimo de 0,16° de ángulo visto desde el asiento (2,8 mm a 1 m; 1,7 cm a 6 m). El encaje fino de `35` solo puede existir como geometría muy cerca; más lejos va en el mapa de normales o no va.

### 2.4 Material (receta de la casa)

Opaco, sin luz de escena, con luz virtual dentro del material. Base: `web/alma-lab/matte.js` y `bushShade` de `web/arbusto-lab/main.js`.

1. **Oclusión horneada que cambia el tono, no el valor.** Afuera crema; adentro de los huecos, coral o terracota casi igual de claro. Eso es `41` tal cual.
2. **Rampa por luz virtual ancha**, calculada con la normal acercada a la forma grande (~0,5) para que los pliegues chicos no hagan vetas. Sin terminador marcado.
3. **Color por grosor** (horneado por vértice): lo fino se aclara y se calienta, como si dejara pasar luz. Es la translucidez fingida que ya se usó en la neurona y en los arbustos.
4. **Profundidad por capas:** el tono se desplaza hacia el color del cielo con la distancia al asiento. Da el "cerca / medio / lejos" sin niebla.
5. **Grano de arenisca** solo de cerca: una textura pequeña de normales que se repite, proyectada en espacio de objeto, que se apaga con la distancia. Es lo que da la escala fina que faltó. Una lectura de textura en el PS.
6. **Borde de terciopelo** en vez de brillo de borde. Especular en cero.
7. Clave alta: luminosidad L* entre ~50 y ~80, nada por debajo.

Estimado del PS: 150 a 200 instrucciones y una textura.

---

## 3. Lo que ya funcionó en Quest y cómo lo reutiliza cada concepto

Pedido del director: cada propuesta debe apoyarse en decisiones que ya dieron resultado en el visor. Esta sección manda sobre el resto del documento: donde un concepto proponía algo nuevo sin necesidad, se cambió por lo probado.

### 3.1 Lo probado

| # | Qué funcionó | Dónde | Dato |
|---|---|---|---|
| P1 | **Masas cerradas hechas fuera de línea en Blender, por capas, con material sin luz de una sola fórmula** (luz envolvente por posición, rampa de 3 tonos, translucidez fingida, bruma clara) y oleaje en el VS que viaja hacia el visitante | El "claro" de Mind (`tools/tunel_mind_v2/gen_scape.py`, paquete `ParaImportar/MindClaro`) | 7 capas, 120,7k vértices; 72 fps en uso; "se ve súper". El remallado afina la arista según la curvatura y a la mitad en las siluetas vistas **desde el asiento**; la concavidad horneada por vértice apaga el borde en los pliegues. |
| P2 | **Forma calculada una vez y guardada; el VS solo lee** | La ameba horneada de Mind | La versión calculada en vivo dio 3-4 fps (miles de lecturas de textura por vértice). Horneada: 2 lecturas por vértice. Lección: en Quest la unidad de costo son las **lecturas de textura por cuadro**. |
| P3 | **Metaball como malla** (cada cuerpo con su malla, proyectada a la superficie común; unión suave por grupos) | Breath (`Test_MetaballMesh`) y la neurona de Mind | 4,0 ms contra 6,9 del raymarch; "se ve muchísimo mejor". |
| P4 | **Modelo mate de Alma** (`matte.js`: Oren-Nayar con envolvente, normal suavizada, sombra levantada, terciopelo, grano) en 3 nodos Custom, opaco y sin luz | `Test_AlmaLab`, aprobado en el visor | ~0 ms en reposo, ~0,5 ms hablando. |
| P5 | **Mate = el sombreado cambia el color, no el valor**; luz calculada a escala del objeto; oclusión horneada una vez que lleva a un tinte claro | `bushShade` (lab de arbustos), medido contra las referencias en CIELAB | Rango de L* igual al de la referencia. Probado en el lab, no en el visor. |
| P6 | **Poses horneadas que se funden en el VS** + fase integrada en el Blueprint (nunca tiempo × velocidad) | Entorno elegante (terreno de 126k vértices) | Aprobado en vista previa VR. **Sin medir en el visor.** |
| P7 | **Motas de Mind** (claras, translúcidas, lentas) | Entorno elegante | Aprobadas. El polvo propio, los velos y las partículas oscuras fueron rechazados. |
| P8 | **Trama de celdas redondeadas de tamaños muy distintos** (`gen_organic_cells.py` → `T_AttractOrganic_SC`) | Attracting V4 | "Se ve súper el patrón". V4 completa: 72 fps sostenidos 3,5 min. |
| P9 | **Objetos modelados en Blender sin interfaz, en piezas, con normales exactas, oclusión horneada por vértice y datos en los canales UV; material sin luz** | HUD3, contenedor, sensor, paleta, mando, Hall, Hang2 | El HUD2 hecho con surface nets + diezmado se vio "horrible" (normales con ruido). Es la misma causa del intento 2 de esta etapa. |
| P10 | **Lenguaje de la casa:** piedra en capas, juntas finas, armado de 1,5 s; el Hang2 ya tiene botones de piel de Alma que reaccionan con el color de su nota | Paquetes en `ParaImportar/` | Aprobados. |
| P11 | **Lab WebGPU con la misma malla y el mismo material que van a Unreal** | Alma, HUD3, neurona, claro, hang | El paso a Unreal dio igual al lab (ameba: 0,002 mm). |

Reglas de Quest ya pagadas, que valen para todos los conceptos:
- **Precisión de 16 bits:** el tiempo acumulado corta el movimiento a los pocos minutos → precisión completa donde haga falta, períodos acotados, fases integradas en el Blueprint.
- **Degradados:** tramado estático en pantalla contra el bandeado (no hay TAA).
- **Nada de listas indexadas en tiempo de ejecución dentro de un lazo del VS** (costó 7 ms en V4 y dibujó en un solo ojo en Breath) → variantes sin listas, lazos desenrollados.
- **Cargar cuando se necesita, no cargar y esconder:** lo escondido también cuesta.
- **Un instrumento saturado no mide:** medir con margen bajo los 13,9 ms, dos pasadas.
- **El peso del VS decide cuántos vértices caben:** en V4, la malla de 68k vértices con su material dio 47 fps y la de 41k dio 72. Breath aguanta 139k con un VS liviano.
- V4 tuvo que bajar a MSAA ×2 durante la etapa. El visual nuevo tiene puentes finos: **necesita ×4**, y el presupuesto debe dejarlo.

### 3.2 Cómo lo reutiliza cada concepto

| Concepto | Se apoya en | Extiende | Primera vez en Quest (riesgo) |
|---|---|---|---|
| **1. La trama** | P1 (masas cerradas por capas, remallado por curvatura, siluetas desde el asiento); P3 (unión suave por grupos, solo fuera de línea); P4 y P5 (material); P9 (datos por vértice en UV, sin texturas); P7 (motas); P10 (perlas con piel de Alma y color de nota) | El crecimiento: cada vértice va de su punto del esqueleto a su lugar final según una hora de nacimiento guardada en UV. Es el "armado" de los objetos llevado a una estructura. | El crecimiento por datos de vértice a esta escala (~100k vértices). La variante con VAT **queda como opción, no como base**: nunca se midió una VAT en el visor. |
| **2. El dosel** | P8 (el patrón de celdas ya aprobado decide dónde van los huecos); P1 y P9 (malla horneada, datos en UV); P4 y P5; P7 | Abrir cada hueco con un desplazamiento guardado por vértice. | Una textura de 64 × 1 leída en el VS (1 lectura por vértice; la ameba horneada hace 2, pero con 8k vértices). Bajo. |
| **3. El humo de arcilla** | P6 (poses horneadas); P1 (oleaje); P4 y P5 | Huella local de las perlas en el VS. | P6 nunca se midió en el visor. Lazo de 8 perlas en el VS: escribirlo desenrollado. |
| **4. La gruta** | P1 (es el mismo proceso del claro, con otra forma); P9 y el Hall (luz final horneada en textura, verificada render contra reimportado); P7 | Mezclar 3 estados de luz horneada. | Ninguno relevante. Es el de menor riesgo técnico. |

Lo que se descarta por no estar probado y no ser necesario: metaball calculado en vivo para la estructura, raymarch, partículas de Niagara como protagonistas, superficies translúcidas.

---

## 4. Los conceptos

### Concepto 1 — "La trama" (el boceto del director)

**La imagen.**
- *En reposo:* un espacio amplio y claro, casi vacío. Del suelo, cerca del hang, sale un tallo fino que termina en un cuerpo lobulado, como una ameba de arcilla. Respira apenas.
- *Al tocar una nota:* del lado de esa nota nace un tallo que sube en curva; en su punta se hincha un cuerpo. Con cada golpe el cuerpo crece, saca lóbulos, y los lóbulos buscan a los vecinos. Cuando dos se tocan, se funden con una unión blanda y dejan un hueco ovalado.
- *A los 5 minutos:* el visitante está dentro de una trama porosa que lo rodea por delante, a los lados y arriba: masas gruesas cerca, puentes tensados a media distancia, tejido fino a lo lejos. En las bahías hay perlas mate, una por cada frase tocada. Detrás de los huecos se ve el segundo color.

**Por qué es elegante.** Es una sola piel con grosor variable, huecos irregulares con dirección, jerarquía de escalas y perlas como contrapunto: los ocho puntos del diagnóstico. Es el boceto `32`, y está en la familia de `33`, `35`, `36` y `39`.

**Cómo la manejan las notas.** El hang tiene 8 o 9 notas; cada una es dueña de un **racimo** situado en su dirección. Cada golpe suma avance al racimo (con frenado suave); además sale una perla del hang, viaja en curva y se acomoda en una bahía. Cuando suena una nota, las perlas de esa nota laten una vez, con cambio de color y no de brillo. Si nadie toca, la trama se queda: nunca se deshace. Ya está viva sin tocar (respiración por WPO).

**Cómo se construye.**
1. *Red.* Colonización del espacio sobre una cáscara guía alrededor del asiento (más densa al frente, abierta atrás), con lazos; relajación elástica; radios por la ley de Murray; perfil de cada puente más fino al medio.
2. *Cuerpos.* En nodos elegidos, grupos de 3 a 6 gotas aplastadas y relajadas (el método de la neurona v3).
3. *Tiempo.* Cada racimo tiene su línea de tiempo: el orden de nacimiento sale de la distancia a lo largo de la red desde el hang.
4. *Piel.* Con el proceso del claro de Mind (P1): masas cerradas en Blender sin interfaz, unión suave por grupos, remallado con la arista según la curvatura y a la mitad en las siluetas vistas desde el asiento, unas pocas pasadas de flujo de curvatura. Nada de surface nets con diezmado (P9).
5. *Horneado.* Una malla final por racimo. Por vértice, en canales UV y color (P9): punto del esqueleto al que pertenece, hora de nacimiento, grosor, oclusión y concavidad. Sin texturas de animación. Triángulos ordenados desde el asiento.
6. *Visor.* El VS lleva cada vértice desde su punto del esqueleto hasta su lugar final según el avance del racimo (un escalar por racimo, integrado en el Blueprint) y suma el oleaje lento (P1). Antes de nacer, el vértice está recogido en el esqueleto y no pinta píxeles. Cada racimo se crea cuando suena su primera nota (cargar cuando se necesita). Al terminar de crecer cambia a un material sin la parte de crecimiento.
7. *Perlas.* Una malla instanciada de esfera, 40 a 80, con el modelo mate de Alma (P4) y el color de la nota, como los botones del Hang2 (P10); las posiciones de las bahías se calculan fuera de línea.
8. *Opción, no base:* si el crecimiento por datos de vértice no da fusiones limpias, la alternativa es la VAT con proyección por pieza (§2.3). Es técnica nueva en el visor y se mediría antes de adoptarla.

**Presupuesto estimado.** 9 racimos × 10 a 14k vértices = 90 a 125k vértices; ~200k triángulos; sin texturas de animación; 10 a 12 draw calls; VS liviano (sin lecturas de textura); 3,5 a 5 ms con MSAA ×4. A medir: por vértices está en la zona de Breath (139k), que no tiene margen.

**Riesgos.**
- Es el pariente directo del intento 2. Si la forma no supera a las referencias en una imagen fija, no sirve seguir.
- Puentes finos que titilan a distancia (regla de 0,16°).
- En el crecimiento por datos de vértice, los triángulos que unen vértices de edades distintas se estiran un momento: hay que suavizar el campo de horas de nacimiento. Los vértices sin nacer siguen costando VS.
- El crecimiento de una red suele verse como "gusano que avanza". Hay que crecer por hinchado y con frenado, no por frente recto.

### Concepto 2 — "El dosel"

**La imagen.**
- *En reposo:* una bóveda baja y ancha de membrana gruesa color crema, cerrada, lisa, con pliegues suaves. Detrás, una segunda capa de color (terracota o lila) que casi no se ve.
- *Al tocar una nota:* en la zona de esa nota, la membrana se adelgaza en un punto, se abre un ojo ovalado y sus bordes se engrosan como un labio. Por el ojo se ve el color de atrás y una perla que flota en el hueco.
- *A los 5 minutos:* la bóveda es un encaje de óvalos de todos los tamaños, con puentes cada vez más finos; la luz de atrás entra por los huecos y tiñe los bordes.

**Por qué es elegante.** Es `40`, `41` y `42`: membrana gruesa, huecos con dirección, dos capas de color. La forma grande es simple y se lee de inmediato; lo complejo aparece tocando.

**Cómo se construye.** Se modela el estado final (superficie de la bóveda → reparto de huecos con el generador de celdas ya aprobado en V4 (`gen_organic_cells.py`, P8), estirado por un campo de flujo → grosor → suavizado → alta a baja). Cada hueco lleva un identificador y un desplazamiento "cerrado" por vértice: en ese estado el borde del hueco se recoge hacia su centro y la membrana parece continua. El VS mezcla cerrado → abierto con el valor de cada hueco, leído de una textura pequeña (64 × 1) que escribe el Blueprint. Sin VAT.

**Presupuesto estimado.** 60 a 90k vértices, 2 draw calls más perlas, 2,5 a 3,5 ms. El más barato de los cuatro.

**Riesgos.** Un hueco cerrado deja un hoyuelo visible en la membrana (hay que aceptarlo como parte del diseño: "poros dormidos"). La bóveda cerrada alrededor del asiento puede sentirse encierro; la regla del entorno elegante pide espacio vasto, así que debe ser alta, lejana y abierta en el horizonte. Menos fiel al boceto: aquí nada "crece desde el hang".

### Concepto 3 — "El humo de arcilla"

**La imagen.** Frente al visitante, una masa grande de pliegues apilados que fluye muy lento, como humo detenido hecho de arcilla (`38`). Cada nota desprende una perla que sube y, al pasar, hunde y abre los pliegues; la masa guarda la huella un rato. A los 5 minutos la masa se ha abierto en capas y decenas de perlas flotan a distintas alturas.

**Cómo se construye.** Tres o cuatro poses horneadas de una superficie plegada (simulación de tela o advección por un campo de flujo, que ya se probó que nunca se cruza), mezcladas en el VS como el terreno del entorno elegante; las perlas deforman la superficie con una fórmula local en el VS (hasta 8 a la vez). Oclusión horneada por pose.

**Presupuesto estimado.** 80 a 120k vértices, ~3 a 4 ms. Técnica ya dominada.

**Riesgos.** Es el menos poroso y el menos "complejo": se parece a lo que la casa ya hizo en Breath y en el entorno. Los pliegues finos con rampa dura dan vetas metálicas (ya pasó). No tiene crecimiento, así que la sesión de 5 minutos cambia poco.

### Concepto 4 — "La gruta"

**La imagen.** Un claro rodeado de arcos y columnas de arenisca erosionada, con ventanas ovaladas, en lila y durazno (`37`). El hang está en el centro. Cada nota suelta una perla que sube y va a posarse en un nicho; al llegar, el nicho se entibia. La luz gira muy lento con lo que se toca: de amanecer a atardecer en 5 minutos.

**Cómo se construye.** Escultura fuera de línea (campo de distancias con erosión por flujo) → alta a baja con normales; la luz se hornea en 3 estados y el material los mezcla (el mismo recurso de las poses del terreno). Nada se deforma.

**Presupuesto estimado.** 100 a 150k triángulos, 2 a 3 ms. El más seguro en rendimiento y el que más se beneficia del horneado (sombras suaves de verdad).

**Riesgos.** Es un paisaje: lo más cercano a "escenario de videojuego" si la escultura no es excelente. Poco abstracto. La estructura no responde al visitante; solo la luz y las perlas.

### Comparación

| | Fiel al boceto | Cerca de las referencias | Vivo al tocar | Riesgo de forma | Costo estimado |
|---|---|---|---|---|---|
| 1. La trama | Alto | Alto | Alto | Alto | 4–5 ms |
| 2. El dosel | Medio | Alto | Medio | Medio | 2,5–3,5 ms |
| 3. El humo de arcilla | Bajo | Medio | Medio | Medio | 3–4 ms |
| 4. La gruta | Bajo | Medio | Bajo | Medio | 2–3 ms |

---

## 5. Recomendación

**Primero: Concepto 1, "La trama".** Es lo que el director dibujó, se apoya en lo ya probado en el visor (el proceso del claro de Mind, datos por vértice, modelo mate de Alma; ver §3) y es el único donde tocar construye el lugar.

**Segundo: Concepto 2, "El dosel".** Es el de menor riesgo de los dos (todo probado, con el patrón de celdas ya aprobado) y el respaldo si la trama no pasa la prueba de la imagen fija; y además sirve como capa lejana de la trama (una bóveda de membrana con huecos al fondo le da el "lejos" barato).

La condición de la trama es dura: **la forma se juzga antes que todo lo demás**, en imagen fija, un solo racimo, fondo neutro. Si no se ve al nivel de `35` y `39`, se pasa al dosel sin gastar en animación.

### 5.1 Camino de prototipo

| Paso | Qué se hace | Qué mira el director | Criterio para seguir |
|---|---|---|---|
| **0. Imágenes de referencia** | Pegar los prompts de §6 en ChatGPT y elegir 2 o 3. | La dirección de forma y paleta. | Elige una dirección. |
| **1. Forma, fuera de línea** | Un racimo terminado, a resolución final (nada de versiones facetadas). 3 variantes de forma. Render con oclusión real y el sombreado mate. Vistas: desde el asiento, 3/4, y un acercamiento. Fondo neutro oscuro. | Solo la forma. | "Esto es orgánico." Si no, segunda vuelta de forma o cambio al dosel. |
| **2. Lab WebGPU, un racimo** (`web/trama-lab`, misma base que `alma-lab`) | La misma malla horneada y el mismo material que irá a Unreal: oclusión que cambia el tono, color por grosor, grano de cerca, capas por distancia. Cámara a la altura del asiento, con órbita. Perillas: paleta (2 o 3 presets), grano, luz virtual. Con perlas. | Material, color y escala fina. | Aprueba el aspecto del racimo. |
| **3. Lab, el crecimiento** | El crecimiento por datos de vértice, con el mismo VS que irá a Unreal; el teclado toca las notas; llegada de perlas; vida por WPO. | Que crezca por hinchado, suave, sin escalones ni temblor. | Aprueba el movimiento. |
| **4. Lab, la sala completa** | Los 9 racimos alrededor del asiento, el dosel lejano, el cielo. Contador de vértices y triángulos por ojo. Modo "0, 1, 5 minutos". | Composición cerca / medio / lejos; que no se vea vacío ni encierre. | Aprueba la sala. |
| **5. Unreal** | Nivel de prueba aparte (copia del nivel del hang, sin tocar el original ni los plugins). Mallas y material con nodos Custom portados del lab. El Blueprint escribe el avance por racimo desde las notas del hang. | Vista previa en VR. | — |
| **6. Medir** | APK de prueba solo con su orden. Medir de a una palanca: orden de triángulos, material con y sin crecimiento, número de racimos, MSAA ×2 y ×4. | Cifras en el visor. | 72 fps estables con margen. |

Fidelidad del lab: debe mostrar exactamente la malla y el material finales, como se hizo con el HUD3. Un lab más lindo que el visor engaña.

---

## 6. Prompts para imágenes de referencia

Para pegar en ChatGPT, en inglés. Evitan marcas, nombres de artistas y las palabras "glossy", "neon" e "iridescent".

### Concepto 1 — La trama

1. *"A VR environment seen from a seated viewpoint: an abstract organic lattice grown around the viewer, made of matte unglazed clay. Thick rounded lobed masses connected by thin stretched bridges that get thinner in the middle and flare smoothly where they join. Irregular oval openings of very different sizes, no repetition, no symmetry. A few perfect matte spheres resting in the hollows. Fine sandstone grain on the surface. Soft wide raking light, gentle shadows that turn warm coral instead of dark. Cream and pale peach palette with a soft lilac background. Calm, meditative, sculptural, high-key, no reflections."*
2. *"Macro view of a hand-sculpted porous structure in matte cream plaster, like stretched organic tissue: one continuous skin, saddle-shaped junctions, bridges of varying thickness, teardrop-shaped voids aligned along a gentle flow. Inside the voids, a second layer in soft terracotta, almost as bright as the front. Small matte pearl spheres nested in some cavities. Soft diffuse side light, visible fine grain, shallow depth, no shine, no metal."*
3. *"Three stages of growth of an abstract clay sculpture on a pale neutral background, shown side by side: first a thin curved stem rising from a small round pad and ending in one soft lobed body; then two stems with two larger lobed bodies; finally the bodies fused into a porous web with oval holes and three matte spheres nested inside. Matte powder-blue clay with fine pore texture, soft raking light, elegant, minimal, product-photography framing."*

### Concepto 2 — El dosel

1. *"A VR environment seen from a seated viewpoint inside a vast, high organic canopy: one thick continuous membrane of matte cream sandstone with smooth oval openings of many sizes, edges softly thickened like lips. Through the openings, a second surface in warm terracotta and a pale sky. Matte pearl spheres floating in a few openings. Soft raking light, long gentle gradients, shadows shifting to rose and lilac rather than black. Spacious, quiet, meditative, no reflections."*
2. *"Close view of a thick matte clay membrane with flowing elongated holes, like eroded stone smoothed by water. Cream front layer, soft coral layer behind, both bright. Fine woven grain on the surface catching soft side light. Wide soft shadows, high-key pastel palette, sculptural and calm, no shine."*
3. *"The same organic canopy in two states side by side: on the left almost closed, a smooth matte cream vault with only a few small dimples; on the right fully opened into an elegant lace of oval voids with thin bridges and matte spheres resting in the hollows. Soft pastel light, sandstone grain, meditative VR architecture, no metal, no gloss."*

---

## 7. Dudas para el director

1. ¿La estructura debe rodear al visitante (estar dentro) o estar delante de él como una escultura grande que se mira? El boceto admite las dos lecturas y cambia la composición y el presupuesto.
2. ¿Paleta? Las referencias van de crema con terracota a azul empolvado y a lila con durazno. Propongo decidirlo en el paso 2 con presets.
3. ¿La trama queda al terminar la etapa (se ve irse) o se desarma?
4. Blender está asignado a ART en el estudio V7. El plan usa Python y `blender -b` como proceso aparte, igual que la flor; confirmar que sigue permitido.

---

## Fuentes

- Meta, guía de arte y rendimiento (rangos de triángulos y draw calls para Quest 3): https://developers.meta.com/horizon/design/art-and-performance/
- Meta, optimización para aplicaciones móviles en Unreal: https://developers.meta.com/horizon/documentation/unreal/po-perf-opt-mobile/
- Runions y otros, *Modeling trees with a space colonization algorithm* (2007): https://www.algorithmicbotany.org/papers/colonization.egwnp2007.pdf
- Runions, *Modeling Biological Patterns using the Space Colonization Algorithm*: https://algorithmicbotany.org/papers/runionsa.th2008.html
- *Modeling Full-Scale Leaf Venation Networks* (ley de Murray en redes con lazos): https://arxiv.org/pdf/2410.24009
- Epic, entornos para VR móvil con iluminación horneada en un material sin luz: https://www.unrealengine.com/tech-blog/pushing-the-boundaries-of-mobile-vr-with-stunning-environments
- Complementos de Blender de celosía tipo hueso con suavizado por campo de distancias: https://superhivemarket.com/products/lattice-generator-for-3d-printing · https://superhivemarket.com/products/3d-tessellation
- BNAO, horneado de oclusión y normales dobladas: https://github.com/Fewes/BNAO
- Notas de la casa: `mate-suave-color-no-valor`, `metaball-optimizado`, `mind-tunel-estudio`, `attracting-jardin-arbustos`, `entorno-elegante-lecciones`, `hud3-reconstruccion`; código `web/alma-lab/matte.js`, `web/arbusto-lab/main.js`, `tools/neurona_mind/`.
