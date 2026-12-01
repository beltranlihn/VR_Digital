---
name: hang-lab-botones-alma
description: "24-11: version A PACKAGED in ParaImportar/Hang2 with its entrance animation · 2026-11-23 (sigue la A; la B fue rechazada): rediseño del hang en web/hang-lab (WebGPU): piedra 'en capas' tipo canto rodado + 9 botones de piel de Alma (casquetes en nidos) que reaccionan a su nota como Alma a su voz; propuesta en prueba, falta el veredicto de Beltrán"
metadata:
  type: project
---
**Pedido de Beltrán (23-11):**
- Rediseñar el hang manteniendo la forma que ya existe.
- Los botones de hoy son "muy literales". Cada botón tiene que ser un pedazo de esfera, medio ameboso, que reaccione como Alma.
- "No tan nave espacial": un objeto de diseño, fácil de tocar.

**Hecho:** `web/hang-lab/`, en el servidor `alma-lab` (8769), en `/web/hang-lab/`. Todo está en el README.
- **La piedra:** misma cúpula, más un borde redondo grande. La junta oscura está BAJA en el cuenco, no en la línea más ancha: ahí estaba lo que lo hacía parecer platillo. La espalda celeste va retirada.
- **Los botones:** casquetes de esfera en nidos con una junta oscura fina. El borde queda quieto (parche de tambor) y solo se mueve la corona.
- **La reacción** usa la envolvente de la nota:
  - el ruido despierta;
  - la corona se hincha;
  - un temblor afinado a la altura;
  - anillos desde el dedo;
  - resorte y hoyuelo;
  - una luz interior del COLOR DE LA NOTA;
  - las octavas y quintas responden.
- El sonido es síntesis propia.

**2.º pedido (23-11): "la estructura base debe ser más cul, armada por piezas, con divisiones; armaste un simple óvalo".**
- Ahora la piedra va por piezas: plato central elevado (ding) + anillo de 8 pétalos (una pieza por nota, juntas en giro de diafragma de 11°) + aro exterior un escalón más abajo + espalda celeste.
- Juntas = ranura fina + línea oscura desde la distancia por vértice, que en Unreal sería un canal UV.
- Regla: un objeto de la familia NUNCA es un sólido liso; se lee armado por piezas con juntas y niveles.

**3.er pedido (23-11): "mirado de perfil es feo; fíjate en el Neotone (cantos más pronunciados)".**
- Neotone One/Mutant = el handpan digital de madera de la foto original del hang.
- Su perfil es una lente: dos cascos poco profundos que se juntan en un canto nítido con una banda fina.
- Hecho: cúpula + canto de radio 0,6 + banda vertical de 1,4 + junta + casco inferior celeste de 5,5 de alto y retirado. Los botones se cortan planos dentro del nido.
- Lección: el borde redondo gordo sobre un cuenco hondo se lee como un puf. Los objetos de la familia llevan cantos definidos.

**4.º pedido (23-11): otra versión para comparar en el mismo navegador.** "Todo unificado, no una esfera dentro de una estructura, sino un mesh continuo con divisiones; que si toco, la deformación se extienda más allá del botón."
- Hecho: selector A · Nests / B · One skin.
- B = una sola superficie: domos de la misma piel con una ranura de división.
- Al tocar en B, los anillos de luz del color de la nota recorren toda la cara hasta el canto, y el temblor se extiende ~2,6 radios.
- Lo corrigió: "no entendiste; el one skin es como si fuera un solo mesh con animaciones audiorreactivas; si toco dos, se mezclan entre sí".
  - B rehecha: TODO el hang es piel de Alma, con divisiones grabadas.
  - Cada nota es un campo de energía; los campos se suman y saturan, así que se funden, y los colores se mezclan.
  - La piel escucha el audio real (nivel, graves, agudos).
- Veredicto sobre la B: "se ve feo; sigamos mejorando la versión 1". La A es la línea; la B queda en el lab solo para comparar.
- **A refinada (23-11):**
  - botones casi al ras (domo 0,13 del ancho);
  - juntas finas (0,035 cm) que se apagan en ángulo rasante;
  - el aro exterior absorbido por los pétalos;
  - botones más pálidos en reposo, que toman color al sonar;
  - cinta de luz en la junta de cada botón, con el color de la nota.
  - El movimiento de la piel se mide en cm (no en radios de esfera), y la piel en reposo está más calma.
- Migración del localStorage: un valor guardado igual al default VIEJO se reemplaza por el nuevo (`OLD_DEFAULTS`), así sus ajustes no pisan los nuevos defaults.

**Lecciones:**
- Visto desde arriba, el botón está casi todo en el tono claro de Alma. Una luz interior celeste casi no se notaba; lo que se lee es el color de la nota.
- Anillos angostos (0,11 rad).
- El panel del navegador oculto estrangula el rAF; para revisar está `__hang.pause()`/`advance()`. Hay que soltarlo con `pause(false)`, porque Beltrán estaba tocando al mismo tiempo.

**24-11: version A packaged** — after his "diseñale una buena animación de entrada y lo dejas listo para Unreal".
- The entrance grows from zero: rim → petals closing like an iris → ding plate → the back closes underneath → the buttons bloom from their nests, each sounding its note.
- Package: `ParaImportar/Hang2` (cm). Tracker: `.claude/skills/blender-3d/assets/hang2.md`.

**Pendiente (antes del 24-11):**
- Su veredicto.
- Después, Blender (piedra + casquetes desde el Export) y el material de la familia de Alma con Custom Primitive Data. Al Director, SOLO cuando él diga.

Relacionado: [[alma-lab-webgpu]], [[direccion-de-arte-objetos-2026-11-21]], [[estado-2026-11-04-attracting-hang]].
