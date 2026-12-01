# Charge Lab: la carga, etapa por etapa

Se abre con el servidor `alma-lab` en **http://localhost:8769/web/charge-lab/**. También sirve cualquier servidor que sirva la raíz del repo, como `neurona-lab` en el 8771. Hay que usar Chrome o Edge (WebGPU).

## Dos escenas (arriba a la izquierda)
- **1 · The scan + the five stages (Hall):** primero el escaneo de las manos, que hace aparecer el HUD; después Alma explica qué se hará en cada etapa. Dura unos 50 s (16 s de escaneo).
- **2 · The charges:** las cinco cargas, cada una con el fondo de su color, el repaso y el final con partículas.

## Escena 1 · Primero, el escaneo (la plataforma de las manos)
La narrativa nueva (Beltrán, 24-11) reemplaza "tomar el sensor → sale el HUD → la ameba → el anillo → la explicación":
1. **Se arma la plataforma** frente a ti, a la altura de las manos (40 cm delante y 42 cm bajo los ojos): es la del Scan Lab, aprobada (preset c), con su armado por mitades. Miras hacia abajo, hacia ella.
2. **Alma te invita:** *"Before we begin, rest both hands on the platform in front of you."*
3. **Tus manos bajan**, translúcidas como las de la Obra, y se apoyan sobre sus siluetas. El plano se hunde con su resorte y se enciende.
4. **Escanea** como en el Scan Lab: la barra pasa dos veces, salen aros de luz y, al terminar, un destello, un acorde y dos aros.
5. **El escaneo termina entero** y sacas las manos: la luz se desvanece y **la plataforma se desarma** mientras la sigues mirando.
6. **Recién cuando se fue**, levantas la vista y **una línea de luz recorre tu visor** de abajo hacia arriba, con un brillo suave en el borde del lente. **El HUD nace cuando la luz pasa sobre él.** Este efecto se ve solo en la vista *Your eyes*.
7. **Alma:** *"You've been scanned... Now this place knows you."*
8. **Aparece tu alma** al frente, suave, y sigue todo lo de abajo.

- **Las dos voces son borradores** (`audio/VO_SCAN_A.wav`, `VO_SCAN_B.wav`). Están hechas con la voz y la receta de siempre de Alma (Soul Charger Woman, multilingual v2, velocidad 0,925), directo de ElevenLabs y sin proceso. Los textos y los tiempos de cada palabra están en `audio/vo_scan.json`. Para cambiar un texto: se edita en `audio/gen_vo_scan.py` y se corre `python web/charge-lab/audio/gen_vo_scan.py VO_SCAN_B` (solo esa).
- **La plataforma no está copiada:** `scan.js` importa la malla, el material y los valores de `web/scan-lab/`, así que si allá cambia algo, acá cambia igual. Lo que corre con el reloj del lab (armado, escaneo, aros, hundimiento, sonidos de síntesis) es su misma lógica, escrita como función del tiempo.
- **Perillas** (grupo *Scene 1 · First, the scan*): con o sin escaneo, dónde está la plataforma, manos visibles, cuánto tardan, cuánto miras hacia abajo, cuándo y cuánto dura la luz del visor, el volumen de la plataforma.

## Escena 1 · Las cinco etapas (en el Hall)
- **Tu alma.** Primero aparece **la ameba sola**, blanca, en grande frente a ti (a 1,9 m), con un halo suave (1,2 s, `introSoulIn`). Suena `VO_05`: *"This is your soul. It will grow with you through five different stages."*
- **El contenedor viene del HUD.** El HUD nace en el escaneo **con su contenedor** en la cuna derecha. **Mientras Alma dice *"five different stages"*** (3,3 s después del inicio de su frase, `introUndockAt`; *"five"* empieza a los 3,34 s), el contenedor **se suelta del HUD**: sube un poco hacia ti y se hincha (0,35 s). Después se va con un pop, su anillo de luz y el sonido de salida, y deja la cuna vacía. Enseguida **se forma alrededor de tu alma**, en grande frente a ti (110 cm), con el armado aprobado: 1,8 s, más lento que en el HUD (`introAsmTime`). Termina justo después de *"stages"*. La primera etapa espera a que esté formado.
  - Si el HUD todavía no está en ese momento (sin el escaneo y sin *The HUD is already there from the start*), el contenedor se forma como antes: cuando Alma está terminando de decir *"stages"*, 0,7 s antes del final de su frase (`introAsmLead`).
- **Cada etapa.** Suena su voz (`VO_06b`…`VO_06f`, la mezcla final). El contenedor **está quieto** (sin vibración; la perilla *The container trembles while they tell each stage* queda en 0) y **aparece el título de la etapa alrededor del contenedor**, curvado sobre un anillo pegado a él, junto a su segmento. **Su barrita se carga durante la voz y la ameba se tiñe de ese color desde ese segmento**, con la reacción de una carga, como si se estuviera cargando.
  - **Un solo continuo de la primera etapa a la última.** La forma no se reinicia al pasar de una etapa a otra: la ameba reacciona entera y pareja, y su luz interior no espera a que entre el color nuevo. El color que se va sigue calmándose a su ritmo mientras entra el siguiente desde su segmento: no cae de golpe a su versión en reposo.
- **Los títulos.** Usan la letra de la obra: **Microgramma**, la del título SOUL CHARGER, con la rampa de colores de la etapa que fluye a lo largo de la palabra y el barrido líquido al entrar y al salir.
  - Todos se leen derechos: los de abajo van de izquierda a derecha, con la parte de arriba de las letras hacia el centro.
  - Todos tienen la misma altura, que se ajusta sola al anillo (a 1,2 veces el radio del contenedor) para que ninguno pise al vecino (hoy 4,6 cm).
  - La fuente la toma del sistema. Si falta, abajo lo avisa y usa otra parecida.
- **El cierre.** Suena `VO_06g` (*"Each stage will charge one part of your soul."*). Los títulos se van, los segmentos se apagan y la ameba vuelve al blanco (todavía no se cargó nada). **El HUD ya está**, con su cuna derecha vacía desde que el contenedor salió, esperando que vuelva. Nació en el escaneo; sin el escaneo, está desde el inicio (*The HUD is already there from the start*) o nace mientras se van los títulos. La ameba **se queda blanca y quieta medio segundo** (`introWhiteHold`); después **el contenedor y la ameba tiemblan juntos**, se hinchan y **se teletransportan** al HUD como al final de una carga: pop con su anillo de luz (azul pálido, más suave: uno blanco era una mancha sobre el blanco del Hall) y renacen en la cuna con rebote. Ahí se va a dar el pase para seguir.

## Escena 2 · Las cargas: qué se ve
Todo depende de un solo reloj, así que la barra de abajo permite ir a cualquier momento. El recorrido entero dura unos 103 s:
1. **El HUD nace** en el blanco del Hall.
2. **El fondo pasa del blanco al color de Entering**, mientras se ve su nombre. La protoameba está **blanca, con sombreado gris**, en la cuna derecha del HUD. En la izquierda está el alma de la etapa, en tonos cálidos.
3. **La carga de cada etapa** (por defecto, **teletransporte**, como hoy en la Obra):
   - **aviso:** el contenedor del HUD y su ameba **tiemblan cada vez más** (como hoy: 0,3 cm en el HUD). La ameba se encoge un poco y se hincha ×1,25 (`ProtoHover`);
   - **¡pop!** el contenedor del HUD (cuna, aro y segmentos) **se va con su ameba**: un anillo de luz se cierra sobre ellos y termina en una chispa suave. En el HUD queda solo el nido (`SBubbleHoverOut`);
   - **nace grande al frente**, de 0,55 a 1 con rebote y girando mientras frena: un brillo en el centro y el anillo de luz que se abre hacia afuera (`SBubbleHoverOn`);
   - **carga** con el sonido real (`Charge1`):
     - el segmento de la etapa se llena, en el contenedor y en el HUD;
     - **el contenedor vibra fuerte y parejo** todo el tiempo que está en grande al frente, desde que nace hasta que se va, sin depender del audio (8 mm por defecto). **La ameba no vibra: reacciona**, intensa y pareja todo el tiempo que está al frente. Empieza en el mismo instante en que nace ahí y el contenedor empieza a vibrar. **No sube ni baja con el sonido**: tiene la forma de la reacción de voz de Alma, pero con un nivel fijo, y los anillos le recorren la piel a ritmo parejo (1,6 por segundo). Reacciona entera; donde ya entró el color, un poco más. De vuelta en el HUD se calma;
     - el color de la etapa **entra en la ameba desde el lado de su segmento**;
     - **a medida que se tiñe, la ameba reacciona al sonido como Alma cuando habla** (la reacción de voz de su propuesta A · Membrane, **bastante más fuerte** que la de TestAlma): cada "sílaba" del sonido es un anillo que recorre la piel, la envolvente la hincha hacia ti, los agudos le dan un temblor fino, su cuerpo va más rápido, y el color y el borde se encienden con la voz. Solo reacciona la parte ya teñida, y sobre todo la cara que mira hacia ti: la de atrás descansa en la cuna y nunca la atraviesa;
   - **queda encendida** unos segundos;
   - **aviso de vuelta:** el contenedor grande tiembla (como hoy: 1,2 cm), se encoge y se hincha; el anillo de luz se cierra sobre él. **¡Pop!**, y el contenedor y la ameba renacen juntos en el HUD con rebote y su halo (`SBubbleHoverOn`, `ProtoSelect`). El golpe fuerte de `Charge1` (a los 6,9 s) cae justo cuando se va, como en la Obra;
   - conserva el color de la etapa, más calmo, hasta la carga siguiente.
   - La opción **Glide** es la propuesta anterior: el contenedor se levanta de la cuna y vuela.
4. **Después de la última carga (Surrounding), el repaso:** *"felicitaciones, cargaste todas, te las vuelvo a mostrar rápido"*:
   - los segmentos se vacían;
   - las cinco cargas vuelven, una cada 1,15 s, con una reacción más intensa (×1,35);
   - en cada una, el segmento se llena, la ameba toma el color de esa etapa y el contenedor da una vuelta y **frena con el segmento de esa etapa arriba**, con un anillo de luz de su color y un `ProtoSelect` suave en cada parada;
   - **la ameba vibra con el contenedor de principio a fin** y su reacción es continua: nunca vuelve a la calma entre un color y otro;
5. **Entre una etapa y la siguiente, el fondo pasa de un color al otro** (3,5 s, `gradeT`), mientras se ve el nombre de la etapa que empieza.
6. **El final** (Beltrán 24-11): al terminar el repaso, la ameba y su contenedor **tiemblan cada vez más** (0,8 s), se encogen un poco y se hinchan ×1,25, como antes de un teletransporte (`ProtoHover`). Después, **¡plop!**: desaparecen en una décima de segundo (`SBubbleHoverOut`) y quedan las partículas:
   - **en el plop sale un polvo fino de golpe**, que es el estallido;
   - **después salen hebras**, como zarcillos que se despliegan desde donde estaba la ameba y se curvan al crecer: un diente de león que se deshace, tinta en el agua. Cada hebra sale en su momento, en el medio segundo que sigue, no todas a la vez;
   - **los colores:** la mayoría tiene el color de la ameba al final (el de Surrounding); algunas hebras llevan **los colores de las cinco cargas**; las del contenedor son blancas pálidas;
   - **se alejan y se desvanecen despacio** (6 s), y las hebras se van abriendo hasta deshacerse;
   - **mientras tanto, el verde del fondo se va a negro** (6,5 s) y todo termina junto, en negro;
   - el HUD se desarma al principio del estallido.
   - Las perillas están en *The end: it trembles, plop, and particles*: cuánto tiembla antes, cuánto dura el plop, cuántas partículas, cuánto vuelan, cuánto se curvan, tamaño, duración, brillo y cuánto tarda el negro.

Los tiempos y lugares salen de la Obra:
- **Coreografía:** la de `RunCharge`: aviso de 0,8 s, carga a los 2,47 s, cargas de 4 y 6 s, quietud de 2 s.
- **HUD:** a 34,9 cm delante y 15,5 cm debajo de los ojos, con `HudScale` 0,44 y `HudCurve` 56.
- **Punto de carga:** unos 2,4 m al frente.

## El halo
Es luz en el aire, de la familia del portal: un anillo fino y un brillo suave, en el color que tiene la ameba en ese momento (blanco antes de la primera carga). Aclara lo que tiene detrás hacia su color y nunca deja un borde oscuro. En Unreal es un plano mirando a la cámara con un material traslúcido de un pase (`fs_halo`); el BP le pasa 4 números por cuadro.

## El fondo
Beltrán (24-11): *"No armes un environment para mostrarme los lugares de las animaciones. Simplemente pon un fondo neutro del color y que gradúe de un color a otro para pasar de etapa."*
- **No hay mundo ni velo.** El fondo es un degradé liso del color de la etapa: el tono suave a la altura de los ojos, más hondo y más oscuro hacia arriba y hacia abajo. Se aclara u oscurece con *The background: dark ← → light*.
- **Entre etapas, el fondo pasa de un color al otro** (`gradeT`), y se ve el nombre de la etapa que empieza (en el lab es un texto provisorio).
- **Al final, el último color se va a negro** mientras se van las partículas.
- Los entornos reales están en Unreal: esto es solo un fondo para ver las animaciones.

## Origen de cada pieza
- **HUD y contenedor:** `web/hud-lab` (mallas `hud_B`, `cont_B`; material aprobado; valores `presets/Beltran_2026-11-23.json`).
- **Ameba:** el sombreado de Alma (`alma-lab`, `matte.js`). Lo nuevo está en `shaders.js` (`fs_alma`):
  - la paleta blanca;
  - la paleta de cada etapa (lo que conserva ↔ lo que muestra mientras carga), derivada de sus dos colores (los del HUD);
  - el color que entra desde su segmento;
  - el brillo con el sonido.
- **Sonidos:** los de la Obra, sin proceso:
  - `VR_Test/Plugins/SC_Base/Content/Audio/Charge1.wav` y `ChargeFinal.wav`;
  - `Recursos/Music/Export/FX/ProtoHover`, `SBubbleHoverOut`, `SBubbleHoverOn` y `ProtoSelect`.
- **Reacción al sonido:** es el mismo análisis que hace Alma con su voz (`alma-lab/audio.js`), corrido una vez sobre el sonido de carga, así la reacción sigue sincronizada aunque se mueva la barra:
  - la envolvente usa la curva del BP, 1−e^(−g·√rms), con ataque de 0,05 s y salida de 0,28 s;
  - los agudos van de 2 a 8 kHz;
  - las "sílabas" se detectan cuando un seguidor rápido sube por encima de uno lento.
  - El cuerpo (`voiceAt` en `shaders.js`) es la propuesta A de Alma, con el origen de los anillos redondeado: `acos` tiene una punta y dejaba un piquito.

## Teclas
**Espacio** reproduce o pausa · **1-5** van a la carga de esa etapa · **R** vuelve al inicio · arrastrar mira alrededor.

Vistas:
- *Your eyes*: la del visor;
- *Side*: de costado;
- *Behind you*: desde atrás;
- *The HUD, close*: el HUD de cerca.

## Para Unreal (cuando Beltrán lo decida)
- **La ameba:** su material (el de Alma con su reacción de voz) necesita además lo siguiente:
  - dos paletas, `From` y `To` (7 colores cada una);
  - `Fill`, `Vivid` y `FloodDir` (la dirección del segmento en el espacio del contenedor);
  - `Glow`, `Amp` y `ShapeClock`, que el BP escribe por cuadro;
  - la envolvente de `Charge1`/`ChargeFinal`, que puede ser una curva (`CurveFloat`) horneada desde el mismo análisis.
- **Las partículas del final:** cada una es una función del tiempo desde el estallido (`vs_part` en `shaders.js`): no hay simulación. En Unreal puede ser un Niagara con la misma receta (hebras que se curvan, polvo, colores de las cargas) o un material de partículas por GPU.
- **El vuelo:** es una curva Bézier entre la cuna del HUD y el punto de carga. El tamaño **en la vista** cambia en escala logarítmica, y la escala real sigue a la distancia (`flight()` en `main.js`).
