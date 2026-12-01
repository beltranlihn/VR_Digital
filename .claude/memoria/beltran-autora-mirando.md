---
name: beltran-autora-mirando
description: "Beltrán autora MIRANDO, no escribiendo números: el Blueprint es la fuente de verdad y el mundo debe reflejarlo exacto; toda decisión técnica que rompa el preview del editor está mal"
metadata: 
  node_type: memory
  type: feedback
  originSessionId: b7dd38c3-0a25-4b55-8f07-1fe242c11473
  modified: 2026-08-19T14:23:32.671Z
---

**Beltrán ajusta la obra mirándola, en el viewport, sin darle Play.** Y fijó la regla textualmente el 2026-08-19: *"deben quedar exactamente como yo los dejo dentro del BP"*. O sea: **el Blueprint es la fuente de verdad y el mundo tiene que reflejarlo**, no al revés.

**Why:** es artista, no programador. Un parámetro que sólo se ve en Play es un parámetro que no puede ajustar, y una diferencia entre lo que ve en el BP y lo que ve en el nivel le hace perder confianza en todo lo demás. Cuando pasó (los 4 anillos distintos en el BP e idénticos en el world) no era cosmético: bloqueaba el trabajo.

**How to apply:**
- **Preferir siempre la técnica que se previsualiza en el editor.** El nodo `Time` de un material anima en el viewport; un Tick de Blueprint no. Por eso toda la vida visual de Alma y la proto ameba vive en el MATERIAL (WPO con sumas de senos) y no en el grafo — y por eso se descartó Niagara para los anillos pese a ser la respuesta "obvia".
- **Exponer el progreso de una animación como una variable scrubbeable** (`Reveal` 0→1,05) además del disparador de runtime: así ve el trazo dibujarse arrastrando un slider.
- **Un solo lugar donde autorar cada cosa, y decírselo explícitamente.** Cuando un valor vive en dos lados (CDO, template, instancia) se pierde trabajo. Al terminar una mecánica, dejarle escrita la tabla "qué se toca dónde".
- 🔴 **Si el mundo no refleja el BP, es un bug con prioridad, no un detalle** — y la salida suele ser recolocar los actores (con permiso, volcando y restaurando sus valores), no parchear la instancia.
- Corolario del proceso: **medir antes de teorizar**. En esa jornada cinco reportes suyos ("nacen iguales", "se loopean", "se ve raro achicado") tuvieron cinco causas distintas, y en todas la lectura del valor efectivo la encontró en una llamada. Ver [[verificar-estado-estable-no-spawn]] y [[instance-editable-nace-en-cero]].

**2026-11-24 (galería V7):** "La idea es que los tenga en el editor para yo posicionarlos donde quiera. Si no, no tengo margen de ajustar nada y tengo que pedírtelo todo". Regla: todo lo que aparece al Play sale de un actor/punto VISIBLE y arrastrable en el editor (TargetPoints, actores colocados); nada de poses guardadas en un BP que pisen el editor, y el viewport del editor tiene que mostrar lo mismo que el juego (Construction Script). Solo lo relativo por diseño (HUD a la cámara) queda en código, y se le dice cuál.
