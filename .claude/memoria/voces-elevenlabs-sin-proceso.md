---
name: voces-elevenlabs-sin-proceso
description: "Regla de Beltrán (2026-11-13): las voces de ElevenLabs van directo, sin ningún proceso de audio; el nivel se ajusta solo en Unreal; tampoco se tocan los volúmenes de sus sonidos"
metadata:
  node_type: memory
  type: feedback
  originSessionId: f9aec743-c26f-4d4e-b51a-0e96cb51e57c
  modified: 2026-11-13T01:14:02.624Z
---

Las voces que genero con ElevenLabs van **directo, sin ningún proceso**: nada de normalizar (loudnorm), filtrar, de-plosivo ni
remuestrear. Solo recortadas si hace falta. Se usan tal cual en Unreal y se le pasan tal cual a él. El nivel de la voz se ajusta
**dentro de Unreal** (multiplicador de volumen del componente), para que encaje con su mezcla. Sus sonidos (SFX, pad) vienen mezclados
de Ableton: **no tocar sus volúmenes en Unreal** (todo a 1).

**Why:** mi loudnorm metió una banda espuria de 12-14 kHz y las voces le sonaron "horribles, sin antipop"; cuando propuse una
limpieza con filtros, dijo que no: prefiere el original de ElevenLabs y mezclar él.

**How to apply:** en Inner Canvas, `tools/innercanvas/gen_vo_ic.py` ya usa `tts_raw` (pcm_24000 tal cual). En otra mecánica o en la
demo (`tools/demo/gen_vo_demo.py` todavía normaliza), preguntar antes de reusar esa receta. Si la voz no se puede subir sin saturar,
decírselo y proponer que él baje el fondo; no comprimir ni limitar la voz. Relacionado: [[ic-recorrido-v2-marco]].
