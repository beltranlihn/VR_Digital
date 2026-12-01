# Cuaderno de NAR · V7

> La primera sección se **reescribe**; las demás solo crecen.

## Dónde quedé (04:00)
- Tarea en curso: ninguna. REV aprobó el guion y la Partitura. A2 de ANI resuelto (N15: de la piel de Alma solo suena la salida). Antes: V7-005, V7-303 y V7-006 construidas y actualizadas: D20 quedó revocada por Beltrán y la salida final también es por el portal. Esperan la revisión de REV.
- Último hecho verificado:
  - `GUION-V7.md` §1, §4, §6.2-6.3, §8, §10 y §11 reescritos para el portal del final;
  - `partitura_v7_def.py` corre: 60 de la Obra + 20 nuevas (se sumaron `SalidaP_PortalA` y `Panel_Fade`, y se quitó `Hall2_LuzDur` por F-2), asserts OK.
- Siguiente paso exacto: responder lo que devuelva REV. Al cierre, V7-406 con REV.
- Bloqueos: ninguno.
- Turno: no tengo y no necesito.

## Hallazgos
- 03:10 · **Los textos de las voces que mandan son los de la mezcla final** (`VR_Test/Saved/ClaudeScripts/vo_final/vo_lista.json`), no los del guion V5 §10.4. Varias frases cambiaron al grabar: `VO_02`, `VO_04`, `VO_05`, `VO_06e/f/g`, `VO_13`, `VO_18`, `VO_20`, `VO_27d` ("shape", no "worm"), `VO_29`, `VO_34b`.
- 03:10 · Duraciones medidas sobre los `.wav` de `Hall/Audio` y `Obra/Audio` (módulo `wave`). Coinciden con `vo_final/duraciones_mezcla.txt`.
- 03:15 · **Las voces del timbre ya no sonaban**: `VO_01d` quedó fuera en la mezcla v3 (10-01) y `VO_01h` nunca se conectó (tracker `BP_HallDirector_SC`, "Hints ⬜"). Al sacar el timbre no se pierde ninguna voz activa.
- 03:15 · **La salida final de la Obra es por la puerta de ENTRADA** (`HallEnterExit` abre `East = false` = Oeste; el nado de SHARE va a `final_fish_door` en x −636, junto a la Oeste). Hall2 tiene esa puerta. La premisa de D14 ("SHARE sin puerta de salida") no se cumple → D20.
- 03:15 · La Obra **ya hace** una salida del Hall "hacia la luz del color de la etapa": `DoorCold` = el color con que abre el velo de Entering, y `BP_HallGlow_SC` es el afuera blanco azulado. El blanco del portal que pasa al color de Entering es la misma idea con otro objeto.
- 03:20 · Los ritmos del Hall: los fantasmas corren en la fase 6 hasta el primer gesto (`GhostTick`). Las voces de instrucción:
  - Entering: `VO_11` en la fase 5, a ~1,8 s de `StageIntro` (`BP_BreathStage_SC.StepStageVO`);
  - Recognizing: `VO_16` en `StageBegin` (`BP_HeartManager_SC.StageVO`);
  - Attracting: `VO_27`/`VO_27d` en la fase 5 (`StageCues`); `bInstrReady` se cumple al empezar `VO_27d`;
  - Surrounding: `Instr_Dur` 0,6, con `VO_32`/`VO_32d` ya en la fase 6.
  → el panel se ata al fantasma, no a la fase 5 (D21).
- 03:20 · Precedentes de sonido de aparición y salida en la Obra:
  - sensor: `ProtoSelect` al aparecer y `VR_shep_scale_down_02` al irse (`BP_UserTool_SC`);
  - paleta: `VR_shep_scale_up_02` / `_down_02`;
  - metaball: `VR_shep_scale_up_01` / `_down_02`;
  - mando: `Tomado`;
  - cuadro de resultados: `SBubbleHoverOn/Out`.
  Búsqueda: `grep -a` del nombre del sonido sobre los `.uasset`.
- 03:25 · Créditos verificados contra las texturas `Obra/Titles/T_Credit_CR1..CR6.png`, el título y la bajada (hoja de contacto en el scratchpad): coinciden con la memoria oficial del 09-30.
- 03:25 · Las fuentes `.dsl` del Hall (`Saved/ClaudeScripts/Hall/dsl/`, 09-30 22:56) son anteriores a los cambios del 10-01 (sin `VO_01d`/`VO_06a`, paso 10 con 1,6 s, paso 30 sin `SetLifeSpan`). INT tiene que leer el grafo vivo.
- 03:25 · La caminata de entrada de hoy (`EnterTime` 7 s, `StopDoor` −980 → `StopInside` −300) llega a un pico de ~1,6 m/s y ~0,64 m/s², por encima del tope que el PLAN pone al portal. Es de la Obra: se mide, no se cambia.

## Decisiones tomadas
Registradas como N10-N14 en `DECISIONES.md` (con prefijo N: MEC usó los mismos números a la misma hora):
- 10: el panel es la línea de texto del guion V5 y vive lo mismo que el fantasma (D21);
- ~~11: la salida final es por la puerta de Hall2 (D20)~~ → **revocada 03:20 por Beltrán**: al final se sale por el portal (GUION §6.2-6.3);
- 12: el blanco pasa al color de Entering antes de `bHallDone` (D11);
- 13: un sonido por evento (D18);
- 14: se conserva la numeración de pasos del Hall (D5).

## Traspasos
- **INT · V7-014 / V7-106 / V7-207** · `GUION-V7.md` §2-4, §6 y §11:
  - la numeración de pasos;
  - `HallTiles` vivo con las baldosas ocultas;
  - `hall_portal` y `hall_alma_exit`;
  - `HallReturn` con `VO_34a` y `bReturnDone` al terminar la voz;
  - `hall_portal_final`, y `final_fish_door/away` a la membrana del portal final;
  - la salida final por el portal (§6.3): la espera de `DoorW ≥ 0,99` en SHARE sin mover la puerta de Hall2, y el salto a `StopExit` bajo el blanco;
  - los tiempos nuevos en `partitura_v7_def.P_V7`.
- **MEC · V7-301** · §5.1: textos del panel, cuándo entra y sale (la señal `GDoneK` de `GhostTick`), `bShowText` de los fantasmas en false.
- **ANI · V7-302** · §5.2: los armados reemplazan a las apariciones en el mismo instante. El panel aprobado dura 1,6 s, no 1,5.
- **ANI · TK-07 (A2) · 04:00** · los sonidos de la piel de Alma (N15, GUION §8):
  - `V7Sfx` toca **solo la salida**, `Alma_Out_Exhale_t1`, con el volumen del laboratorio, cuando `bLeaving` se enciende, **salvo** que en ese cuadro suene una voz en el Driver;
  - la entrada (`Alma_In_ExhaleRev_t1`) y el viaje (`Alma_Move_Glide_t1`) quedan **sin asignar** (mudos, como hoy). Se revierte asignando el clip en la instancia.
- **QA · V7-003 / V7-107** · §11: marcas del humo del Hall (el paso 6 ya no es el timbre; no hay cruce de la puerta Este), velocidades de la caminata al portal, prueba de cabeza del blanco y del panel.

## Trampas nuevas
- Los textos del guion V5 §10.4 son **tentativos**: la grabación los cambió. Para citar una voz, usar `vo_final/vo_lista.json`.

## Registro
- 03:05 · Leídos el brief, el bloque común, el PLAN, ESTUDIO, CORRECCIONES-1, la guía, la Partitura, los trackers del Hall y de la Obra, el LEEME de Hall2, `partitura_def.py`, las 4 memorias y el guion V5 (§1-2, §7.0, §10.4).
- 03:30 · V7-005 `GUION-V7.md` (con la tabla de sonidos de V7-303) · dudas D20-D23 · decisiones 10-14 · filas del tablero.
- 03:40 · V7-006 `tools/unreal/partitura_v7_def.py`.
- 03:50 · D20 revocada (director, palabras de Beltrán): §6.2-6.3 rehechas.
  - El portal del final se arma `SalidaP_PortalA` después de la elección, en `hall_portal_final` (del otro lado de la base, visto desde `StopCard`).
  - En SHARE el alma nada al portal y entra (`Comp_Nado`/`Comp_Lejos` de hoy).
  - Después: caminata, blanco, salto a `StopExit` bajo el blanco y el blanco baja a la noche (`SalidaP_BlancoANoche`), luego constelación y créditos.
  - Partitura: 20 nuevas. Dudas y decisiones actualizadas.
- 04:00 · A2 de ANI resuelto (N15): de la piel de Alma solo suena la salida, y nunca encima de su voz; la entrada y los viajes quedan mudos. Fila en GUION §8 y traspaso a ANI.
- 04:10 · `Regreso_VozA` 1,4 → 1,6 (traspaso de INT: 1,4 pedía una cirugía fuera de la lista cerrada). Narrativamente no rompe nada: la voz entra con el negro ya abierto, junto con la salida de la ameba, y los resultados empiezan ≈ 6,1 s después del salto. GUION §6.1 y §10, partitura actualizados.
- 04:20 · N16: con `BrakeTime` 1 (Beltrán), la caminata al portal frena a ~0,96 m/s², con una velocidad tope de 0,96 m/s y una aceleración de 0,39 m/s².
  - Se acepta, porque la frenada cae bajo el blanco pleno (de 7,5 a 8,5 s).
  - Para llegar a 0,5 m/s² haría falta una caminata de ~14,8 s.
  - Se agregó la regla a `Blanco_Fin` y un chequeo en `partitura_v7_def.py`.
  - Vale igual para la salida final.
- 04:30 · REV T10-b / F-2: se quitó `Hall2_LuzDur` de `partitura_v7_def.py` y de GUION §2 y §10. La luz de Hall2 dura el `FadeSeconds` (3) de Beltrán. Ahora hay 19 nuevas, igual que el DA de INT.
- 07:00 · `Panel_Fade` 0,4 (decisión del director 06:55) en `partitura_v7_def.py` (categoría 8) y en GUION §10. Quedan 60 + 20. INT lo carga en el DA en TK-21; MEC lo lee en TK-19 (`FadeTime`).
- 12:00 · `docs/obra-v7/GUIA-PRUEBA-V7.md` (pedido del director): una página con lo que cambió, cómo abrir, qué mirar y la lista de cotejo. Estados tomados del TABLERO; los huecos de la ola 2 marcados *(falta)*.
- 14:00 · Attracting = el hang (Beltrán 13:25, TK-30). GUION §5.0 nuevo, con la tabla de voces.
  - Mezclas de la Obra donde existen: VO_26, 27b, 28, 29, 30.
  - V6_41/42/43 para las líneas propias del hang (D35).
  - Fuera: VO_27, 27d, 27h, 27c.
  - Panel *Strike a note with the tip of your controller*, que se va con la primera nota.
  - Sin SFX_V6: sube con shep_up_01 y se va con shep_down_02.
  - Partitura: 10 `Attr_*` de la V6 (categoría 11) y `CAMBIOS_V7` (Etapa_Tope[3] 95, solo en la copia). Ahora 60 + 30 = 90, asserts OK.
  - GUIA-PRUEBA actualizada.
- Traspaso **INT · TK-30**: cargar las 10 `Attr_*` + `Etapa_Tope[3]` 95 en `DA_Partitura_V7`; comparar los `Attr_*` con el `DA_Partitura_V6` vivo (si difiere, manda el DA y se anota); apagar `VO_27`/`VO_27d` (`StageCues`) y `VO_27h`/`VO_27c` (`CueAttract`) para el hang; `bInstrReady` al empezar `V6_41`; `Phase` = 2 en la primera nota (de eso depende el panel). **MEC:** textura del panel de Attracting con la línea nueva; sin `DA_Ghost_Attract` en la celda.
- 14:20 · Correcciones del director:
  - `Corte_Espera` vuelve a 30. La coda corta cabe: 20 + 1,5 + 2,5 = 24 < 30, y hay un chequeo nuevo en el def.
  - Mi duda pasa a ser D35 (D34 es de INT).
  - Traspaso a **INT · TK-30**: el adaptador cierra `bStageDone` por la coda corta (`Attr_HangSaleTope` / `Attr_HangSeVa` / `Attr_CodaCola`), no por el `EndHold` 36 de `AW`; si no, el director corta a los 30 s.
- 14:50 · Sonidos de Beltrán (TK-33 de ANI) en GUION §8 y en GUIA-PRUEBA. Lo que reemplaza a qué:
  - sensor: `ProtoSelect` → `BreathSensorIn_SC` · `shep_down_02` → `BreathSensorOut_SC`;
  - mando en la mano: `Tomado` → `MotionControllerIn_SC`; en los rigs, In/Out con el armado P1; al volverse sensor no suena;
  - paleta: `shep_up_02`/`down_02` → `PaletteIn_SC`/`PaletteOut_SC`, con los clics intactos;
  - el orbe del Hall, el panel, el contenedor, el HUD2 y el portal no cambian.
- 15:30 · Loving = La corriente (Beltrán, TK-34): GUION §5.0b, ventana de calma en §6.2, GUIA-PRUEBA y D37.
  - Los tiempos de la mecánica (`StartDelay` 2, `RevealTime` 2,5, `StageTime` 80, `EndHold` 10) quedan en la instancia de `Test_Mind_Drift`: un solo dueño, como `StageDuration` en la Obra.
  - Partitura: solo `Lov_Voz22A` 15 / `Lov_Voz23A` 42 / `Lov_VozEspera` 8 (los valores de la célula de la Obra). Ahora 60 + 33 = 93, chequeos OK.
  - Ninguna global cambió: `Etapa_Tope[2]` sigue en 120 (seguridad > 92 s).
  - Voces de la Obra: `VO_20` (D37: alternativa `V6_30`), `VO_22`, `VO_23`, `VO_23b` y `VO_25`. Sin panel.
  - Ventana de calma: el `Calm` de La corriente durante Loving; sin datos, vacía.
- Traspaso **INT · TK-34**:
  - cargar las 3 `Lov_*`;
  - un solo dueño de las voces y de la mecánica (la `BP_LovingCell_SC` de Drift no corre la suya);
  - el `StartDelay` de Drift empieza con la etapa, no al cargar;
  - la serie de `Calm` llega a `BP_JourneyContent_SC`, sin caer a la muestra.
- 15:50 · Traspaso **INT · TK-30 (voces del hang)**: decisión de NAR, **las dos cosas, porque una sola no alcanza**. Las voces del hang no impiden que `CueAttract` dispare `VO_27h` a los 20 s, y el guardia solo no da la consigna del hang.
  1. **Guardia de 1 nodo** en la copia V7 del director. Si la celda 3 es el hang, no corren `StageCues` (etapa 3) ni `CueAttract`, y `bInstrReady` queda en true, como ya pasa en la etapa 4. Sin eso, la fase 5 esperaría `Instr_Dur` + 20 = 26 s. Es una cirugía fuera de la lista cerrada: la aprueban el director y REV.
  2. **Las voces del hang las dispara solo el adaptador** (`BP_AttractHangV7_SC`), con `Alma.SayClip` y la regla de la Obra: nunca encima de otra voz (fin + 0,6 s), y solo si Alma está libre:
     - `V6_41` a 0,8 s de `StageIntro`;
     - `V6_42` al `StageBegin`;
     - `V6_43` a `Attr_AyudaInactivo` sin notas (2 veces como máximo);
     - `VO_27b` a `Attr_PoemaA` con ≥ 8 notas (tope `Attr_PoemaTope`);
     - `VO_28` a `Attr_Voz45A` de coda.
  - **Se apagan en el hang** (lista exacta; ninguna suena en la celda 3):
    - `VO_27` y `VO_27d` (`StageCues`, fase 5);
    - `VO_27h`, `VO_27b`, `VO_27c` y `VO_28` (`CueAttract`, fase 6). `VO_27b` y `VO_28` siguen sonando, pero **desde el adaptador**: así no se duplican.
  - **No cambian** (las dice el director como hoy): `VO_26` (fase 4), `VO_29` (antes de la carga) y `VO_30` (despedida).
