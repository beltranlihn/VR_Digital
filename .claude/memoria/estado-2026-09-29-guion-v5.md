---
name: estado-2026-09-29-guion-v5
description: "GUION V5 (docs/GUION-V5-2026-09-29.md, sin commit): obra completa ~14:15 con Hall circular, fantasmas grabados, baldosas, anillo contenedor, regreso al Hall; siguiente paso = prototipo web interactivo"
metadata:
  node_type: memory
  type: project
  originSessionId: 4e6c96c4-8fb5-4b5e-a4f1-3786731604db
  modified: 2026-09-29T12:59:58.381Z
---

**Qué es:** el guion narrativo + development de toda la obra, escrito con Beltrán el 2026-09-29, en `docs/GUION-V5-2026-09-29.md`. Reemplaza al V4 cuando se apruebe. **Todavía sin commit.** Siguiente paso acordado: **el prototipo web interactivo** que recorre este guion.

**Decisiones de Beltrán tomadas en la conversación** (todas quedaron escritas en el doc):
- **Inicio:** niebla azul con partículas que se arremolinan con las manos translúcidas. Después el título SOUL CHARGER + *A VR Interactive Biofeedback Experience by Alma Digital*. El play llega **por OSC desde la PC** (en pruebas, arranque automático).
- **Viaje:** 25 s, con `VO_01` (preguntas retóricas). Luego el portal redondo cálido tras el vidrio esmerilado, "Soul Charger Center", el timbre con slider radial `FX_CARGABELL` y las puertas `FX_DOOROPEN`.
- **Hall:** bienvenida → tomar el sensor (define la mano hábil) → elegir el alma → explicación con **las 5 baldosas del Hall** (cada una se eleva 2-3 cm, se ilumina un poco y su nombre aparece encima con el material de los títulos; **no flotan**) → nace el HUD → puerta de salida → Centro.
- **Anillo contenedor:** `SM_ChargeRing_SC` **contiene a la proto-ameba**. Lo que se mueve es el anillo (se ancla al HUD, se desprende para cada carga, va a la carta). **No más anillos de cinta.**
- **Instrucciones demostrativas** (sin marcos ni paneles):
  - un **fantasma grabado por Beltrán con los mandos** (grabador en VR), reproducido **entrecortado a ~11 poses/s con estela de ecos**;
  - una línea de texto mínima;
  - el botón real brilla;
  - termina cuando el usuario hace el gesto.
- **Entering:** ~20 s de **exploración libre** del biofeedback antes de que arranque el pacer.
- **Cortafuegos en TODA espera**, incluso las que termina el usuario (SAVE de melodía y dibujo: forzado a los 120 s).
- **Cada etapa aparece por capas:** entorno → Alma → elementos → herramienta. En Attracting: Alma, luego el gusano, luego las esferas.
- **Final:**
  - negro → portal → **de vuelta al Hall**;
  - la **carta** personal (las 5 baldosas encendidas);
  - la pregunta de Alma;
  - tu alma sale primero por la puerta del comienzo;
  - la **constelación + créditos en la niebla azul** (la salida), y la obra queda en el estado del inicio.
- **Sensor:** desaparece para siempre al terminar el dibujo; vuelven las manos.
- **Duración ≤ 15 min:** el final se acortó a ~1:55 (lo pidió él) + recortes chicos. Presupuesto ~14:15.
- **VO:** en inglés, integrando su guion antiguo (frases 📜) y **partidos en clips** que disparan acciones.

**Abierto** (§12 del doc): variante del velo, color y cierre de Recognizing, textos de VO, si la barra del HUD sobra, pregunta final con o sin elección, créditos.
**Para explorar juntos en el prototipo web** (§11b): la animación de las baldosas, el anillo (¿gira?), el desprendimiento y la carga, la carga final, la carta, el fantasma y su estela, el velo.

**How to apply:** al retomar la narrativa, leer primero el doc (es largo: ~1100 líneas; buscar por sección). No rehacer el análisis. Los IDs de sonido (`FX_*`), háptica (`HAP_*`), VO (`VO_nn`) y VFX (`VFX_*`) de ese doc son los que Beltrán usa para crear assets. Relacionado: [[estado-2026-09-28-guion-v4]], [[estado-2026-09-29-recorrido-v4-cortes-negros]].

## Prototipo web = timeline editable (2026-09-29 noche)
- Artifact https://claude.ai/artifact/1BGkcExUptjr3U9Snjy1xd (v4). Archivos en `web/prototipo-narrativo/`: `world.js` (escena), `timeline.js` (motor + editor), `guion.js` (el guion como datos: momentos + clips anclados). `app.js` ya no existe.
- El estado del mundo es función del tiempo (se puede recorrer). Esperas = gates: en vivo sostienen lo que sigue; simuladas duran lo esperado.
- Los cambios de Beltrán (tiempos, anclas, cortafuegos, TEXTOS de VO) se guardan en la base del artifact: colección `timeline`, doc `main` (`edits` = [{uid, d, dur, fw, at, text}], `plan` = tiempos de cada momento). Leerlo con ArtifactData get para pasar sus ajustes al guion .md.
- v5 del artifact: audios reales por ID (VO/FX/AMB). Beltrán los suelta en la página (el nombre del archivo = el ID; soltar sobre un clip lo asigna a ese sonido). Van como asset JSON `{format:'sc-audio-v1', name, mime, b64}` (los assets no aceptan audio) y la base guarda `audio/<ID>` = {asset, name, dur}. Una VO con audio dura lo que su audio (+0,3 s). Si él me manda archivos, puedo subirlos yo con el mismo envoltorio (Artifact asset + ArtifactData set).
- v7: guardado reforzado (localStorage al instante con fecha + base a 1,2 s; flush al cerrar; gana lo más nuevo; ajustes de uids que ya no existen se conservan como huérfanos; respaldo `timeline/bk-AAAAMMDDHHMM` antes del primer cambio de cada sesión). 🔴 Al editar guion.js, NO renombrar keys de clips/momentos: son las llaves de sus ajustes. Botón "Voz: texto + audio / solo texto / solo audio". El sonido se enciende solo si la obra tiene audios.
- v9: LOCATORS (uno por acto + los que agregue él con M o "+"; arrastrar = escala k de la parte anterior, lo posterior se corre; guardados en `locators`), panel ESTÉTICA por parte que sigue al cabezal (niebla, cielo, suelo, partículas, velo, luz del Hall; guardado en `look`), ambientes como barras hasta el siguiente, FX con wav duran lo del wav sin empujar el momento. Los `look` que elija son para llevar a los materiales de Unreal.
- v13 (noche 09-29): 60 VO generadas con ElevenLabs (voz "Soul Charger Woman" vJQtyq8I9JyhL0Xpkd5I, eleven_multilingual_v2, mp3; key en ~/.elevenlabs/api_key.txt, script scratchpad el_all.py) en Escritorio/"Soul Charger VO". + 9 ambientes, PadM1 (AMB de Attracting, loop = 1 vuelta 5,333 s), M1S1-20 = FX_ORB_1..20, y los FX de Recursos/Music/Export/FX (mapa en bundle.py: HeartFinal→FX_CHARGE_2, BreathCount→FX_BREATHCOUNT por ciclo del pacer, Charge1→FX_CHARGE). Subidos como 3 assets-paquete JSON (sc-audio-bundle-v1) + docs audio/<ID> {asset, part}. Guion: V3 = PAD_M1 (sin ambiente), V4 = AMB_07, AMB_09 entra en 9.7. Con audio, manda la duración del audio (VO y FX).
- v19: 🔴 regla de Beltrán: TODA demostración (fantasma) va con una voz que dice qué hacer. Agregadas VO_01d (timbre), VO_04b (elegir), VO_27d (esferas), VO_32d (dibujo), generadas con Soul Charger Woman y subidas en sc_audio_4 (docs audio/VO_01d…). También en docs/GUION-V5 (tabla de VO + regla).
- v20: el momento 2.7 (Hall, las cinco etapas) quedó en pasos: 2.7 (intro VO_06a) · 2.7a-e (un paso por etapa: clip PASO de 4,5 s en la pista Interacción manda el ritmo; VO_06b-f, TILE, LABEL, LUZ y FX arrancan al inicio del paso) · 2.7f (VO_06g + las baldosas bajan). Las keys viejas 2.7/VO_06b… ya no existen (no había ajustes de Beltrán ahí).
