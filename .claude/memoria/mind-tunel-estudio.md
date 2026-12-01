---
name: mind-tunel-estudio
description: "23-11: Beltrán pidió estudiar un Mind nuevo: túnel líquido orgánico (metaball) que avanza hacia ti + neurona metaball amebosa que se expande/contrae con el foco; veredicto SÍ, sin construir"
metadata:
  node_type: memory
  type: project
  originSessionId: 404e1f50-3aa1-4d31-94c7-4449c1b8088c
  modified: 2026-11-23T13:55:49.889Z
---

**Pedido (23-11).** Mind nuevo con la técnica de malla deformada en el VS (la del entorno elegante y el metaball optimizado, [[metaball-optimizado]], [[entorno-breath-elegante]]):
- entorno = túnel de algo líquido orgánico, tipo metaball (refs: esferas lilas fundidas, final del túnel en luz clara, cáusticas suaves);
- la neurona/ameba = metaball nuevo con forma neuronal (soma + brazos finos con bulbos), que se expande y contrae con curl y uniones según el foco;
- el entorno también reacciona a la actividad;
- sin túnel eterno: la malla queda fija y la deformación viaja hacia el usuario.

**Lo que respondí (solo estudio, nada construido):** sí es posible y debería entrar en 72 Hz.
- Túnel: tubo fijo ~25k vértices; cada vértice sale radial desde el eje a casquetes de esfera en una grilla (ángulo × profundidad) que se desliza; 9 celdas vecinas, smooth-max, hash por celda; fase integrada en el BP. Final en niebla clara. Opaco, PS corto. Límite: no hay cuellos reales en la pared (relieve), se compensa con burbujas sueltas que hinchan la pared.
- Neurona: el método del metaball generalizado de punto a esqueleto: icoesfera soma + tubo por brazo + icoesfera por bulbo, cada pieza proyectada desde su esqueleto y evaluando solo sus vecinos. Foco = brazos se estiran y se unen; distracción = se retraen y los bulbos se desprenden.
- Estimado total ~6-9 ms de 13,9 (base 2,2 medida; túnel 2-3; neurona 1-2; amebitas/motas 1-2). Advertí que el estimado del metaball salió 8× corto: medir pronto.
- Riesgo principal: mareo del avance sentado.
- Propuse: 1) prototipo offline con imágenes, 2) nivel aparte Test_Mind_Tunel (copia de Test_Mind_Drift, sin tocarlo), 3) APK solo con su orden.

**How to apply:** si dice que sí, empezar por el prototipo offline; no tocar Test_Mind_Drift, SC_* ni la Obra.

**23-11 tarde: Beltrán eligió empezar por la NEURONA, offline (el director usa el editor).** Refs: hojas LOW→VERY HIGH ACTIVITY (cuerpo + brazos con bulbos, membrana que crece).
- Prototipo hecho: `tools/neurona_mind/` + `docs/neurona-mind/` (LEEME, hoja_actividad, hoja_validacion, transicion.gif, metrics.json). Imágenes enviadas al teléfono.
- 29 primitivas (esferas + segmentos ahusados), malla 21.268 v (cuerpo L4, tubos 16×32, bulbos L4), mismo MB_ProjectVertex de Breath.
- Lo que costó encontrar: (1) brazos que nacen en el centro se adueñan del cuerpo → nacen en la superficie; (2) propiedad por "eje fino" (Qo: segmento con su radio menor, empezando en la superficie del cuerpo) en vez de sesgo global: sin bordes dentados ni puntas; (3) descarte previo por vértice con margen de propiedad 0,3 (con 0,02 fallaba).
- Silueta vs raymarch 0,35-0,48 %; estimado 2,2 ms (3,1 a actividad 0), modelo anclado en lo medido de Breath. Sin Unreal, sin commit.
- **v2 (23-11 noche):** Beltrán: "se ve muy geométrico; quiero lo de la refe, súper orgánico" + "como curl noise, deformando en TODAS las direcciones; precalculado pero que se vea aleatorio". Hecha `nr_neuron2.py`: 7 pseudópodos curvos de 4 tramos ahusados, cuerpo = núcleo + lóbulos aplastados (estrella de mar), curl noise 3D (curl de potencial de senos inconmensurables) sobre todo el esqueleto, color por GROSOR (campo en punto hundido 0,9·núcleo). Costo subió: ~3,0-3,2 ms típico, 4,4 en reposo. Enviadas v2_cerca, transicion.gif, hoja_actividad. Espera su opinión.
- **v3 "líquida" (23-11 noche)** tras "la forma es siempre igual, solo cambia de tamaño", "tiritón y rugoso", "brazos como cuncunas": `nr_neuron3.py` + video `docs/neurona-mind/movimiento_v3_10s.mp4` (`tools/neurona_mind/video.py`). Claves: cuerpo = 5 gotas que orbitan como Breath; brazos = UNA curva Bézier por brazo (8 tramos) que migra y respira, curl de UNA capa lenta (la 2.ª capa tiritaba); raíz del brazo = mezcla suave de gotas (argmax saltaba); marco del anillo del tubo con referencia propia del brazo (contra eje fijo giraba de golpe); **smooth-min POR GRUPOS** (col 10/11 de Q): cada brazo se une consigo mismo casi sin k y después al cuerpo con k grande. El secuencial de Breath dejaba pliegues duros que viajaban (la causa del tiritón, medida: normal p99.9 0,36→0,02). Solape de costura 0,08. Sin desprendimiento de bulbos (cortaba la punta en seco). Medidor de temblor: 2.ª diferencia de normales en vértices sobre la superficie vs control rígido. Costo NO recalculado aún (75 primitivas, 27,5k vértices).
- **Neuron Lab WebGPU (23-11 noche):** `web/neurona-lab/` (neuron.js = esqueleto portado de nr_neuron3, shaders.js = VS que iría al WPO de Unreal, main.js, README con el paso a Unreal). Abrir `localhost:8769/web/neurona-lab/` (alma-lab) o 8771 (entrada nueva `neurona-lab` en launch.json: el 8769 lo tenía otra sesión). Perilla de actividad manual o señal aleatoria + resorte, Tempo integrado, vista de piezas, medición de GPU con timestamp. Verificado: 60 fps, 1,1 ms de GPU en el PC, sin errores. Beltrán aceptó que se ladee a veces ("es un continuo"). Quest sin medir.
- **23-11, "muy plano, como estrella; es una ameba que se deforma en todas direcciones":** en el lab (`neuron.js`) los brazos ahora se reparten por TODA la esfera (Fibonacci + rotación al azar) y deambulan por ella (`Drift` 0,55, `DriftSpeed` 0,11); el cuerpo ya no se aplasta en X, y toda la ameba gira despacio (`Tumble` 0,07 rad/s, sobre un eje que deriva). Verificado desde frente, costado y arriba. El lab es la versión vigente; el Python v3 quedó con el anillo plano.
- **Partículas de contorno (23-11):** Beltrán: "se ve súper"; pidió partículas sutiles que armen el contorno y se deformen con la ameba. Hechas en el lab: quads que hacen la misma proyección `surface()` del VS desde un vértice al azar, derivan sobre la piel, flotan según la normal y se ven solo de canto ((1-|n·v|)²), aditivas. Defaults: 2.000 partículas, intensidad 0,7, tamaño 0,03, distancia 0,06, titilar 0,6. Botón Save image. Captura en `docs/neurona-mind/lab_particulas_contorno.png`. Pendiente: anillos en la raíz de un brazo visto de punta. Truco de verificación: el panel del navegador mide 286 px, así que capturo el canvas con `window.__capNext` + un servidor POST local (scratchpad/save_server.py, puerto 8772).
- **Sombreado de dos colores (23-11):** a pedido ("que tenga sombra como el de los metaballs, así elegimos dos colores"). Modo `Two colours` por defecto = el de Breath literal (lerp(Shadow, Light, dot·0,5+0,5)·Brightness; valores de Test_Breath; L yaw −54°, alto 45°). Selectores de color, brillo, dirección y altura de la luz, botón Breath. Modo Thickness = el anterior. Las partículas toman el color de luz. Captura: `docs/neurona-mind/lab_sombreado_dos_colores.png`.
- **Anillos de luz en los brazos RESUELTOS (23-11):** normal de los vértices de tubo = promedio con ±½ tramo a lo largo del brazo, apagado cerca de la costura (smoothstep sobre −gap; si no, salía un escalón con el cuerpo). Toggle Smooth arm normals. Beltrán: "esto no debe tener luz el entorno, va en Quest" → el shader YA es unlit (dirección fija en el material, como Breath); se renombraron las perillas y se agregó una nota. Pendiente: astilla clara/escalón en algunas costuras brazo-cuerpo (cuerda del tubo por fuera de la membrana cóncava).
- **Astillas de costura (23-11):** causa = vértices recortados a la frontera de su celda quedan DENTRO del cuerpo y su normal se calcula en un punto interior (la astilla clara era luz equivocada, no geometría que se sale). Arreglo `seamFix`: si están a menos de `seamReach` 0,06 de la piel, 3 pasos de Newton los devuelven a la superficie. Medido con un diagnóstico (rojo donde la normal del sombreado se aparta >25° de la real): 1.392 → 736 px en 72 vistas. Un rango mayor (0,25) crea astillas nuevas. LECCIÓN: el primer instrumento ("fragmento fuera de la piel") no distinguía el control positivo del negativo (64 vs 80): se descartó.
- **Anillos de la raíz RESUELTOS (23-11):** se reemplazó el suavizado solo de brazos (que se apagaba en la costura) por un suavizado en TODAS las piezas: promedio con 4 muestras en el plano tangente, `blurR` 0,10. Misma función a los dos lados de la costura, así que no hay escalón. Verificado en 3 vistas, incluida la del brazo de punta. Costo: +4 evaluaciones por vértice (~0,74 → ~0,96 ms en el PC, medición ruidosa).
- **TÚNEL v1 en el lab (23-11):** `web/neurona-lab/tunnel.js`. Vista Seat (VR) por defecto, con la ameba a 2,3 m y escala 0,14. Malla fija de 166×128 (21k vértices), cada vértice hace sphere tracing desde el eje hasta un cilindro unido a esferas en una grilla de 12×1,3 m que se desliza hacia el usuario (Flow 0,35 m/s), 9 celdas vecinas, hash por celda. PS unlit: dos colores, pliegues hacia la sombra, cáusticas suaves, niebla clara que cierra los extremos. La actividad abre, suaviza, aclara y acelera. GPU en el PC ~0,2 ms. Límite: cortinas estiradas en los costados de las burbujas (relieve radial). Pendiente: burbujas sueltas que se funden con la pared; probar el mareo en el visor.
- **Túnel v2 (23-11)**, tras "más líquido metaball, la cáustica no va, mate con sombreado marcado y luz en las divisiones": dos grillas de esferas (grandes 1,5 m + chicas ×0,5; tamaño por hash²; ninguna a menos de R0/2 del eje), cáusticas eliminadas, Lambert mate desde el núcleo del fondo (`tL` (−0,85, 0, 0,3) + 0,45·hacia el eje), luz cálida en las uniones (pow(1−ao, 3)) y en los bordes. 176 vértices alrededor. LECCIÓN: con la luz radial "desde el eje" todo quedaba iluminado (las normales de la pared miran al eje) → lavado. Pendiente: bordes deshilachados en siluetas grandes cercanas.
- **Túnel v3 (23-11)**, tras "esferas nomás; gotas que casi se desprenden; sombras más notorias; normales rarísimas; morphing elegante". LECCIÓN CLAVE: una malla de una sola capa no puede dibujar dónde una forma tapa a otra (rayos desde el eje → cortinas; desde el asiento → dientes; los dos se probaron). Solución: pared con rayos desde el eje + regla de no-sobresalir `rc ≥ sqrt((R0−0,12)² + rs²)` (relieve continuo, bultos hasta ~0,9 m) + 16 gotas con malla propia (cuello, propiedad + margen k, depth bias en vez de discard) + normales por diferencias finitas tetraédricas + morphing por burbuja + Lambert casi sin envolvente. Captura lab_tunel_v3.png. WGSL: `target` es palabra reservada; un entry point no se puede llamar desde otra función.
- **Túnel v4 (23-11)**, tras "normales paupérrimas": normal y pliegues POR PÍXEL desde el campo (gradiente analítico exacto, con las ondulaciones del radio) → vetas y manchas resueltas. Gotas: piel completa con rayo limitado + propiedad por píxel en fs_d (corte liso) + depth bias; tamaños 0,18-0,45 m. Regla de no-sobresalir con la tangente 6 cm detrás de la pared, k 0,36, 256 alrededor. LECCIONES: un bind group incompleto invalida todo el command buffer en silencio (imagen negra) → `uncapturederror`; el recorte por vértice siempre deja serrucho, el corte por píxel no. Costo en el PC: túnel 2,6-3,2 ms → en Quest NO entra así; falta optimizar.
- **Túnel EN BLENDER (23-11 noche)**, tras "se sigue viendo pobre; ¿por qué Breath sí?". Respuesta: no era WebGPU sino el método (grilla genérica proyectada en vivo contra malla offline + poses horneadas). Hecho: `tools/tunel_mind/gen_tunel.py` (headless). Pared de metaballs reales + cáscara densa, 4 poses A-D con la misma malla (57.577 vértices; ajuste por normal + correcciones suavizadas: 0,07 % de triángulos dados vuelta), morphing sin saltos. Tracker: `.claude/skills/blender-3d/assets/tunel-mind.md`. Enviados `docs/neurona-mind/blender_tunel_poses.png` y `blender_tunel_morph.mp4`. Pendiente: su veredicto, bajar vértices, hornear normales y luz por pose, cómo avanza hacia el usuario, llevarlo al lab. OJO: otra sesión usa el puerto 8772 (arbusto-lab); mi servidor de capturas debe usar otro.
- **Túnel Blender v2 (23-11):** tras "geométrico; el Quest aguanta vértices como Breath". Rigidez de las metaballs 1,1, resolución 0,095 SIN Decimate (152.561 vértices; el peso del grupo del Decimate indica QUÉ se reduce), Taubin, chicas al 50 % de movimiento, poses relajadas → 0 triángulos dados vuelta. Enviados `blender_tunel_poses_v2.png` y `blender_tunel_morph_v2.mp4`.

**23-11 (noche): túnel de Blender integrado en el laboratorio web** (tunnel2.js + data/tunel.bin; modo "Blender" por defecto, el de campo queda como "Field (old)").
Se pidió más oscuro, con niebla y sombras más marcadas. Lo plano venía de la luz de frente, que llegaba desde detrás del espectador.
Ahora la luz sale del núcleo, con un ángulo lateral, contraste 2.0, niebla 0.11 y colores lit (0.13,0.085,0.30) / shade (0.003,0.002,0.010).
Los "hoyos negros" son poros del metaball, no agujeros (solo están abiertas las dos bocas). Coste: 0,28 ms en el PC.
Capturas guardadas con un servidor en el puerto 8773, porque el 8772 lo usa arbusto-lab.
**23-11, más tarde.** Beltrán: "no se ve animado y todo puntiagudo".
- Causa: las poses solo difieren unos 12 cm y el ciclo duraba 31 s.
- Arreglo de la animación: ganancia de deformación en el VS (mean + (blend-mean)·2.2) y onda a 0.9 m/s con λ 10 m.
- Arreglo de la silueta facetada: malla nueva con res 0.065 + tverts 210000, guardada en out_hr/ (210k vértices, aristas de 6,3 cm cerca). Coste: 0,42 ms.
- Pendiente: medir en Quest; con 419k triángulos el presupuesto está justo, aunque se podría recortar el tramo del fondo.

**23-11 (noche) — túnel de Blender RECHAZADO** ("el entorno está quedando horrible"). Nueva referencia: `docs/neurona-mind/ref_entorno_v2.webp`.
Fable 5.2 (esfuerzo alto) hizo el estudio `docs/neurona-mind/ESTUDIO-ENTORNO-V2.md`.
- Diagnóstico: un tubo de una sola piel no tiene siluetas contra la bruma; lo más oscuro quedaba detrás de la neurona; un solo matiz; sin jerarquía de escala.
- Recomendación: A, "claro de masas por capas". Masas cerradas offline en Blender, en 5 capas, con material unlit de una fórmula: luz envolvente posicional, rampa de 3 tonos, borde, translucidez falsa y niebla hacia la bruma clara. Oleaje en el VS que viaja hacia el espectador.
- Prueba en `tools/tunel_mind_v2/gen_claro.py`: 121k vértices; hojas `estudio_v2_hoja_*.png`.
- Coste estimado del entorno: 3,2–5,5 ms; de la etapa, 9–13 de 13,9 ms.
- Siguiente paso del plan: el veredicto de Beltrán; después un generador de producción y un modo "Clearing" en el laboratorio web (`scape.js`), sin tocar lo aprobado.

**23-11 (noche): Beltrán eligió A. Claro v1 CONSTRUIDO (pasos 1-2 del plan).**
- Generador `tools/tunel_mind_v2/gen_scape.py` (Blender headless, 4–7 min; con fast=1, 1 min) → 7 capas en `web/neurona-lab/data/claro_*.bin`: 82k vértices / 150k triángulos.
- Laboratorio: `scape.js`; el modo "clearing" es el de por defecto (37 perillas en 7 grupos). La superficie más cercana queda a 2,75 m; el pase cuesta ~0,2 ms en el PC.
- Pendiente para el paso 3:
  - el claro es más angosto y el marco más pesado que en la referencia;
  - un montículo grande delante de la neurona;
  - líneas donde se tocan las capas;
  - la sombra horneada no sigue a la luz;
  - las gotas libres que se fusionan quedan para la fase 2.
**23-11 (noche) — claro v2: polígonos y normales en las junturas.**
Causas encontradas:
- El remallado solo miraba el radio de la bola, no la curvatura: las junturas quedaban gruesas.
- El remallado solo colapsa, así que el RES inicial de nearback (0,12) y floor (0,25) limitaba la finura.
- Los tallos de las gotas estaban clavados dentro de otra malla (647 vértices dentro), con un filo y pelitos de luz.
- El borde iluminado entraba en los pliegues.
Arreglos en gen_scape.py:
- Arista objetivo con el radio de curvatura por arista (L/ángulo entre normales) y la mitad en las siluetas vistas desde el asiento.
- RES nearback 0,06 y floor 0,12.
- Máscara del oleaje cerca de otras capas.
- Copia de la bola anfitriona en el campo de la gota, que da un cuello de metaball, borrando lo que coincide con la masa real.
- beautify_fill contra astillas.
- En scape.js, el borde iluminado × oclusión².
Respaldo de la v1: tools/tunel_mind_v2/out/v1_bins + gen_scape_v1.py.
Precio: 152k vértices, por encima del objetivo de 110k (nearback 30k, near 35k, shell 25k); falta recortar.
**23-11 (noche) — claro v3.**
- Las estrías en las junturas eran el BRILLO DE BORDE: se aisló apagando término por término y solo el rim las quitaba. Se horneó la concavidad por vértice (aux u8, stride 40) y el rim se apaga en los pliegues cóncavos.
- La medialuna en el cuello de las gotas era el labio del corte: se hunde 3 cm en la masa.
- Avance: bandas de luz multiplicativas que viajan hacia el espectador (cPulse*).
- Sensor: la actividad sube el oleaje, las bandas y las motas.
- Trampa del lab: con el panel del navegador oculto el rAF se frena y la animación casi no avanza. Para fotos del avance hay que mover __scapeState.adv a mano.
**24-11, madrugada: PAQUETE PARA UNREAL a pedido del Director (sesión "Director", nivel nuevo ObraV7/Maps/Test_V7Mind).**
`VR_Test/Saved/ClaudeScripts/ParaImportar/MindClaro/` (LEEME completo). Ya avisado al Director de las dos tandas.
- Claro: 7 FBX, recortado a 120.700 vértices (NearBack/Shell/Far con `lq_<capa>` en gen_scape.py; v3 de 152k respaldado en out/v3_bins). El lab quedó con los recortados.
- CLAVE de ejes: la cámara del lab es ZURDA como Unreal (right = up × forward = +Y), así que lab × 100 = Unreal. El FBX se escribe con la Y negada para que la conversión estándar de Blender la devuelva.
- Datos en UV con un centinela 0,25 en la V, que detecta si se invirtió.
- Ameba: RT 89×15 RGBA32f (+64 de offset), esqueleto, WPO y partículas en HLSL. Los mismos .hlsl corridos como C++ (tools/neurona_mind/ameba_unreal/, MSVC + hlsl_shim.h) dan lo mismo que el WGSL del lab corrido en la GPU (ref_surface.html, por 8771): p99 0,002 mm.
- La ameba va TWO SIDED: el WPO voltea el 2-9 % del área de la piel.
- No verificado: el sentido de las filas del lienzo de Unreal (perilla RowFlip) y el costo en el Quest (~1.500 lecturas del RT por vértice: el riesgo).
- **Variante para el Quest (24-11):** el Director avisó que `int sel[48]` indexado en tiempo de ejecución en un VS es el patrón que dibujó el metaball de Breath en UN ojo en el Quest. Se hicieron `AmebaWPO_noarray.hlsl` / `AmebaMotesWPO_noarray.hlsl` (`make_noarray.py`): 3 máscaras de bits + `[loop]` sobre las 89 primitivas. Dan bit a bit lo mismo que las normales.
  - `check_hlsl.py` ahora cuenta los `alloca` del DXIL (normales 1, noarray 0). Usarlo como prueba de este patrón en cualquier VS para el Quest.
- **24-11: el Director midió 3-4 fps en el Quest (GPU ~300 ms).** Causa contada: cada vértice de la ameba de §9 hacía 2.000-3.600 lecturas del RT, en el VS × 2 ojos × binning + motas. Hice la **ameba horneada** (`tools/neurona_mind/ameba_unreal/quest/`, LEEME §10):
  - el mismo algoritmo, en un pase Draw Material a un RT 256×128 (un texel por vértice o mota, índice por `SvPosition`); el VS hace 2 lecturas;
  - malla ligera de 8.136 vértices; reparto en N cuadros con 3 RTs y mezcla A→B;
  - cambios exactos: una lectura por fila, la normal en una pasada, bisección de 2 niveles por pasada, bloques 8×8 de vecinos.
  - Verificado en C++ contra la aprobada: 0,08 mm. Costo estimado de la ligera: ~1-5 ms con N=8; falta que el Director mida C1.
  - Lección: en el Quest la unidad de costo son las LECTURAS de textura por cuadro, contando la lane más lenta. Contarlas en el banco antes de mandar.
- **16 bits, el claro (§11):** el cielo `normalize(WP-Cam)` a 150 m desborda el half (corregido con ×0,001). `AdvanceCm` en el PS da NaN a los 15,6 min: hay que pasarle `fmod(AdvanceCm, gap)`. Full Precision en el esqueleto y en el horneado es obligatorio.
