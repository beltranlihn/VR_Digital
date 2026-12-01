# Audio de Soul Charger V6 (generado el 2026-11-21)

Voces y efectos de la V6 según `docs/obra-v6/GUION-V6.md` §12 y §13. **Sin ningún proceso de audio**: ni normalización, ni filtros, ni recorte de silencios (solo cambio de formato). El nivel se ajusta en Unreal (`VoiceVol` / `SfxVol` del director V6). **Nada de esto está importado a Unreal todavía.**

## Voces (`VO/`)

- Generador: `tools/obra_v6/gen_vo_v6.py` · lista y datos: `tools/obra_v6/vo_v6.json` (duración real, pico, RMS, marcas).
- Voz **Soul Charger Woman** (`vJQtyq8I9JyhL0Xpkd5I`), `eleven_multilingual_v2`, stability 0,75, similarity 0,80, style 0, speed 0,925, speaker boost. `pcm_24000` → wav 24 kHz 16 bit mono.
- **86 archivos** (82 líneas; `V6_07` cortada en 5) · **duración total 335.0 s (5:35.0)** · todos mono 24 kHz.
- Verificación: ningún wav vacío ni saturado. Pico máximo -0.42 dBFS (todos < 0); duración mínima 0.65 s (`V6_16b`, > 0,3 s).
- `V6_07` se pidió en una toma con `with-timestamps` (`VO/_V6_07_toma_completa.wav`, 7.29 s, queda como referencia) y se cortó en `a…e` en el **punto medio de cada pausa**, medido en el audio dentro del hueco que da la alineación: 3.121 (breath / heart) · 3.947 (heart / mind) · 4.821 (mind / sound) · 5.818 (sound / and) s. Los cortes juntos reconstruyen la toma completa, muestra a muestra.
- `V6_63` (10.82 s) con `with-timestamps`. **Marcas de inicio de palabra → `Res_Voz63_Cues`**: breath 4.191 · heartbeat 5.283 · focus 6.560 · melody 7.906 · what you carry 9.137 s. Por si se prefiere encender con el comienzo de la frase hablada ("your breath", "and what you carry"): 3.936 · 5.004 · 6.293 · 7.663 · 8.905 s (`cues_inicio_frase` en el json).

Origen: `=` mismo texto que un asset existente (su plan B) · `≈` texto ajustado · `nueva`. Todas salieron de ElevenLabs: no hizo falta el plan B.

| Id | Texto | Duración (s) | Pico (dBFS) | Origen |
|---|---|---|---|---|
| V6_01 | What resonates inside you when you hear the word "soul"?… What does it mean to you? | 6.41 | -2.1 | = `VO_01a` |
| V6_02 | As you get comfortable in your seat, take a moment to listen… What is the sound of your soul? | 7.20 | -0.5 | = `VO_01c` |
| V6_03 | Hi… I'm Alma. Here, your body speaks… and this place listens. | 6.50 | -2.9 | = `VO_02` |
| V6_04 | Before we begin, reach out and touch this light with the hand you'd like to use. It will become your sensor… your connection with this place. | 11.01 | -1.0 | ≈ `VO_03` |
| V6_04h | Just reach out… and touch it. | 2.28 | -1.9 | ≈ `VO_03h` |
| V6_05 | Now, choose the soul that best represents you today. Point at the one that calls you… and pull the trigger. | 9.29 | -1.2 | = `VO_04` |
| V6_05h | Point at one… and pull the trigger. | 2.18 | -1.5 | nueva |
| V6_06 | This is your soul. | 1.25 | -1.9 | ≈ `VO_05` |
| V6_07a | Five stages await you: breath… | 3.12 | -2.1 | nueva (reemplaza `VO_06b–f`) |
| V6_07b | heart… | 0.83 | -7.3 | nueva (reemplaza `VO_06b–f`) |
| V6_07c | mind… | 0.87 | -7.7 | nueva (reemplaza `VO_06b–f`) |
| V6_07d | sound… | 1.00 | -6.3 | nueva (reemplaza `VO_06b–f`) |
| V6_07e | and movement. | 1.47 | -2.9 | nueva (reemplaza `VO_06b–f`) |
| V6_07f | Each one will charge a part of your soul. | 2.65 | -2.7 | ≈ `VO_06g` |
| V6_08 | It will travel with you… right here. Now, follow me. | 3.34 | -2.4 | ≈ `VO_07` |
| V6_10 | This is Entering. Imagine your breath like gentle waves… moving naturally within you. | 7.52 | -1.0 | = `VO_10` |
| V6_11 | Rest your sensor on your belly, just below your ribs. | 3.44 | -5.1 | ≈ `VO_11` + `VO_IB2` |
| V6_11h | A little lower… flat against your belly. | 2.65 | -1.0 | ≈ `VO_11h` |
| V6_12 | Now breathe, slowly. See? The circle follows you. | 4.09 | -4.3 | ≈ `VO_IB3` |
| V6_13 | Take a moment to explore… breathe as you like, and notice how everything moves with you. | 7.15 | -1.4 | = `VO_11b` |
| V6_14 | Now, let's breathe together. In through your nose… and out slowly through your mouth, as if through a straw. I'll guide you. | 12.03 | -1.4 | ≈ `VO_12` + `VO_DB2` |
| V6_15a | Three… two… one… | 2.23 | -4.2 | ≈ `VO_12c` |
| V6_15b | Inhale. | 0.74 | -1.5 | ≈ `VO_12c` |
| V6_16a | Breathe in. | 0.97 | -3.4 | = `VO_BI2` |
| V6_16b | Hold. | 0.65 | -4.0 | = `VO_BH` |
| V6_16c | And breathe out… slowly. | 2.14 | -3.8 | ≈ `VO_BE2` |
| V6_16d | One last time… breathe in deeply. | 2.32 | -1.9 | = `VO_BF1` |
| V6_16e | Now a long, slow exhale… all the way out. | 3.44 | -4.9 | = `VO_BF2` |
| V6_16f | Hold… with your lungs empty. | 2.18 | -2.8 | ≈ `VO_BF3` |
| V6_16g | Breathe in through your nose. | 1.72 | -2.4 | = `VO_BF4` |
| V6_16h | And let it go, with a sigh… and a smile. | 3.06 | -3.3 | = `VO_BF5` |
| V6_16i | Now let your breath return to its natural rhythm. | 3.39 | -0.8 | = `VO_BF6` |
| V6_17 | Beautifully done… you and this place breathed as one. Let's give this breath to your soul. | 7.71 | -1.6 | ≈ `VO_13` |
| V6_18 | Now… let's listen a little deeper. | 2.55 | -2.0 | ≈ `VO_14` |
| V6_20 | This is Recognizing. Here, we listen to the heart. | 3.85 | -1.8 | ≈ `VO_15` |
| V6_21 | Place your sensor on your chest, over your heart… and stay still for a moment. | 5.85 | -1.6 | ≈ `VO_16` |
| V6_21h | A little higher… and very still. | 2.37 | -2.4 | = `VO_16h` |
| V6_22 | Can you hear your heartbeat?… Can you feel its rhythm? | 3.44 | -1.3 | = `VO_17a` |
| V6_23 | Your heart has kept time for you, every moment of your life… quietly, without asking. Rest here, and thank it. | 9.38 | -1.8 | = `VO_DH5` |
| V6_24 | Does gratitude flow through your heartbeat? | 2.69 | -3.5 | = `VO_17c` |
| V6_25 | Well done… your heart has spoken. Let's give its rhythm to your soul. | 5.06 | -2.7 | ≈ `VO_18` |
| V6_26 | Now… let your thoughts become quiet. | 2.46 | -3.6 | ≈ `VO_19` |
| V6_30 | This is Loving. Here, there is nothing to do… only one place to rest your attention. | 7.20 | -2.0 | nueva (reemplaza `VO_20`) |
| V6_31 | Look at the light in front of you… and simply stay with it. | 3.44 | -1.4 | nueva |
| V6_32 | When your gaze rests and your body is still, everything around you grows calm. If you drift away… it stirs. Just come back. | 11.42 | -1.5 | nueva |
| V6_33 | Rest your eyes on it… and let everything else go. | 3.67 | -3.7 | nueva |
| V6_34 | There… stay with it. | 1.58 | -3.5 | nueva |
| V6_35a | …and come back. Gently. | 2.28 | -3.7 | nueva |
| V6_35b | It's alright… come back to the light. | 2.23 | -2.4 | nueva |
| V6_36 | Where your attention rests… light gathers. | 3.16 | -0.7 | nueva |
| V6_37 | And relax… and relax… and relax. | 3.30 | -3.0 | nueva |
| V6_38 | Look how bright it has become. Let's give this stillness to your soul. | 4.78 | -1.0 | nueva (reemplaza `VO_23b`) |
| V6_39 | Now… let's wake the body. | 1.62 | -2.8 | ≈ `VO_25` |
| V6_40 | This is Attracting. Every sound here is waiting for you. | 4.55 | -2.0 | ≈ `VO_26` |
| V6_41 | Strike a note with the tip of your controller. Soft or strong… it listens. | 6.18 | -1.9 | nueva |
| V6_41h | Go on… touch any note. | 1.90 | -1.2 | nueva |
| V6_42 | Now play… and listen to what comes back. | 2.65 | -1.9 | nueva |
| V6_43 | Touch a note… the place will answer. | 2.00 | -1.8 | nueva |
| V6_44 | Can you feel your magnetism?… What are you attracting? | 3.44 | -0.4 | = `VO_27b` |
| V6_45 | Listen… this is your melody. | 2.09 | -3.8 | = `VO_28` |
| V6_46 | Let's charge this melody into your soul. | 2.65 | -1.3 | = `VO_29` |
| V6_47 | One last stage. Now… you create. | 3.02 | -3.5 | = `VO_30` |
| V6_50 | This is Surrounding, the final stage of your journey. Use this space as a canvas… to create your own world. | 8.36 | -1.4 | = `VO_31` |
| V6_51 | This is your palette… and this is your brush. | 3.39 | -2.1 | ≈ `IC_14` |
| V6_52 | Choose a color, a brush, and the size of your stroke. | 3.67 | -1.7 | nueva (reúne `IC_15–17`) |
| V6_53 | These two undo, and bring back, your last stroke. | 4.41 | -2.6 | nueva (reúne `IC_18–19`) |
| V6_54 | Touch the palette with the tip of the brush to choose. Then hold the trigger… and draw. | 5.57 | -1.9 | ≈ `IC_21` |
| V6_55 | The canvas is yours. | 1.58 | -1.6 | ≈ `IC_27` |
| V6_55h | Hold the trigger… and move your hand. | 2.23 | -2.5 | ≈ `VO_32h` |
| V6_56 | A painting of love, a dance of life, an image of the soul. | 4.60 | -1.7 | = `VO_32` |
| V6_57 | Can your emotions become visible textures? | 2.79 | -1.8 | = `VO_32b` |
| V6_58 | Take your time… a few last strokes. | 2.79 | -3.4 | nueva (reemplaza `VO_32c`) |
| V6_59 | Now let it rest… and look at what you carried inside. | 3.71 | -0.8 | nueva |
| V6_60 | Let's give your creation to your soul. | 2.65 | -1.6 | nueva |
| V6_61 | Your soul is fully charged. | 1.67 | -1.8 | = `VO_33` |
| V6_62 | As you gently return… notice what has changed. | 4.27 | -0.6 | = `VO_34a` |
| V6_63 | Welcome back. This is what I could perceive of you: your breath… your heartbeat… your focus… your melody… and what you carry inside. | 10.82 | -1.3 | ≈ `VO_34b` ("calm" → "focus") |
| V6_64 | Point at anything you'd like to see closer. | 2.51 | -2.1 | nueva |
| V6_65 | Would you like to share your journey? Your soul would join the constellation. | 4.78 | -1.6 | = `VO_36b` |
| V6_66 | Point at your answer… and pull the trigger. | 2.79 | -2.0 | = `VO_36p` |
| V6_67 | Your soul will lead the way. | 1.72 | -3.7 | = `VO_35a` |
| V6_68 | Then keep it close. Follow me. | 1.76 | -1.9 | nueva |
| V6_69 | Every soul that passed through here left a light. Now, yours is among them. | 5.57 | -2.0 | = `VO_35b` |
| V6_69k | Every soul that passed through here left a light. Yours stays with you. | 4.88 | -1.7 | nueva |
| V6_70 | If your soul left you a gift today… what would it be? Hold it softly throughout your day. Thank you for showing up. | 8.92 | -1.6 | = `VO_37` |
| V6_71 | You can take off your headset now. | 1.95 | -1.8 | ≈ `IC_31` |

## Efectos (`SFX/`) · PLAN B

**No se generó ningún efecto.** La clave de ElevenLabs no tiene el permiso `sound_generation` (HTTP 401 `missing_permissions`, en los dos formatos probados). No es cuota: reintentar no sirve. Para generarlos: agregarle ese permiso a la clave (o crear una con él) y correr `python tools/obra_v6/gen_sfx_v6.py` (dos tomas de cada uno, `prompt_influence` 0,4; elige solo la toma sin golpe ni corte al final y la copia como `SFX_V6_<Nombre>.wav`; el criterio y las medidas quedan en `tools/obra_v6/sfx_v6.json`).

Mientras tanto, placeholders de `SC_Base` (plan B del plan de desarrollo). La asignación por efecto es una **propuesta** de este agente:

| Asset | Dónde suena | Duración pedida | Placeholder |
|---|---|---|---|
| `SFX_V6_VeilClose` | el velo cierra | 2,5 s | `/SC_Base/Audio/SBubbleHoverOut.SBubbleHoverOut` |
| `SFX_V6_VeilOpen` | el velo abre | 2,5 s | `/SC_Base/Audio/SBubbleHoverOn.SBubbleHoverOn` |
| `SFX_V6_Title` | aparece el título de la etapa | 3,0 s | `/SC_Base/Audio/ProtoSelect.ProtoSelect` |
| `SFX_V6_StepOk` | un paso del panel cumplido | 1,0 s | `/SC_Base/Audio/ProtoSelect.ProtoSelect` |
| `SFX_V6_HandChosen` | la luz entra en el mando | 1,5 s | `/SC_Base/Audio/ProtoSelect.ProtoSelect` |
| `SFX_V6_SoulOut` | el alma sale del HUD | 1,2 s | `/SC_Base/Audio/SBubbleHoverOn.SBubbleHoverOn` |
| `SFX_V6_ChargeFill` | se llena una cavidad | 3,5 s | `/SC_Base/Audio/Charge1.Charge1` |
| `SFX_V6_ChargeSet` | la cavidad queda fija | 1,5 s | `/SC_Base/Audio/Charge1.Charge1` |
| `SFX_V6_SoulBack` | el alma vuelve al HUD | 1,2 s | `/SC_Base/Audio/SBubbleHoverOut.SBubbleHoverOut` |
| `SFX_V6_FinalCharge` | giro de la carga final | 3,0 s | `/SC_Base/Audio/Charge1.Charge1` |
| `SFX_V6_FinalBurst` | el estallido | 4,0 s | `/SC_Base/Audio/Charge1.Charge1` |
| `SFX_V6_RingRelease` | el anillo se desprende | 2,0 s | `/SC_Base/Audio/SBubbleHoverOut.SBubbleHoverOut` |
| `SFX_V6_Comet` | el viaje del cometa | 10,0 s | mudo (ninguno encaja) |
| `SFX_V6_Arrive` | el cometa frena y se posa | 2,5 s | `/SC_Base/Audio/SBubbleHoverOut.SBubbleHoverOut` |
| `SFX_V6_FocusOn` | Loving: se recupera el foco | 1,2 s | `/SC_Base/Audio/SBubbleHoverOn.SBubbleHoverOn` |
| `SFX_V6_FocusStir` | Loving: se pierde el foco (en bucle, sube con la distracción) | 6,0 s | mudo (ninguno encaja) |
| `SFX_V6_HangRise` | sube el hang | 2,5 s | `/SC_Base/Audio/SBubbleHoverOn.SBubbleHoverOn` |
| `SFX_V6_HangLeave` | el hang se desarma | 5,0 s | `/SC_Base/Audio/SBubbleHoverOut.SBubbleHoverOut` |
| `SFX_V6_ResultTick` | se enciende una ventana | 0,8 s | `/SC_Base/Audio/ProtoSelect.ProtoSelect` |
