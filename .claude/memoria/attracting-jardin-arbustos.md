---
name: attracting-jardin-arbustos
description: "23-11: Beltrán pidió estudiar un Attracting nuevo: campo de arbustos surreales de láminas (refs: nubes-rosa de pétalos, dunas con arbustos, bloom de Windows 11) que crecen cuando pasa el cometa de cada nota del hang; veredicto SÍ con condiciones, nada construido"
metadata:
  node_type: memory
  type: project
  originSessionId: 117d6936-44cf-4a76-b9b2-f47892feb3a0
  modified: 2026-11-23T21:23:31.762Z
---

**Pedido (23-11).** Con la técnica de malla deformada en el VS ([[metaball-optimizado]], [[entorno-breath-elegante]]): cada nota del hang manda un punto de luz (el cometa de V4, [[attracting-tres-versiones-2026-11-16]]) que recorre el campo y hace crecer arbustos de forma orgánica; tocando, el campo se llena.

**Lo que respondí (solo estudio):** sí, con condiciones.
- Arbusto = láminas finas apiladas (lenguaje del bloom de Windows), opaco mate con translucidez FINGIDA (color por capa y borde claro); nada de translúcido real (fill-rate).
- Crecimiento horneado en Blender como VAT o parámetros por vértice + vida procedural en el VS; por instancia solo la hora de nacimiento (PerInstanceCustomData, se escribe una vez).
- HISM con AddInstance al nacer (lo no nacido no cuesta VS); 3 LOD; el BP replica la trayectoria del cometa (la de DustW) para saber qué crece.
- Presupuesto: V4 ya gasta ~9-11 ms; los arbustos REEMPLAZAN la trama/rieles y los pozos, no se suman. Meta ~3 ms para arbustos. El estimado del metaball salió 8× corto: medir temprano.
- Riesgos: brillo de bordes finos a distancia (aliasing), el campo hasta el horizonte (ref 1) necesita una versión barata lejana, Blender está concedido a ART en el estudio V7.
- Propuse: 1) prototipo offline de UN arbusto (forma + crecimiento + sombreado) con hoja y gif al teléfono, 2) campo offline llenándose, 3) nivel aparte copiado de Test_Attract_ContraluzV4 con turno del MCP, 4) APK solo con su orden.

**23-11, diseño del arbusto (offline, `tools/arbusto_attract/`):** Beltrán: "el modelo que estás armando es cero orgánico". Mandó un video (`curls_hero_05_anim_19_light2.mp4`: crece desde abajo y se desenrolla en ~1,5 s, después vida mínima) y una hoja del modelo 3D (bola azul de láminas finas apiladas, pliegues en U, remolino arriba).
- Probé 5 construcciones por fórmula en el VS: rosetas de pétalos (`arb_model`, se lee como rosa = figurativo), rollos (`arb_curl`, tubos rígidos), paquetes de discos rizados (`arb_ruffle`, se cruzan), casquetes anidados (`arb_peony`, masa sin capas) y un paquete único tipo lechuga (`arb_ruffle` SINGLE=1, se lee como maqueta de terrazas). NINGUNA llega a la referencia.
- Lección: un campo de alturas compartido garantiza que las láminas no se crucen, pero no puede hacer pliegues que vuelven sobre sí mismos: eso es lo que hace orgánica a la referencia. Lo orgánico sale de SIMULAR el crecimiento (el borde crece más que el centro y se pandea), no de fórmulas.
- Propuesta: simular offline el crecimiento diferencial de la pila de láminas → hornear en VAT; la vida, procedural en el VS. Esperando su respuesta.

**23-11, tras "esta bien feo y geométrico; investiga formas generativas orgánicas sin millones de vértices":**
- Investigado: el Bloom de Windows 11 lo hizo Six N. Five (su referencia de siempre); se recrea con simulación de tela (Houdini Vellum); crecimiento diferencial (paper Cabbage 2025); y deformación por FLUJO (advección por un campo curl): el mapa de flujo de un campo suave es biyectivo → nada se cruza nunca, aunque haya pliegues sobre sí mismos (MeshODE; von Funck 2006).
- Prototipo `arb_flow.py` + `run_flow2.py` (sombreado mate con AO real y sombra del sol, `arb_light.py`, `arb_render3.py`). Paquete de discos (`flow_v2_s3.png`) = crecimiento orgánico real; capullo de casquetes anidados abierto por el flujo (BUD=1, `bud_v2_s5_single.png`) = el más cercano a la referencia.
- Pendiente: astillas donde la malla se estira mucho (capullo chico o casquetes muy juntos) → menos casquetes, más separados, más resolución; video del crecimiento; paleta durazno.
- En Unreal: hornear el flujo (crecimiento) + AO en VAT; la vida, pequeña en el VS.

**23-11, hoja de semillas + "piénsalo como una flor":** semillas de un capullo (`semillas_azul.png`) = cáscaras lisas sin capas; racimo de capullos = se desarma; flor por flujo (`arb_flower.py`, 36 pétalos en filotaxis, `flor_v1_vistas_s0.png`) = masa cerrada, sin bordes finos ni U. El video NO se hizo (no valía animar eso).
- Conclusión: el look de la referencia (Six N. Five) sale de simular TELA. Propuse Blender 5.2 en segundo plano (`blender -b`, proceso aparte del MCP de ART): pila de pétalos con el encogimiento de tela en negativo (crecimiento), más fuerte en el borde (pandeo = rizos reales), colisión propia → hornear a VAT. Esperando su OK (ART es dueño de Blender en el estudio V7).

**23-11 tarde: Beltrán aprobó la simulación de tela en Blender → FUNCIONA.** `tools/arbusto_attract/blender/flor_tela.py` (headless) + `render_tela.py` (suavizado Taubin + AO mate).
- Mejor resultado: `out/tela/flor14L2.npz` = 14 discos × 2 láminas, 32k vértices, rigidez 320, crecimiento −2,0 en 105 cuadros, 25 min de simulación. Video `flor_crecimiento_azul.mp4` + `flor14L2_vistas_suave.png` enviados.
- Descartados: pétalos anclados por la base (`flor_petalos.py`) = papel arrugado; disco blando = pollera.
- Trampas de la API de tela → skill blender-3d `gotchas.md`.
- Pendiente: paleta durazno, variantes (semillas), vida en el VS, LOD (32k es mucho para un campo), VAT.

**23-11 ~18 h, correcciones de Beltrán:** (1) "sombra horrible; no habrá directional light → shader propio con sombreado" → `arb_unlit.py`: unlit, luz virtual en el material, degradado de hemisferio, oclusión horneada UNA vez en el color de vértice que va hacia un tinte claro (lila), sin sombras. (2) "se ve tiritando; debe ser ondulación suave desde el material" → crecimiento = simulación suavizada en el tiempo (gaussiana σ 3 cuadros); vida = WPO de senos lentos, más fuerte en los bordes (`wpo_life`). Videos `flor_peach.mp4` / `flor_blue.mp4`, con suavidad medida.
- 🔴 Feedback de proceso: "demoras y fallas mucho; piensa bien el plan antes; otros agentes resuelven en minutos". Plan corto y con tiempos, ANTES de ejecutar. Las variantes a baja resolución (12×44) salen facetadas: no sirven para explorar.
- La geometría todavía "no está buena".

**23-11 noche: laboratorio WebGPU `web/arbusto-lab` (launch.json `arbusto-lab`, puerto 8772)** = campo instanciado de la flor de tela: 3 LOD, VAT de 32 cuadros clave espaciados por APERTURA visual (`tools/arbusto_attract/export_web.py`), crecimiento desde 0 con frenado (ease-out) + emergencia desde la arena, ondulación WPO que entra durante el frenado, shader sin luz de escena, sombras de contacto instanciadas, ondas en la arena, cielo según la mirada y cámara libre (WASD/QE). Beltrán lo mira en su Chrome. Pide "hornear lo más posible". Pendiente: LOD que cuiden la silueta (los de grilla salen facetados), vida horneada en bucle y 3 formas.

**23-11 ~19:45: mate + horneado alta→baja HECHO en el lab.** Beltrán: "todo mate, sin reflexiones, como Breath/metaball/heart/draw"; ¿alcanza con mallas de 100k? → recomendé: no tarjetas con recorte alfa (caro en Quest, planas en estéreo); sí malla baja opaca + mapas horneados; la VAT solo mientras crece y después la versión estática horneada.
- Shader = modelo mate de Alma (`web/alma-lab/matte.js` + valores de TestAlma: Oren-Nayar 0,9, normal suave 0,3, sombra levantada 0,2, rampa de 3 tonos + terminador, terciopelo, grano), sin especular ni fresnel brillante.
- `tools/arbusto_attract/blender/bake_low.py`: decimación 0,2 (12,2k tris) + normales en espacio de objeto + (AO, borde) horneados. 🔴 Trampa: `image.save()` no guarda una imagen generada con ruta relativa y `save_render` aplica AgX → volcar `pixels` a .npy y armar el PNG afuera.
- Medido en el lab: el campo con la versión horneada = 961k tris contra 2.783k de la malla completa, y a la vista son iguales.

**23-11 ~20:30: 3 formas + versión lejana HECHO.** `flor_chica` (9 pétalos, 0,8 m), `flor14` (14, 1,2 m) y `flor_grande` (16, alargados 0,3, 1,4 m). Cada una: VAT de crecimiento + cercana horneada (8–14k tris) + lejana (1,4–2,4k). `bake_form.sh` hace las dos versiones. Campo de 150 en modo Quest: ~880k tris, 0,79 ms en el PC (no prueba el Quest).

**23-11 ~21 h: comparado con Breath (medido en el Quest: 139k vértices / 275k tris por ojo, 10,9 ms a 72 fps sin margen).** El campo pasó a 4 niveles: cercana < 6 m, media (~2–3,5k tris) hasta 15 m, lejana (~500–900) hasta 45 m y nada más allá; cerca del corte se hunden en la arena (sin alfa). Resultado: **200–240k tris por ojo (≤ Breath) pero 260–300k vértices** (más que Breath), por las costuras de UV (Smart UV parte la malla: ~1 vértice por triángulo). **Arreglado (`bake_low.py uv=grid`):** UV polar por lámina (un disco por casilla, sin costuras) → vértices −39 a −55 %. Campo: **134–155k vértices y 200–237k tris por ojo = al nivel de Breath (139k / 275k)**. Siguiente: medir en el Quest (nivel aparte en Unreal, con turno del editor y su OK).

**23-11 noche: "se ve súper vacío"** → estudio lanzado con Fable 5.2 alto (`docs/arbusto-attract/ESTUDIO-REFE.md`). Análisis de las referencias (8.webp dunas; 9.webp = 1.webp mar de láminas): clave alta y contraste bajo (luminancia 114–212, nada oscuro, sombras coral/malva); paleta durazno #f4b398, coral #e29886, coral hondo #cb8176/#b8685d en los pliegues, crema #f6cbb8 en los bordes, lila #b698a4 en cielo y lejanía; montículos bajos y anchos medio enterrados (no bolas), 10–30 láminas finas en abanicos como olas, contraluz naranja en los bordes, jerarquía de escala (héroes que enmarcan → racimos → copas como textura), en bandas siguiendo las dunas, perspectiva aérea durazno. El lab salía pálido: arena casi blanca y arbustos malva desaturados.

**Estudio de Fable terminado (`docs/arbusto-attract/ESTUDIO-REFE.md`, maquetas en `docs/arbusto-attract/estudio/`, copia web `web/arbusto-lab-estudio/` en el puerto 8780).** Recomienda el camino C híbrido:
- héroes de 3–4 m que enmarcan (6–13 m);
- ~350 flores en racimos y en bandas sobre dunas hasta ~60 m;
- de ~45 m al horizonte, el terreno mismo como mar de láminas con mapas horneados;
- dunas del entorno elegante, motas de Mind, oclusión cálida (los huecos coral, no lila), transmisión fingida a contraluz, laguna solo como espejo del cielo.
- Costo estimado: ~9–12 ms (Breath 10,9).
- Hallazgos medidos: ordenar el índice de afuera hacia adentro baja el sombreado de 4 a 2,1 capas; entre el 33 y el 81 % de los triángulos no se ven.
- 🔴 Lo que NO resuelve: **la forma unitaria** se sigue leyendo como rosa o repollo, y la prueba de 4 láminas por disco sigue siendo una bola y sale marrón. Mi revisión: la maqueta sigue pálida, y el mar del fondo se lee como cerros rocosos.

**23-11 ~23 h, "ese campo no está lleno; no se parece nada a la refe (mar)":** los racimos sobre arena no sirven.
- Ahora en el lab: un MAR. Grilla con jitter y separación menor que la planta (se superponen). Anillos con escala que crece con la distancia: 3–12 m cada 0,95 m a escala 1; 12–26 m cada 1,9 a escala 1,9; 26–70 m cada 3,6 a escala 3,4. Plantas hundidas 0,40, suelo rosa y héroes.
- Bruma más cerca (55 m); cielo con una banda de horizonte ancha y un brillo hacia el sol, en el cielo y en la bruma.
- Se parece a la referencia en composición, pero cuesta ~1.950 plantas y 2,2M tris por ojo (8× Breath). Es solo una prueba visual: para el Quest, el anillo lejano tiene que pasar a ser terreno (el "mar" del estudio).

**How to apply:** si dice que sí, empezar offline; no tocar Test_Attract_ContraluzV4, BP_Harp_SC, la V7 ni SC_*.

**23-11 (tarde): formas nuevas en el lab.** `flor_monticulo`, `flor_ola` y `flor_abanico` (simuladas con `flor_tela.py` y horneadas con `bake_form.sh`) son ahora las formas por defecto de `web/arbusto-lab`. Con `?old=1` se ven las viejas; con `?solo=<forma>` se ve una sola planta. Fotos: `tools/arbusto_attract/out/tela/formas_nuevas.jpg` y `mar_formas_nuevas.jpg`.
- El mar ya se lee lleno.
- Pendiente: las formas siguen siendo "una flor" y no un montículo continuo (la ola desde el costado es la más rara). El mar sigue costando ~8× Breath: lo lejano tiene que pasar a ser terreno horneado.

**24-11 ~11:05: EN UNREAL — `Test_Arbustos` (TK-59, turno dado por el Director).**
- Ruta: `/Game/SoulCharger/Mechanics/Arbustos/` (Maps, Meshes, Materials, Textures).
- Las 3 flores (montículo, ola, abanico) a resolución completa, con el pipeline del entorno elegante:
  - VAT RGBA32F EXR de 32 cuadros + PNG de normales, nearest, sin mips;
  - UV1 = el texel del vértice en ENTEROS (exacto incluso en UV de media precisión);
  - UV0 = (ao, rim).
- `M_Arbusto_SC` (unlit, dos caras):
  - Custom `ArbVS`: crecimiento + ondulación + pivote en la base;
  - Custom `ArbPS`: modelo C en el espacio local de la planta + bruma;
  - perillas en el vector `GrowA` (GrowDur, Hold, Cycle, ManualGrow ≥ 0 congela el crecimiento).
- Un MI por forma; cielo y arena con `M_ArbFondo_SC` / `MI_ArbCielo_SC`.
- Nivel = copia de `Test_QuestCtrl` sin sus BP: 18 actores (8 plantas: a 2,5 m ×1, a 6,5 m ×1,6 y a 12 m ×2,6).
- Fuentes: `tools/arbusto_attract/unreal/` (export_unreal, gen_fbx, gen_specs, hlsl/, ue_mat.py) y los archivos en `VR_Test/Saved/ClaudeScripts/Arbustos/`.
- Trampas:
  - la entrada de los nodos Transform/TransformPosition se llama `None`;
  - los vectores que entran como float4 al Custom van por la salida `RGBA`.
- Falta: su veredicto en VR Preview y medir en el Quest (APK solo con su orden).

**2026-11-24 TK-59b — animación arreglada (Beltrán: "entrada tosca, cambia de velocidades; salida rapidísima").**
- Causa medida: claves del VAT espaciadas por "apertura" → las últimas 2-3 abarcaban 40-65 cuadros de sim (10-26x más recorrido por clave = salto de velocidad); la curva era ease-out (arranca a velocidad máxima); la salida era rebobinar en 1,5 s.
- Arreglo: `export_web.py` KEYING=arc (claves por recorrido real, misma forma inicial y final) + Catmull-Rom en ArbVS + curva u=6t²-8t³+3t⁴ con emergencia em=u + salida propia (bordes primero, caída, asentarse en la arena).
- Perillas: GrowA=(Entrada 10, Pausa abierta 6, Salida 12, Manual -1|0..1|1..2), GrowB=(Pausa cerrada 3, Cierre 0,6, Caída cm 14, Desfase 0,35).
- Texturas nuevas `T_Arb*{Pos,Nrm}2_SC` (import_file no sobrescribe); las `*_SC` viejas quedan sin uso, NO borrar sin orden.
- Réplica numpy del shader para medir velocidad sin editor: scratchpad anim/arbvs_sim.py (gráfico en out/tela/velocidad_antes_despues.png).
- El lab web también tiene la curva de entrada nueva (sin salida: en el lab las plantas se quedan).

**2026-11-24 v3 "pétalos" (Beltrán: "es solo un cambio de escala; debería crecer de 0 formando sus pétalos").**
- Causa: la sim de Blender (flor_tela.py) arranca con TODOS los discos ya formados en un capullo de 0,6 m (la mitad del final); de 0 al capullo era escala del shader = casi todo el movimiento visible.
- Arreglo en shader (sin volver a simular): pétalo = disco de tela; vértice iv = ((d*L+l)*NR+r)*NT+c (LOD0 = orden de la sim). Cada pétalo con su tiempo (desfase por disco, centro/arriba primero) y largo visible Lp: lee el vértice de la fila r*Lp del mismo pétalo → la tela nueva aparece en el borde. Salida inversa (exteriores primero, se recogen + caen). Núcleo escala 0,25→1.
- Grillas: monticulo (9,4,16,56), ola (6,4,16,56), abanico (12,3,16,56); LOD1 NT/2; LOD2 9 filas, NT/4, 1 capa.
- Lab: `?loop=1` (ciclo como Unreal) + perillas `stagger birth hold exit rest droop`. Prototipo numpy: scratchpad anim/petal.py. Esperando visto bueno de Beltrán en el lab antes de portarlo a ArbVS (Unreal).

**2026-11-24 TK-71 campo (Test_ArbustosCampo) — preparado sin editor, esperando turno del Director.**
- Material NUEVO `M_ArbCampo_SC` (+ MI_ArbCampo{Monticulo,Ola,Abanico}_SC); M_Arbusto_SC NO se toca (Test_Arbustos igual, condición del Director).
- `gen_tiers.py`: mallas SM_Arb<Forma>T1/T2/T3_SC = submallas de la sim que leen la MISMA VAT (UV1 del vértice completo). T1 8k/5,4k/8k, T2 2k/1,3k/2,7k, T3 0,5k/0,3k/0,7k.
- `gen_campo.py`: 299 plantas en anillos (2,5-6 m T1 ×1; 6-14 T2 ×1,6; 14-30 T3 ×2,8), ~684k tris 360°, ~230k en vista; MPC_ArbCampo_SC 13 escalares (ola, tiempos, Density, Radius, PetalMode v2/v3); plan_campo.json.
- `hlsl/ArbCampoVS.hlsl`: ola con retraso distancia/velocidad, pivote de instancia = TransformPosition local→world de (0,0,0) (VERIFICAR en HISM), v3 pétalos con índices por UV1.
- Turno: fase 1 imports+MPC+material (ue_import mesh, ue_mpc, ue_mat WHICH=M_ArbCampo_SC, ue_mi) · fase 2 duplicar Test_Arbustos → Test_ArbustosCampo, quitar las 8 plantas, ue_campo.py (probar primero __ONLY__=ArbOlaT3: PerInstanceSMData por texto), motas SM_ElegMotes*_SC.

**TK-71 HECHO (24-11, turno 20:58-21:45):** `Test_ArbustosCampo` abierto y guardado, 19 actores (9 `ArbCampo_*` de `BP_ArbCampo_SC`, 299 arbustos). Ola y pivote verificados por capturas (`Saved/ClaudeScripts/Arbustos/campo_grid.png`, `wave_strip.png`). Avisado al Director para VR Preview. Pendiente: motas de Mind (necesitan `ApplyMotes` de EntornoElegante), niebla de altura, stat unit (no se puede leer por MCP: lo mira Beltrán), juicio de Beltrán. Trampas nuevas (en toolsets.md): `PerInstanceSMData` no se escribe → BP con CS + `AddInstances`; transforms por set_properties = formato location/rotation/scale del MCP; `ParameterId` de CollectionParameter no se escribe.

**24-11 noche: Beltrán RECHAZÓ el campo VAT en VR Preview** ("se ven horribles como material y la geometría es durísima… me replanteo si es el camino"). Referencia: `Saved/ClaudeScripts/Arbustos/ref/ref_beltran_campo_rosas.webp` (campo de rosas/nubes de tela gruesa enrollada, luz que atraviesa, bruma durazno-rosa-lila). Propuesta del Director: flor POR FÓRMULA en el VS + sombreado de Mind. v1 hecha en `web/arbusto-lab/rosa.html` (WebGL2; ?view=close|grow|field, ?g=0..2, ?capture): 22 pétalos en espiral áurea, cada pétalo arco con curvatura a(t)/b(t), punta redonda, borde que se dobla; crece del centro afuera y cierra los exteriores primero; opaca 2 caras, 4.862 v/flor cercana. Capturas en `Saved/ClaudeScripts/Arbustos/rosa/` (con Edge headless: `msedge --headless=new --use-angle=d3d11 --screenshot`). Falta: grosor de tela, masa continua (más flores), forma más de nube enrollada que de rosa. Espera el juicio de Beltrán.
