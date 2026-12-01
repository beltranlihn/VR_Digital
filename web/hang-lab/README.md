# Hang Lab: el hang con botones de piel de Alma

Laboratorio WebGPU del hang rediseñado, hermano de `web/alma-lab/` y `web/proto-lab/`. Se abre en
`http://localhost:8769/web/hang-lab/` (servidor `alma-lab` del `.claude/launch.json`), en Chrome o Edge.

## El pedido (Beltrán, 2026-11-23)
- La forma del hang que ya existe le gusta. Los botones de hoy (bolsillos hundidos con ranura de luz) son muy literales.
- Cada botón tiene que ser un pedazo de esfera, medio ameboso, que al tocarlo reaccione como Alma.
- Que no parezca una nave espacial: un objeto de diseño, lindo y fácil de tocar.

## El diseño
- **La piedra**, en el lenguaje "piedra en capas" de la familia (sensor, paleta, contenedor):
  - la misma cúpula del hang de hoy (esfera R 55,2 cm, Ø 52 cm);
  - cara y canto blancos mate;
  - la espalda celeste pálida, retirada.
- **Perfil tipo Neotone** (3.er pedido del 23-11: "mirado de perfil es feo; fíjate en el Neotone, que tiene bordes con cantos más pronunciados").
  - Es una lente: la cúpula arriba, un canto definido de radio chico (0,6 cm), una banda vertical blanca fina (1,4 cm), la junta al pie de la banda y el casco de abajo celeste, poco profundo (5,5 cm) y retirado.
  - Ya no es un borde redondo gordo sobre un cuenco hondo.
  - Los botones se cortan planos a 1,6 cm bajo la piedra para no asomar por debajo.
- **Armado por piezas** (2.º pedido del 23-11: "la estructura base debe ser más cul, armada por piezas, con divisiones; armaste un simple óvalo"):
  - un plato central elevado (el del ding);
  - un anillo de 8 pétalos, una pieza por nota, con juntas que giran como un diafragma;
  - el aro exterior, un escalón más abajo, que baja por el borde hasta la junta del cuenco;
  - la espalda celeste.
  Cada cambio de nivel tiene su escalón redondeado. Las juntas son ranuras finas y una línea oscura dibujada desde la distancia a la junta, como se haría en Unreal con un canal UV. Cada pieza tiene un blanco apenas distinto. Todo se ajusta en "The stone: pieces and shape".
- **Los botones son piel de Alma**, del mismo modelo mate (`matte.js`) y con la paleta del preset TestAlma.
  - Cada uno es un casquete de esfera metido en un nido de la piedra. El nido es un agujero un poco más grande que la esfera, con labio redondo.
  - Así cada botón queda rodeado por una junta oscura fina y nada corta a nada.
  - Hay 8 alrededor y el ding al centro, en zigzag como un hang de verdad: la nota más grave queda más cerca de ti y los graves son más grandes.
- **En reposo están vivos:** respiran despacio con el ruido de Alma (seis ondas planas).
- **Al tocarlos reaccionan como Alma a su voz**, con la envolvente de la nota:
  - el ruido despierta y se acelera;
  - la corona se hincha;
  - aparece un temblor fino afinado a la altura de la nota (los agudos tiemblan más fino y más rápido);
  - salen anillos desde el punto exacto del dedo, con un eco;
  - el botón cede bajo el dedo con un resorte y deja un hoyuelo;
  - la nota lo ilumina desde adentro con el color de la nota;
  - **el borde lo sostiene la piedra, como un parche de tambor**: solo se mueve la corona, así nunca atraviesa el nido.
- **Simpatía:** al tocar una nota, sus octavas y quintas tiemblan un poco, como en un handpan real.
- **Sonido:** síntesis propia, sin samples. Cada nota suma la fundamental, la octava y la quinta compuesta (la afinación de un handpan), un batido lento, el ruido del toque y una sala generada. Hay 4 escalas.

## Dos versiones para comparar (selector arriba: A · Nests / B · One skin)
- **A · Nests:** cada botón es una pieza aparte de esfera de piel de Alma, metida en un nido de la piedra. Solo se mueve el botón.
- **B · One skin** (corregida el 23-11: "el one skin es como si fuera un solo mesh con animaciones audiorreactivas; si toco dos, se mezclan entre sí"):
  - Todo el hang es UNA malla de piel de Alma, con las divisiones grabadas (piezas, ranura alrededor de cada botón y junta del canto). Ya no hay piedra blanca.
  - Cada nota es un campo de energía alrededor del dedo: florece y se apaga con la nota.
  - Los campos se SUMAN y saturan (`1 − e^(−F)`). Por eso dos toques se funden en una sola hinchazón, sus temblores interfieren, sus anillos se cruzan y sus colores se mezclan donde se encuentran.
  - Además, la piel ESCUCHA el sonido real (un AnalyserNode sobre la salida), como Alma escucha su voz:
    - el nivel despierta el ruido;
    - los graves la hinchan;
    - los agudos la hacen temblar.
  - El canto la sostiene quieta.
  - Está en `defSkin`/`fs_skin` de `shaders.js`. En Unreal es un solo material con WPO sobre una sola malla. Los campos son de 12 notas, pasadas como parámetros; el sonido, 3 escalares (nivel, graves y agudos) desde el envelope follower o los Audio Analyzers.
- Con `?v=A` o `?v=B` en la URL se abre directo en una de las dos.

## Uso
- **Tocar:** clic en un botón (Mayús = suave) o las teclas 1-9.
- **Melodía sola:** Espacio.
- **Mirar:** arrastrar. **Zoom:** rueda. **Vistas:** Player, 3/4, Side y Top (tecla V).
- **Perillas:** en el panel de la derecha, con presets y Export (.json).
  - El json trae cada botón con su centro, eje, radio de esfera, profundidad y nido en cm, listo para Blender.
- **Para revisar cuadros cuando la página está estrangulada** (pestaña oculta):
  - `__hang.pause()` detiene el reloj;
  - `__hang.advance(seg)` lo avanza y dibuja;
  - `__hang.pause(false)` lo suelta.


## La entrada (2026-11-24): crece desde cero
Pedido de Beltrán: *"diseñale una buena animación de entrada y lo dejas listo también para cargar en el Unreal"*. Se prueba con el botón **Appear / Leave** del dock.

1. **El aro** crece y sube a su lugar (0–0,6 s).
2. **Los 8 pétalos** llegan uno tras otro y se cierran girando alrededor del eje, como un diafragma (0,15–1,24 s).
3. **El plato del ding** baja (0,75–1,3 s).
4. **La espalda** se cierra por debajo (0,9–1,5 s). Va al final porque, si aparecía primero, se veía un disco oscuro desde arriba.
5. **Los botones** brotan de sus nidos en el orden de sus notas (1,3–2,93 s), y cada uno suena su nota suave.

- **Los nidos solo se oscurecen cuando su botón está.** Antes son un hueco blanco: si no, se veían 9 agujeros negros.
- **En `vs_stone`**, cada pieza se mueve por su id: `apr` es el avance de cada pieza y `aprG`, los pivotes. Ojo: `asm` es palabra reservada de WGSL.
- **En `main.js`:**
  - `splitPieces` da vértices propios a los triángulos que cruzan dos piezas;
  - `ASMT` es la línea de tiempo.

**Paquete para Unreal:** `ParaImportar/Hang2`, generado con `__hang.exportPackage()` → `gen_hang2.py`. Su LEEME tiene el contrato.

## Paso a Unreal (cuando Beltrán lo apruebe)
1. **La piedra en Blender**, con el perfil de `body.js` (cúpula, borde, cuenco, junta, espalda retirada) y los nidos.
   - Malla baja con las juntas por UV, como el contenedor.
   - Los centros y ejes de los botones salen del Export.
2. **Un botón = una malla de casquete** (la parte de esfera que asoma, más un poco hacia adentro), con su origen en el centro de la esfera y +Z en el eje.
3. **Un material de la familia de Alma** (`M_AlmaLab_SC` como base): opaco, unlit y mate.
   - `shapeAt` de `shaders.js` va al WPO y la normal se calcula con 2 vecinos.
   - Por botón, en Custom Primitive Data: la envolvente de la nota, la altura (pitch), el apriete, el punto del toque y las edades de 2 a 3 anillos.
   - El BP (`BP_Harp_SC`) escribe esos valores cuando suena la nota. Todo lo demás vive en el material.
