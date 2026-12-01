# Cómo trabajamos en Soul Charger: laboratorios, bakes y aprobación

Guía práctica escrita el 2026-11-25 a pedido de Beltrán para que otro equipo (Ressonància, VEATION Touch) monte un sistema parecido.
Todo lo que nombra está en este repo (`VR Unreal/`). Las rutas son relativas a su raíz. Se puede leer todo; no hay que tocar nada.

> Resumen en cinco líneas
> 1. **Beltrán decide mirando.** El sistema entero sirve para ponerle delante, rápido, algo que pueda juzgar: fotos, un lab en el navegador, el visor.
> 2. **Un elemento a la vez, en un laboratorio WebGPU propio**, con su sonido y sus perillas, antes de gastar en el motor.
> 3. **Lo caro se cocina fuera de tiempo real** (luz, oclusión, poses, texturas) y el tiempo real solo mezcla y deforma con sumas de senos.
> 4. **Lo aprobado es capital**: se porta tal cual, nunca se rediseña de paso.
> 5. **Se mide con instrumento validado** (dos pasadas, A/B en la misma sesión) antes de afirmar un número.

---

## 1. Organización del trabajo

### Lo que funcionó: una sesión por tarea, trabajo directo
- El reparto que mejor anduvo es **un chat (sesión de Claude) por tarea o por pieza**: el Director integra en Unreal; otras sesiones hacen Mesh 3D, Drawing, Narrativa, el editor web, etc.
- Dentro de cada sesión, **el trabajo se hace directo**. Como mucho un subagente para una lectura larga o un estudio cerrado (por ejemplo "estudio de sombreado" o "veredicto offline del metaball"), con entrega en un archivo.
- Beltrán lo dejó como regla: *"nosotros ya estamos dividiendo en agentes con cada chat"*. Las flotas de agentes en paralelo gastan mucho y llegan tarde: él decide en minutos mirando bocetos, y un análisis de 13 agentes llega con supuestos viejos.

### Lo que salió peor: la reconstrucción con muchos agentes
- La **V6** (la obra rehecha entera, con varios agentes en paralelo) pasó todas las pruebas automáticas y Beltrán la encontró **peor que la original**. Las causas están en el §6. Es muy parecido a lo que contáis de la versión larga de Ressonància.
- El **estudio V7** (8 roles: NAR narrativa, ART Blender, MAT materiales, ANI animación, INT integración, MEC mecánicas, QA, REV) está documentado en `docs/obra-v7/estudio/` (`ESTUDIO.md`, `BRIEFS.md`, `TABLERO.md`, `TURNO.md`, `DECISIONES.md`, `notas/<SIGLA>.md`). Sirve como plantilla de organización, pero ojo: se paró 4 horas porque un turno se concedió por archivo y nadie avisó al agente (§6).

### Cómo se escriben los encargos (si se usan agentes)
Plantilla real: `docs/obra-v7/estudio/BRIEFS.md`. La estructura que sirve:
1. **Bloque común** que leen todos: qué es la obra, reglas que no se rompen, dónde está cada cosa, cómo se entrega, a quién se avisa.
2. **Sección por rol**: qué le toca, qué NO toca, qué archivos son suyos, criterio de terminado y **hora de entrega concreta** ("a las 11:45, una línea por ticket"; nunca "cuando puedas").
3. **Lanzar con una línea**: "Eres <SIGLA>. Lee BRIEFS.md (bloque común + tu sección)". **Reanudar** con: "Retoma: lee tu cuaderno notas/<SIGLA>.md y sigue".
4. **Mensajes al director ≤ 10 líneas**; el detalle va a archivos.
5. **Un solo dueño por recurso compartido**: un solo agente toca el motor a la vez (con ticket en `TURNO.md` **y** mensaje en el mismo minuto); un solo agente usa Blender.
6. El director deja un **latido** (tarea periódica cada ~12 min) que lee el turno y empuja al que toca. Sin empujón, la cola se detiene sin dar error.

### Modelos
- Por defecto el trabajo va en la sesión principal (Opus). Cuando hay agentes: **Opus en esfuerzo medio**; Sonnet cuando hay que ahorrar créditos; Fable en esfuerzo alto solo para planear o investigar algo grande (los estudios de visual del hang, el plan V6/V7).
- Cuántos a la vez: **uno**, salvo que Beltrán pida explícitamente paralelizar.

### Quién aprueba
- **Solo Beltrán**, mirando. Ni las pruebas automáticas, ni un revisor, ni yo. Las palabras que cuentan son las suyas ("Super", "Perfe, estamos con este modelo", "por acá va súper") y se anotan textuales en el tracker del asset con la fecha.
- Lo que hago antes de mostrarle algo: mirarlo yo mismo (captura recortada del elemento, §4) y mandarle **fotos al teléfono** (él suele estar lejos del PC). Un video, solo si lo pide o si es barato (≤ ~5 min de render).

---

## 2. Herramientas y flujo

### Del laboratorio WebGPU al motor
Cada elemento estético nace en un **lab hermano** en `web/`, servido desde la raíz del repo (servidor `alma-lab`, puerto 8769, en `.claude/launch.json`):
`alma-lab` (Alma), `proto-lab`, `hud-lab`, `hang-lab`, `charge-lab`, `scan-lab`, `hall-lab`, `portal-lab`, `arbusto-lab`, `results-lab`…

La forma de cada lab (mirar `web/alma-lab/` y `web/hud-lab/` primero):
- `index.html` + `main.js` + `shaders.js` (WGSL) + `schema.js` (las perillas) + `presets/*.json` + `README.md`.
- **Todo es función de un solo reloj** y hay una **barra para recorrerlo**. Así se puede saltar a cualquier momento y comparar.
- **Perillas** declaradas en un esquema; los ajustes de Beltrán se guardan como preset (`presets/Beltran_2026-11-23.json`). Ese preset es la especificación que se lleva al motor.
- **Variantes A/B/C lado a lado** o conmutables, con una por defecto elegida por mí. Él elige mirando ("B, segmentos").
- **Sonido real**: los sonidos de la obra, o síntesis propia (`web/hang-lab/synth.js`). La interacción se juzga con sonido.
- **La misma malla y el mismo material que irán al motor.** `hud-lab` carga `hud_mesh.bin` (la malla exportada de Blender) con el mismo sombreado unlit que se monta en Unreal. Lo que se aprueba en el lab es lo que se integra; no hay reinterpretación.
- **Shaders portables**: sumas de senos, sin texturas o con muy pocas, unlit opaco con luz propia. El modelo mate compartido `web/alma-lab/matte.js` (Oren-Nayar con wrap, normal suavizada, sombras levantadas hacia el tono medio, borde de terciopelo, sin rim brillante) se tradujo casi literal a nodos Custom en Unreal.

Pasos de un elemento:
1. Pedido de Beltrán → lab con 2-3 variantes en un par de horas → fotos al teléfono.
2. Itera mirando (forma primero; la ambientación solo si la pide).
3. Aprobado → **paquete** en `VR_Test/Saved/ClaudeScripts/ParaImportar/<Pieza>/` con FBX, texturas, `LEEME.md` (medidas, colores, tiempos, curvas, cómo se integra) y una **verificación render vs reimportado**.
4. El Director integra **cuando Beltrán lo dice**, en un nivel de prueba aparte, lado a lado con lo anterior.
5. Visor (para vosotros: la sala) → medición → recién ahí entra en la obra.

Para Ressonància la ventaja es que **el lab ya es el medio final** (navegador). Aun así conviene separar "lab de un elemento" de "la pieza": un lab por idea, con barra de tiempo y variantes, y la pieza solo integra lo aprobado.

### Blender MCP: qué sirve y qué evito
Guía completa: `.claude/skills/blender-3d/SKILL.md` y `references/` (`modeling-loop.md`, `bpy-patterns.md`, `export-unreal.md`, `quest-budgets.md`, `gotchas.md`). Un tracker por asset en `.claude/skills/blender-3d/assets/` (ejemplos buenos: `bio-stones.md`, `mando-v2.md`, `hud3.md`, `hall2.md`, `hang2.md`).
- **Lo que mejor funciona: generadores Python sin interfaz** (`blender -b --python gen_x.py`). Cada pieza es una función con parámetros con nombre; el script es la fuente editable y se regenera. Ejemplos: `VR_Test/Saved/ClaudeScripts/HUD3/scripts/gen_hud3.py`, `BioStones/scripts/gen_sensor_v4.py`.
- El MCP en vivo sirve sobre todo para **inspeccionar** y para encuadrar en el Blender de Beltrán; para construir, Python.
- **Verificar mirando**: render multivista → mirar la imagen → criticar → arreglo localizado. Que el código corra sin error no prueba nada.
- **Edición incremental**, nunca regenerar todo de cero (sale otro objeto y se pierden ajustes).
- `try/except BaseException` en todo script; salida corta (nunca volcar la escena).
- Trabajar sobre **copias** de los `.blend`.
- Lo que evito: SDF mallado con surface nets + diezmado para piezas de producto (normales con ruido, malla visible en lo transparente: el HUD2 se rehízo por eso). Para piezas "de producto" va **geometría exacta por pieza**, cada una su isla, normales exactas.
- Renders de producto 4K para comunicación: `tools/hang_visual/render_producto_4k.py` (Cycles, órbita alrededor de la cámara guardada, no guarda el `.blend`).

### Validar una interacción o animación antes de invertir
- **Prototipo en el lab con el reloj único y la barra.** Si no convence quieta y recorrida a mano, no va a convencer en la sala.
- **Fotos primero, video solo si hace falta.** Una hoja de contacto de momentos clave le basta a Beltrán para decidir.
- **Un gesto se da por probado solo con entrada real.** Los modos automáticos (`bAuto`, notas automáticas) prueban la lógica, no la experiencia: Heart "pasó" en la V6 sin que nadie pusiera la mano.
- **Comparar contra lo que ya funciona**, en captura lado a lado, momento por momento.

---

## 3. Bakes: qué cocinamos y cómo se carga

| Qué | Cómo | Dónde verlo |
|---|---|---|
| **Luz y look completos de un espacio** | Cycles en Blender, bake a texturas `T_Hall2_*_Luz` (1024 muestras, ~23 min). En el motor el material es unlit y solo lee la textura. | `ParaImportar/Hall2/LEEME.md`, `assets/hall2.md` |
| **Oclusión por vértice** | BVH con 48 rayos por vértice en el generador; va en el color de vértice. El volumen sale de las piezas, las juntas y la oclusión: **sin luz direccional**. | `assets/hud3.md`, `gen_hud3.py` |
| **Poses de un terreno animado** (tipo VAT) | Tres poses A/B/C, cada una con su luz, guardadas en texturas `T_ElegPoses*`; el vertex shader las funde con periodos que no se repiten (113/157/203 s) más una onda que viaja por las crestas. Se siente siempre nuevo y cuesta casi nada. | `tools/entorno_elegante/`, `docs/entorno-breath-elegante/E4..E9` |
| **Animaciones de armado** de objetos | Malla esquelética con pocos huesos (5 en el sensor) y tomas cocinadas: armado 1,5 s, desarmado 1,2 s, con rebote al encajar. | `ParaImportar/SensorBio/`, `MandoV2/`, `Hang2/` |
| **Texturas procedurales caras** | Se generan offline una vez: la trama orgánica de celdas de Attracting (`gen_organic_cells.py`). | `tools/bp_fuentes/AttractWorlds/gen_organic_cells.py` |
| **Distancia a la junta** | Canal por vértice (`jd`) que el shader convierte en línea oscura fina: las juntas se leen sin textura y a cualquier distancia. | `web/hud-lab`, `web/hang-lab` |
| **Un raymarch convertido en malla** | El metaball de Breath (raymarch, 7,0 ms) pasó a icoesferas cuyo vertex shader desliza cada vértice a la isosuperficie del mismo campo: **2,85-3,2 ms y se ve mejor**. | `docs/metaball-optimizado/ANALISIS.md`, `tools/metaball_opt/` |

Reglas de carga en tiempo real:
- **La vida va en el material, no en la lógica**: deformación con sumas de senos en el vertex shader, tiempo del shader. Alma entera vive en su material. Cero trabajo por cuadro en CPU.
- **Mezclar, no calcular**: el shader de tiempo real interpola entre cosas cocinadas (poses, luz, oclusión) y suma movimiento barato encima.
- **Mallas como binario plano** (`.bin` + `.json` con el formato) en los labs: se cargan en un solo `fetch` local, sin parsear FBX ni glTF en el navegador.
- **Siempre una verificación render vs reimportado** del bake: el paquete trae la imagen que lo prueba.

---

## 4. Calidad visual: cómo no caer en «animación barata»

### La vara
- Lo que Beltrán siente elegante: **Alma con su sombreado mate azul claro, el metaball de Breath y el mar de Heart.** Lo que no: "mesh genérico de videojuego VR". Cada pieza nueva se mide contra esas tres.
- Referencias leídas de verdad (no de memoria): **Six N. Five** (Ezequiel Pini: piedra y cerámica mate, luz suave, pasteles), **Studio Above&Below, Quantum Lens** (objetos sobre una membrana con ondas, degradé cobalto a lavanda), **James Turrell** (luz de color en el aire). El lenguaje de producto: "ensamblado casi por Apple".
- Notas completas: `docs/` del entorno elegante y el tracker `bio-stones.md` (la historia de cuatro vueltas hasta la aprobada).

### Criterios que salieron de sus correcciones
- **Objetos armados por piezas**, con juntas, niveles y cantos definidos. Un sólido liso u óvalo se lee barato ("armaste un simple óvalo").
- **Nada figurativo** (un sensor de latido con forma de corazón es "infantil").
- **Mate = la variación es de color, no de valor.** Mucho contraste de valor, terminador marcado o pliegues finos con rampa dura se leen como metal. Funciona: luz casi de cielo, sombras que suben de saturación en vez de oscurecerse, transmisión fingida a contraluz, clave alta. Se calibró por zonas en CIELAB contra las referencias (`tools/arbusto_attract/color_match.py`): medir también el rango de tono, no solo la mediana.
- **Partículas claras y translúcidas**, nunca oscurecidas.
- **El movimiento tiene que sentirse siempre nuevo**: periodos que no se repiten, campos por posición; la misma loma subiendo y bajando en el mismo lugar es predecible.
- **Cambio de estado instantáneo pero suave.**
- **Escala**: "estar al centro de un lugar re grande".
- **Mostrar solo el objeto**: fondo neutro oscuro, vistas claras (3/4, perfil, planta). La escenografía no se juzga y distrae.

### Cómo se comparan las variantes con Beltrán
- 2-3 variantes reales, conmutables en el lab o en una hoja de contacto, con una por defecto marcada.
- Cuando dos pedidos suyos apuntan a lados opuestos ("por acá va súper" y "qué feo los colores"), se muestran **las dos** y él elige mirando.
- Lo aprobado se guarda como preset con su nombre y fecha.

---

## 5. Rendimiento

### Presupuesto
- Quest 3 standalone: 72 Hz (13,9 ms), renderer móvil, fill-rate bound. Vuestro caso (A6000, 7196×912 ≈ 6,6 Mpx, 60 fps = 16,7 ms) también es de **relleno de píxeles**: el costo lo manda cuánta pantalla cubre lo caro.

### Cómo medimos
- **Dos pasadas de la base sin cambios, siempre.** Su separación es la resolución real del instrumento (en Quest dio 15 % entre dos pasadas idénticas). Si la mejora esperada es menor, no se puede ver.
- **A/B dentro de una sola sesión**, alternando cada ~20 s con un parámetro escalar en tiempo real (nunca un switch de compilación). Misma escena, misma pose, misma temperatura.
- **Un instrumento saturado no mide**: si todos los modos caen pegados al tope de vsync, la diferencia es ruido. Prueba de fuego: si el modo que dibuja menos mide más, no se está midiendo costo. Para salir del tope, subir la carga por igual en las dos fases.
- **Apagado por partes** (`DbgCut` 0/1/2/3…) para saber cuánto cuesta cada capa de un shader.
- Medir lo que importa: ms de GPU, no solo fps.

### Lo que más fps dio por menos costo
- **Raymarch → malla deformada en el vertex shader** (metaball: 7,0 → 2,85-3,2 ms, y mejor aspecto). Después: una sola cara y menos pasos.
- **Menos vértices donde no se ven**: el valle de Attracting pasó de 68k a 41k vértices y de 47 a 72 fps.
- **Bucles de shader con listas locales indexadas: `[unroll]` + `[branch] if`** (costaban 7 ms). Sacar lo uniforme del bucle lo empeoró (registros): medir cada cambio.
- **Todo unlit con la luz cocinada**: nada depende de luces de escena.
- **MSAA por etapa** (2x en la etapa cara, vuelta a 4x al salir).
- Partículas con muy poco overdraw (1-2 %) y lejos de la cara.

---

## 6. Errores que ya no repito

1. **Rediseñar lo que ya funcionaba en vez de portarlo** (V6: el velo, el anillo del Hall, el viaje final). Lo aprobado se porta con su código y sus valores; se cambia solo si Beltrán lo pide.
2. **Una función nueva que degrada una aprobada**: un parámetro nuevo en un material compartido nació con un valor por defecto artístico (0,6) y cambió la cinta aprobada. El valor por defecto de algo compartido es siempre el **neutro**; leerlo después de crearlo.
3. **Dar por bueno lo que pasa las pruebas**: la V6 pasó humo, PIE y 72 fps y estaba peor. Los automáticos prueban lógica; el juicio es visual y en el medio real.
4. **Cosas pegadas a la cámara**: en el editor se ven igual que las fijas en el mundo; en el visor marean. Probar moviendo la cámara.
5. **"Se ve igual" sobre la captura entera**: un metaball tenue había desaparecido y no se notaba. Comparar el **elemento recortado y ampliado** en tres estados: antes, con el cambio, restaurado.
6. **Uniform usado sin declarar**: el material deja de dibujarse sin lanzar error. Después de tocar shaders, recorrer **toda** la pieza (no solo la parte tocada) y comprobar que compilan todos.
7. **Iterar luz y escenografía cuando lo rechazado era la forma.**
8. **Renders de video largos** para propuestas ("es demasiado tiempo"): fotos primero.
9. **Construir desde la descripción de una referencia sin leerla** (tres pasadas fallidas con un tutorial de nubes). Las referencias se leen enteras y se construye con sus números.
10. **Turno concedido por archivo sin avisar**: 4 horas paradas. Con agentes: archivo **y** mensaje, plazos con hora, latido periódico.
11. **Escribir sobre un lab sin mirarlo antes**: los labs de `web/` no están en git y pisé uno. Mirar antes de escribir; respaldar.
12. **Material de comunicación mezclado**: si la pieza final está en un medio, la comunicación sale de ese medio (en nuestro caso, solo de Unreal, nunca de los labs).

### Si empezara hoy
- Un **lab por elemento desde el primer día**, con barra de tiempo, presets y la misma malla y material que la pieza final.
- **Paquetes de entrega con LEEME y verificación** como único puente entre "modelar" e "integrar".
- La pieza final **solo integra lo aprobado**; nada se diseña dentro de la integración.
- Para vosotros: un **tráiler corto** es exactamente el formato en que esto rinde. Pocas piezas, cada una aprobada en su lab, unidas por un reloj único.

---

## 7. Qué leer (solo lectura)

| Para | Ruta |
|---|---|
| Labs de referencia (estructura, reloj, perillas, presets) | `web/alma-lab/`, `web/hud-lab/`, `web/hang-lab/`, `web/charge-lab/` (cada uno con README) |
| Modelo mate portable | `web/alma-lab/matte.js` |
| Organización con agentes y plantilla de encargos | `docs/obra-v7/estudio/ESTUDIO.md`, `BRIEFS.md`, `TURNO.md` |
| Método de Blender | `.claude/skills/blender-3d/SKILL.md` + `references/modeling-loop.md`, `bpy-patterns.md` |
| Trackers de assets (historia de aprobación) | `.claude/skills/blender-3d/assets/bio-stones.md`, `mando-v2.md`, `hud3.md`, `hall2.md`, `hang2.md` |
| Paquetes de entrega | `VR_Test/Saved/ClaudeScripts/ParaImportar/<Pieza>/LEEME.md` |
| Generadores | `VR_Test/Saved/ClaudeScripts/HUD3/scripts/gen_hud3.py`, `.../BioStones/scripts/gen_sensor_v4.py`, `tools/entorno_elegante/` |
| Terreno con poses cocinadas | `docs/entorno-breath-elegante/` (E4-E9) |
| Optimización medida (raymarch → malla) | `docs/metaball-optimizado/ANALISIS.md` y las mediciones `medicion_quest_*.txt` |
| Calibración de color | `tools/arbusto_attract/color_match.py` |
| Reglas cortas que muerden | `docs/REGLAS-DE-ORO.md` |
