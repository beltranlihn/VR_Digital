---
name: verificar-estado-estable-no-spawn
description: "la lección del bug de bIsHUD: verificar la posición del spawn no es verificar la posición estable, y el log no ve lo que el usuario ve — pedir video del visor"
metadata: 
  node_type: memory
  type: feedback
  originSessionId: 94fecb90-ebc3-43ab-802e-b1f7ec9b1b6a
  modified: 2026-08-13T11:33:11.613Z
---

**Tres días perdidos en Soul Charger (2026-08-11 al 13) por verificar la cosa correcta en el instante equivocado.** Beltrán reportó tres veces el MISMO síntoma en el visor (*"solo vi una proto ameba"*, *"se puso automáticamente en mi hud"*, *"nunca vi 5 y no pude elegir"*) y yo di tres diagnósticos distintos y todos falsos, arreglando síntomas inventados. La causa real: `bIsHUD = true` en el CDO de `BP_ProtoSoul` hacía que **cada** candidata se teletransportara por Tick a la posición del HUD frente a la cámara.

**Por qué no lo vi:** mi log imprimía la posición **en el frame del spawn** (5 posiciones distintas, correctas) y yo lo cantaba como "verificado". El Tick las movía al frame siguiente.

**Las reglas que salieron (están en `references/gotchas.md` del repo, que es lo canónico):**
1. Si algo tiene que **quedarse** en un lugar, la aserción va **segundos después**, no al crearlo. Guardia permanente implementada: `LateAudit` (timer 3 s) en `BP_SoulChoice`.
2. Antes de spawnear N copias de un BP, **mirar su CDO**: un flag de comportamiento en true por default convierte cada copia en otra cosa. Hermana de [[instance-editable-nace-en-cero]].
3. 🔴 **Cuando el reporte del usuario contradice al log, el log está midiendo la cosa equivocada.** No insistir con más logs del mismo tipo: **pedir un video del visor**. 16 frames resolvieron en minutos lo que dos días de logs no.
4. **No decir "verificado" cuando lo verificado es un camino que el usuario no recorre** (PIE sin manos ni HMD no ejercita casi nada de VR). Decir qué se verificó y qué no. Beltrán se molestó con razón: *"es un poco molesto que digas que funciona, porque no está funcionando"*.

Relacionadas: [[debugging-instrumento-sin-validar]] (la observación del usuario le gana a mi tooling) · [[soul-charger-declarado-no-aplicado]] · [[soul-charger-esqueleto-estado]]
