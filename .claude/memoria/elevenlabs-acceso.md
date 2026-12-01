---
name: elevenlabs-acceso
description: "ElevenLabs API — la clave de Beltrán vive en ~/.secrets/elevenlabs.txt (fuera del repo); voz de Alma = \"Soul Charger Woman\" (vJQtyq8I9JyhL0Xpkd5I)"
metadata:
  node_type: memory
  type: reference
  originSessionId: 8c9dac66-9985-48f2-b0ad-4c76bf588735
  modified: 2026-09-30T23:49:54.919Z
---

API de ElevenLabs (2026-10-01): la clave está en `C:\Users\beltr\.secrets\elevenlabs.txt` (fuera del repo, nunca copiarla a archivos versionados ni mostrarla). Uso: header `xi-api-key: $(cat ~/.secrets/elevenlabs.txt)` contra `https://api.elevenlabs.io/v1/...`. Verificado con `GET /v1/voices` (HTTP 200, 53 voces). El endpoint de suscripción no devolvió plan/cuota (probable permiso limitado de la clave).

Voces del proyecto: **Soul Charger Woman** `vJQtyq8I9JyhL0Xpkd5I` (Alma; con ella se hizo VO_12c y VO_34c) · Soul Charger Voice `YrCykMKNPEP3LFhKsmhB`. Las VO de la obra van en wav 48 kHz mono, textos in-headset en inglés ([[soul-charger-textos-in-headset-ingles]]).

⚠ Beltrán pegó la clave en el chat el 10-01: quedó en el transcript → sugerirle rotarla cuando termine la tanda.

**Receta en uso (10-01, "la S2"; SIN de-esser por pedido de Beltrán):** Soul Charger Woman · `eleven_multilingual_v2` · stability 0,75 · similarity 0,80 · style 0 · speed 0,85 → 1,0 → **0,925 (v4, 10-01: "intermedia")** · speaker_boost on. Formato: el plan (Free/Starter) solo deja `pcm_24000`/mp3 128 (pcm_44100 = Pro, mp3 192 = Creator); 24 kHz sin pérdida suena igual al mp3. Las "s" duras son de la VOZ (medido: igual en mp3 y sin pérdida, en los 4 modelos; Flash y v3 peor, Turbo algo mejor; el remix de la voz las EMPEORA +2-4 dB). Lo único que las baja: post con ffmpeg `highpass=f=70,deesser=i=0.7:m=0.6:f=0.5:s=o,treble=g=-2.5:f=7500:t=s,aresample=48000:resampler=soxr` (−17 dB en el pico de sibilantes) → wav 48 kHz mono. Pruebas en `VR_Test/Saved/ClaudeScripts/voces_vo01a/`. No usar voces diseñadas nuevas: Beltrán las encontró inestables y de baja calidad.

**10-01, tanda final:** Beltrán prefería el remix `SC_R2_eterea_2` (5.º archivo), pero no se pudo guardar: cuenta en 11/10 voces propias y él NO va a borrar más. Las 64 VO de la lista nueva (`docs/VO-SOUL-CHARGER-2026-10-01.md`, datos en `VR_Test/Saved/ClaudeScripts/vo_final/vo_lista.json`, generador `gen_vo.py <voice_id>`) se generaron con **Soul Charger Woman + receta S2, SIN de-esser** (Beltrán: "tú no le hagas nada de de-esser") → `Escritorio/Soul Charger VO 2026-10-01/` por acto, wav 24 kHz mono; él las mezcla en Ableton antes de Unreal. Créditos aprox.: 30.000 en la cuenta (dato de Beltrán).
**v3 (10-01):** VO_01d también eliminada → 60 clips, velocidad 1,0, voz total 4:21; `gen_vo.py` lee la velocidad de `VO_SPEED` (default 1,0). En la VO_12c v3 "inhale" cae a 2,66 s (< LeadIn 3 del pacer → al instalarla hay que retrasar el arranque de la cuenta ~0,34 s; ver TURNO4.md).
**v4 (10-01):** velocidad 0,925 (intermedia), 60 clips, 4:33. VO_12c v4: "inhale" a 2,11 s, dura 2,93 s.
**10-01, "voz original de Alma":** los `Recursos/Audio/VoiceOvers/Voice Over 1..33.mp3` también son de ElevenLabs (sello Lavf60.16.101); comparando timbre (log-mel/MFCC) contra las muestras de todas las voces de la cuenta, la más cercana es **Soul Charger Woman** (7,7 vs 9,5 la siguiente) = la misma que usamos; la clave no tiene `speech_history_read` para confirmar modelo/ajustes. Carpeta extra `Escritorio/Soul Charger VO 2026-10-01 - voz original Alma` a velocidad 0,95 (4:31). `gen_vo.py` acepta `VO_DIR` y `VO_SPEED`.
