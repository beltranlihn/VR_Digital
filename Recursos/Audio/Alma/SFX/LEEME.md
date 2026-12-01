# Efectos de Alma (2026-11-21)

Sonidos de entrada, salida, viaje y presencia de Alma para el laboratorio `web/alma-lab/`.
Generados con ElevenLabs (`POST /v1/sound-generation`, `prompt_influence` 0,45, `pcm_44100`), **sin ningún proceso**:
el PCM de la API se guarda tal cual. Dos tomas de cada uno (`_t1`, `_t2`). Generador: `tools/alma_lab/gen_sfx_alma.py` (ahí están los textos).

| Archivo | Para qué | Duración |
|---|---|---|
| `Alma_In_Bloom` | entrada Bloom (crece desde una semilla) | 2,5 s |
| `Alma_In_Drop` | entrada Drop (gota que se condensa) | 2,2 s |
| `Alma_In_Gather` | entrada Gather (las motas se juntan) | 3,0 s |
| `Alma_Out_Exhale` | salida Exhale (exhala y se pliega) | 2,2 s |
| `Alma_Out_Implode` | salida Implode (succión hacia adentro) | 1,6 s |
| `Alma_Out_Scatter` | salida Scatter (se deshace en motas) | 2,8 s |
| `Alma_Move_Glide` | viaje Glide | 2,5 s |
| `Alma_Move_Arc` | viaje Arc | 2,5 s |
| `Alma_Move_Fold` | viaje Fold (se pliega, vuela, se abre) | 2,0 s |
| `Alma_Presence` | zumbido de presencia, en bucle (opcional) | 8,0 s |

🔴 **La API devuelve ESTÉREO** (wav de 2 canales, 44,1 kHz). Si se guarda como mono, el archivo dura el doble y suena una octava abajo.
`tools/obra_v6/gen_sfx_v6.py` los había guardado como mono; el Director corrigió los encabezados de los 57 `SFX_V6_*.wav` y el generador (2026-11-21).
