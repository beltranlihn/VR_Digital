---
name: entorno-breath-elegante
description: "Test_EntornoElegante (22-11): el valle de Breath elevado (lomas que se transforman, motas de Mind, respiración que controla el entorno, aire de la boca). Estado al cierre del 22-11, assets, perillas, qué aprobó y qué rechazó Beltrán, pendientes"
metadata:
  node_type: memory
  type: project
  originSessionId: de0f035b-a9ce-4b9b-8f21-0e01555624fa
  modified: 2026-11-22T21:57:52.138Z
---

**Qué es.** Un nivel de prueba, `/Game/SoulCharger/EntornoElegante/Maps/Test_EntornoElegante`, nacido el 2026-11-22 cuando la prueba SixNFive no funcionó ([[entorno-lomas-sixnfive]]). Pedido original de Beltrán:
- tomar el entorno de Breath y "elevarlo en elegancia y profesionalismo";
- siluetas hermosas, "que no se sienta videojuego, que se sienta surreal";
- sin fog;
- una malla sin polígonos visibles y óptima para Quest.

Referencias en `docs/entorno-breath-elegante/ref/`.

**Estado al cierre del 22-11: Beltrán lo probó en VR Preview y lo aprobó por partes.** Sin APK ni commit. Todo lo nuevo vive en `EntornoElegante/`, en copias, sin tocar Breath, Mind, la Obra ni SC_Breath. El nivel tiene 15 actores:
- `EntornoElegante` (`BP_EntornoElegante_SC`): terreno, cielo, polvo y motas.
- `Elegante_BreathRig` (`BP_BreathRig_SC`, configuración de Test_Breath).
- `Elegante_Aire` (`BP_ElegAire_SC`).
- `Elegante_Rig` (`BP_SeqRig_SC`).
- PlayerStart.
- Las referencias B0 de Breath, ocultas.

**Por capas (lo que hoy está prendido):**
1. **Terreno** (`SM_ElegE5f_SC` + `M_ElegTerreno_E5_SC`, 126k vértices).
   - Tres poses horneadas A/B/C, cada una con su luz, que se funden en el VS. Periodos 113/157/203 s más un campo por azimut. Las poses viven en las texturas `T_ElegPoses*5f_SC`.
   - Una onda viaja por las crestas.
   - 12 filas de lomas. La primera fila son lomas sueltas a 30-58 m con pasos entre ellas; la altura crece desde el frente hacia el horizonte, a 3 km. La planicie del asiento es fija en 0-6 m.
   - El sol está en yaw 45, a 13°.
   - Ondas de viento procedurales en el PS, sombra de contacto y separación de tono por capa.
   - Generador: `tools/entorno_elegante/` (`eleg_model.py`, `comps_e5.py`, `build_codes.py`, `hlsl/`). Notas en `docs/entorno-breath-elegante/E4..E7`, más el tracker `BP_EntornoElegante_SC.md`.
2. **Motas de Mind** (aprobadas). Son la copia de las 3 capas de `BP_FluidMedium_SC` (`SM_ElegMotes*_SC`, `M_ElegMotes_SC`, `MPC_ElegMotes_SC`) más una 4.ª capa `MotesVFar` de 400 m que se pierde entre las lomas.
   - Curl suave: CurlAmt 60, CurlScale 70, CurlSpeed 0,12.
   - MoteSize 0,67 (lo puso Beltrán).
   - El polvo propio E6/E6c (componente `Dust`) quedó OCULTO; no se borró.
3. **Respiración** (aprobada: "está súper").
   - El entorno lee `MPC_Breath` (`Signed`, `On`) con el mapeo EXACTO del metaball: `Rest + On·S·lerp(Rest−Exh, In−Rest, smoothstep((S+1)/2))`. Sin seguidor extra; el tick va después del rig.
   - Valores (inhalar / exhalar / reposo): MorphAmt 0,14 / 0,83 / 0,485 · MorphSpeed 4 / 10 / 7 · ReliefScale 0,7 / 1,4 / 1,05.
   - La fase del morph la integra el BP, así que no salta.
   - Los 10 colores tienen 3 versiones. Reposo = los de 4-Color.
4. **Aire de la boca.** Es la copia de `BP_BreathAir_SC`, con SOLO los puntitos: Beltrán rechazó las estelas, así que `TrailAmount` está en 0.
   - Los tintes quedaron claros, con intensidad 2. Si los quiere exactamente como en Breath, se ponen en (1, 1, 1).

**Perillas de `BP_EntornoElegante_SC` por categoría:**

| Categoría | Qué controla |
|---|---|
| 4-Color | Colores: ColLit…SkyGlow + `bCustomColors` |
| 7-Movimiento | Poses y onda de crestas |
| 8-Textura | Ondas de viento, contacto y separación de capas |
| A-Polvo | Polvo propio (oculto) |
| B-Motas | Motas de Mind |
| C-Respiracion | Respiración |
| C-Simulacion | `bSimBreath`; siempre apagado al entregar |

El aire tiene sus perillas en D-Aliento, dentro de `BP_ElegAire_SC`.

**Pendientes:**
- Medir en el Quest (no hay APK sin su orden). Costos estimados:
  - VS del terreno ~300 instrucciones; PS 163;
  - motas con un overdraw de 1-2 %.
- Posibles siguientes pasos que propuse y que él NO pidió aún:
  - las motas del entorno atraídas por la respiración;
  - los velos de aliento;
  - traer el metaball, que él dijo "todavía no".
- Assets sin uso para limpiar cuando lo diga: mallas y texturas de E4/E5/E5b/E5c/E5d/E5e, `SM_ElegPolvo*_SC`, y 936 MB de cuadros del reel en `Saved/ClaudeScripts/EntornoElegante/reel/`.
- ReliefScale 1,4 lleva la pendiente a ~64°: vigilar si se ve una cara "parada".

Lecciones de esta tanda: [[entorno-elegante-lecciones]].
- **23-11:** Beltrán pidió poner el metaball optimizado ([[metaball-optimizado]]) en Test_EntornoElegante, empaquetarlo y probarlo.
  - Variante nueva `entornoelegante` (com.almadigital.entornoelegante).
  - Medición por capas con -MBPerf.
- **MEDIDO en el Quest (23-11), APK `entornoelegante` con el metaball optimizado (`Elegante_Metaball`; 17 actores, incluido `Elegante_Perf`, que solo actúa con -MBPerf).**
  - Todo: 10,6 ms GPU a 72 fps, pero el visor sube el reloj a 545-599 MHz. A 456 MHz serían ~12,7 ms, cerca del tope de 13,9.
  - Por capa a 456 MHz: terreno ~4,5-5,8 ms (lo más caro), metaball ~2-3, motas ~0,8-2, aire ~0, cielo más base ~3,2.
  - Contra Breath original: 9,4 ms. Si hay que recortar, la palanca es el terreno: 126k vértices con VS de 3 poses + 6 lecturas de textura.
- **23-11, pedidos tras verlo en el APK:**
  1. Velocidad: "al cambiar la velocidad cuando inhalo o exhalo es como que cambiara de seed… intensísimo". La fase salta; inhalar = más lento y exhalar = más rápido, SIN saltos.
  2. Optimizar el terreno sin cambiar el look.
  3. Arreglar las costuras del metaball.
  - Reparto: el agente del entorno hace 1 y 2; el del metaball hace 3, offline primero y al MCP solo con turno. Un solo APK al final.
- **E9 (23-11, 02 h):** APK conjunto instalado, con velocidad sin saltos (BreathShapeAmt 0: solo respira la velocidad), terreno en 9 sectores con densidad por azimut (GroundS0..S7 + GroundSC; bTerrainSectors) y costuras del metaball arregladas (M_BreathBlobMesh_Opt2_SC).
  - Medido en ms crudos: terreno de frente 3,42 → 2,69 (−21 %); atrás 5,23 → 3,14 (−40 %).
  - "Todo, frente" = 10,88 ms crudos (~13 ms a 456 MHz). A 72 fps, pero con poco margen.
  - Lo que queda del terreno de frente es costo de PÍXEL (media pantalla × PS ~120 instrucciones). Próximas palancas: el PS del terreno, y revisar por qué la base (cielo + app) cuesta ~3,2 ms.
  - Medidor: BP_ElegTerrPerf_SC (-TerrPerf) + `tools/entorno_elegante/medir_terrperf.sh`.
