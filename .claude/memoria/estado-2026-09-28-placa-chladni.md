---
name: estado-2026-09-28-placa-chladni
description: "2026-09-28: entorno de Attracting = SALAR de Chladni pastel (v2); prototipo web docs/historia/prototipos/placa-chladni.html publicado como artifact; sin juicio de Beltrán"
metadata:
  type: project
---

Beltrán pidió un entorno para el secuenciador en la línea del valle y la membrana, sin repetir colinas ni mar. Propuse salar espejo, Chladni y arpa de luz; **eligió Chladni** ("el sonido que crea forma").

Prototipo: `docs/historia/prototipos/placa-chladni.html` · artifact https://claude.ai/artifact/EUUZzbNmfxfHsZhrcE1C2P
- La placa está en el piso, centrada en el usuario. Placa vacía = anillos. Cada slot tiene su modo (múltiplos de `Symmetry` 5, así la suma siempre es un mandala). Poner una esfera suma ese modo y la arena se reordena. Cada nota tiñe las líneas y lanza una onda desde el gusano. `ResponseMode` "nota" = la figura sigue a cada paso.
- La arena se calcula SIN estado: proyección de Newton sobre F=0 en el vertex shader, portable a un material de UE con W0..W7 con nombre.
- Incluye el gusano (raymarch con los slots y colores reales) y el domo como referencia. Futuro actor: `BP_ChladniFloor_SC`.

**Why:** Beltrán autora mirando ([[beltran-autora-mirando]]); mismo patrón que el fluido ([[estado-2026-09-28-fluido-cerebral]]).
**How to apply:** ⬜ juicio de Beltrán · ⬜ visor (WebXR) · ⬜ plan de port + medir (la etapa ya es la más cara). La sesión "Narrativa y guion actualizado" lo va a incluir en el prototipo que une las etapas.

**v2 (mismo día), tras su juicio de la v1: "interesante idea, feo representado".** Pidió nada de neón ni colores ultrasaturados; pastel, claro y agradable; la estética del artista **Six N. Five** (cielos pastel, sol grande y difuso a medio hundir, bruma, mate); el **salar de Uyuni**; y los granos de dos videos de Chladni en Niagara (granos con volumen y luz lateral, apilados en franjas; los vi: youtube heirD2UHyRc y Zeco5kf6fls). Autorizó llevar a pastel también las esferas y el gusano.
Hecho: con la mesa vacía, el salar muestra sus polígonos (Voronoi) con crestas iluminadas por el sol bajo. Las notas suben un orden de 0 a 1 y la sal migra en arco de los polígonos a las líneas nodales. Hay reflejo del cielo por Fresnel ("agua"). Los granos se sombrean como bolitas; paleta pastel propuesta, con la del proyecto como opción. Republicado en la misma URL (v2).

**v3:** Beltrán pidió que el patrón se vaya transformando y que las partículas se vean reorganizándose, como un Chladni real. Además, grano de desierto en el piso (el desierto blanco de *Piratas del Caribe*).
Hecho: la arena pasó a ser una **simulación física en GPU con estado** (texturas float ping-pong). Donde la placa vibra (|F|) los granos saltan y se dispersan; en la zona quieta alrededor de la línea (`QuietZone`) se quedan, así forman franjas y no hilos. La placa recorre las figuras de las notas cada 4,5 s. Sin notas la placa calla y la última figura queda impresa. La arena empieza sobre los polígonos del salar. El port natural a Unreal es un emisor **Niagara GPU**.
🔴 Tres trampas: `pow(x, 2.0)` con base negativa da NaN en GLSL (usar x*x). El panel del navegador en segundo plano **no corre requestAnimationFrame** (frame 0 tras 5 s): para verificar una simulación hay que avanzarla a mano. El blanco sobre blanco no se lee, así que la arena necesita su propio tono con sombra marcada.

**v4 (la vigente):** Beltrán encontró la v3 recargada: *"mucha info entre las partículas y el piso"*. Pidió que el piso tome las figuras, con el efecto de la malla de Heart pero con patrones Chladni en vez de ondas, más textura de grano: *"como si los patrones del salar se formaran con cada sonido"*. Después: *"y no haría lo de los pulsos"*. Lo leí como que no quiere pulso rítmico por paso; queda como perilla `bPulsePerStep`, apagada.
Hecho: **sin partículas**. Membrana polar como `SM_HeartMembraneLite_SC` (192 sectores, 32.641 vértices). Agregar una nota produce **una sola ola** (curva de Heart, `FormTime` 1,6 s) con la forma de su modo, y **talla** crestas finas de sal (`LineWidth` 3,2 cm) en sus líneas nodales. Al sacar la esfera, la figura se erosiona (`FormDecay`). Los polígonos se borran dentro del mandala. Se ve como sal repujada. Tuvo ~60 fps en el panel.
🔴 El paso de ejes UE a three es un **espejo** (determinante −1): invierte el orden de los triángulos de una malla generada en coordenadas UE. Y un corte de texto por marcadores puede llevarse una función del medio (se perdió `hash12`).

**v5 (la vigente):** *"va bastante mejor"*. Beltrán pidió tres cosas: (1) que el patrón cambie **solo al empezar cada vuelta del secuenciador**, porque el BPM es alto; (2) que tenga **relieve como las ondas de Heart**; (3) **textura de granito**, de granos pequeñitos.
Hecho: `commitPattern()` en el paso 0, verificado (una esfera que llega en el paso 7 se ve recién en el 0). Perilla `ChangeOn` con la opción inmediata. El relieve es **geometría** (lomas `exp(-(F/ReliefWidth)²)` × `ReliefHeight` 7 cm en el VS) con la luz desde la pendiente analítica de la misma altura, más una arista fina opcional (`CrestLine`). El granito son motas de tres tamaños y tres tonos (lavanda gris, tibia, clara) sobre el grano, perilla `Granite`.

**v6:** Beltrán: *"No haría que el patrón termine concéntrico en puntitas. Se ve como una textura aplastada"* (las líneas convergían en rayos hacia el centro). Hecho: centro calmo (`CenterCalm` 160 cm): los pétalos de cada modo NACEN a un radio propio (`MR[i]`), como las Bessel J_n de una placa circular real; adentro solo quedan anillos suaves. Más una deformación orgánica fija de la placa (`Organic` 0,5), para que no parezca una textura perfecta.

**EN UNREAL (2026-09-28 noche):** `BP_ChladniFloor_SC` + `M_ChladniFloor_SC` + `T_SaltCells_SC` en `Mechanics/Sequencer/Chladni/`, colocado en `Test_Sequencer` como `GAL_12_ChladniFloor` (en la PlayerStart). El `BP_Ganzfeld_SC` quedó oculto por pedido de Beltrán ("para que no consuma"). Material GENERADO (`scripts/gen_chladni_material.py` → HLSL + json → `apply_chladni_material.py`). Malla de Heart. Compila; el viewport se ve bien. En PIE sigue `CurrentStep` y hace commit en el paso 0 sin errores. ⬜ Falta probar con una esfera real (`Occupant` no se puede setear por MCP), el visor, la medición y la paleta pastel en el nivel (autorizada, sin aplicar). Plan: `docs/historia/PLAN-SALAR-CHLADNI-2026-09-28.md`; tracker `BP_ChladniFloor_SC.md`. 🔴 Gotcha 489: **`execute_tool_script` corre DOS veces** → scripts idempotentes.

**2a pasada en Unreal:** Beltrán pidió líneas más delgadas, quitar la costura con los polígonos y una textura de arena en vez de motas. Después: *"se ve pintado, más puntoso se nota mejor"* y *"un entremedio geométrico con el salar"*. Hecho: crestas por pixel con perfil triangular (`Sharp`); loma suave de geometría; borde del mandala ancho e irregular; centro calmo sin mandala; ondas TRIANGULARES y radio pentagonal (`Geo` 0,8 y `GeoFreq` 1,8); arena horneada `T_SandGrain_SC`. Detalle en el tracker. ⬜ Veredicto de Beltrán.

**3a a 5a pasada (misma noche):** el entremedio con aristas redondeadas se veía "pixelado". Beltrán tuvo que elegir un patrón y probó el recto (pentágonos y rayos): *"qué horripilancia, todavía hay dos patrones, volvamos al ondulado"*. **Vigente:** Chladni ondulado (`Geometric` 0) con crestas finas de ancho uniforme por distancia real (3 cm) y filo; dentro del mandala solo el ondulado sobre arena; los polígonos del salar solo afuera. 🔴 Lección: no mezclar dos vocabularios en la misma zona.

**Cierre:** Beltrán dijo *"dejémoslo así por ahora"* (ondulado). Después pidió paleta pastel y *"las esferas se ven grises"*. La causa estaba en `M_BlobOrb_SC`: la sombra de TODAS las esferas era `ShadeColor`, un color compartido, y al mezclar tonos quedaban grises; además `ShadeFloor` 0,036 las oscurecía casi a negro. Arreglado con `OwnShade`/`OwnShadeDepth` en el director (el CDO queda neutro, en 0); en la instancia `ShadeFloor` 0,45 y `ShadowTint` 0,15. Los valores previos están en los trackers. ⬜ Ideas para integrar las esferas y el gusano al desierto (propuestas, sin hacer). ⬜ Sin commit.

**2026-09-29 (mañana): OPTIMIZADO A 72 FPS.** Narrativa midió Attracting a 36 fps en el APK del recorrido (App 25,6 ms). Beltrán pidió 72 fps "máxima calidad siempre", sin tocar FFR, resolución, PixelDensity ni MSAA.
- Banco por capas: `PerfMode`/`PerfForce` en el material + eventos `ChladniPerf0..9` en el actor. APK `com.almadigital.sequencer`, script `quest_chladni_perf.ps1`.
- Ronda 1: el piso PS pesaba 15,8 ms (mandala 11,2 + acabado 4,9).
- Ronda 2: gradiente analítico + ángulos múltiples + capas salteadas donde aportan menos de 1/500 + camino recto fuera. Resultado **11,43 ms, 72 fps**, con las 8 figuras forzadas.
- `Geometric` quedó sin efecto (el recto está en git `1c36d03`). Gotcha 499. Detalle en el tracker.
- ⬜ Juicio visual de Beltrán sobre el modo 0 nuevo (en la captura solo cambia el 0,24 % de píxeles, en el borde de las crestas).
- ⬜ Gusano y sol en las esferas con Beltrán mirando: `CON_GUSANO` = True en el generador, y medir otra vez con el banco.
