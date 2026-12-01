# Neurona de Mind: prototipo offline (2026-11-23)

## v2 "orgánica" (la vigente), tras el pedido "se ve muy geométrico; quiero lo de la refe"
Esqueleto en `tools/neurona_mind/nr_neuron2.py` (`NPAR2`). Las hojas de esta carpeta son de la v2; `v2_cerca.png` la muestra de cerca.

| | v1 (geométrica) | v2 (orgánica) |
|---|---|---|
| brazos | 5 palitos rectos de 2 tramos | 7 pseudópodos curvos de 4 tramos: base carnosa que se afina a un cuello; juntas suaves |
| cuerpo | esfera + lóbulos | núcleo chico + lóbulos hacia cada brazo, aplastado: a alta actividad es la unión de las bases (estrella de mar) |
| variedad | casi iguales | largos y grosores muy distintos (1,55 a 0,45), repartidos; ramitas con bulbito; bultitos en el cuerpo |
| bulbo | esfera pegada | el cuello se abre hacia el bulbo (suavidad grande) |
| movimiento | mecerse de lado | **curl noise 3D** sobre todo el esqueleto: curl de un potencial de senos con frecuencias y velocidades que no coinciden. Dobla cada brazo, mueve los lóbulos y los bulbos en las 3 direcciones y nunca se ve igual; lo lejano se mueve más |
| color | lila parejo | sigue al **grosor**: el campo en un punto hundido 0,9 × núcleo (una evaluación más en el VS). Lo grueso es violeta profundo, lo fino lila-rosado. Luz suave desde arriba a la izquierda y algo atrás, más un borde de terciopelo |

- **Validación:** la silueta de la malla difiere del raymarch en 0,46–0,71 %. La malla sale más suave que el raymarch.
- **Costo:** 53 primitivas, 18.508 vértices. El trabajo de VS es 1,0–1,1 veces el de Breath con actividad de 0,4 a 1, y 1,7 veces con actividad 0, donde todo queda apretado. Estimado: **~3,0–3,2 ms** típico y **~4,4 ms** en reposo total.
- **Palancas sin probar:** el grosor por una vía más barata; menos tramos en los brazos cortos; menos trazos cuando la actividad es baja.

---

## v1 (primera versión, geométrica)

Es una neurona-ameba que se expande y se contrae con la actividad. Usa el mismo sistema del metaball optimizado de Breath:
una malla cuyos vértices se deslizan en el vertex shader hasta la superficie de un campo de distancia. Todavía no hay nada en Unreal.

- Código: `tools/neurona_mind/` (`nr_field.py`: campo y esqueleto · `nr_mesh.py`: piezas, banco de pruebas y sombreado · `run_neurona.py`: hojas)
- Regenerar: `python tools/neurona_mind/run_neurona.py` (unos 45 s)
- Hojas: `hoja_actividad.png` (6 niveles × 3 vistas) · `hoja_validacion.png` (malla contra raymarch) · `transicion.gif` · `metrics.json`

## Qué cambia con la actividad (0 → 1, de forma continua)
| | baja | alta |
|---|---|---|
| cuerpo | redondo, 0,8 | más grande (1,0) e irregular: 5 lóbulos que empujan hacia los brazos |
| brazos | muñones cortos con el bulbo pegado | largos; uno dominante; base gruesa (membrana) que se afina en un cuello |
| bulbos | chicos, parejos | grandes y desiguales |
| membrana (suavidad k) | 0,15 | 0,70 |
| curl | casi quieto | los brazos se doblan y se mecen despacio |
| ramitas | 2 bultitos en el cuerpo | 2 ramitas salen de la mitad de dos brazos |

Todos los valores están en `NPAR` (`nr_field.py`). En Unreal serían las perillas.

## Cómo está armada
- **Campo:** 29 primitivas (cuerpo + 5 lóbulos, 5 brazos de 2 segmentos ahusados, 5 bulbos, 4 ramitas con su bulbo), unidas con el smooth-min secuencial de Breath y una k por primitiva.
- **Malla:** una sola, con 21.268 vértices, 1 draw call:
  - cuerpo: icoesfera L4;
  - brazos: un tubo de 16 × 32 cada uno;
  - bulbos: icoesfera L4 cada uno;
  - ramitas: tubos de 12 × 16 con bulbos L3.

  Las esferas salen desde su centro; los tubos, en perpendicular desde su esqueleto. Esto último es lo nuevo frente a Breath.
- **VS:** el mismo `MB_ProjectVertex` de Breath (10 trazos + 2 Newton + 10 bisecciones de celda) más dos cosas nuevas:
  1. **Descarte previo por vértice:** antes de iterar, el vértice se queda solo con las primitivas que alcanzan su rayo. La prueba usa una esfera envolvente, con la suavidad y un margen de propiedad de 0,3. Es exacto: error ≤ 0,02 sobre un cuerpo de radio 1.
  2. **Propiedad por "eje fino":** para decidir qué pieza dibuja cada trozo, el brazo cuenta como un eje fino que nace en la superficie del cuerpo. Así el cuerpo dibuja la membrana y el tubo dibuja el brazo, sin bordes dentados ni puntas. La forma no cambia.
- **Normal:** el gradiente analítico se calcula en el VS y se interpola. El PS queda casi gratis: un mate con envolvente y un borde de terciopelo lila-rosado.
- **Costuras:** solape de 0,015, la misma solución que se usó para las líneas del metaball.

## Validación (contra el raymarch del mismo campo)
- La silueta difiere en 0,35–0,48 % de sus píxeles, todo en el borde.
- El número de piezas es el mismo.
- La malla sale más suave que el raymarch: no tiene la escalera de las normales por diferencias.

## Costo estimado en el Quest
El modelo está ajustado a lo **medido** con el metaball de Breath (L5 = 2,85–3,21 ms; L4 = 1,48–1,58 ms):
1,0 ms fijo + 2,0 ms × (trabajo de VS de la neurona / trabajo de VS de Breath). El trabajo de Breath se contó con el mismo proyector.

| actividad | 0,0 | 0,2 | 0,4–1,0 |
|---|---|---|---|
| trabajo de VS vs Breath | 1,06 | 0,70 | 0,61–0,62 |
| estimado | ~3,1 ms | ~2,4 ms | ~2,2 ms |

A actividad muy baja cuesta más porque todo queda apretado: más primitivas cerca de cada vértice. Es un estimado. El primer
estimado del metaball salió 8 veces corto, aunque este ya está anclado en mediciones del mismo algoritmo. Lo que no está medido:
el peso real de un segmento frente a una esfera, y el bucle con máscara en la GPU del Quest.

## Paso a Unreal (cuando haya turno de editor)
1. Generar la malla con las piezas, en un script de Python del editor o en Blender. Cada vértice lleva su número de pieza y su (t, ángulo) en UV.
2. Material opaco, unlit, con WPO:
   - el esqueleto se calcula en el material, como el primer bucle del Custom de Breath, a partir de `Activity` y `CurlPhase`;
   - el VS de arriba;
   - el PS mate.
3. Un BP que suavice `Activity` con un resorte de 1–2 s ("se mueve gradualmente") e integre `CurlPhase` (sin saltos de velocidad).
   La entrada es `EEGIn` / foco, con o sin sensor.
4. Un nivel de prueba aparte, lado a lado con la ameba actual. Después, un APK de medición, solo con orden.
