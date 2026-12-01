---
name: alma-arquitectura
description: "Alma (la guía de la obra) se rehízo limpia en Core/Alma/ — toda su vida está en el MATERIAL, sin spawn/destroy, y sus puntos son TargetPoints tagueados"
metadata: 
  node_type: memory
  type: project
  originSessionId: 349b4d49-7d90-4eb8-9ca9-3646ee5ab979
  modified: 2026-08-18T13:56:33.042Z
---

**`Core/Alma/BP_Alma_SC` + `M_Alma` + `SM_AlmaSphere`** (2026-08-18) es la versión limpia de Alma, la que guía la obra con voice over. Verificada en PIE por Beltrán. El detalle completo es **canónico en el repo**: `blueprints/BP_Alma_SC.md`. Acá sólo las decisiones que hay que recordar para no reabrirlas:

🔴 **Toda la vida visual vive en el MATERIAL, no en el Blueprint.** Deformación tipo ameba, gradiente, doble Fresnel y el flotar (deriva + giro) son **sumas de senos con frecuencias en relación NO entera**, en World Position Offset. Consecuencias: se ve **animada en el viewport del editor sin darle Play**, y el BP **no tiene Tick** para nada de eso. El precio, que hay que tener presente: **el actor no se mueve, sólo su dibujo**.

🔴 **NO hay spawn ni destroy.** Una sola Alma que se teletransporta y aparece/desaparece. Beltrán lo preguntó explícitamente y esta fue la respuesta: es más simple y **regala la memoria del voice over** (mismo actor, la variable nunca se pierde). Spawnear reabriría toda la clase de bugs de [[instance-editable-nace-en-cero]].

🔴 **Un solo registro de puntos, dos verbos.** Beltrán planteó "dos sistemas, uno de aparición y otro de movilización"; se armó como uno. Un punto de aparición y uno de movilización son el mismo dato — un destino con nombre — y lo que cambia es cómo se llega: **corte** (`AppearAt`) o **viaje** (`MoveTo`). Así cualquier TargetPoint sirve para las dos cosas. Se identifican por **actor tag**, convención `alma_<sala>_appear` / `alma_<sala>_move`; hay 12 colocados en el **persistente** (dos por sala).

⚠ **`GetAllActorsOfClassWithTag` sólo ve lo cargado** → los puntos van en el persistente si hay que llamarlos antes de que la sala se streamee.

**Why:** Beltrán pidió recrear Alma de cero en la etapa limpia ([[soulcharger-version-limpia-v2]]), con una ameba translúcida "tipo noise de TouchDesigner" pero optimizada para Quest. El nodo `Noise` de Unreal se descartó **con los números de Epic** (16 a 80 instrucciones **por octava**, más lecturas de textura): en el vertex shader de Quest no se paga.

**How to apply:** al retomar Alma, leer `blueprints/BP_Alma_SC.md` — tiene el mapa de las 9 categorías de variables, el rig de teclas 3/4/5 (que **sólo anda en Play, no en Simulate**) y las trampas que costaron tiempo: la translucidez a dos caras que se ve "cuadriculada", el borde que salía blanco por sumar en vez de interpolar, y el `Bounds Scale` que hay que subir con WPO. Falta: array de VO con memoria, audios de entrada/salida, reactividad al VO y avisos a otros BPs.
