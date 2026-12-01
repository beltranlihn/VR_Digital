# Attracting — estudio de la referencia del campo de arbustos (2026-11-23)

Cómo llegar, o acercarse lo más posible, a la referencia del entorno nuevo de Attracting en el Quest 3.
Solo estudio: nada de Unreal, nada commiteado, `web/arbusto-lab/` y sus datos sin tocar.

![Referencia, hoy y la maqueta de la dirección propuesta](estudio/comparacion_refe_hoy_maqueta.jpg)

## 0. En corto

- **El campo se ve vacío por composición, no por cantidad.** Hoy son 150 bolas del mismo tamaño apoyadas sobre un plano
  con rayas. La referencia son montículos bajos, enterrados y apiñados en racimos, con héroes enormes delante, dunas
  de verdad y un fondo que no termina nunca.
- **Recomendación: camino C, híbrido.** Cerca y a media distancia, racimos instanciados de las flores de tela (lo que ya
  existe). De ~45 m al horizonte, **el propio terreno es el mar de láminas**: una sola malla desplazada y sombreada con
  mapas horneados desde las flores reales vistas desde arriba. Es la técnica del terreno del entorno elegante.
- **Costo estimado: al nivel de Breath, sin margen.** ~10–10,5 ms de GPU contra 10,9 medidos en Breath. Hay tres
  palancas nuevas, medidas en este estudio, que lo hacen entrar (§2).
- **Qué tan cerca queda:** atmósfera, color, densidad y escala, cerca. La lámina fina y translúcida, a medias: se finge
  bien de lejos y regular de cerca. La laguna con reflejo de los arbustos, no (§5).
- **Lo que la maqueta todavía no resuelve es la forma.** Las tres flores actuales, agrandadas, se leen como rosas. Hace
  falta una simulación nueva de montículos con más láminas y más finas. Es el paso 1 del plan.

## 1. Diagnóstico: la brecha, punto por punto

Medido sobre las imágenes (luminancia 0–255 y color promedio de la mitad inferior):

| Imagen | Luminancia p5 / p50 / p95 | Mitad inferior (RGB) |
|---|---|---|
| Referencia 1 (dunas) | 113 / 168 / 211 | 194, 136, 126 |
| Referencia 2 (mar) | 123 / 170 / 212 | 212, 139, 123 |
| Hoy (laboratorio) | 172 / 198 / 214 | 222, 199, 195 |
| Maqueta C, hacia el sol | 149 / 180 / 215 | 207, 164, 156 |

| Aspecto | La referencia | Hoy | Qué falta |
|---|---|---|---|
| **Densidad** | Ref. 2: no se ve suelo. Ref. 1: racimos de 3–8 que se tocan, y arena limpia entre racimos | ~20 bolas a la vista, separadas, repartidas parejo | Agrupar. El vacío entre racimos es bueno; el vacío entre bolas sueltas, no |
| **Fondo** | Hay forma hasta el horizonte: lomas con copas rizadas que se leen como textura | Más allá de 45 m no se dibuja nada | Una capa lejana barata y continua |
| **Relación con el suelo** | Medio enterrados, sin hueco bajo la base, arena acumulada al pie, migas alrededor | Bola apoyada en un punto, con mancha oscura debajo | Hundir 30–50 %, aplastar, fundir la base con la arena |
| **Proporción** | Montículos bajos y anchos, ≈ 2 : 1 | Esferas, ≈ 1 : 1 | Aplastar y enterrar; forma nueva |
| **Escala** | Tres órdenes: héroes de 3–5 m que enmarcan, racimos medianos, copas chicas a lo lejos | Todo entre 0,8 y 1,4 m × un factor parecido | Jerarquía fuerte y héroes |
| **Láminas** | 10–30 láminas finas y paralelas por montículo, en abanicos como olas; borde claro y fino | Pocos pétalos grandes y gruesos: se lee como rosa o repollo; la malla baja muestra facetas | Simulación nueva con más capas; quitar facetas del primer plano |
| **Terreno** | Dunas de 5–10 m con lado de luz y lado de sombra lila; arena con grano | Plano casi liso con rayas (las ondas de la arena se leen como rayas) | Las dunas del entorno elegante; sin rayas |
| **Luz** | Sol bajo desde atrás-derecha; sombras largas y blandas | Luz alta y pareja; mancha de contacto redonda | Sol a ~15° en el material; sombra alargada |
| **Color** | Clave alta pero con cuerpo: sombras coral y malva, nunca grises; huecos MÁS cálidos y saturados que el exterior | Pálido; los huecos van a lila oscuro y ensucian | Invertir la oclusión: hueco = coral cálido |
| **Translucidez** | El sol atraviesa los bordes finos: se encienden en naranja | Nada: el reverso es sombra | Transmisión fingida en el material |
| **Atmósfera** | Bruma cálida fuerte hacia el sol, lila al otro lado; el fondo se disuelve | Bruma pareja de un solo color | Bruma por distancia, altura y azimut |
| **Primer plano** | Formas gigantes cortadas por el cuadro, a los dos lados | Nada enmarca | 4–5 héroes asimétricos, sin cerrar anillo |
| **Agua** | Laguna con reflejo del cielo y de los arbustos | No hay | Ver §5 |

## 2. Lo que se midió en este estudio

Todo sale de la copia del laboratorio (`web/arbusto-lab-estudio/`), en modo Quest: un ojo de 1680 × 1760, 96° de campo
vertical, mirando hacia el sol con 424 arbustos en el campo.

**a) El problema de llenado de las láminas es real, y la mitad se arregla gratis.**

| Medición | Capas medias donde hay arbusto | Fragmentos de arbusto, en pantallas de ojo |
|---|---|---|
| Todas las capas (sin prueba de profundidad) | 11,0 | 1,96 |
| Con prueba de profundidad, orden de triángulos actual | 4,0 | 0,72 |
| Con los triángulos de cada malla ordenados de afuera hacia adentro | 2,1 | 0,37 |
| Además ordenando las instancias de cerca a lejos | 2,1 | 0,37 |

- Los arbustos tapan solo el 17,8 % del ojo, pero detrás de cada píxel hay 11 láminas.
- Reordenar el índice de cada malla (de la cáscara al centro) es un paso offline, sin costo en el visor, y **baja a la
  mitad los píxeles sombreados**. Ordenar las instancias no suma nada.
- Con eso los arbustos sombrean 0,37 pantallas: menos que el terreno de Breath, que cubre ~0,5.
- Límite de la medición: cuenta fragmentos en el PC. No mide los ms del Quest ni el efecto del MSAA en los bordes.

**b) Entre un tercio y cuatro quintos de los triángulos de cada flor casi no se ven.** Con la oclusión ya horneada
(48 direcciones, las dos caras):

| Forma | Triángulos nunca vistos | Vistos desde ≤ 1–2 direcciones |
|---|---|---|
| `flor_chica` | 4 % | 33 % |
| `flor14` | 16 % | 60 % |
| `flor_grande` | 50 % | 81 % |

- Hoy la decimación reparte el presupuesto parejo entre lo que se ve y lo que no. Por eso la cáscara exterior queda con
  pocos triángulos y muestra facetas.
- Borrar lo oculto antes de decimar da, al mismo costo, 1,5–3 veces más triángulos donde se mira. O el mismo aspecto a
  menos costo.

**c) Enterrar no ahorra.** Cortar lo que queda bajo la arena saca solo 5–15 % de los triángulos (los discos son grandes y
cruzan todas las alturas). No es una palanca.

**d) Conteos de la maqueta, por ojo.** Breath medido: 139k vértices / 275k triángulos.

| Variante | Arbustos en el campo | Vértices | Triángulos |
|---|---|---|---|
| Hoy (laboratorio) | 150 | 134–155k | 200–237k |
| Camino A, solo racimos hasta 210 m | 908 | 319–335k | 456–496k |
| Camino C, racimos hasta 62 m + mar | 424 | 174–237k | 269–377k |
| Camino C sin los 2–3 héroes en malla completa | 424 | ~100–130k | ~130–180k |

- En la maqueta los héroes usan la malla completa de la simulación (61–70k triángulos cada uno) para no mostrar facetas.
  Son 122–200k triángulos de más. En producción llevan un horneado propio de ~25k.
- El terreno con mar de la maqueta tiene 92k vértices en 360°. Partido en sectores como en E9, a la vista quedan ~35–45k.

## 3. Los caminos

### Camino A — Racimos y dunas (solo instancias)
La referencia 1 al pie de la letra: todo arbusto es una instancia.

- **Cómo:** lo de hoy, recompuesto. Racimos en bandas sobre las dunas, hundidos y aplastados, jerarquía de escala,
  héroes. Un cuarto nivel de detalle para lo lejano.
- **Cercanía:** buena de cerca y a media distancia. De lejos se ve punteado: bolitas sobre lomas peladas, no un mar.
- **Costo:** 319–335k vértices y 456–496k triángulos por ojo en la maqueta, 2,3 veces Breath. Con un cuarto nivel
  bajaría a ~200k vértices, todavía por encima. Estimado: 4,5–7 ms solo los arbustos. **No entra.**
- **Riesgo:** bordes finos lejanos con MSAA 2× (parpadeo), y el fondo sigue sin llenarse.

![Camino A y el camino C creciendo](estudio/caminos_A_y_crecimiento.jpg)

### Camino B — Mar continuo (el terreno es el arbusto)
La referencia 2 al pie de la letra: una alfombra de láminas desde el asiento hasta el horizonte, sin instancias.

- **Cómo:** una malla de terreno desplazada por un mapa de alturas del mar y sombreada con normal, oclusión y borde
  horneados. Los mapas salen de las flores reales, empaquetadas en una baldosa y vistas desde arriba
  (`bake_carpet.py`, hecho: 111 flores en 24 × 24 m, cobertura 98 %).
- **Cercanía:** de 40 m para atrás, muy buena. De cerca falla: un mapa de alturas no tiene láminas que vuelan ni
  profundidad entre láminas en estéreo. A menos de ~30 m se lee como maqueta en relieve, que ya se rechazó.
- **Costo:** el más barato. Terreno ~2,5–3,2 ms y nada más.
- **Riesgo:** el crecimiento por cometa pasa a ser una fusión, no un desenrollarse. Se pierde lo ya logrado.

### Camino C — Híbrido (recomendado)
Racimos reales donde el ojo los puede recorrer, mar horneado donde solo se lee textura, héroes que enmarcan.

| Capa | Distancia | Qué es | Qué se hornea | Qué va en el material |
|---|---|---|---|---|
| Héroes | 6–13 m | 4–5 formas de 3–4 m, asimétricas, cada una con 3–4 chicas al pie | Malla propia de ~25k triángulos, sin lo oculto, normales y oclusión a 2k | Ondulación suave; el sombreado de abajo |
| Racimos | 9–62 m | ~350 flores en racimos de 3–10, en bandas que siguen las dunas; migas de 0,2–0,5 m cerca del asiento | Las 3 mallas de hoy, sin lo oculto e índice reordenado | Por instancia: nacimiento, tinte de familia, aplastado |
| Mar | 42 m → horizonte | El terreno mismo, desplazado | Baldosa: altura suave (128²), normal + borde y oclusión (1024²) | VS: 2 lecturas de altura. PS: 4 lecturas + la misma rampa mate |
| Arena y dunas | todo | El generador del entorno elegante, una sola pose | Normal y tono | Luz del sol bajo por la normal; sin rayas |
| Aire | todo | Las motas de Mind, tal cual | — | — |

**El sombreado** (sin luz de escena, opaco, mate; el modelo de Alma más cuatro términos baratos):
1. **Huecos cálidos.** La oclusión horneada lleva a coral saturado en vez de a sombra lila. Es lo que más cambia el color.
2. **Transmisión fingida.** Si el sol da en el reverso de la lámina que mira al ojo, se enciende en naranja, más cerca
   del borde. Un producto escalar y una mezcla.
3. **Borde claro y fino** con el mapa de borde que ya existe, y degradado de centro saturado a borde pálido por lámina.
4. **Familias de color por racimo** (rosa, durazno, crema) con un valor por instancia.

**La atmósfera:** bruma por distancia, más densa abajo, cálida hacia el sol y lila al otro lado. El cielo usa el mismo
color en el horizonte, así el mar se disuelve en él. Resplandor ancho del sol, sin disco.

**Cercanía a la referencia:** ver la hoja de arriba. Lo que queda lejos se lista en §6.

## 4. Costo del camino C contra Breath

Ancla: Breath con entorno elegante y metaball, 10,9 ms de GPU a 72 fps sin margen. Por capa: terreno 2,7–4,5, metaball
~3, motas ~1, cielo y base ~3,2.

| Capa | Estimado | De dónde sale |
|---|---|---|
| Cielo + base de la app | 3,2 ms | Medido en Breath |
| Hang, mandos y cometas | 0,5–1 ms | Sin medir aislado; hoy viven dentro de los 9–11 ms de V4 |
| Terreno + mar | 2,2–3,0 ms | El terreno de E9 mide 2,69 de frente con 78k vértices, 3 poses y 6 lecturas en el VS. Aquí: 35–45k vértices, 1 pose, 2 lecturas, y un PS parecido sobre la misma media pantalla |
| Arbustos | 2,0–3,5 ms | 105–140k vértices con VS corto (malla estática + una onda, sin lecturas); 0,37 pantallas sombreadas con un PS de ~100 instrucciones y 2 lecturas |
| Motas de Mind | ~1 ms | Medido: 0,8–2,0 |
| Sombras de contacto | 0,1–0,3 ms | ~130 parches translúcidos rasantes |
| **Total** | **9–12 ms, centro ~10,5** | Breath: 10,9 |

Por ojo, con héroes horneados, sin lo oculto y con el terreno: **~140–185k vértices y ~220–295k triángulos** (Breath:
139k / 275k). Igual que Breath o hasta un 30 % más de vértices, pero con un VS mucho más corto que el del metaball
(405 instrucciones) o el del terreno de 3 poses.

**Cuánto creerle.** La estimación del metaball quedó 8 veces corta. Esta tiene mejor ancla: el terreno es la misma
técnica ya medida, y el llenado de los arbustos está contado. Pero el número de los arbustos es el más débil. Por eso
el paso 3 del plan es medir un campo estático en el Quest antes de construir el crecimiento.

**Palancas si no entra, en orden:**
1. MSAA 2× durante la etapa, como ya hace V4.
2. Acercar el mar (de 42 a ~30 m): menos instancias, mismo fondo.
3. Bajar los héroes a la vista de 3 a 2, o su malla a 15k.
4. Sombras de contacto horneadas en el terreno en vez de parches.
5. Aclarar por qué la base cuesta 3,2 ms (pendiente de E9, sirve a todas las etapas).

## 5. Lo que no se puede, y con qué se reemplaza

| De la referencia | ¿Se puede? | Truco |
|---|---|---|
| Láminas translúcidas de verdad | No. Translucidez real sobre 11 capas es justo el caso que mata al Quest | Opaco, con huecos cálidos, transmisión fingida y borde claro. De lejos convence; de cerca se ve cera mate, no vidrio esmerilado |
| Ver una lámina a través de otra | No | Nada. Se pierde |
| Laguna que refleja el cielo | Sí, casi gratis | Una zona plana del terreno que toma el color del cielo en la dirección reflejada. Sin geometría nueva |
| Laguna que refleja los arbustos | Solo duplicando geometría | Copias espejadas bajo el plano, aclaradas hacia el cielo. Dobla los vértices de la orilla. No lo recomiendo en la primera versión |
| Sombras largas reales | No hay luz ni sombras dinámicas | Parche alargado contra el sol por instancia (está en la maqueta), o horneado en el terreno |
| Desenfoque del primer plano | No hay posproceso; en VR tampoco se quiere | Nada |
| Nubes del cielo | Sí | Textura en el cielo, muy tenue. Ojo con la regla de "nada de velos ni rayas" |
| Grano y piedritas de la arena | Sí | Grano procedural en el PS y migas instanciadas |

Sobre la laguna: en el entorno de lomas pediste sin laguna, y todo lo aprobado es mate. La dejaría fuera de la primera
versión y, si se quiere, entraría como espejo de cielo sin reflejo de arbustos.

## 6. Límites honestos de la maqueta

- **Las flores se leen como rosas.** Sobre todo el héroe. Es la forma actual agrandada, no el sombreado. No se arregla
  sin simulación nueva.
- **Sigue más pálida que la referencia** (tabla del §1): la arena plana ocupa media imagen. Se corrige con más cobertura
  cerca y con la paleta, que conviene ajustar con Beltrán mirando.
- **El mar, entre 45 y 80 m, se lee algo coralino.** La baldosa es una vista desde arriba: no tiene láminas voladas. Más
  lejos funciona.
- **La silueta del mar depende de la densidad de la malla.** Con pocas filas sale en picos, y eso ya se rechazó
  (Cordillera). La maqueta lo resuelve leyendo la altura más borrosa con la distancia.
- **El primer plano de arena sigue amplio.** Sentado a 1,2 m sobre un plano, la mitad inferior es suelo. La referencia 1
  lo llena con la laguna y los héroes; la 2, tapando todo.
- **No es estéreo ni son ms del Quest.** Son conteos y capturas de un PC.

## 7. Recomendación y plan

**Camino C.** Es el único que llena el fondo sin pagar instancias, conserva el crecimiento ya logrado y reutiliza el
terreno ya medido en el visor.

Los tiempos son de trabajo y vienen de lo medido hoy: una simulación tarda ~25–30 min de máquina, la baldosa del mar
~1 min, y la maqueta completa de este estudio ~40 min.

| Paso | Qué | Tiempo | Compuerta |
|---|---|---|---|
| 1 | **Forma nueva.** Simular montículos bajos de 3–4 láminas por disco (`flor_tela.py layers=3..4`), 3 semillas. Hoja de vistas al teléfono | 2–3 h (1,5 h son de máquina) | Beltrán aprueba la forma. Si no, se itera aquí, que es barato |
| 2 | **Horneado mejor.** En `bake_low.py`: borrar lo oculto antes de decimar, reordenar el índice de afuera hacia adentro, horneado de héroe. Rehacer la baldosa del mar con las formas nuevas | 2 h | Medir en la copia del laboratorio: capas ≤ 2,5 y sin facetas a 6 m |
| 3 | **Mirar.** La copia del laboratorio con formas nuevas, paleta y composición. Beltrán la ve en su Chrome | 1–2 h + sus vueltas | Aprueba el look |
| 4 | **Medir en el Quest, estático.** Nivel aparte, campo ya crecido + terreno con mar + cielo. Medición por capas como en E9 | Medio día, con turno del editor y su orden para el APK | Terreno + arbustos ≤ 6,5 ms. Si no, las palancas del §4 |
| 5 | **Crecimiento.** Lo que ya existe (VAT mientras crece, malla horneada después) + el mar por sectores | Medio día a uno | 72 fps con notas automáticas, como se midió V4 |
| 6 | Integrar en una copia de `Test_Attract_ContraluzV4` con el hang; pasada en visor | Medio día | Su pasada |

Los pasos 1–3 son offline y no dependen de nadie. Los pasos 4–6 necesitan turno del MCP de Unreal.

### Primera prueba del paso 1 (hecha en este estudio)

`flor_tela.py` con 9 discos de **4 láminas** cada uno (`layers=4 lay_gap=0.006`), 28k vértices, 27 min de simulación,
al primer intento y sin que nada se cruce:

![Forma con 4 láminas por disco](estudio/forma_capas4_vistas.png)

- Aparecen los bordes paralelos escalonados de la referencia (ver "top", "back" y "perspective").
- Mirar solo la geometría: el render es el sombreado offline viejo, con sombras oscuras.
- Todavía es una bola. Falta hacerla baja y ancha (más discos arriba, menos abajo) y probar 2–3 semillas.
- Datos en `tools/arbusto_attract/estudio/out/mound_L4.npz`.

### Cómo se conecta con el crecimiento por cometa

- **Un cometa hace crecer un racimo, no una flor.** Las 3–10 flores del racimo nacen escalonadas en ~1,5 s, la mayor
  primero. Con menos notas se llena más, y cada nota se ve desde lejos.
- **Por instancia sigue siendo solo la hora de nacimiento** (más tinte y aplastado, que se escriben una vez). Nada cambia
  en el diseño ya acordado: VAT mientras crece, malla horneada después, instancia agregada al nacer.
- **Los héroes se reservan.** Crecen con momentos, no con cualquier nota: por ejemplo el primero con la primera nota y
  los demás al cerrar frases. Son los que más se ven.
- **El mar sube con la carga acumulada, por sectores.** El terreno ya va partido en 8 sectores (E9). Cada sector lleva un
  escalar "cuánto mar": el cometa que vuela hacia un azimut sube el de ese sector. Son 8 parámetros, sin lazos en el
  shader (la lección de V4: los lazos costaron 7 ms).
- **Arco de la etapa:** empieza como las dunas de Breath, peladas y lilas. Las primeras notas prenden racimos cerca. Al
  final el horizonte entero es mar. Eso responde al "se ve súper vacío" y además cuenta la carga.

En la hoja de arriba están los dos estados intermedios de la maqueta (22 s y 40 s).

## 8. Archivos

| Archivo | Qué es |
|---|---|
| `docs/arbusto-attract/ESTUDIO-REFE.md` | Este estudio |
| `docs/arbusto-attract/estudio/comparacion_refe_hoy_maqueta.jpg` | Referencias, hoy y maqueta C |
| `docs/arbusto-attract/estudio/caminos_A_y_crecimiento.jpg` | Camino A y el C creciendo |
| `docs/arbusto-attract/estudio/C_*.png`, `A_*.png` | Capturas sueltas a 1600 × 900 |
| `docs/arbusto-attract/estudio/od1_yaw-8.png`, `od2_…`, `od3_s0_…`, `od3_s1_…` | Sondas de llenado (§2a) |
| `docs/arbusto-attract/estudio/carpet_tile_preview.png` | La baldosa del mar vista desde arriba |
| `web/arbusto-lab-estudio/` | Copia del laboratorio con la dirección propuesta (lee los datos de `../arbusto-lab/data`) |
| `tools/arbusto_attract/estudio/make_estudio_lab.py` | Genera `main.js` de la copia a partir del original, sin tocarlo |
| `tools/arbusto_attract/estudio/bake_carpet.py` | Hornea la baldosa del mar desde las flores reales |
| `tools/arbusto_attract/estudio/serve_estudio.py` | Servidor de la copia; guarda las capturas |
| `tools/arbusto_attract/estudio/make_sheets.py` | Arma las hojas y saca luminancia y color |
| `tools/arbusto_attract/estudio/out/mound_L4.npz` + `docs/arbusto-attract/estudio/forma_capas4_vistas.png` | Prueba de forma con 4 láminas por disco |

Para verla:
```
python tools/arbusto_attract/estudio/serve_estudio.py 8780
http://localhost:8780/arbusto-lab-estudio/?grown=1          (todo crecido; sin ?grown crece por oleadas)
   &carpet=0   camino A (sin mar)        &yaw=-8   fija la mirada (grados)      &quest=1   dos ojos del Quest
   &od=1|2|3   sondas de llenado         &sort=1   índice de afuera hacia adentro
```
