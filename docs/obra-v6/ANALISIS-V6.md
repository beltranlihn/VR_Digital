# Soul Charger V6 · Análisis de la Obra actual y de lo que se trae

> Fable 5.2, 2026-11-21. Responde al pedido `BRIEF-BELTRAN-2026-11-21.md`.
> Se lee junto con `GUION-V6.md` (qué tiene que pasar) y `PLAN-DESARROLLO-V6.md` (cómo se construye).
> Los códigos **C** (crítica), **B** (bug) y **R** (riesgo) se citan desde el guion y el plan.

## 0. De dónde sale cada afirmación

| Fuente | Qué aporta |
|---|---|
| Trackers `.claude/skills/unreal-vr/blueprints/*.md` | cómo está hecho cada BP |
| `VR_Test/Saved/ClaudeScripts/Obra/dump/obra1002_all.txt` | lectura DSL de todos los grafos de `BP_Obra_SC` (10-02) |
| `obra/unreal/traza.json` | duración **medida** de cada fase de la Obra (prueba de humo a velocidad 1) |
| `tools/bp_fuentes/` (`Demo2/flow_dsl.py`, `InnerCanvas/ic_flow2_dsl.py`, `ic_tutor2_dsl.py`, `AttractWorlds/aw_src.dsl`, `MindVersions/mind_src.dsl`, `Hall/`) | las fuentes de lo que se trae |
| `docs/PARTITURA.md`, `docs/VO-SOUL-CHARGER-2026-10-01.md`, `tools/demo/vo_demo.json` | tiempos y textos de voz reales |
| Lecturas en vivo del editor (solo lectura, nivel `L_InnerCanvas`, sin cambios) | `BP_ICTutor_IC`: `Dist` 150, `Below` 2, `FrameW` 137, `FrameH` 75, `PedScale` 1,8, `PalScale` 0,91 · `BP_ICFlow_IC`: `VoTut` = IC_14…IC_21 + IC_26, `TutAt` = 0,8 · 4,2 · 6,2 · 8,5 · 11 · 13,6 · 15,6 · 19 · 27 · `BP_TBDirector_NC`: `InkMeters` 75, `HoldTime` 26 |

Lo que no se pudo confirmar leyendo está en §7, con la tarea del plan que lo resuelve (T01).

---

## 1. Diagnóstico en una página

La Obra actual **recorre** todo, pero no **cuenta** de corrido. Tres causas estructurales explican casi todos los glitches:

1. **La obra carga todo y esconde** (6 celdas encendidas y apagadas por visibilidad). Cuesta rendimiento (Attracting 66 fps en el recorrido y 72 sola), produce tirones al encender una celda en un cuadro y obliga a trucos (`HideSpawned`, `Known`) que esconden cosas que después "reaparecen" (el dibujo).
2. **La ameba del usuario son cuatro actores distintos** que se relevan (HUD → anillo de carga → pez → anillo otra vez → pez). Cada relevo es un "desaparece y vuelve a aparecer". En el final hay cinco relevos seguidos.
3. **Los tiempos se suman en serie y no se solapan.** Cada bloque espera a que termine el anterior y agrega un margen. Entre que termina una mecánica y empieza la siguiente pasan **37 a 40 s**, de los cuales **unos 22 s son silencio de Alma** (12,3 s antes de la invitación y 9,9 s después).

Lo que sí funciona, y por eso se trae: las mecánicas y los entornos (valle, membrana del latido, océano, salar), el Hall como lugar, la voz de Alma, el ritual de tomar el sensor, el panel y el dibujo de Inner Canvas, la respiración y el latido de BDW, el hang V4 y la quietud de Mind Still.

**La V6 cambia la estructura, no las mecánicas:**
- una celda cargada a la vez, que entra y sale debajo de un velo de color mientras Alma habla;
- un solo actor para el alma del usuario en todo lo que hace fuera del HUD, y ningún relevo a la vista;
- cada voz gatilla algo visible, y cada cosa visible empieza antes de que termine la voz anterior (solape);
- una gramática fija: **Alma presente = escucha y mira; Alma se retira = es tu turno**.

---

## 2. Qué se reutiliza, qué se adapta y qué se rehace

### 2.1 Se reutiliza tal cual (se referencia, no se copia ni se modifica)
| Pieza | Asset | Nota |
|---|---|---|
| Sistema de respiración | plugin `SC_Breath` (`BP_BreathRig_SC`, metaball, `BP_Pacer_SC`) + `BP_BreathStage_SC` | con los **valores de instancia de `L_Demo_Breath`** |
| Valle, aire y vida | `BP_BreathValley_SC`, `BP_BreathAir_SC`, `BP_ValleyLife_SC`, `BP_Ganzfeld_SC` | entorno aprobado |
| Latido | `BP_HeartManager_SC`, `BP_HeartScape_SC`, `BP_HeartDust_SC` (+ `SM_HeartDust_Demo_SC`) | con los valores de `L_Demo_Heart` |
| Dibujo | plugin `SC_Draw` (`BP_TBDirector_NC`, `BPC_TBTool_NC`, `BP_TBStroke`, `BP_TBPalette`, `BP_DrawPalette_SC`, `BP_TBTable`) + `BP_DrawSea_SC` | con los valores de instancia de `L_InnerCanvas` (`InkMeters` 75, disco oculto, 4 colores y 4 pinceles) |
| Hang | `BP_Harp_SC` (`InstrumentType` 1, `SoundIndex` 3), `BP_AttractWorld_SC` Mode 9, `M_AttractValley_SC`, `SM_AttractValleyM_SC`, `M_AttractDust_SC` | con los valores de instancia de `Test_Attract_ContraluzV4` |
| Fluido y célula de Loving | `BP_FluidMedium_SC`, `BP_LovingCell_SC`, `M_MindMote_SC`, `NS_ThoughtMotes_SC` | la célula la maneja el director nuevo de foco |
| Alma | `BP_Alma_SC`, `BP_AlmaAura_SC`, `M_Alma` | se ajusta por **valores de instancia y parámetros en runtime**, sin tocar el material |
| HUD | `BP_SoulHUD3D_SC` + `BP_FaceAnchor_SC` | el alma del usuario pasa a ser un actor aparte que "vive" en el HUD (§4, B01) |
| Hall | `BP_HallDirector_SC`, `BP_HallAmbience_SC`, puertas, baldosas, timbre, `BP_SoulPicker_SC`, las 5 `BP_ProtoSoul_SC` | se ajusta por perillas de instancia en una copia del nivel |
| Láser y hápticos | `BP_SeqRig_SC` (`ResultsBeam`, `GetBeamHitActor`, `ResPressN`, `Pulse`, `SetRightHanded`) | ya lo usan la demo e Inner Canvas |
| Mando y aparición | `BP_QuestCtrl_SC`, `BPC_AppearLuz_SC`, `BP_UserTool_SC` (`ShowMando`, `ToSensor`, `Release`) | plugin `SC_Base` y `Shared` |
| Botones | `BP_ShareButton_SC` | SHARE / KEEP |
| Final | `BP_Constellation_SC`, `BP_Credits_SC`, `MI_Credit_*`, títulos `MI_TourTitle_*`, `BP_IntroTitle_SC`, velo `M_TourVeil_SC` | créditos oficiales sin cambios |
| Manos | `SKM_ICMano8_R/L` + `MI_Hand_SC` | se aplican en runtime sobre el pawn, como hace Inner Canvas (`FHands`) |
| Sonidos de Beltrán | `SND_Demo_Amb*`, `SND_Demo_HoverOn/Out`, `SND_Demo_InOut`, `SND_IC_PaletteIn`, `SND_IC_DrawIn/Out`, pads del pacer | a volumen 1, sin tocar |

### 2.2 Se adapta (asset nuevo de V6 construido a partir de una fuente que ya anda)
| Pieza V6 | Sale de | Qué cambia |
|---|---|---|
| Celdas `V6_Hall`, `V6_Entering`, `V6_Recognizing`, `V6_Loving`, `V6_Attracting`, `V6_Surrounding` | copias de `Test_Hall`, `L_Demo_Breath`, `L_Demo_Heart`, `Test_Mind_Still`, `Test_Attract_ContraluzV4`, `L_InnerCanvas` | se quita el andamiaje propio de cada proyecto y se agrega el guion de etapa V6 |
| `BP_InstrPanel_V6_SC` + `M_V6Panel_SC`, `M_V6Text_SC`, `M_V6Mantle_SC`, atlas `T_V6Texts` | `BP_ICTutor_IC` (`ic_tutor2_dsl.py`, `ic_spec_tutor.py`), `M_ICPanel_IC`, `M_ICText_IC`, `M_ICMantle_IC`, `gen_texts_ic.py` | panel genérico por datos; sin cartas de mano, sin pistas de idioma, sin aviso de borde |
| `BP_StageEntering_V6_SC`, `BP_StageRecognizing_V6_SC` | `BP_DemoFlow_SC` (`BreathTick`, `BreathCue`, `BreathSay`, `HeartTick`, `HeartFig`) | sin menú, sin tomar el sensor en cada etapa, sin resultados ni FINISH; con el contrato de etapa |
| `BP_StageSurrounding_V6_SC` | `BP_ICFlow_IC` (`GuideTick`, `DrawTick`, `TutAct`) | sin idioma, nombre, espacio de pie, enlace al PC ni PICO |
| `BP_LovingFocus_V6_SC` | `mind_src.dsl` recortado: Still (`MdStill`, `MdEye`, `MdDeliver`, `MdMain`, `MdLook`) + mirada (`MdGaze`) + punto (`FcGaze` / `M_FocusDot_SC`) | el motor pasa de calma a **foco = mirada × quietud** |
| `BP_ResultsV6_SC` | `BP_DemoResults_SC` (`results_dsl.py`, mallas `SM_DemoResults_*`) | cuatro ventanas nuevas y franja de texto al apuntar |
| `BP_PartituraV6_SC` + `DA_Partitura_V6` | `BP_Partitura_SC` | filas nuevas; la Partitura de la Obra no se toca |
| Variante `v6` de `empaquetar_obra.py` y `smoke_obra_v6.py` | variantes y prueba de humo actuales | app aparte `com.almadigital.soulchargerv6` |

### 2.3 Se rehace
| Pieza V6 | Reemplaza a | Por qué |
|---|---|---|
| `BP_ObraV6_SC` (director) | `BP_Obra_SC` | carga por etapa, transiciones solapadas, un solo reloj por `Tick`, sin `HideSpawned` ni cuatro representantes del alma. Las funciones que ya andan (velo, título, ambiente, nacimiento del HUD, flujo de SHARE, constelación) se **cosechan** de los grafos de `BP_Obra_SC` |
| `BP_SoulV6_SC` (el alma del usuario, con su anillo) | `RingSoul` del HUD + `BP_ChargeFx_SC` + `BP_SoulFish_SC` | un solo actor de punta a punta (B01) |
| Guion de etapa de Attracting `BP_StageAttracting_V6_SC` | secuenciador | la etapa pasa a ser el hang |
| El final (carga final, anillo, cometa, regreso) | fases 8 (K=4), 10 y 11 de `BP_Obra_SC` | B01–B09 |
| Composición del hall de resultados | `Final_Cuadro` + `BP_JourneyContent_SC` + anillo a 1,9 + dibujo a escala × 55 | B10–B12 |
| Todas las voces de V6 | mezcla de VO de la Obra, de la demo y de Inner Canvas | una sola tanda, misma receta, para que Alma suene igual en toda la obra (§5, R08) |

---

## 3. Crítica de guionista: la Obra actual, momento a momento

Sigue la Partitura y los VO reales. Tiempos medidos de `traza.json`. Veredicto: **M** mantener · **A** ajustar · **R** rehacer.
El `GUION-V6.md` responde a cada A y cada R con el mismo código.

### 3.1 Inicio y Hall (fase 9, 176 s medidos)

| # | Momento | VO (texto y juicio) | Ritmo | Animación | Interacción | Instrucciones | V |
|---|---|---|---|---|---|---|---|
| C01 | Título SOUL CHARGER (0–20 s) | sin voz | 17 s de título quieto antes de moverse: largo para abrir | revelado correcto | ninguna | — | **A**: 10 s |
| C02 | Viaje en la niebla (26 s) | `VO_01a` *"What resonates inside you when you hear the word 'soul'?…"*: buena pregunta de apertura, poética. `VO_01b` *"Listen to the sounds around you."*: redundante con `VO_01c`, que repite "listen". `VO_01c`: bien | tres voces con 1,5 s fijos entre ellas; se siente recitado | la niebla baja a negro: correcto | ninguna | — | **A**: quitar 01b, viaje 20 s |
| C03 | Timbre | no hay voz ni texto que diga qué hacer (`VO_01d`/`01h` se eliminaron) | hasta 25 s de cortafuegos si no se entiende | el timbre se hunde: bien | sostener 3 s es largo y nadie lo anuncia | **no hay** | **R**: pista de texto + 1,5 s |
| C04 | Alma se presenta | `VO_02` *"Hi… I'm Alma. Here, your body speaks… and this place listens."*: la mejor línea de la obra | aparece 1,6 s antes de hablar: bien | aparición correcta | — | — | **M** |
| C05 | Tomar el sensor | `VO_03` *"…take this sensor with the hand that feels most natural to you…"*: confuso. El usuario ya tiene un mando en cada mano y no "toma" nada: toca una luz. "Sensor" aparece sin explicar | 9 s de voz y hasta 20 s de espera | el sensor se pega a la mano en un cuadro (el guion V5 pedía un viaje de 0,2 s) | sirve como elección de mano, pero no se entiende que eso es lo que se elige | **no hay**; la ayuda `VO_03h` sin umbral | **R** |
| C06 | Elegir el alma | `VO_04`: clara y bonita | bien | las cinco amebas se ven neón (B17) | apuntar y gatillo: es la primera vez que aparece el láser y nadie lo muestra | **no hay** | **A**: panel con el gesto |
| C07 | "This is your soul" + baldosas | `VO_05` bien. `VO_06b`–`06g`: seis frases de lista (*"Entering… you will breathe with the place. Recognizing…"*): explicativo, 22 s de enumeración antes de empezar | el tramo más lento del Hall | baldosas una por una: correcto, pero la voz manda y la imagen ilustra | ninguna | — | **R**: una sola frase, cinco baldosas en cascada |
| C08 | Nace el HUD | sin voz | 3 s sin explicación | el alma elegida desaparece y "nace" otra en el HUD: primer relevo de actores | — | — | **R**: el alma vuela al HUD |
| C09 | Salida del Hall | `VO_07` *"There you are. Everything is ready. Follow me."*: "There you are" no tiene sentido después de tres minutos juntos | bien | apagado del Hall y `SetCell` en un cuadro: tirón (B04) | — | — | **A** |

### 3.2 El patrón de cada etapa (fases 0, 4, 5, 6, 7, 8, 2)

| # | Momento | VO | Ritmo | Animación | Interacción | Instrucciones | V |
|---|---|---|---|---|---|---|---|
| C10 | Apertura (fase 0, 5,5 s) | sin voz | **5,5 s de velo y título sin voz**, después de 2,5 s de velo cerrando: 9,9 s de silencio desde la invitación | 1 s de negro pleno entre color y color | — | — | **R**: la invitación suena sobre el velo; el título se revela sobre el velo; sin negro |
| C11 | Alma presenta (fase 4) | fórmula *"This is X. …"* | Alma espera 1,5 s para hablar y se queda **3 s quieta** después (`Alma_TrasVoz`) | aparece al frente y después se corre al costado en 3 s | — | — | **A**: 0,9 s y 0,3 s; se corre mientras habla |
| C12 | Instrucciones (fase 5) | cada etapa lo resuelve distinto: Entering con fantasma, Loving con 6 s sin voz, Attracting y Surrounding con dos voces encadenadas | duraciones fijas (`Instr_Dur`) que no miran si el usuario entendió | fantasmas de instrucción: se entienden poco | el usuario no confirma nada | sin panel: es lo que el brief pide cambiar | **R**: panel de Inner Canvas en todas |
| C13 | Mecánica (fase 6) | Alma queda al costado, a 0,6 de escala, hablando poco | las ayudas de Attracting y Surrounding dependen del progreso: sin progreso, **silencio hasta el tope** (240/205 s) (B14) | — | — | — | **A**: ayudas por inactividad; Alma se retira |
| C14 | Cierre y felicitación (fase 7) | `VO_13`, `VO_18` terminan igual: *"Now, let's charge your soul."* (fórmula repetida); en Surrounding **no dice nada** | 0,6 s muertos tras la voz | Alma habla desde el costado y desaparece justo antes de la carga: la carga queda sin testigo | — | — | **A**: cada cierre nombra **qué** se le da al alma |
| C15 | La carga (fase 8, 10,8 s) | **sin voz**; un solo sonido (`Charge1`) | 0,45 s vacíos tras el "pum" y **2 s de quietud** (`HoldTime`) con el anillo lleno | el alma del HUD colapsa y **otra** nace al frente (teletransporte entre dos actores); al volver, lo mismo. Solo se enciende la cavidad que carga: no se ve el progreso acumulado | ninguna (correcto) | nadie explica qué es el anillo ni sus cinco cavidades | **R**: vuelo continuo de ida y vuelta, 7,2 s, cavidades acumuladas |
| C16 | Despedida (fase 2) | `VO_14`, `VO_19`, `VO_25`: *"…Let's continue to Recognizing."* El nombre se dice aquí, se lee en el título y se repite en *"This is Recognizing"*: tres veces en 12 s | Alma reaparece 0,9 s después de la carga y se va 0,4 s después de hablar; el velo tarda 2,5 s más | Alma reaparece **al tamaño del costado (0,6)** en el frente (B16) | — | — | **R**: sin nombre, y el velo cierra sobre su voz |

### 3.3 Las cinco etapas

| # | Momento | VO | Ritmo | Animación | Interacción | Instrucciones | V |
|---|---|---|---|---|---|---|---|
| C20 | Entering · bienvenida | `VO_10` *"…Imagine your breath like gentle waves…"*: bien | 11,5 s | — | — | — | **M** |
| C21 | Entering · sensor al abdomen | `VO_11` bien; `VO_11h` útil | 8,5 s fijos | fantasma | el umbral existe pero no se le muestra al usuario si lo logró | sin figura que reaccione | **R**: modelo BDW (la figura respira contigo) con el panel de Inner Canvas |
| C22 | Entering · ejercicio | `VO_12`, `VO_12c`, `VO_12f1/f2`: solo el primer ciclo tiene voz, después **silencio** | pacer 4-3-4-3 × 5 | bien | el usuario se pierde en el segundo ciclo | — | **R**: el breathwork de BDW, guiado en cada fase |
| C23 | Recognizing · bienvenida e instrucción | `VO_15` plana (*"Let's bring the focus to the heart"*); `VO_16` bien | 6,7 s | — | la zona del pecho no da feedback hasta que late | sin figura | **R**: modelo BDW (anillo que late en el panel) |
| C24 | Recognizing · poemas | `VO_17a`, `VO_17c`: poéticas y buenas | 134 s con dos frases: mucho silencio | la esfera sube: bien | — | — | **A**: sumar `VO_DH5` de la demo |
| C25 | Loving · bienvenida | `VO_20` *"…a visual representation of your brain activity."*: técnica, fría, y **falsa sin EEG** | — | la célula crece: bien | **no se sabe qué hacer** | 6 s sin voz | **R** |
| C26 | Loving · mecánica | `VO_22`, `VO_23` hablan de pensamientos y constelaciones: no corresponden al ejercicio de foco | 60 s de mirar | bonita, pero pasiva | ninguna: "mirar es aburrido" (Beltrán, 11-16) | — | **R**: foco con consecuencia visible |
| C27 | Loving · cierre | `VO_23b` *"Let's gather all these thoughts…"* | — | — | — | — | **R** |
| C28 | Attracting completa | `VO_26` bien; `VO_27d`, `27h`, `27c` son del secuenciador (esferas, SAVE) | 63 fps con bajones a 51 | — | apuntar, traer, colocar, SAVE: cuatro verbos | dos voces largas encadenadas | **R**: el hang |
| C29 | Attracting · poesía | `VO_27b` *"Can you feel your magnetism?… What are you attracting?"*, `VO_28` *"Listen… this is your melody."*: se conservan | — | — | — | — | **M** |
| C30 | Surrounding · bienvenida | `VO_31`: bien, algo larga (10,3 s) | 13,3 s | — | — | — | **M** |
| C31 | Surrounding · instrucción | `VO_32d` (6,9 s de instrucción hablada, sin apoyo visual) | `Instr_Dur` 0,6 | paleta y pincel aparecen | elegir color acercando el pincel: no se entiende sin verlo | **es la que Inner Canvas resolvió** | **R**: tutorial de Inner Canvas |
| C32 | Surrounding · dibujo | `VO_32` (poética, se conserva), `32b` bien, `32c` nombra SAVE | ayudas atadas a la tinta gastada | — | SAVE sostenido para terminar | — | **A**: termina por tiempo o tinta, sin SAVE |
| C33 | Surrounding · presentación | sin voz | 12 s | el dibujo se des-dibuja y vuelve: bien | — | — | **A**: con una línea de Alma |

### 3.4 El final

| # | Momento | VO | Ritmo | Animación | Interacción | Instrucciones | V |
|---|---|---|---|---|---|---|---|
| C40 | Carga final | **Alma no dice nada** antes; `VO_33` *"Your soul is fully charged."* llega **después** del clímax, en 2D | 11,6 s | impactante, pero el alma salta de material al terminar (B08) y de pose (B09) | — | — | **R**: la voz cae en el estallido |
| C41 | Anillo → cometa → Hall | sin voz hasta `VO_34a` | 15 s con tres negros | cinco relevos de actor, dos teleports del usuario, el Hall apagado 2 s con el velo ya abierto | — | — | **R**: es el B01–B09 |
| C42 | Lectura de resultados | `VO_34b` *"…your breath… your heartbeat… your calm… your melody… and what you carry inside."*: muy buena, pero **nada se enciende** cuando nombra cada cosa | 10,4 s + 25 s de explorar sin guía | el cuadro entra con caída de cuadros (B10) | apuntar muestra solo un rótulo (`TipNames`) | no se dice que se puede apuntar | **R**: cada palabra enciende su ventana; al apuntar aparece una frase legible |
| C43 | SHARE | `VO_36b`, `VO_36p`: bien | — | el pez reemplaza al anillo otra vez | bien | — | **A**: mismo actor; KEEP en vez de DON'T SHARE |
| C44 | Constelación y créditos | `VO_35b`, `VO_37`: bien; van en 2D, sin Alma | 60 s de créditos | el alma llega **teletransportada** a su punto | — | la obra reinicia sin avisar que terminó | **A**: 45 s, llegada volando, y texto final para quitarse el visor |

**Balance de voces:** la V6 tiene 82 líneas (86 archivos). 31 conservan el texto exacto de un asset actual (de la Obra, de la demo o de Inner Canvas), 27 lo ajustan y 28 son nuevas (instrucciones por panel, foco, hang, final). De las 60 de la Obra dejan de usarse unas 18 (lista de baldosas, EEG, secuenciador, SAVE). Lista completa en `GUION-V6.md` §12.

---

## 4. Bugs y glitches: causa raíz y arreglo

Orden de gravedad. "Tarea" remite a `PLAN-DESARROLLO-V6.md`.

| # | Síntoma | Causa raíz (evidencia) | Arreglo en V6 | Tarea |
|---|---|---|---|---|
| **B01** | En el final "la ameba desaparece y vuelve a aparecer", "se ven dos" | El alma son 4 actores: A `RingSoul` del HUD (`BP_HUDRingSoul_SC`, 1,5 cm) · B `BP_ChargeFx_SC` con `BP_ChargeSoul_SC` · C `BP_SoulFish_SC` · D = B de vuelta a escala 1,9. Relevos A→B (`ChargeStart`), B→C (`ReturnCheck`: `RingShow false` + `FishOn`), C→D (`FlowFinal`: se cruzan ~0,1 s), D→C (`ShareFree`), C teletransportado en `FlowConst` | Un solo actor `BP_SoulV6_SC` para todo lo que el alma hace fuera del HUD: cambia de pose, escala y estado, nunca de actor. El paso entre el HUD y ese actor ocurre en el mismo cuadro, lugar, tamaño y material, así que no se ve. Desde la carga final hasta la constelación no hay ningún relevo | T12, T26 |
| **B02** | "Se va a negro y vuelve a aparecer el escenario" | Tres negros: velo de la carga final (`FlowVeil` 9,5→11,5) · velo de `HallBack` · y **`HallEnterReturn` paso 0 hace `HallLight(false)` y espera `PaceReturnDark` 2 s cuando el velo ya abrió** (`Regreso_VeloFin` 1,4) | Un solo oscurecimiento: el entorno baja a oscuro en la carga y **ese mismo oscuro** es el viaje del cometa y la noche del Hall antes de encender. `PaceReturnDark` 0 en la copia del Hall. Sin abrir ni cerrar velo | T26 |
| **B03** | El usuario "salta" dos veces | Dos teleports: `HallBack` a `StartLoc[5]` y, 1,6 s después, `HallTeleport(StopReturn)` | Un teleport, dentro del oscuro, directo a `StopReturn` | T26 |
| **B04** | Tirones en los cambios | `SetCell` enciende o apaga una celda entera **en un cuadro** (`HallLeave`, `HallBack`); `HideSpawned` y `EnterStage` recorren `GetAllActorsOfClass(Actor)` | Carga por etapa: `LoadLevelInstance` debajo del velo pleno; la celda anterior se descarga con el velo cerrado | T14 |
| **B05** | Restos de una celda sobre otra (hipótesis, sin conteo) | `StepQueue` solo corre en la fase 0, a 2 componentes por cuadro, e imprime un `PrintString` por componente; si no termina en 5,5 s queda a medias | Desaparece con B04 | T14 |
| **B06** | El dibujo "se ve dos veces" | `HideSpawned` en `HallBack` oculta los trazos (nacieron después de `Known`); `ResultsShow` los vuelve a mostrar | El dibujo **se entrega al alma** a la vista (se des-dibuja con `SketchVanish` durante la carga final) y **se vuelve a dibujar** en resultados (`SketchAppear`) cuando Alma dice *"what you carry inside"*. La celda de dibujo no se descarga hasta los créditos | T25, T27 |
| **B07** | El cometa "pega saltos" | `HallTickLead` coloca al `LeadActor` 2,5 m delante del pawn **sin interpolar** en los pasos 0–2 | El `LeadActor` del Hall pasa a ser un TargetPoint invisible; el alma lo **sigue** con frenada física | T26 |
| **B08** | El alma "salta" al terminar la carga final (hipótesis) | `FinalLook` (material DDT, sort 32610, MID nuevo: se pierden `FloatScale` y la fase) se aplica dos veces: en `FlowFinal` (fase 8) y en `FinalStart` | El alma tiene dos MID creados una vez (normal y sin prueba de profundidad) con los mismos parámetros, escritos por una sola función | T12 |
| **B09** | El anillo salta al empezar el regreso | `FinalRing` lo engancha cada cuadro a cámara + 2,53 m después de una carga posicionada por el TP `sc4_charge` | El alma interpola siempre desde su pose actual; nunca se le asigna una pose de golpe | T12 |
| **B10** | Caída de cuadros al aparecer el cuadro de resultados | `ResultsShow` hace todo en un cuadro: `Build` → `JcEnsure` crea 6 `CreateRenderTarget2D` + 6 MID + la malla; `JcData` recorre 180 casillas; 6 Canvas con bucles de BP; `PlaceSketch` transforma todos los trazos; `NormalLook`; `ApplySoulLook`. Además, primera aparición de esos materiales en la sesión (compilación de pipeline: la demo midió ~0,5 s congelado) | El panel se arma **durante el viaje del cometa**, una ventana por cuadro, oculto. Los materiales translúcidos de V6 se precalientan en el negro del arranque | T14, T27 |
| **B11** | "No se alcanza a leer, muy lejos" | Letra de 1,4–2,4 cm a 1,9 m (10–18 px en Quest 3), RT sin mips, material aditivo | Técnica de `BP_DemoResults_SC`, ya probada como nítida: Canvas a 2 px/mm reducido a 1 px/mm, rótulos de 24–26 mm, número de 100 mm, a 1,61 m y curvo | T27 |
| **B12** | "El dibujo gigante a un lado y la ameba gigante al otro" | Anillo a escala 1,9 (≈87 cm) en Y +112; dibujo a escala × 55 en Y −100; Alma a 3,5 m y 49°; todo repartido en ≈100° | Composición en ±30°: alma de 16 cm a la izquierda, dibujo en una esfera de 36 cm a la derecha (`GUION-V6.md` §10) | T27 |
| **B13** | Animaciones a velocidad irregular | `TickAll` corre por un **timer de 0,011 s** (1 o 2 veces por cuadro); las interpolaciones con `GetWorldDeltaSeconds` van a velocidad variable | Director por `Event Tick` con `Dt` acotado | T14 |
| **B14** | "Alma se queda callada" | (a) §3.2: márgenes en serie; (b) ayudas condicionadas al progreso (`CueAttract`, `CueDraw`); (c) Loving: 6 s sin voz en instrucciones | Transiciones solapadas por Partitura; ayudas por inactividad; panel en todas las etapas | T14, T20–T25 |
| **B15** | Una voz corta a otra (hipótesis) | `Alma.SayClip` funde la voz anterior en 0,3 s; `AlmaCharge` puede cortar `VO_28` o `VO_27c` | El director espera `Alma` libre + `Cierre_AlmaA` antes de la línea de cierre; las ayudas no se disparan con la etapa cerrando | T14 |
| **B16** | Alma reaparece chica al frente | `FlowBye` no llama a `AlmaSclIn`; `AlmaSclTgt` queda en 0,6 | En V6 Alma no desaparece entre el cierre y la invitación; su escala la fija una sola función | T14 |
| **B17** | Protoameba "muy neón" | `M_ProtoSoul`: `FresnelPower` 0,2 (el color del borde invade todo el cuerpo), `EdgeIntensity` 1,4 (una intensidad de 1,2 ya recorta a blanco en móvil sin HDR), `RimColor` (0,159; 0,146; 1) saturado. `ApplySoulLook` copia solo Core, Edge, GradA y GradB: el `RimColor` saturado se queda. Halo `HaloSat` 1,6, `HaloGlow` 1,1 | Perillas de look en `BP_SoulV6_SC` y en las 5 almas de la copia del Hall; valores de partida en el plan; Beltrán da el visto bueno con fotos | T30 |
| **B18** | Marco del HUD dibujado dos veces en PIE | aparece un segundo `BP_HUDArt_SC_C_0` (pendiente sin investigar) | Verificar en la V6 con un censo de actores en PIE; si persiste, ocultar el duplicado por nombre | T14 |
| **B19** | La salida del Hall duró 1,3 s en la traza (debería durar 8–9 s) | sin documentar; hipótesis: `bExitDone` ya venía en true | La V6 pone `bExitDone` en false antes de `HallExit` y la prueba de humo verifica la duración | T27, T40 |
| **B20** | La obra dura 17 min sin usuario | suma de topes | Partitura V6 con objetivo de 17 min y tres perillas para llegar a 15 | T11 |

---

## 5. Lo aprendido que se trae, y con qué matiz

### 5.1 Inner Canvas: panel, UX, manos y dibujo
- **El panel** (`BP_ICTutor_IC`): no es UMG. Son planos con material propio (rectángulo redondeado con antialiasing por `fwidth`, borde de 0,45 cm, fondo gris verdoso al 27 %) y **texto horneado en un atlas** (Avenir Book). Mide **137 × 75 cm**, a **150 cm** y **2 cm bajo los ojos**. Entra en 0,5 s y sale en 0,45 s.
- **Por qué funciona**: la explicación la hacen **actores reales del juego animados por script** (el mando a escala 1,8 con el gatillo latiendo, la paleta real, un trazo real que se dibuja), con etiquetas que se acumulan a medida que la voz las nombra. No hay video ni flipbook.
- **Qué cambia en V6**:
  - Inner Canvas avanza por una tabla de tiempos (`TutAt`). En Soul Charger eso solo sirve para lo narrativo; donde hay un gesto que aprender, el paso avanza **cuando el usuario lo hace**, como en BDW, y con tope de tiempo.
  - Sin delimitar espacio, sin idioma, sin nombre.
  - La mano: Inner Canvas terminó eligiéndola con dos cartas y láser. El brief dice "la mano se elige al inicio (allí se toma el control)", que describe el ritual del Hall. **Decisión: se conserva el gesto del Hall** (tocar la luz con la mano que se quiere usar), ahora explicado con el panel. Las cartas quedan como alternativa documentada.
- **Las manos** (`SKM_ICMano8_R/L` con `MI_Hand_SC` a escala 0,9): Inner Canvas no modifica el pawn; se las pone en runtime (`FHands`) y escribe `PoseAlphaIndexCurl` en el `ABP_MannequinsXR` porque `IA_Hand_IndexCurl` da 0 cuando hay un `IMC_Weapon_*`. La V6 hace lo mismo desde el director. ⚠ La malla es CC-BY 4.0 (PolyOne Studio): ver R12.
- **El dibujo**: es el plugin `SC_Draw` con valores de instancia de Inner Canvas. Lo que se quita: `BP_ICLink_IC`, `BP_ICSpace_IC` (`DrawGuard`, aviso de borde), PICO, teclado, HUD de nombre y reloj.

### 5.2 BDW: respiración y latido
- No son mecánicas distintas de las de la Obra: son **las mismas clases con otro director y otros valores de instancia**. Lo que resolvieron mejor: el breathwork guiado en cada fase, las instrucciones que avanzan con el estado real (umbral 1,5 s, 2 respiraciones, 3 pulsos), una figura que reacciona dentro del panel, y topes en todas las esperas.
- Lo "horrible": el panel (`SM_InstrCard2_*`, 800 × 450 mm, imágenes de muestra, letra pesada). Se reemplaza por el panel V6 y se conserva **la lógica de avance**.
- Matiz de duración: Breath de la demo dura 149 s de mecánica. En una obra de cinco etapas se acorta por Partitura a 3 ciclos + el ciclo largo + el suspiro (≈105 s).

### 5.3 Attracting V4 (hang)
- Aprobado por Beltrán ("corre súper bien", "se ve súper el patrón"); 72 fps sostenidos con MSAA 2x.
- **No cumple el contrato de etapa**: arranca solo en `BeginPlay`, solo tiene `bStageDone`.
- La salida animada del hang **ya existe y está apagada** (`AwDismantle` / `AwPadFly`, `bDismantle` false).
- Con la carga por etapa, dos de sus tres riesgos desaparecen solos: el MSAA 2x de `AwBoot` pasa al cargar la celda (debajo del velo) y vuelve a 4x en `EndPlay` al descargarla; y `GetActorOfClass(BP_BreathValley_SC)` ya no puede encontrar el valle de Breath.
- El tercero (el hang monta los mandos y esconde las manos en cuanto tickea) se resuelve desde el guion de etapa.

### 5.4 Mind "versión 2" = `Test_Mind_Still` (Mode 1)
**Confirmado.** En `MdStill` el único motor es `Calm` (quietud de la cabeza y de las manos): `cf = SS(CalmNeed−0,15, CalmNeed+0,15, Calm)` y `MApproach += Dt·cf/ApproachTime − Dt·0,5·(1−cf)/ScatterTime`; al llegar a 1, `MdDeliver` manda los paquetes que cargan a la central. El comentario de la fuente dice *"la quietud trae a las amebitas tímidas, una por vez, y se funden"*. Es el único modo que coincide con "a medida que uno se queda quieto, las amebas de alrededor van cargando a la del centro". Drift carga por mirada a las amebitas que pasan y Lantern por barrer con la cabeza, que es lo contrario de quedarse quieto. Still es además la segunda en el orden de construcción y en la tabla de la memoria. (Contando desde 0, o por orden alfabético, "la 2" sería Lantern: se descarta por la descripción.)

Para el foco hacen falta dos piezas que ya existen en otros modos: el cono de mirada con histéresis (`MdGaze` de Drift, `FcGaze` de `Test_Focus`) y el punto con anillo (`M_FocusDot_SC`). De Drift se conservan además las decisiones del 11-20: ameba a la altura de los ojos (z 120), crecimiento lineal sin achicarse, vibración al recibir, fluido sin sus amebas.

---

## 6. Riesgos técnicos

| # | Riesgo | Detalle | Mitigación |
|---|---|---|---|
| **R01** | **Alcance contra una noche** | Director nuevo, alma nueva, panel, seis guiones de etapa, final, resultados, voces, medición | Plan por fases con **línea de corte**: después de cada fase la V6 corre de punta a punta. Cada tarea trae su plan B. Prioridades P0/P1/P2 |
| **R02** | Estabilidad del editor | Duplicar `.umap` dentro de un script ya tumbó Unreal (gotcha 588); un script que falla dispara un Undo | Duplicados de nivel y materiales en llamadas directas, nunca en `execute_tool_script`; guardar con rutas explícitas después de cada tanda; `is_dirty` antes de cada `load_level` |
| **R03** | Rendimiento en Entering y Recognizing | La demo midió GPU 0,94 y 0,92 **al 100 % de resolución**, sin Alma ni panel ni alma del usuario | Resolución por etapa (`RenderPct`), panel y Alma fuera durante la mecánica, medición en el visor antes de pulir |
| **R04** | Rendimiento del Hall | 62,5 fps medidos a 125 % (falta ~1 ms: `BP_LightShaft_SC`), y encima van el panel de resultados, el dibujo y el alma | Hall a 100 %; haz de luz apagado en la copia si no llega a 72; panel armado antes |
| **R05** | Loving sin medir en el Quest | `Test_Mind_Still` nunca se midió en visor | Es la primera medición del plan de pruebas; presupuesto de amebitas `FillMotes` 6 |
| **R06** | Mirada sin seguimiento ocular | En Quest 3 la "mirada" es la dirección de la cabeza. Mirar con los ojos sin girar la cabeza puede leerse como distracción | Cono generoso con histéresis (10° / 14°), punto guía que aparece **solo** al perder el foco, quietud como segunda señal, perillas en la instancia para la pasada de Beltrán |
| **R07** | Blueprints compartidos | `BP_Harp_SC`, `BP_AttractWorld_SC`, `BP_TBDirector_NC`, `BP_SeqRig_SC`, `BP_HallDirector_SC` los usan la Obra, la demo e Inner Canvas; Inner Canvas y V4 están **sin commit** | La V6 no modifica grafos existentes. Lo único que se agrega es una función nueva a `BP_Harp_SC` (`Release`), con respaldo, nivel neutro y prueba de `Test_Attract_ContraluzV4` después |
| **R08** | Coherencia de la voz | Las VO de la Obra y de la demo están mezcladas por Beltrán; las de Inner Canvas son crudas. Mezclar las tres con voces nuevas se nota | Toda la V6 se genera en una tanda cruda con la misma receta (carpeta propia). Plan B: los assets existentes para las líneas de texto idéntico |
| **R09** | Carga de niveles en runtime | `LoadLevelInstance` midió 0,58 y 1,67 s para la misma carga; el `BeginPlay` de la celda corre al entrar | El velo no abre por tiempo sino cuando la celda está visible (con tope `Trans_CargaTope`); ninguna etapa arranca en `BeginPlay` |
| **R10** | MSAA | `BP_AttractWorld_SC` pasa a 2x en `BeginPlay` y vuelve a 4x en `EndPlay`; el cambio realoca los render targets | Sucede debajo del velo pleno por diseño de la carga por etapa. La carga de Attracting se ve en 2x (ya medido así) |
| **R11** | Datos simulados presentados como medidos | Sin Muse, `bFakeSignal` simula BPM, EEG e índice de calma; el documento maestro (colaboración con bioética de Johns Hopkins) pide que ningún dato se presente como lo que no es | Los resultados muestran **solo lo que la obra midió**: ciclos de respiración, pulsos sentidos, tiempo de foco, notas tocadas, dibujo. El BPM solo aparece con señal real |
| **R12** | Licencia de las manos | `SKM_ICMano8_*` es CC-BY 4.0: pide atribución. Los créditos de la obra son oficiales y no se inventan | No se toca la lista de créditos. Queda como decisión de Beltrán (`RESUMEN-PARA-BELTRAN.md`); mientras tanto, el crédito va en el LEEME de la versión |
| **R13** | Plugin PICO OpenXR | reescribe `DefaultEngine.ini` en cada arranque del editor | `git diff` de `DefaultEngine.ini` y `tools/unreal/ini_respaldo.py` antes de empaquetar; la variante `v6` usa el camino de Quest que ya tiene `empaquetar_obra.py` |
| **R14** | Dependencias de Inner Canvas con `Demo/` | 116 assets; los DSL nombran clases de `Demo/` por ruta fija | Nada de `Demo/` ni de `InnerCanvas/` se mueve ni se renombra. Las fuentes copiadas se reescriben con las rutas de V6 antes de construir |
| **R15** | Colisiones de nombres | Ya existen `Test_Focus`, `BP_FocusDirector_SC`, `BP_ResultsPanel`; el DSL quita los guiones bajos de los nombres y dos funciones pueden chocar | Todo lo nuevo lleva `V6` en el nombre; `find_node_types` antes de cada función nueva |
| **R16** | Widgets world-space | En el proyecto se ven dentados (`TextRender`) o borrosos (UMG) | La V6 no usa ninguno: texto fijo en atlas, texto que cambia por Canvas a render target |
| **R17** | Lo oculto sigue chocando con el láser | gotcha 637: planos ocultos del tutor se comían el láser | El panel V6 apaga la colisión al esconderse; lo apuntable lleva tag `Aimable` y tipo de objeto `ECC_Destructible` |
| **R18** | Memoria | Con una celda a la vez baja respecto de hoy (6 celdas). En el final conviven Hall + dibujo | Aceptado; medir `meminfo` en la pasada del visor |

---

## 7. Lo que no se pudo confirmar leyendo (lo resuelve T01 del plan)

1. `StartLoc[0..5]` y `StartYaw` de la instancia de `BP_Obra_SC` (la V6 usa un TargetPoint `v6_start` por celda, así que solo importa como referencia).
2. Si `L_SoulCharger_Obra` tiene subniveles registrados en el panel Levels (afecta a su copia).
3. Los valores de instancia de `BP_AttractWorld_SC_C_0` en `Test_Attract_ContraluzV4` (`StageTime`, `EndHold`, `StartDelay`, `CodaFrom/To`, `TorFrom/To`) y si el nivel conserva los TP `sc3_*`.
4. Los valores de instancia del fluido y la célula en `Test_Mind_Still`, y si `StageCouple` de `BP_LovingCell_SC` escribe el `EEG` del fluido a la vez que el director.
5. Los nombres exactos de las funciones del hang que montan los mandos y esconden las manos (`MountQCtrl`, `ConcealHands`, `EnsureInput` según el tracker).
6. Si `HallEnterExit` todavía dice `VO_35a` por su cuenta (`HallSay 20`).
7. `bFakeSignal` del `BP_BioHub` de la Obra (los documentos se contradicen).
8. Rendimiento en visor de: `Test_Mind_Still`, el dibujo de Inner Canvas dibujando, y el panel de resultados al aparecer.
