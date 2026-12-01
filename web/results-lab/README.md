# Results Lab: los resultados, en el Hall

Se abre con el servidor `alma-lab` en **http://localhost:8769/web/results-lab/**, en Chrome o Edge (WebGPU).

El pedido de Beltrán (25-11): *"En la parte final vamos a estar dentro del Hall y aparece el HUD en grande. En la parte central, donde iba el gráfico EEG, va un cuadro rico diseñado con los resultados de toda la data. A la derecha va nuestra ameba cargada con su contenedor y a la izquierda una cúpula, y dentro de esta cúpula está el dibujo 3D que hicimos en Surrounding. Habría que diseñar si es exactamente el mismo mesh o si tiene un rediseño, y quiero ver cómo se verían los distintos gráficos con la data de manera elegante. Todo pensando en la estética actual."*

**Los datos son de un visitante de muestra** (`data.js`). Sirven para diseñar: el lab nunca hace pasar la muestra por datos reales.

## Qué se ve
1. **El negro se abre** (después de la última carga) y estás **en el Hall**: la versión B (*Bowl*), con los valores de Beltrán, la base al centro y el polvo en el haz del óculo. Suena `VO_34a`: *"As you gently return… notice what has changed."*
2. **El HUD se arma frente a ti, en grande:** 2,6 m de ancho a 1,9 m de tus ojos, curvado hacia ti, con su armado aprobado (más lento por el tamaño, 1,6 s).
3. **A la derecha, tu alma cargada** en su cuna, con su contenedor. Las cinco cargas entran en los segmentos una tras otra y la ameba toma **los cinco colores, cada parte desde su segmento** (como en el final del repaso del Charge Lab). Respira suave.
4. **A la izquierda, la cúpula:** un vidrio sobre la cuna, y adentro **tu dibujo de Surrounding, en miniatura**, que se vuelve a dibujar en el orden en que lo hiciste y gira despacio. Una **perla** marca dónde estabas tú, en el centro de tu dibujo.
5. **En la ventana del centro, los resultados.** Suena `VO_34b`: *"Welcome back. This is what I could perceive of you: your breath… your heartbeat… your calm… your melody… and what you carry inside."*
   - En *"Welcome back"* aparece el título (*YOUR JOURNEY*, los minutos, las etapas).
   - **Cada parte se enciende con su palabra:** *breath* a los 3,70 s del audio, *heartbeat* a los 4,68, *calm* a los 5,92, *melody* a los 7,10. Los tiempos se midieron sobre la forma de onda.
   - Cuando se enciende la melodía, **suenan sus 8 notas** (D34: puntitos que suenan).
   - En *"…and what you carry inside"* (8,32) se encienden juntas el alma y la cúpula.
6. Después todo queda vivo: la cúpula gira y el alma respira. **Con el mouse:** pasar sobre una parte la resalta (en la obra sería el puntero del mando), un clic en la melodía la vuelve a tocar y un clic en la cúpula vuelve a dibujar el dibujo.

## Los diseños de los datos (arriba: *The data*)
Beltrán (25-11): *"Este HUD es grande, así que la pantalla se debiera leer bien. Los gráficos son temporales, así que deben ser horizontales."*

Todos van sobre la lámina clara del HUD (D36: el contenido se lee sobre claro), con la letra de la obra (Microgramma) para los títulos y los números, y los colores de cada etapa: el hondo para la tinta y el suave para los rellenos.
- **Five rows (por defecto).** **Una fila por etapa**, a todo el ancho, y **el tiempo corre de izquierda a derecha** en cada una:
  - a la izquierda, la marca de color de la etapa, su nombre y una línea que lo explica;
  - en el centro, su gráfico en el tiempo, que se dibuja de izquierda a derecha cuando suena su palabra;
  - a la derecha, **un número grande**.
  - Lo que muestra cada fila:
    - **Entering:** la respiración como un cuerpo que respira, una banda simétrica tan gruesa como el aliento. Cada ciclo es más ancho (más lento) y más lleno (más hondo).
    - **Recognizing:** el pulso que se asienta de 83 a 69, en su propio rango, para que se vea el descenso.
    - **Loving:** la calma de La corriente, con su umbral punteado.
    - **Attracting:** las últimas 8 notas del loop del hang, sobre los 9 tonos del instrumento.
    - **Surrounding:** **el dibujo en el tiempo**: cada trazo es una barra desde que empezó hasta que terminó, a la altura a la que se dibujó y en su tinta.
  - Letra grande: nombres de 34 px, números de 74 px (el lienzo mide 2048 px).
- **One line.** Los 15 minutos como **una partitura**: una sola línea de izquierda a derecha que cambia de carácter en cada etapa, con el nombre y el número debajo.
- **Five chapters.** Una columna por etapa, con su gráfico chico y su número.
- *(Five rings, los glifos circulares, quedaron fuera el 25-11: no son temporales. El código sigue en `panel.js`.)*

## Los tres diseños del dibujo en la cúpula (arriba: *The drawing in the dome*)
La pregunta de Beltrán: ¿es la misma malla o tiene un rediseño? Las tres salen **de los mismos trazos** (sus puntos, su color, su ancho y el orden en que se dibujaron):
- **A · As drawn:** **la misma malla**, las cintas planas del pincel, en su tinta, sin luz, a escala. Es lo más fiel: *"esto es lo que hiciste"*.
- **B · Light:** un rediseño. Los trazos son **hilos de luz** dentro de un **globo de noche**: un pozo oscuro en el HUD blanco, con poca luz bien puesta, a lo Turrell. Es lo que más se lee de lejos y lo más distinto del resto del HUD.
- **C · Sculpture:** un rediseño. Los trazos son **tubos mates de piedra** teñidos por su tinta, con la misma luz fija del HUD: un objeto de museo bajo vidrio, de la familia de las piezas nuevas.
- En los tres: el vidrio (borde, un brillo y una veta, casi sin cuerpo), el redibujado con una punta de luz, el giro lento y la perla de *"donde estabas"*.

## Perillas
Las principales están arriba, en *The data* y *The drawing in the dome*. El panel de la derecha tiene:
- **The results:** el diseño, cuánta lámina hay detrás, los bordes de la ventana para diseñar dentro de los arcos, si cada parte espera su palabra y cuánto tarda en dibujarse.
- **The dome:** el diseño, el tamaño y la altura del vidrio, cuánto llena el dibujo, el giro, el redibujado, los anchos, la noche, la tinta de la piedra, la perla, la punta y el vidrio.
- **The soul:** sus cinco colores o el de Surrounding, cuánto vive, y si se enciende en *"what you carry inside"*.
- **Where things are:** la distancia, el ancho y la altura del HUD, su curva, tus ojos (sentado 1,2 m), la base y el campo visual.
- **The moment:** cuándo se abre el negro, cuándo se arma el HUD, cuándo llega la cúpula, las dos voces y los volúmenes.

**Teclas:** Espacio reproduce · R desde el inicio · E el final · arrastrar mira alrededor.

**Vistas:** *Your eyes* · *The results, close* · *The dome* · *Your soul* · *Behind you*.

## De dónde sale cada pieza
- **Hall:** `web/hall-lab` (`hall.js` lo dibuja sin cambiar nada: `room.js`, `base.js`, sus shaders y los valores B guardados en este navegador).
- **HUD, contenedor y ameba:** `web/hud-lab` (`hud_B`, preset de Beltrán del 23-11) y el shader del Charge Lab (`web/charge-lab/shaders.js`), con los valores del Charge Lab guardados en este navegador.
- **Lo nuevo:**
  - `panel.js`: los tres diseños de los datos, en Canvas 2D;
  - `dome.js` y `shaders.js`: la cúpula, el dibujo y el negro;
  - `data.js`: el visitante de muestra y el dibujo de muestra (los cuatro colores de la paleta *terrazas*).
- **Voces:** `VO_34a` y `VO_34b` de la Obra, sin proceso. El hang es síntesis, solo para oír la melodía acá: en Unreal suena `BP_Harp_SC`.

## Para Unreal (cuando Beltrán lo decida)
- **El cuadro:** es lo que ya hace `BP_JourneyContent_SC`: un Canvas que se dibuja en un render target **una vez**, y unas pocas veces más mientras aparece.
  - Va sobre la **lámina del HUD3**, cuya UV0 ya es la ventana de 0 a 1 (`ParaImportar/HUD3`). La textura entra derecha.
  - En la obra, la lámina es translúcida al 0,32. Para los resultados necesita una opacidad propia (*sheetA*, 0,9).
  - 🔴 El render target, **sin mips** como hoy (gotcha 546), o con mips generados: a 1,9 m se lee chico.
  - Las ventanas tienen los lados cóncavos (arcos con centro en ±9,387 cm y radio 3,892 cm): el contenido va dentro (`WIN` y `edge()` en `panel.js`).
- **El HUD en grande:** es el mismo SK_HUD3_SC a escala ×10,2 (2,6 m), puesto en el mundo y no pegado a la cabeza, con su armado.
- **La cúpula:** una malla de vidrio, que es un casquete (`buildCap`), con un material unlit translúcido de un pase (borde, brillo y veta horneados en su propio espacio).
- **El dibujo:**
  - **A** necesita la malla de los trazos de Surrounding escalada dentro de la cúpula: se puede copiar la malla procedural del dibujo, o reconstruirla desde los puntos de cada trazo.
  - **B** y **C** necesitan los puntos de cada trazo. B es una cinta que mira a la cámara (un material en el VS, o Niagara Ribbons) y C es un tubo de 8 lados.
  - En los tres, el redibujado es un número por vértice (*cuándo se dibujó*) contra un parámetro del material.
- **Costo en el lab (PC, 1920×1080, MSAA ×4):** unos 4,5 ms por cuadro con todo. Mientras el cuadro aparece sube a unos 13 ms, porque el lab redibuja el Canvas y sus mips en cada cuadro. En el Quest conviene dibujar el RT en pocos pasos (uno por palabra) y revelar con el material.
