---
name: soul-charger-v6-reconstruccion
description: "2026-11-21: Beltrán pidió recrear Soul Charger entero (V6, para Cannes) con todo lo aprendido; pedido completo en docs/obra-v6/BRIEF-BELTRAN-2026-11-21.md; plan con Fable 5.2 alto, desarrollo con Opus 5.5 alto, noche entera"
metadata:
  node_type: memory
  type: project
  originSessionId: de0f035b-a9ce-4b9b-8f21-0e01555624fa
  modified: 2026-11-20T23:35:10.225Z
---

El 2026-11-21, en tres notas de voz, Beltrán encargó una **versión nueva de Soul Charger**, de principio a fin, para presentarla en Cannes. El pedido completo está en `docs/obra-v6/BRIEF-BELTRAN-2026-11-21.md`, que es el documento canónico. En resumen:
- **Instrucciones**: el modelo de Inner Canvas para todas las etapas (voz + panel con animaciones), sin delimitar el espacio (la obra es sentada); la mano se elige una vez al inicio.
- **Etapas**:
  - Surrounding = el dibujo de Inner Canvas;
  - Attracting = el hang (`Test_Attract_ContraluzV4`), con guion nuevo;
  - Loving = Mind "versión 2" (`Test_Mind_Still`) convertida en ejercicio de foco: mirar la ameba central la ilumina y calma la escena; mirar a otro lado apaga la ameba y desestabiliza el noise;
  - Entering y Recognizing = las de BDW, con instrucciones rehechas.
- **Estética**: protoamebas menos neón y el shader de Alma ajustado; manos de Inner Canvas en lugar de las del VR Template.
- **Glitches a resolver**: los silencios de Alma, el fin de cada etapa (la carga), los cortes del final (cometa → hall) y la composición del panel de resultados.

**Why:** la Obra actual recorre todo pero tiene muchos glitches; las experiencias sueltas (BDW, IC, Mind, Attracting) enseñaron cómo hacerlo bien.

**How to apply:**
- Fable 5.2 en esfuerzo alto hace el análisis, el plan y el guion, y deja los archivos en `docs/obra-v6/`.
- Después desarrolla Opus 5.5 en esfuerzo alto, con agentes en paralelo permitidos para este trabajo, pero **un solo agente toca Unreal a la vez**.
- Para esta tarea hay permiso de ElevenLabs (voces y efectos) y de pruebas en las gafas para optimización, siempre como **app aparte**.
- Nada se pisa: la V6 va en assets nuevos y se respalda cada asset compartido antes de tocarlo.
- Sin commit hasta que él lo pida.
- Mandar fotos del avance ([[fotos-de-avance-al-telefono]]).

Relacionado: [[mind-tres-versiones-2026-11-16]], [[attracting-tres-versiones-2026-11-16]], [[ic-recorrido-v2-marco]], [[demo-bdw-2026-10-16]], [[no-lanzar-agentes-en-paralelo]].

**Estado de la noche 11-21 (se va actualizando):**
- Fable terminó los documentos en `docs/obra-v6/`: ANALISIS-V6, GUION-V6, PLAN-DESARROLLO-V6 (35 tareas, unas 25 h, no cabe en una noche) y RESUMEN-PARA-BELTRAN (enviado al teléfono).
- Las reglas comunes de los agentes están en `docs/obra-v6/REGLAS-AGENTES-NOCHE.md`.
- T00 hecho: respaldos en `_Deprecated/respaldo-v6-2026-11-21/` (43 archivos) y `out/git_antes.txt`.
- Agentes lanzados: el de Unreal (T01, T10, T11); voces y efectos (P1, P2); atlas, herramientas y docs (P3, P4, P5).
- Siguiente agente de Unreal: T12 (alma) → T13 (panel, necesita el atlas de P3) → T14 (director) → B1 → B2.
- Decisiones de Beltrán pendientes: mano (tocar la luz o las cartas de IC), dónde va el crédito CC-BY de las manos de IC, y si mezcla él las voces.
- **Hecho, 2.ª tanda**: P1 (86 voces en `Recursos/Audio/V6/VO`, `tools/obra_v6/vo_v6.json`), P3 a P5 (atlas, torso, variante `v6`, `smoke_obra_v6.py`, `medir_v6.sh`, fichas), T01, T10 (7 niveles en `/Game/SoulCharger/ObraV6/`) y T11 (`DA_Partitura_V6`, 89 filas).
- **P2 (efectos) falló**: la clave de ElevenLabs no tiene el permiso `sound_generation`. Beltrán tiene que habilitarlo y correr `tools/obra_v6/gen_sfx_v6.py`.
- **Trampas**:
  - `BP_Obra_SC`, `BP_Harp_SC` y `BP_TBDirector_NC` quedan sucios en memoria solo por leerlos: no guardarlos y nunca usar `save_assets([])`;
  - `L_SoulCharger_V6` heredó los 6 subniveles de la Obra (no cargan al inicio y el MCP no los quita: hay que sacarlos a mano en el panel Levels);
  - en `V6_Loving`, el Ganzfeld tiene tag `TestOnly`, así que el director V6 no destruye los `TestOnly`.
- **En curso**: Unreal con voces, T12 y T13; en paralelo, las fuentes de T14 y B1 en `src/t14`, `src/b1`.
- 🔴 **Beltrán (22-11, 2 a. m.)**: "No esperes mi confirmación para ninguna tarea. Desarrolla completamente el trabajo porque mañana quiero ver la obra terminada". Hay permiso de mouse sobre Unreal, ya aprobado con la ruta del exe, para quitar los subniveles de `L_SoulCharger_V6` en el panel Levels. Si no sale, se sigue igual.
- 🔴 **Beltrán (22-11, se fue a dormir)**: "No es necesario que me mandes fotos, dedícate a hacer el trabajo; solo saca fotos si a ti te sirven para revisar". Mañana prueba todo en la oficina. Quedé a cargo.
- 🔴 Las gafas quedan conectadas. Empaquetar e instalar la variante `v6` para medir los fps está permitido, pero **como etapa final**, cuando la estructura de la obra completa esté armada.
- **Hecho, 3.ª tanda**:
  - voces importadas (86, ForceInline);
  - T12, `BP_SoulV6_SC`: carga de 7,15 s, sin cuadros vacíos ni dobles;
  - T13, `BP_InstrPanel_V6_SC`: maquetas 2, 3 y 7, estilo IC, legible;
  - **subniveles quitados a mano** de `L_SoulCharger_V6` (mouse, panel Levels → Remove Selected → Yes), que quedó en 62 actores y guardado;
  - fuentes listas en `VR_Test/Saved/ClaudeScripts/ObraV6/src/` (t14, b1, b2, b3 parcial; LEEME_FUENTES.md).
- **En curso**: Unreal con T14 + B1 (jobs 01-07); fuentes del resto de B3. Después: B2 (jobs 08-12), B3 (13-16), humo, APK `v6` + medición y el informe de la noche.
- **Hecho, 4.ª tanda (~05:00)**:
  - T14 + B1: el director `BP_ObraV6_SC` y los 6 guiones mínimos construidos y colocados; PIE de punta a punta hasta la fase 7 de K=4, una celda a la vez, 0 errores;
  - las fuentes de B3 están completas (jobs 13-18c);
  - detectado: Alma tapa el panel en la fase 5 (se corrige en B2); Surrounding y Attracting cierran por el tope.
- **En curso**: Unreal con B2 (final, resultados, arreglo de Alma/panel, prueba hasta `V6 END`). Después: B3 (jobs 13-18c), humo, APK + medición, informe.
- 🔴 **Beltrán (tras el 2.º corte por límite, que se reinicia a las 8:10 de París)**: "Continúa, ya sin usar Fable. Solo desarrollo con Opus 5.5 y cuidando el uso de tokens". Desde entonces: retomar los agentes con SendMessage (no lanzar nuevos si se puede reanudar), nada de subagentes dentro de los agentes, salidas filtradas y pocas capturas.
- **Hecho, 5.ª tanda (B2, ~12:20)**:
  - T26: final continuo desde DebugStage 5; el cometa y el polvo se ven sobre el velo negro (`OverVeil` en BP_SoulV6_SC);
  - T27: resultados SHARE/KEEP, constelación y créditos; las dos ramas llegan a V6 END;
  - Alma se corre a `sc<K>_alma_side`, con la fila nueva `Alma_AlLadoDur` = 3 s;
  - PIE de la obra entera (bAuto, Speed 3): 9 min 14 s hasta V6 END, 0 errores;
  - pendiente: la franja de hover de resultados no se ve;
  - informe en `out/informe_B2.md`.
- **En curso**: el mismo agente (a9432fb) con B3: Loving foco → Harp.Release → panel 17/17b → etapas 18/18b/18c → prueba completa. Después: humo, APK v6 + medición, informe de la noche.
- 🔴 **Beltrán (21-11, mediodía)**:
  - "No hagas el APK hasta que tengas todo testeado y revisado": primero B3, la prueba completa, la revisión de cada etapa y la prueba de humo; recién después el APK v6.
  - Los efectos de sonido los ve él al llegar a la oficina (permiso `sound_generation`): mientras, la obra se termina igual, con esos sonidos mudos.
  - Aclaración de Beltrán: el APK sirve para mi propia medición de optimización (fps en las gafas), y se hace cuando la construcción está completa.
- **Hecho, 6.ª tanda (21-11, tarde)**:
  - B3 completa: Loving de foco, Attracting con `Release`, maquetas 1, 4, 5 y 6;
  - fase C: aspecto (T30), franja de hover por el atlas, revisión de cada etapa a Speed 1 (`out/revision_etapas.md`);
  - pruebas de humo OK: la V6 en -game (447 s, 0 errores), la Obra original y los plugins;
  - APK v6 instalado (llega al Hall, 0 errores); medición con `medir_v6.sh` en curso;
  - docs: GUIA-V6 §7 (qué mirar en el visor), `_INDEX.md`, MAPA, CLAUDE.md §3.b; fuentes copiadas a `tools/bp_fuentes/ObraV6/`.
- 🎥 **Pedido nuevo de Beltrán (21-11)**: robot de Windows de la V6, como el de BDW (espejo por OSC: el Quest emite, el PC recibe), para grabar el tráiler en 4K. La grabación interna del Quest muestra un ojo, chueco y en baja calidad.
  - Lo que hay que asegurar: textos y texturas en alta calidad (`HighDpiAware`, 4K real, texturas) y un `Robot_grabar.bat` sin cartel de conexión.
  - Destino: `Packagings/Soul Charger V6 Robot/`. Lo construye el agente de Unreal: `BP_MirrorLink_V6_SC` y el director en modo seguidor.
- **Estado al 21-11, ~16 h**:
  - APK v6 de las 15:17 instalado: la obra entera, 72 fps (2 pasadas, App 9,3 ms), 12 de 19 SFX asignados (velo, título, cometa, llegada y hang sin variable);
  - robot de Windows a medias, en PAUSA por orden de Beltrán: `BP_MirrorLink_V6_SC` y el director en modo seguidor ya construidos y probados con dos -game (las 58 fases); falta "V6 END" en el robot, los .bat, el build y el 4K;
  - las claves de ElevenLabs viven en `~/.secrets`: elevenlabs.txt = la nueva con SFX; elevenlabs_tts_anterior.txt = la vieja.
- 🔴 **Veredicto de Beltrán sobre el APK (21-11 tarde)**: "está como el pico, me defraudó muchísimo, estaba mejor la versión vieja". Primera tanda de correcciones en `docs/obra-v6/CORRECCIONES-1.md` (velo de transición, Heart, anillo del Hall, dibujo, carga final y viaje, hang, audios). La estética de las instrucciones la dibuja él.
- Pregunta de Beltrán: las voces suenan "pegadas al micrófono".
  - Los ajustes de generación son los mismos en todos los generadores.
  - Diferencia probable: las de la Obra pasaron por SU mezcla en Ableton (`Recursos/Music/.../Consolidate/`). También puede influir `use_speaker_boost`.
  - Falta medir el espectro (pip install soundfile) y generar una voz de prueba sin speaker boost.
- **21-11, ~18 h**:
  - CORR1 aplicada; el humo en -game da 0 errores. El BioHub va en el persistente.
  - Un agente nuevo verifica Loving (que las amebitas lleguen), el Hall lado a lado, Heart con mano real, Attracting y el audio.
  - 🔴 **Bug de los SFX**: `gen_sfx_v6.py` guardaba como mono un PCM que era estéreo, así que cada efecto duraba el doble y sonaba una octava abajo. Aviso de la sesión "Mesh 3D". Arreglé las cabeceras de los 57 wav y el script, y pedí reimportar los 19 assets.
- 📌 **En cola**, pedido de Beltrán vía la sesión "Mesh 3D": recrear en Unreal el Alma del laboratorio WebGPU.
  - Fuente: `web/alma-lab/`, preset `presets/TestAlma.json` (propuesta A · Membrane).
  - Nivel de prueba negro; copia de `BP_Alma_SC`; material opaco, unlit y mate.
  - Botones con láser: Speak, Stop, Appear, Disappear, Move.
  - Empaquetable.
  - La receta está en el README del lab, sección "Paso a Unreal". Se hace cuando el editor quede libre, después de la V6.
- ⏸️ **V6 EN PAUSA (21-11, ~19:30)**: Beltrán pidió pasar al Alma Lab primero. Estado en `VR_Test/Saved/ClaudeScripts/ObraV6/out/informe_corr1_verif_PAUSA.md`.
  - Verificado: Loving (las amebitas se detienen y la central carga), Heart con mano real (cierra a los 2,17 s por la mano), Attracting (cometas a 120 cm al frente, prueba de cabeza OK), el anillo del Hall igual al de la Obra, y los 19 SFX reimportados en estéreo con la duración correcta.
  - `MergeGap` quedó en 110 desde el centro (≈ 60 cm de la membrana).
  - Para retomar: el log del audio por etapa, las capturas CORR1, `smoke_obra_v6.py`, la gotcha del pawn en PIE, y después el APK para Beltrán.
- ▶️ **Alma Lab en curso**: agente Opus; nivel `/Game/SoulCharger/AlmaLab/Maps/Test_AlmaLab`; variante de APK `almalab`; plan en `docs/alma-lab/PASO-A-UNREAL.md`.
- 🟢 **Alma Lab (21-11, noche)**: APK `com.almadigital.almalab` instalado; a Beltrán le gusta cómo se ve.
  - Cambios después de verla: motas a la mitad de tamaño y más transparentes; la entrada es el Exhale en reversa (`inStyle` "exhale_rev"); sin `PressSound` en los botones del nivel.
  - **Costo medido en Quest** (55 s por estado, banderas `-AlmaHidden`, `-AlmaSpeakLoop`, `-AlmaMoveLoop` en `UECommandLine.txt`):

    | Estado | App |
    |---|---|
    | sin Alma | 3,72 ms |
    | reposo | 3,71 ms |
    | moviéndose | 3,67 ms |
    | hablando | 4,18 ms |

    Alma cuesta ~0 ms en reposo y ~0,5 ms hablando.
  - 🔴 **Trampa**: en Git Bash, `adb shell mkdir`/`push` a `/sdcard/...` necesita `MSYS_NO_PATHCONV=1`; si no, Git Bash convierte la ruta y las banderas no llegan.
