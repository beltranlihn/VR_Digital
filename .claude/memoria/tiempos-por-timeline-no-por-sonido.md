---
name: tiempos-por-timeline-no-por-sonido
description: "Regla de Beltrán (09-30): toda animación dura lo que dice el timeline; solo la voz en off se rige por la duración de su audio"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 4e6c96c4-8fb5-4b5e-a4f1-3786731604db
  modified: 2026-09-30T15:56:25.770Z
---

Todas las animaciones (aparecer/desaparecer, el pez, el anillo, los botones, los fantasmas, los velos, las transiciones) tienen sus tiempos definidos por el **timeline**: variables de autor en Unreal y clips en la web. **Nunca por el largo del sonido que las acompaña.** El sonido se dispara en el instante del timeline y termina cuando termina; si es más largo o más corto, la animación no cambia.

La **única excepción es la voz en off (VO)**: sus bloques sí duran lo que dura el audio (p. ej. `AlmaTime` = largo de la VO + pausa; las despedidas encadenan VO por su duración).

**Why:** Beltrán va a reemplazar los sonidos provisorios (FX_*) en la web. Si un tiempo dependiera del audio, cambiar un sonido rompería la coreografía que él ajusta en el timeline.

**How to apply:** al construir o revisar una animación con sonido, el tiempo sale de una variable o clip (instance-editable / timeline), nunca de `GetDuration(sound)` ni del largo del WAV. Una duración de VO sí puede salir del audio. Relacionado: [[prototipo-web-sigue-a-unreal]], [[valores-de-test-son-finales]].

**Detalle práctico (fusionado de dos notas duplicadas):** nada de `GetSoundDuration` ni de esperar el fin del audio para cerrar una animación. La espera es una variable (p. ej. `CountTime`, `LeadIn`, `ShowTime`, `FadeOut`); si el sonido es más largo, se corta o se funde según esa variable. Revisado el 09-30: Entering (cuenta, pacer, metaball, herramienta), `SketchAppear`/`SketchVanish`, `BP_GhostPlayer_SC` y la aparición "luz primero" ya cumplen.
