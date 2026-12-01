---
name: mind-tres-versiones-2026-11-16
description: "2026-11-16 Mind repensado con Fable (jurado VR) → 3 versiones construidas para elegir: Test_Mind_Drift/Still/Lantern, un director BP_MindDirector_SC (Mode 0/1/2); Simulate+PIE ok; falta visor; sin commit"
metadata:
  node_type: memory
  type: project
  originSessionId: 444917eb-305c-4d96-a6c7-f844fd324e75
  modified: 2026-11-20T23:01:25.380Z
---

Beltrán (11-16): Mind no lo convence ("mirar es aburrido", Feed "tosco": crece de golpe al final; protoamebas de colores "nada que ver"). Pidió revisión con Fable 5.2 en alto (perfil jurado de Venice/Tribeca/Sundance) y luego: **"Construye las 3 versiones. Así puedo elegir la mejor."**

Construido (no se tocó Test_Feed ni Focus/Thoughts):
- `BP_MindDirector_SC` (ficha `blueprints/BP_MindDirector_SC.md`), perilla `Mode`:
  - 0 `Test_Mind_Drift` La corriente (idea de Beltrán: avanzar, mirar amebitas con palabra, las no miradas quedan atrás) — la que recomendó Fable;
  - 1 `Test_Mind_Still` Aguas quietas (quietud trae amebitas, manos revuelven);
  - 2 `Test_Mind_Lantern` La linterna (la mirada alumbra, notas pentatónicas).
- Carga gradual por paquetes + resorte; amebitas lilas `M_MindMote_SC`; sonidos sintetizados de prueba `SND_MindBead/Note` (Beltrán ofreció ElevenLabs para los definitivos).
- `EEGIn` = entrada para el sensor (con y sin sensor).

Estado: Simulate (las 3) y PIE con pawn (Drift) sin errores; capturas `Saved/ClaudeScripts/MindVersions/*_pair.png`. ⬜ visor (mareo del avance, tamaños), costo Quest, sonidos ElevenLabs, espiral final; **sin commit**. Si elige una, reescribir guion §7.3 y VO_20.

🔴 Beltrán (11-16 noche): "Déjalos así, los reviso mañana" → el 11-17 los prueba en visor; NO tocarlos antes. Quedó cargado Test_Mind_Drift; bDebugAuto false en los 3.

**Why:** Mind sin sensor llevaba semanas sin convencer; Beltrán quiere comparar en visor.
**How to apply:** antes de tocar, leer la ficha; tunear por instancia en cada nivel. Relacionado: [[mind-sin-sensor-tres-caminos]], [[estado-2026-10-29-feed]], [[attracting-sera-instrumento]].

**11-20: Beltrán eligió La corriente (Test_Mind_Drift).** Ajustes hechos y verificados en el editor (detalle en la ficha del BP): palabra en cada amebita (solo en rango, primero se lee y después se elige), punto de mira, la palabra elegida queda fija bajo la ameba (se van sumando), la ameba crece/ruido/luz mientras recibe + vibración continua, sin escalones, fluido sin sus amebas (Mid y Far a 0), manos de Inner Canvas (`MdHands`). Falta: visor. Sin commit; no empaquetar sin su orden.

**11-20 tercera vuelta (b y c en la ficha):**
- El crecimiento sigue a las partículas de cada amebita: parte con la primera y llega al máximo con la última (`MArrived`/`PSrc`).
- Las amebitas aparecen repartidas: el lado alterna y la distancia y la altura siguen secuencias áureas. El rango de selección se alarga (`SelDist` 650, `SpawnDist` 900).
- Las palabras de las amebitas tienen el mismo tamaño que las que quedan abajo (0,13).
- La ameba **no se vuelve a achicar**: la escala es lineal con lo cargado, unos 7 % por palabra. En la instancia, `RecvScale` 0 y `PulseScale` 0; al recibir solo cambian la luz y el ruido.
- La ameba quedó a la altura de los ojos: `BP_LovingCell_SC_C_0` en z 120 (antes 82). El nivel tiene 16 actores y está guardado.
- Fuentes en `tools/bp_fuentes/MindVersions` (`patch_drift_1120.py` y `1120b`).
- Al cambiar de nivel solo para tocar estructura de BP (gotcha 402); los cambios de grafo se hacen en el mismo nivel.
- El 11-20 noche Beltrán abrió Still y Lantern para revisarlas. Quedó cargado `Test_Mind_Lantern`.

**2026-11-21: cambio de elección.** Para la V6, Beltrán toma como base "la versión 2", donde al quedarse quieto las amebas de alrededor cargan a la central (= `Test_Mind_Still`, Mode 1). La convierte en ejercicio de FOCO: mirar la ameba central la ilumina y calma todo; mirar a otro lado o moverse la apaga y sube el noise de la escena. Ver [[soul-charger-v6-reconstruccion]].
