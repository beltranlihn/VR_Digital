---
name: dsl-read-oculta-pines
description: read_graph_dsl solo imprime el pin exec primario — eventos cableados por Started/Completed se ven vacíos y parecen código muerto
metadata: 
  node_type: memory
  type: reference
  originSessionId: 762af0de-ebc6-4dc0-be4b-a2749a94a879
  modified: 2026-08-03T15:24:35.835Z
---

🔴 **`read_graph_dsl` solo imprime el pin exec PRIMARIO.** Un evento cableado por `Started`, `Completed`, `CastFailed` o `Is Not Valid` aparece **sin cuerpo**, como si fuera código muerto. También oculta los caminos que **convergen** (dos exec a un mismo destino: muestra uno solo), y miente con el **prefijo de clase** cuando dos BPs tienen funciones homónimas.

Costó tres desvíos en un día (2026-08-03): se dieron por muertos los eventos de input de `BP_BrushTool`, `BP_CalibProbe` y `BP_Instructions` — y eran **el patrón que sí funciona**. Eso llevó a inventar una Input Action propia que nunca disparó.

**Regla:** ante un evento o rama que el read muestra vacío, `get_node_infos` del nodo y mirar `connected_pins` de **cada** pin de salida antes de concluir nada. Ver [[soul-charger-declarado-no-aplicado]] e [[input-vr-receta]].
