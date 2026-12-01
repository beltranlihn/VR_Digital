---
name: nota-en-negativo-provoca-rebuilds
description: "Una nota que dice \"X no funciona\" se recuerda como \"X no existe\" y provoca reconstruir desde cero; hay que nombrar la pieza exacta que falta"
metadata: 
  node_type: memory
  type: feedback
  originSessionId: 1c3bd192-4a6d-4153-819b-f49267d5f061
  modified: 2026-08-14T23:26:22.896Z
---

En Soul Charger, `assets-existentes.md` decía *"`IA_Grab_*` existen pero no están mapeadas → no asumas que funcionan"*. Es **cierto**, pero yo lo convertí en *"no hay grab"* y estuve a punto de construir un sistema de agarre desde cero. La realidad: **el grab del template estaba entero** en `BP_VRPawn_SC` (los 4 eventos `IA_Grab_*`, `GetGrabComponentNearMotionController`, `TryGrab`/`TryRelease`, el `BP_GrabComponent` y los cubos de ejemplo). Faltaba **una línea de mapeo a tecla**. Lo cazó Beltrán: *"el VR pawn ya tiene un sistema de grab que funciona, sólo que está con el otro botón"*.

**Why:** es la causa raíz del reclamo que Beltrán ya hizo dos veces — *"no crees cosas desde cero si ya existen"*, *"replicar, replicar, replicar"*. El problema no fue no leer la nota: fue que la nota estaba escrita en negativo y borraba la distinción entre "falta lógica" y "falta un dato".

**How to apply:**
1. Al escribir una nota de estado usar **cuatro estados**, nunca dos: *no existe* · *existe la lógica, falta el DATO* · *cableado sin probar* · *probado en visor*. Una nota en negativo tiene que **nombrar la pieza exacta que falta**.
2. Cuando Beltrán contradice una nota mía sobre su propio proyecto, **ir a mirar el asset**, no defender la nota. Su memoria del proyecto le gana a mi documentación.
3. El control positivo sirve y hay que usarlo: antes de concluir que los `IMC` estaban vacíos, validé el método de lectura contra `IMC_Continue`, que sí devolvió sus mapeos. Sin eso habría sido otra conclusión falsa.

Canónico en el repo: paso 2.b del protocolo de arranque en `.claude/skills/unreal-vr/SKILL.md`. Relacionado: [[no-reimplementar-scripts-de-la-skill]], [[soul-charger-declarado-no-aplicado]].
