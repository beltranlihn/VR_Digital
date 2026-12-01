---
name: instalacion-feria-medio-domo
description: "Instalación física de Soul Charger para ferias (2026-10-02): medio domo de madera para 2 personas, estilo Chromasonic, modular por anillos de costillas paralelas; propuesta v2 enviada como esquema, sin modelo 3D aún"
metadata:
  node_type: memory
  type: project
  originSessionId: 85905f8b-6479-4cc5-a21d-c5a8d9724993
  modified: 2026-10-02T14:30:51.528Z
---

Encargo de Beltrán (2026-10-02, sesión "Modelado 3D instalación Soul Charger"): una instalación chica para mostrar Soul Charger en una feria. Es un medio domo con dos sillones wellness y un tótem central con pantalla circular (TV vertical detrás de un marco con un círculo) que muestra resultados en tiempo real. Interior iluminado en azul pastel. Ancho máximo de 3 a 4 m. Tiene que construirse en madera, ser modular y desmontable, y salir **barato y realista** de fabricar, porque se le manda a la gente de la feria.

**Propuesta v2 (la aceptada para seguir):**
- Cuarto de esfera de R 1,70 m sobre un zócalo de 0,45 m: 3,40 m de ancho interior y 3,80 m con el arco portal; 2,15 m de alto interior y 2,35 m exterior; 1,65 m de fondo.
- Tarima de 3,80 × 2,30 m.
- **5 anillos de costillas paralelas al frente**, uno cada 15° de arco (z = 0 / 0,44 / 0,85 / 1,20 / 1,47 / 1,64), más una tapa trasera plana. Cada anillo va partido en 2 mitades (≤ 17 kg).
- Cada medio anillo lleva:
  - 2 costillas CNC de 18 mm (cuarto de anillo con pata, 15 cm de ancho);
  - 6 aletas radiales;
  - piel interior de contrachapado o MDF flexible de 3 mm, que es una banda cónica: se corta plana y se curva al montarla.
- Las juntas entre anillos son las líneas de sombra del interior.
- La v1 "por gajos" con 9 bandas distintas por gajo quedó **descartada** por cara y difícil.

**Why:** Beltrán pidió explícitamente un sistema tipo Chromasonic (costillas de madera a la vista por fuera) y algo barato de armar para mandar a la feria.

**Visor 3D web (Three.js, paramétrico):** https://claude.ai/artifact/WAkHGUxDRouoWY6nDcjGmz
- Tiene perillas de forma y de armado (separar anillos, abrir mitades), color de la luz, terminación y una tabla de despiece con las planchas estimadas.
- La fuente estaba en el scratchpad de la sesión. Para retomarlo hay que leer el artifact con `action: "read"`.

**v2 del visor (10-02, medidas aprobadas por Beltrán):**
- Costilla de 10 cm y zócalo de 0,50 m.
- Sin personas ni halo.
- Luz: cinta LED escondida detrás de un listón bajo y detrás del labio del arco portal (6 cm); la piel la simula con colores de vértice.
- Sillón y gafas/mandos: sus FBX están en el Escritorio, son **FBX ASCII** (Blender no los abre). Se convirtieron con `FBXLoader` de three en Node, decimados con meshoptimizer, a `models.json`.
- Tótem: marco de 0,90 × 1,80 m con círculo de Ø 0,60, una TV de 50" detrás y una mesa estadio de 0,80 × 0,40 m con cinta LED por debajo.
- Trampa resuelta: la costilla trasera de cada anillo y las aletas tienen que seguir el cono de la piel; si no, asoman por dentro.

**v6 del visor (10-02):**
- Sillones a 45° hacia afuera, como en el SketchUp; mesa del tótem a 34 cm.
- Sillón con tela lisa y brillo de tela (sheen), sin textura de relieve; la textura bouclé se descartó porque dejaba costuras. Malla completa.
- Luz con tinte suave tipo Chromasonic, sin brillos blancos; **sin listones visibles en la base** (a Beltrán no le gustaron).
- Recepción: mesa alta redonda de Ø 80 a 85 cm + segundo tótem de marco con la pantalla "Digital Sanctuary", adelante a la derecha.

**v11 (10-02):**
- Tótems de 0,90 × 1,80 m con círculo de Ø 0,77 a 1,10 m de alto. Beltrán: "que se vea grande"; la TV no importa.
- Recepción ubicada según la planta del SketchUp: tótem en (2,33; 1,40), girado −22°, y mesa blanca de 68 cm delante, más baja que el círculo.
- Arco portal blanco; los anillos siguen en madera. Sin tarima por defecto.
- Botón "Despiece axonométrico": cámara ortográfica, anillos, mitades, piel, tapa y portal separados, aristas dibujadas, cintas LED a la vista y etiquetas.

**Render Cycles (10-02):** `docs/instalacion-feria/`, con los renders `render-cupula-{hero,inside}.png` y `blender/`, que tiene el `.blend` con las imágenes empaquetadas, `build_render.py` y `gen_screens.py`.
- Es una escena headless paramétrica (Blender 5.2, OptiX): la cúpula se arma con sólidos propios, bisel con límite por ángulo de 30° y `harden_normals`.
- Portal y piel van con el espejo **antes** del bisel y con merge, para que no quede la junta de la corona.
- Las cintas LED son emisores invisibles a cámara.
- Trampa: `recalc_face_normals` da vuelta caras y desordena las UV asignadas por bucle. Hay que asignarlas por vértice; si no, el texto de la pantalla sale roto. No era el denoiser.

**Carpeta de entrega (10-02):** `Escritorio/Soul Charger - Instalacion Feria/`, con:
- `Renders/`: 11 PNG; 10 y 11 salen de las cámaras que puso Beltrán en Blender.
- `Planos/`: 8 SVG sin texto (planta de techos, cortes en planta a 1,30 y a 0,90, alzados, corte lateral y dos axonométricas).
- `Blender/`: el `.blend` que Beltrán tiene abierto y los scripts.
- `Renders Finales/` es de Beltrán: no tocarla.

Recetas:
- **Cámara de Beltrán:** se lee por MCP (`matrix_world`, lente, sensor, shift) y se renderiza sin interfaz con `CAM_MATRIX`/`CAM_LENS`/`CAM_SENSOR`/`CAM_SHIFTX`.
- **SVG:**
  - El exportador SVG de Grease Pencil, sin interfaz, NO usa la cámara de la escena (sale otra proyección). Se proyectan los trazos horneados con `world_to_camera_view` y el SVG se escribe a mano.
  - Contorno con `silhouette_filtering='GROUP'`, 2 px; interior a 0,9 px.
  - Las mallas tienen que estar soldadas: cada borde suelto sale como línea.
- **Lección:** "a la altura del ojo" en el SketchUp de Beltrán era un horizonte bajo, cerca de 0,7 m. Él pidió 1,30 m y al final acomodó la cámara él mismo; ante una discusión de encuadre, abrirle Blender con la cámara bloqueada a la vista.

**How to apply:**
- Los scripts de los esquemas (`svg1.py`/`svg3.py`) quedaron en el scratchpad de la sesión, que no persiste: los parámetros de arriba son la fuente.
- Siguiente paso propuesto: modelo en Blender (se puede correr sin interfaz con `blender.exe --background`), DXF de corte y una ficha para la feria.

Relacionado: [[blender-mcp-setup]], [[no-revisar-blender-sin-pedido]].
