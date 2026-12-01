# Guion V7 · diferencias sobre la Obra

> NAR, 2026-11-23 (V7-005). **No es un guion nuevo**: es la lista de lo que cambia respecto de lo que la Obra hace **hoy**.
> Todo lo que no aparece acá queda **exactamente como en la Obra** (`BP_Obra_SC`, `BP_HallDirector_SC`, las 6 celdas).
> Plan: [`PLAN-V7.md`](PLAN-V7.md) · dudas: [`DUDAS-BELTRAN.md`](DUDAS-BELTRAN.md) · perillas nuevas: `tools/unreal/partitura_v7_def.py`.

## 0. Cómo leer esto

- **Fuente de lo que la Obra hace hoy:** los trackers `BP_Obra_SC.md` y `BP_HallDirector_SC.md` (no el guion V5, que es el diseño de septiembre).
  Las fuentes `.dsl` de `VR_Test/Saved/ClaudeScripts/Hall/dsl/` son del 2026-09-30 22:56: **el grafo vivo tiene cambios posteriores** (10-01: sin VO_01d ni VO_06a, paso 10 con 1,6 s, paso 30 sin destruir el sensor, timbre con sonido al tocar). INT lee el grafo antes de copiar un paso.
- **Fuente de los textos de las voces:** `VR_Test/Saved/ClaudeScripts/vo_final/vo_lista.json` (la mezcla final de Beltrán). **La grabación manda sobre el guion V5** (varias frases cambiaron al grabar).
- **Duraciones de voz:** medidas sobre los `.wav` del proyecto; coinciden con `vo_final/duraciones_mezcla.txt`. Solo la voz dura lo que dura su audio; todo lo demás sale de una perilla (regla de Beltrán).
- **Rutas de voz:** Hall = `/Game/SoulCharger/Hall/Audio/VO_xx` · etapas y final = `/Game/SoulCharger/Obra/Audio/VO_xx`.
- Los números de paso del Hall son los de `HallEnterIntro` de hoy. **Propuesta: la hija conserva la numeración** (un paso que desaparece queda vacío, 0 s). Así `DebugStart` 2-9, `TestFromStep`, el ensayo `BP_HallRunner_SC` y las marcas del humo siguen apuntando al mismo momento.

## 1. Qué cambia, en una tabla

| Momento | Obra hoy | V7 |
|---|---|---|
| Llegada al Hall | Viaje en la niebla → se enciende el portal → **timbre** (sostener 3 s) → se abren las hojas → entramos | Mismo viaje y mismas voces → **Hall2 se ilumina** al acercarnos → nos paramos frente a la puerta → **la puerta corre sola** → entramos y **dos olas de luz** suben por los anillos |
| Explicación de las cinco etapas | Las baldosas suben de a una con su título | **Sin baldosas**: los cinco títulos de hoy aparecen de a uno en su lugar de hoy; las gotas del contenedor se encienden con ellos (D5) |
| Salida del Hall (inicio) | Alma va a la puerta Este, la puerta se abre, caminamos a la luz blanco azulada | **Aparece el portal**, Alma entra en él, avanzamos y **todo se funde a blanco**; el blanco pasa al color de Entering y la Obra sigue como hoy |
| Loving | La célula y el fluido con EEG (`Test_Mind`) | **La corriente** (`Test_Mind_Drift`): mirar amebitas con palabras que cargan tu ameba (§5.0b) |
| Attracting | El secuenciador (esferas, gusano, SAVE) | **El hang** (`Test_Attract_ContraluzV4`), con la etapa que ya resolvió la V6 (§5.0) |
| Instrucciones de las etapas | Voz + fantasma | Voz + fantasma + **panel con una línea de texto** (la "línea de texto" del guion V5 §7.0b), que vive lo mismo que el fantasma |
| Objetos | Sensor, mando, paleta, anillo, HUD de hoy | Los modelos nuevos, con armado (1,5 s) y desarmado (1,2 s) en el mismo instante en que hoy aparecen y se van |
| Final | Última carga → negro → **regreso por la oscuridad**: puerta, caminata → resultados | Última carga → negro → **el negro se abre y ya estamos adentro**, frente a los resultados |
| Salida final (después de SHARE) | Por la puerta de entrada (Oeste) hacia la niebla, la constelación y los créditos | **Por el portal, como al inicio** (Beltrán: Hall2 tiene solo puerta de entrada). En SHARE el alma entra primero; después avanzamos, todo se funde a blanco y el blanco baja a la noche de la constelación y los créditos |
| Créditos | `BP_Credits_SC` con 6 tarjetas | Sin cambios |

---

## 2. El Hall: la entrada (reemplaza los pasos 0-9 de `HallEnterIntro`)

Lo que la Obra hace antes, sin cambios: aviso apagado (D16) · velo negro → abre a la niebla del Hall (`Hall_VeloAbreIni/Fin` 3,5 → 5,5) · título SOUL CHARGER + bajada + logos (`IntroTitle`, `Titulo_*` 2,5 → 20) · `HallIntro` a `Hall_IntroA` 3.

| Paso | Paso de hoy | Qué se ve | Voz (ruta · duración) | Dura / avanza cuando | Sonido |
|---|---|---|---|---|---|
| 0 | 0 | Negro con la niebla azul noche. Pawn en `StopStart`. Puerta de Hall2 cerrada, Hall2 apagado (la cápsula no se ve: afuera todo es negro). Alma oculta | — | `IntroHold` (17, instancia de `Test_Hall`) | `AMB_01` (como hoy) |
| 1 | 1 | Empieza la caminata hacia `StopDoor`, perfil trapecio (frenada física). La niebla se va | — | `PaceWalkToVO` 3 · caminata `JourneyTime` 26 | `AMB_02` (como hoy), sin pasos |
| 2 | 2 | Avanzamos en la oscuridad | `VO_01a` · 5,49 s · *"What resonates inside you when you hear the word 'soul'?... What does it mean to you?"* | voz + `VOAir` + `PaceJourneyPause` 1,5 | — |
| 3 | 3 | Igual | `VO_01b` · 2,22 s · *"Listen to the sounds around you."* | voz + aire + 1,5 | — |
| 4 | 4 | 🆕 **Hall2 empieza a iluminarse**: la fachada de la cápsula, sus labios y el título SOUL CHARGER CENTER (el de la malla de Hall2) suben de 0 a pleno en el `FadeSeconds` (3 s) de la instancia de `BP_HallLights_SC`, el valor de Beltrán (REV F-2; no es una perilla de la Partitura). Reemplaza "se enciende el portal" (`HallLight(true)`) | `VO_01c` · 6,97 s · *"As you get comfortable in your seat, take a moment to listen... What is the sound of your soul?"* | voz + aire | `Pasos` en 2D a 0,6 (como hoy) |
| 5 | 5 | Llegamos frente a la puerta y frenamos | — | llegada de la caminata + `PaceArrive` 0,5 | — |
| 6 | 6 (timbre) | 🆕 **Quietos frente a la puerta iluminada**: se lee la cápsula entera con su título. No hay timbre, ni fantasma, ni voz | — | `Hall2_PausaPuerta` 1,5 | — |
| 7 | 7 (campana) | Paso vacío (0 s). Sin campana | — | 0 | — |
| 8 | 8 | 🆕 **La puerta corre +X 370 cm y se esconde detrás del título** (smoothstep) | — | `Hall2_PuertaDur` 2,0 · después `PaceDoorOpen` 1,5 | `DoorOpen` en la puerta (lo que hace `HallDoor` hoy) |
| 9 | 9 | **Entramos** caminando hasta `StopInside`. Al cruzar el umbral: 🆕 **dos olas de luz** suben por los 17 anillos, a `Hall2_Ola1` 0 s y `Hall2_Ola2` 2,4 s del cruce (D8) | — | `EnterTime` 7 · `PaceAlmaAppear` 2,5 | `AMB_03` entra con `DoorW > 0,3` (como hoy): **la ola no lleva sonido propio, la acompaña el ambiente del Hall que entra** |

**Lo que se cae y qué hay en su lugar**
- **Voces del timbre: ninguna voz activa se pierde.** `VO_01d` (*"Rest your hand on the bell..."*) ya no sonaba desde la mezcla v3 del 10-01, y `VO_01h` nunca se conectó. Quedan sin uso, como hoy.
- **El timbre entero** (`HallSpawnBell`, la carga de `BellHold`, `FW_Bell`, el sonido `Bell` al tocar, el fantasma `DA_Ghost_Bell`) desaparece. En su lugar: la pausa frente a la puerta iluminada (paso 6) y la puerta que se abre sola (paso 8). El fantasma del timbre queda quieto solo, porque `bBellLive` nunca se enciende.
- `DoorW` sigue siendo "cuánto abrió la puerta de entrada": ahora es la puerta corrediza de Hall2.
- Parada frente a la puerta: el guion pide **~2,5 m del vidrio** para que se lea la cápsula con el título. Con Hall2 girado, la puerta queda en x ≈ −833 y `StopDoor` hoy está en −980 (1,5 m). Sugerencia: correr la flecha `StopDoor` a ~−1080 (se arrastra en la copia; es un dato, no un tiempo).

## 3. El Hall: adentro (pasos 10-24, se conservan)

Mismas voces, mismos cortafuegos y misma mecánica. Solo cambia lo que se ve.

| Paso | Qué se ve (V7) | Voz (ruta · duración) | Avanza | Cambia respecto de hoy |
|---|---|---|---|---|
| 10 | Alma aparece **sobre el centro del disco de la base** de Hall2, a la altura de hoy respecto del asiento (D7) | — | llegada + 1,6 s | posición del TargetPoint `hall_alma_center` |
| 11 | La puerta corre de vuelta y se cierra detrás | `VO_02` · 7,33 s · *"Hi... I'm Alma. Here, your body speaks... and this place listens."* | voz + aire | la puerta es la de Hall2 (`DoorOpen` al cerrar, como hoy) |
| 12 | Alma se corre al costado. Aparece el **sensor v4** flotando y girando (D2) | `VO_03` · 9,10 s · *"Before we begin, take this sensor with the hand that feels most natural to you. It will be your connection with this place."* | voz + aire | el modelo del sensor (MEC) |
| 13 | Lo tomamos: queda en esa mano | (si está conectada: `VO_03h` · 1,70 s · *"Just reach out and take it."*) | toma o `FW_Tool` 20 | — |
| 14 | Aparecen las cinco almas en arco, con el shader de Alma Lab (D6) | `VO_04` · 8,41 s · *"Now, choose the soul that best represents you today. Point at the one that calls you... and pull the trigger."* | elección o `FW_Choose` 25 | el material de las almas (MAT) |
| 15 | La elegida viene al frente y **el contenedor se forma a su alrededor** (hoy: el anillo) | `VO_05` · 5,30 s · *"This is your soul. It will grow with you through five different stages."* | voz + aire | el contenedor en lugar del anillo (MEC) |
| 16 | (hoy sin voz desde la mezcla v3: `VO_06a` quedó fuera) **[verificar en el grafo vivo]** | — | como hoy | — |
| 17-21 | 🆕 **Sin baldosas**: aparece el título de cada etapa (`Title0..4`, `MI_TourTitle_<ETAPA>`) **en el lugar de hoy** (el anillo de r 175 cm alrededor del centro, que ahora rodea la base), uno por voz, con su color. Al mismo tiempo **se enciende la gota del mismo color en el contenedor**: *esta etapa cargará esta luz* | `VO_06b` 2,50 s *"Entering... you will breathe with the place."* · `VO_06c` 3,27 s *"Recognizing... you will listen to your heart."* · `VO_06d` 3,14 s *"Loving... you will let your mind rest."* · `VO_06e` 3,25 s *"Attracting... create your soul's unique melody."* · `VO_06f` 3,73 s *"Surrounding... express yourself through movement."* | voz + aire | se oculta la malla de las baldosas; **las llamadas a `HallTiles` se conservan**, porque mueven `TileCur`, y `TileCur` enciende las gotas (`HallRingStep`, estado 2) y el título |
| 22 | Los cinco títulos siguen a la vista | `VO_06g` · 3,07 s · *"Each stage will charge one part of your soul."* | voz + aire | — |
| 23 | Los cinco títulos se disuelven juntos; las gotas bajan a gris | — | `PaceTilesOff` 1,5 | sin baldosas que bajen |
| 24 | **Nace el HUD2** (su armado). El contenedor con la ameba vuelve a su nido del HUD (`HallRing` estado 3) | — | `PaceHudBirth` 3 | HUD2 y contenedor (MEC, ANI) |

**Qué del Hall viejo no se ve en la V7** (se oculta con tag `V7Off`, no se borra): la cáscara `SM_HallShell_SC` y sus hojas de puerta, las baldosas, el timbre, el título en arco sobre la puerta (`BP_HallTitle_SC`: Hall2 trae su título en la cápsula, y tiene que haber **uno solo**), el resplandor de la puerta Este (`BP_HallGlow_SC`: ya no hay puerta Este) y el haz del óculo viejo (Hall2 trae su haz). Las motas de `BP_HallAmbience_SC` también quedan ocultas: Hall2 está cerrado como diseño (D23). La niebla `BP_HallFog_SC` sigue (inicio y salida final).

## 4. La salida por el portal a blanco (reemplaza los pasos 25-30 y `HallExitEarly`)

| Paso | Paso de hoy | Qué se ve | Voz | Dura / avanza | Sonido |
|---|---|---|---|---|---|
| 25 | 25 | Alma invita. A `Portal_ArmaRetardo` del comienzo de la voz, **el portal se arma** (desde el centro, `Armado_Dur` 1,5 s), así queda completo cuando Alma dice *"Follow me"* | `VO_07` · 3,05 s · *"There you are. Everything is ready. Follow me."* | voz + aire | armado del portal: `VR_shep_scale_up_01` en el portal |
| 26 | 26 | Alma se desliza hasta la membrana del portal (`hall_alma_exit`, que se mueve al portal) | — | `PaceFollowMe` 2 | el viaje de Alma (lo suyo, ANI) |
| 27 | 27 | **Alma entra en el portal y desaparece** (su salida de siempre). No se abre ninguna puerta | — | `Portal_AlmaSale` 1,5 | la salida de Alma (ANI) |
| 28 | 28 | **Avanzamos hacia el portal**, misma caminata (acelera suave, tope, frenada física). Tope: **1,2 m/s y 0,5 m/s²** para el movimiento visible. La frenada usa el `BrakeTime` 1 de la instancia (valor de Beltrán) y llega a ~1 m/s², pero cae entera bajo el blanco pleno: se acepta (N16). Regla: `Blanco_Fin` ≤ `Portal_CaminataDur` − `BrakeTime`. Desde `Blanco_Ini` hasta `Blanco_Fin` (segundos desde que empieza la caminata) **todo se funde a blanco**; el blanco está pleno **antes** de que el pawn llegue a la membrana. `DoorE` = avance de esta salida (la Obra silencia `AMB_03` con `DoorE > 0,05`) | — | caminata `Portal_CaminataDur` 8,5 | `Pasos` (como la caminata de salida de hoy) |
| 29 | 29 | **Blanco pleno** durante `Blanco_Sostiene` 1,0. Después, en `Blanco_AColor` 2,0, el blanco **pasa al color del velo de Entering** (`CTop`/`CHor` del ensayo de `V7_Entering`) | — | 1,0 + 2,0 | — (el ambiente del Hall ya se fue) |
| 30 | 30 | `bHallDone`. La Obra entra a Entering **como hoy**: la fase 0 parte con el velo cerrado en su color, revela ENTERING (`Etapa_Titulo*`) y abre el valle (`Etapa_VeloAbre*`) | — | — | `AMB_04` (como hoy) |

**Decisiones de esta salida**
- **Dónde va el portal** (D22): en el eje del recorrido de hoy, **del otro lado de la base**, ~3,5 m más allá del centro (+X; hoy la salida también era hacia +X), de pie sobre el piso, mirando al usuario. Así, al invitar, Alma queda enmarcada por el portal y la base queda entre los dos. Es un TargetPoint (`hall_portal`): moverlo no toca el flujo. La caminata `Portal_CaminataDur` se calcula para ~6,5 m: si se mueve el portal, `Dur ≥ distancia / 1,2 + 2,75`.
- **El blanco** no es blanco puro: es el **blanco cálido del cielo del óculo de Hall2** (`#FFF6EA`; lineal ≈ 1,0 / 0,92 / 0,82). Una pantalla llena de blanco 1,0 en el Quest encandila, y esto es una obra de calma. Es una variable de color de `V7Veil`, no un tiempo.
- **El portal no se desarma a la vista**: queda tapado por el blanco y se oculta. Al final se usa otro punto, `hall_portal_final` (§6.3).
- 🔴 **El blanco es el velo de la Obra, con su comportamiento de hoy** (D19, aprobado por el director 03:05): acompaña la **posición** de la cabeza y **nunca gira con ella**. Por eso puede subir mientras el pawn avanza sin quedar atrás. Lo que no puede pasar es que siga la rotación (error 1 de la V6); la prueba de cabeza de QA lo verifica.
- **El título de la etapa se lee sobre el color de la etapa, como hoy** (D11): por eso el blanco pasa al color **antes** de que termine el Hall, y la fase 0 de la Obra no se toca.
- `HallExitEarly` (el corte por x ≥ 760, la puerta Este de hoy) no tiene que disparar: el portal queda antes. El Hall termina por su paso 30.

## 5. Las cinco etapas

**Sin cambios de flujo** en Entering, Recognizing y Surrounding: mismos tiempos, mismas voces y mismos fantasmas.
**Loving es La corriente** (`Test_Mind_Drift`, decisión de Beltrán del 23-11; D1 revocada para esta etapa). Ver §5.0b.
**Attracting es el hang** (`Test_Attract_ContraluzV4`, decisión de Beltrán del 23-11 13:25; D1 revocada para esta etapa). Ver §5.0.
Cambian los objetos (MEC: sensor, mando, paleta, contenedor, HUD2), su armado y desarmado (ANI) y se suma el panel.

### 5.0 Attracting: el hang (reemplaza al secuenciador)

**Fuente:** la etapa ya resuelta en la V6, sin inventar nada. Guion: GUION-V6 §8 (A1-A10). Contrato: tracker `BP_StageAttracting_V6_SC`, PLAN-DESARROLLO-V6 T24a/b y CORRECCIONES-1 #7. Integración: INT, TK-30 (adaptador `BP_AttractHangV7_SC`).
Lo que la Obra hace alrededor de la etapa (velo, título ATTRACTING, Alma que presenta, carga y despedida) no cambia.

**Voces.**
- Donde existe una mezcla de Beltrán con el mismo texto, se usa esa (`Obra/Audio/VO_xx`).
- Las líneas propias del hang solo existen en la V6 (`/Game/SoulCharger/ObraV6/Audio/VO/V6_xx`): se usan esas, sin generar nada (D10). Duda de calidad: D35.

| Momento | Qué se ve | Voz (ruta · duración) | Cuándo | Fuente |
|---|---|---|---|---|
| Fase 4 (Alma presenta) | Valle en penumbra, Alma al centro | `VO_26` · 4,27 s · *"This is Attracting. Every sound around you is waiting for you."* (Obra, como hoy) | como hoy | = `V6_40` |
| `StageIntro` (fase 5) | **El hang sube** desde −90 cm frente al usuario, a la altura del regazo, y se montan los mandos | — | sube en `Attr_HangSube` 2,4 | V6 A1 |
| Fase 5 | Alma al costado | `V6_41` · 6,18 s · *"Strike a note with the tip of your controller. Soft or strong… it listens."* | 0,8 s después de `StageIntro`, donde hoy suena `VO_27`. Las instrucciones están dadas (`bInstrReady`) cuando empieza `V6_41`, como hoy con `VO_27d` | V6 A2 |
| `StageBegin` (fase 6) | Entra el bordón; el mundo empieza a responder | `V6_42` · 2,65 s · *"Now play… and listen to what comes back."* | al `StageBegin`, **nunca encima de `V6_41`**: espera su fin + 0,6 s (la regla de la Obra) | V6 A4 |
| Sin tocar | — | `V6_43` · 2,00 s · *"Touch a note… the place will answer."* (2 veces como máximo) | `Attr_AyudaInactivo` 15 s sin notas | V6 A5 |
| Sin tocar, más tiempo | El lugar toca una frase lenta solo, hasta la primera nota del usuario | — | `Attr_FraseSola` 35 s | V6 A5 |
| Tocando | Llamada y respuesta (la mecánica V4 sin cambios) | `VO_27b` · 4,31 s · *"Can you feel your magnetism?… What are you attracting?"* (Obra) | `Attr_PoemaA` 35 s con ≥ 8 notas; si no, a `Attr_PoemaTope` 50 s | = `V6_44` (GUION-V6 A6) |
| `StageRequestEnd` a `Etapa_Tope[3]` 95 s → coda (36 s) | El valle pasa a ámbar; el mundo toca las notas guardadas y los cometas llegan a `sc3_melody`, 120 cm al frente a la altura del ojo | `VO_28` · 2,00 s · *"Listen… this is your melody."* (Obra) | `Attr_Voz45A` 6 s de coda | = `V6_45` · CORR1 #7 |
| Fin de la coda | **El hang se va rápido** por sus rieles; vuelven las manos | — | `Attr_HangSaleA` 0,5 después de que llegó la melodía (tope `Attr_HangSaleTope` 20); dura `Attr_HangSeVa` 1,5; `bStageDone` a `Attr_CodaCola` 2,5 | CORR1 #7 |
| Salida y carga | Como hoy | `VO_29` *"Let's charge this melody into your soul."* · `VO_30` *"One last stage. Now… you create."* (Obra, como hoy) | como hoy | = `V6_46`, `V6_47` |

**No suenan en el hang** (son del secuenciador; el director los dispara hoy con `StageCues`/`CueAttract`, e INT los apaga para esta celda):
- `VO_27` (*"Reach into the space…"*);
- `VO_27d` (*"Point at a sphere…"*);
- `VO_27h` (*"Point at a sphere and pull the trigger"*);
- `VO_27c` (*"…hold SAVE"*): el hang no tiene SAVE.

Tampoco suenan `V6_40` y `V6_44..47` (la Obra tiene esas frases mezcladas) ni `V6_41h` (la ayuda de la fase 5 de la V6; acá la cubre `V6_43`).

**Panel:** *Strike a note with the tip of your controller* (la línea del panel de la V6 en A2, que es la voz `V6_41`). Se va con la **primera nota del usuario**. No hay fantasma: el de la Obra (`DA_Ghost_Attract`) es del secuenciador y no va en la celda nueva.

**Sonidos del hang:** el hang suena como en V4, con su mecánica sin cambios. La V6 le sumó `SFX_V6_HangRise` / `SFX_V6_HangLeave`; en la V7 no se usan sonidos de la V6 (N13). En su lugar van los de la familia de la Obra para una forma grande que nace y se va: sube con `VR_shep_scale_up_01` y se va con `VR_shep_scale_down_02` (`/SC_Base/Audio/`). Ambos se disparan en el instante del timeline y no alargan nada.

**Tiempos.** En `DA_Partitura_V7` cambia un valor de la Obra, y solo en la copia:
- `Etapa_Tope[3]` 240 → **95** (la práctica de la V6; el hang no tiene SAVE y cierra por pedido);
- `Corte_Espera` **queda en 30**: es de las 5 etapas, y Beltrán lo aprobó así. Alcanza: la coda corta de CORRECCIONES-1 cierra a más tardar en `Attr_HangSaleTope` 20 + `Attr_HangSeVa` 1,5 + `Attr_CodaCola` 2,5 = 24 s después del pedido. Para eso, el adaptador cierra por esa coda corta, no por el `EndHold` 36 de `AW`. Sin perilla extra.

Las perillas `Attr_*` son las de `DA_Partitura_V6`, con sus valores (`partitura_v7_def.py`, categoría 11).

### 5.0b Loving: La corriente (reemplaza a la Mind con EEG)

**Fuente:** `Test_Mind_Drift` (`BP_MindDirector_SC`, `Mode` 0), tal como Beltrán la aprobó el 11-20 (tracker `BP_MindDirector_SC`). La integra INT en TK-34.
La mecánica no cambia:
- el mundo avanza;
- las amebitas lilas vienen con una palabra que se lee cuando están en rango;
- **al mirar una con el punto de mira**, se enciende y se vacía en tu ameba, y su palabra queda debajo de ella;
- las que no miras pasan y quedan atrás;
- la ameba crece con cada palabra y no se achica.

La calma (quietud de la cabeza y de las manos; con banda, mezclada con el EEG por `EEGIn`) mueve el fluido.

**Tiempos.** Los de la mecánica son los de la instancia de `Test_Mind_Drift`, que son finales:
- `StartDelay` 2;
- `RevealTime` 2,5;
- `StageTime` 80;
- `EndHold` 10.

Quedan **en su instancia**, igual que en la Obra quedaba `StageDuration` en la de `Test_Mind`. La etapa cierra sola a los ≈ 92 s de su arranque. `Etapa_Tope[2]` (120) **no cambia**: sigue siendo el pedido de cierre de seguridad. Así hay un solo dueño por tiempo.
A la Partitura V7 van solo los tiempos de las voces, que antes manejaba la célula de la Obra (`VO22At`/`VO23At`/`VOWait` de su instancia en `Test_Mind`, con sus valores).

| Momento | Qué se ve | Voz (ruta · duración) | Cuándo | Fuente |
|---|---|---|---|---|
| Fase 4 (Alma presenta) | El fluido, la ameba | `VO_20` · 7,77 s · *"This is Loving. What you are seeing around you is a visual representation of your brain activity."* (Obra, como hoy) | como hoy | Obra. Alternativa en D37 |
| Fase 6 | Las amebitas empiezan a venir | `VO_22` · 7,07 s · *"Observe your thoughts like distant constellations… each one quietly forming, then fading."* | `Lov_Voz22A` 15 s de mecánica | Obra (`VO22At`) |
| Fase 6 | Eliges amebitas con la mirada; las palabras se juntan bajo tu ameba | `VO_23` · 2,59 s · *"Which thought carries a quiet wisdom today?"* | `Lov_Voz23A` 42 s | Obra (`VO23At`) |
| (las dos voces) | — | solo si Alma está visible y callada; si no, esperan hasta `Lov_VozEspera` 8 s y se saltan | — | Obra (`VOWait`, regla A3) |
| Salida y carga | Como hoy | `VO_23b` *"Let's gather all these thoughts… and use this inner motion to charge your soul."* · `VO_25` (Obra, como hoy) | como hoy | Obra |

- No suenan: `VO_24` (sin uso, como hoy) ni las de la V6 (`V6_30..39`, del ejercicio de foco, otra mecánica).
- **Sin panel y sin fantasma**, como el Loving de la Obra: el gesto es mirar, y lo guían el punto de mira, la palabra que aparece en rango y `VO_23` (D37).
- 🔴 Para INT, un dueño por función: `Test_Mind_Drift` trae también un `BP_LovingCell_SC` (la ameba), y el director de la Obra le habla a esa clase en la etapa 2. Esa célula no puede correr su propia mecánica (crecer, `StageDuration`, `VO_22`/`VO_23`) además de La corriente. Las voces las dispara **una sola** pieza.
- Con todas las celdas cargadas desde el arranque, el reloj de La corriente (`StartDelay`) no puede empezar al cargar: empieza con la etapa (igual que el hang y su `StartDelay` 99999).

### 5.1 El panel de instrucciones

**Qué es.** En el guion V5 (§7.0b, decisión de Beltrán del 09-29), cada instrucción tiene cuatro piezas: el fantasma, **una línea de texto de 3 a 8 palabras**, el botón que brilla y "termina haciendo". En la Obra la línea de texto quedó apagada (`bShowText` false en los 7 fantasmas). **El panel es esa línea de texto, ahora sobre el objeto aprobado.** No es un segundo tutorial: sin maquetas, sin pasos, sin botón de "entendido", sin animación del texto.

**Cuándo.** El panel **vive lo mismo que el fantasma de su etapa**, que ya está resuelto en la Obra (`GhostTick`):
- **entra** `Panel_Retardo` (0,5 s) después de `StageBegin` (inicio de la fase 6), con su armado;
- **se va** con el **primer gesto correcto**, la misma señal que apaga al fantasma (`GhostFirst` → `GDoneK`), o a `Panel_Tope[K]` s de `StageBegin`, o al salir de la fase 6, lo que llegue primero. Sale con su desarmado.

Por qué no "antes de que empiece la mecánica" (el defecto de D3): en la Obra, dos de las cuatro instrucciones con gesto suenan **después** de `StageBegin` (`VO_16` en Recognizing, `VO_32`/`VO_32d` en Surrounding) y la fase 5 de Surrounding dura 0,6 s. Un panel limitado a la fase 5 aparecería sin su voz o duraría medio segundo. Atado al fantasma, el panel, el fantasma y el gesto empiezan y terminan juntos (D21).

| Etapa | Texto exacto (inglés) | Fuente | Voz que lo acompaña | Termina con | `Panel_Tope` |
|---|---|---|---|---|---|
| Entering | **Rest the sensor on your belly** | guion V5 `GHOST_BREATH` = `VO_11` | `VO_11` (fase 5) · `VO_11b`/`VO_11h` (fase 6) | `BreathRig.bZone` | 20 |
| Recognizing | **Place the sensor on your chest · stay still** | `VO_16` grabada (el guion V5 decía *"Hold the sensor on your heart"*; se usa la palabra que dice la voz) | `VO_16` (al `StageBegin`) | `HeartManager.bHeartZone` | 20 |
| Loving (La corriente) | **sin panel** | como el Loving de la Obra: el gesto es mirar, y lo guían el punto de mira, la palabra en rango y `VO_23` (§5.0b, D37) | — | — | 0 |
| Attracting (el hang) | **Strike a note with the tip of your controller** | línea del panel V6 (GUION-V6 A2) = `V6_41` | `V6_41` (fase 5) · `V6_42` (al `StageBegin`) | la primera nota del usuario (el adaptador pone `Phase` = 2 en esa nota). Si ya tocó antes del `StageBegin`, el panel no aparece | 20 |
| Surrounding | **Pick a color · draw with the trigger** | guion V5 `GHOST_DRAW` = `VO_32d` | `VO_32` y `VO_32d` (fase 6) | `TBDirector.InkUsed > 0` | 20 |
| Hall | **sin panel** | El Hall ya tiene voz y fantasma (TAKE, PICK); un panel de 137 cm a 1,5 m taparía a Alma, las almas y la base | — | — | — |
| SAVE (Attracting y Surrounding) | **sin panel** | Llega a mitad de la mecánica (`VO_27c`, `VO_32c`): un panel que vuelve en ese momento corta lo que el usuario está haciendo | — | — | — |

**Cómo se ve el texto** (para MEC, MAT y ART):
- una sola línea, centrada, en minúscula de oración tal como está arriba, con `·` como separador;
- tinta `#4A4744` (la de las divisiones del panel) sobre la lámina blanca; Avenir, la letra de la vista previa aprobada y del aviso (`T_Disclaimer_SC`);
- alto de mayúscula ~3,5 cm (≈ 1,3° a 1,5 m), largo de línea ≤ 100 cm;
- **como textura** (`T_PanelTxt_<Etapa>`, con mips), nunca `TextRender`;
- el texto se curva con el panel (R 1,5 m): un plano recto se esconde detrás de la lámina (trampa del tracker `panel-instr.md`);
- en el **tercio de arriba** de la lámina: el fantasma está más cerca (~70 cm) y un poco bajo la mirada, y no debe tapar la línea. Se verifica con una captura desde el asiento en cada etapa.

El panel es fijo en el mundo (TargetPoint `sc<K>_panel`, a 1,5 m del asiento), no sigue a la cabeza. El velo nunca está abierto a medias en la fase 6, así que nunca hay dos capas translúcidas grandes a la vez.

### 5.2 Los objetos: cuándo se arman y se desarman

**Regla: el armado reemplaza a la aparición de hoy, en el mismo instante; el desarmado reemplaza a la desaparición.** No se agrega ningún momento nuevo.

| Objeto | Se arma cuando hoy aparece | Se desarma cuando hoy se va |
|---|---|---|
| Sensor del Hall (`hall_sensor`) | paso 12 | lo toma la herramienta de Entering (la Obra lo oculta 1,6 s después de `UserTool.Mode` = 2) |
| Sensor (Entering, Recognizing) | `ToSensor` (Entering `StageIntro` + 1,5 s) | `Release` (Recognizing `StageOutro`) |
| Mando | cuando cada rig lo muestra hoy (`ShowMando`, Attracting, Surrounding, láser de resultados) | cuando cada rig lo suelta hoy |
| Paleta | `TourWake` de Surrounding | `StageOutro` de Surrounding |
| Contenedor | su coreografía de carga de hoy (`RunCharge`: aviso, salida del HUD, llegada, carga, vuelta) y la del Hall (`HallRing`) | igual |
| HUD2 | paso 24 del Hall (`HudBirth`) | `FinalStart` (hoy `HUDVanish`) |
| Panel | 5.1 | 5.1 |
| Portal | paso 25 del Hall · y en el final, `SalidaP_PortalA` después de la elección (§6.2) | no se desarma a la vista: se oculta bajo el blanco (§4, §6.3) |

## 6. El final directo

### 6.1 De la última carga a los resultados (reemplaza la fase 11 de hoy)

| Momento | Qué se ve | Voz | Tiempo | Cambia respecto de hoy |
|---|---|---|---|---|
| Fase 8, última carga | El contenedor carga Surrounding; al terminar, el entorno se va a negro y el contenedor queda encima del negro | — | `Carga_Dur[4]` 6 · velo 9,5 → 11,5 (como hoy) | el contenedor en lugar del anillo |
| `FinalStart` | Se desarma el HUD2. El contenedor sigue delante, sobre el negro | `VO_33` · 2,00 s · *"Your soul is fully charged."* (2D, como hoy) | — | desarmado del HUD2 |
| Fase 10 | Negro, el contenedor girando delante (`FinalRing`, como hoy) | — | 3 s (como hoy) | — |
| Fase 11 · `Regreso_HallA` 0,3 | 🆕 **Bajo el negro**, el pawn ya está en `StopCard`, mirando al cuadro de resultados, con Hall2 encendido y la puerta cerrada. Sin puerta, sin caminata, sin teletransporte a la vista | — | 0,3 | hoy: teletransporte a 4 m de la puerta Este, puerta, caminata de 8 s |
| `Regreso_VeloIni` → `Regreso_VeloFin` (0,2 → 1,4) | **El negro se abre y estamos adentro**, con el contenedor flotando delante | — | como hoy | — |
| `Regreso_PezA` 1,6 | La ameba sale del contenedor (el pez) y queda flotando delante | — | como hoy | ya no hay `LeadActor` que lleve a la puerta |
| `Regreso_VozA` 1,6 (junto con la salida de la ameba; 1,4 pedía una cirugía fuera de la lista cerrada, traspaso de INT) | Alma todavía no está; la ameba acaba de salir del contenedor | `VO_34a` · 4,00 s · *"As you gently return... notice what has changed."* (hoy sonaba en la caminata, paso 3 de `HallEnterReturn`) | `Regreso_VozA` | se adelanta a la apertura del negro |
| fin de `VO_34a` + `Regreso_TrasVoz` 0,5 | `bReturnDone` → empiezan los resultados (fase 12), **nunca encima de `VO_34a`** | — | ≈ 6,1 s después del salto (hoy ≈ 14 s) | — |

### 6.2 Resultados, SHARE y DON'T SHARE
Igual que hoy hasta la elección: el pez nada a su lugar, Alma lee (`VO_34b` *"Welcome back. This is what I could perceive of you..."*), el cuadro, los botones, `VO_36b`, `VO_36p`, el cortafuegos de 30 s.
**La puerta de Hall2 es solo de entrada: en el final no se abre.**

**La ventana de calma, con La corriente** (D37):
- muestra la **calma que La corriente midió durante Loving**: el `Calm` de `BP_MindDirector_SC` (quietud de cabeza y manos, mezclada con el EEG si hay banda), como la curva de hoy, sobre el tiempo de Loving;
- el texto del tip no cambia;
- **nunca una serie de muestra**: si no hay datos, la ventana queda vacía (ningún dato simulado, como en la melodía del hang, D34);
- de dónde sale el dato y cómo llega al cuadro lo resuelve INT (hoy `BP_JourneyContent_SC.JcData` lee el `BP_BioHub` y, sin datos, cae a la muestra de la web).

| Momento | Qué se ve | Voz | Tiempo | Cambia respecto de hoy |
|---|---|---|---|---|
| Elección (SHARE o DON'T SHARE) | El cuadro y los botones se van, como hoy | — | `Res_SalidaRetardo` 0,5 (como hoy) | — |
| `SalidaP_PortalA` después de la elección | 🆕 **El portal se arma** (`Armado_Dur` 1,5) en `hall_portal_final`: frente al usuario, **del otro lado de la base**, en el eje que mira desde `StopCard` (~3,5 m más allá del centro hacia la entrada, x ≈ −350). Es la misma distancia que al inicio, en espejo | — | 1,0 | hoy: nada (la puerta Oeste) |
| **SHARE** | La ameba sale del contenedor (como hoy) y **nada hasta la membrana del portal y entra en él**: `final_fish_door` = la membrana, `final_fish_away` = ~1 m detrás, donde se apaga | — | `Comp_Nado` 4 · `Comp_Lejos` 3 (como hoy) | el destino del nado: el portal en vez de la puerta |
| **DON'T SHARE** | El contenedor se va con su ameba (como hoy). El portal queda armado, esperando | — | como hoy | — |
| `ShareExit` (las dos ramas) | Alma desaparece (como hoy) | `VO_35a` · 2,00 s · *"Your soul will lead the way."* (2D, como hoy) | como hoy | en SHARE la frase ahora se ve: el alma acaba de entrar al portal |

### 6.3 La salida final: por el portal (reemplaza `HallEnterExit`) · Beltrán, D20 revocada
Es la salida del inicio en espejo: mismas perillas `Portal_*` y `Blanco_*`.

| Paso | Qué se ve | Tiempo | Sonido |
|---|---|---|---|
| 0 · fase 13, `Salida_HallA` 0,5 | Empezamos a avanzar hacia el portal (ya armado) con la misma caminata: acelera suave, tope 1,2 m/s y 0,5 m/s², frenada física | caminata `Portal_CaminataDur` 8,5 | sin pasos (como la salida final de hoy) |
| 1 | Desde `Blanco_Ini` hasta `Blanco_Fin` de la caminata **todo se funde a blanco** (el blanco cálido del inicio, `#FFF6EA`); pleno antes de llegar a la membrana. El ambiente de los créditos (`AMB_09`) sigue como hoy | 4,5 → 7,5 | — |
| 2 | **Blanco pleno** `Blanco_Sostiene`. Debajo del blanco: el pawn pasa a `StopExit`, Hall2 se apaga, se oculta el portal y sube la niebla azul noche (`HallFogSet(true)`, como hoy) | 1,0 | — |
| 3 | **El blanco baja a la noche** de la constelación en `SalidaP_BlancoANoche` → `bExitDone` | 3,0 | — |
| fase 14 | Constelación y créditos **como hoy** (§6.4) | — | — |

Notas para INT:
- La rama SHARE de la Obra llama `HallDoor(East = false, Open = 1)` y espera `DoorW ≥ 0,99`. En la V7 esa espera tiene que cumplirse **sin mover la puerta de Hall2** (por ejemplo, que la hija responda a esa llamada armando el portal y que `DoorW` refleje su armado). Lo resuelve INT.
- `HallExit` de la hija: sin `HallDoor`, sin caminata a `StopExit`. El paso a `StopExit` es un salto bajo el blanco pleno.
- El blanco que baja a la noche lo escribe `V7Veil`, solo dentro de su ventana (un escritor por estado). Después, el velo queda como en la fase 14 de hoy.

### 6.4 Constelación, créditos y reinicio: sin cambios
`VO_35b` *"Every soul that passed through here left a light. Now, yours is among them."* (si compartió) · `VO_37` *"If your soul left you a gift today... what would it be? Hold it softly throughout your day. Thank you for showing up."* · `Creditos_Dur` 60 · `Fundido_Dur` 3,5 → reinicio en **`L_SoulCharger_V7`**.

## 7. Créditos (fuente oficial: dictado de Beltrán del 2026-09-30, verificado contra las texturas `Obra/Titles/T_Credit_CR1..CR6`)

Se usan **las texturas de hoy, sin cambios** (`MI_Credit_Title`, `MI_Credit_Sub`, `MI_Credit_CR1..CR6`):

> **SOUL CHARGER**
> A VR Interactive Biofeedback Experience
>
> Created and produced by **Alma Digital Studio**
> Written and directed by **Vicente Manzano**
> Music by **Vicente Manzano**
> Development director **Beltrán Lihn**
> Development assistant **Nicolás Perilli**
> In collaboration with **Johns Hopkins Berman Institute of Bioethics**

Nada se agrega ni se abrevia. Si hiciera falta un crédito nuevo (por ejemplo, por los modelos de esta noche), lo decide Beltrán.

## 8. Sonidos de los momentos nuevos

Todos existen en el proyecto. Los del sensor, el mando y la paleta son los que entregó Beltrán el 23-11, importados sin proceso a `ObraV7/Audio/Objetos/` (TK-33).

Regla: el sonido se dispara en el instante del timeline y termina cuando termina; **ninguna animación espera a un sonido**. Volumen 1, salvo donde hoy hay otro valor (se conserva). En el objeto, con `/SC_Base/Audio/ATT_Objeto_SC`, como los sonidos de objeto de hoy.

| Momento | Sonido | Ruta | Dur. | Por qué este |
|---|---|---|---|---|
| Hall2 se ilumina (paso 4) | **ninguno** | — | — | hoy `HallLight` tampoco suena; acompaña `VO_01c` |
| Puerta de Hall2 se abre y se cierra | `DoorOpen` | `/Game/SoulCharger/Core/Audio/Sounds/DoorOpen` | 2,73 | es el de las puertas de hoy (`HallDoor`, 0,8 en la puerta); la hoja dura 2 s y el sonido sigue solo |
| Ola de luz | **ninguno** | — | — | la acompaña `AMB_03` (`/Game/SoulCharger/Core/Audio/AmbientClips/Ambient_Clip_3_-_Hall`), que entra al abrir la puerta |
| Caminatas (entrada y portal) | `Pasos` | `/Game/SoulCharger/Core/Audio/Sounds/Pasos` | 6,49 (loop) | como hoy |
| Armado del sensor (Entering, `ToSensor`) | **`BreathSensorIn_SC`** (Beltrán, 23-11) · antes `ProtoSelect` | `/Game/SoulCharger/ObraV7/Audio/Objetos/BreathSensorIn_SC` | 3,50 | sonido nuevo de Beltrán; **reemplaza** al de hoy en la copia V7 (TK-33 de ANI). El orbe del sensor en el Hall sigue con el de hoy |
| Desarmado del sensor (Recognizing, `Release`) | **`BreathSensorOut_SC`** (Beltrán) · antes `VR_shep_scale_down_02` | `/Game/SoulCharger/ObraV7/Audio/Objetos/BreathSensorOut_SC` | 3,13 | reemplaza al de hoy |
| Mando: aparece en la mano (Hall, `ShowMando`) · aparece y se va en los rigs (Attracting, resultados, dibujo) | **`MotionControllerIn_SC`** / **`MotionControllerOut_SC`** (Beltrán) · antes `Tomado` en la mano y nada en los rigs | `/Game/SoulCharger/ObraV7/Audio/Objetos/MotionControllerIn_SC` · `…Out_SC` | 3,38 · 3,00 | en el Hall reemplaza a `Tomado`. En los rigs entra con el armado P1 (V7-302). Cuando el mando se vuelve sensor (`ToSensor`) **no suena**: en ese cuadro ya suena `BreathSensorIn_SC` |
| Armado / desarmado de la paleta (`TourWake` / `StageOutro` de Surrounding) | **`PaletteIn_SC`** / **`PaletteOut_SC`** (Beltrán) · antes `VR_shep_scale_up_02` / `_down_02` | `/Game/SoulCharger/ObraV7/Audio/Objetos/PaletteIn_SC` · `…Out_SC` | 2,75 · 2,88 | reemplazan a los de hoy en la paleta V7. **Los clics de la paleta no cambian**. Si la paleta nueva no entra, queda la de hoy con sus sonidos |
| Contenedor | los de la carga de hoy: `ProtoHover` (aviso) · `SBubbleHoverOut` (sale) · `SBubbleHoverOn` (llega) · `Charge1` / `ChargeFinal` · `ProtoSelect` (asienta) | `/SC_Base/Audio/…` | — | `BP_ChargeFx_SC` y `HallRing` ya los tocan: no se suma nada |
| Armado del HUD2 | **ninguno** | — | — | hoy el nacimiento del HUD es mudo |
| Armado / desarmado del panel | `VR_shep_scale_up_02` / `VR_shep_scale_down_02` | `/SC_Base/Audio/…` | — | la familia de la paleta (objeto de interfaz, mismo plugin) |
| Armado del portal | `VR_shep_scale_up_01` | `/SC_Base/Audio/VR_shep_scale_up_01` | — | el de la entrada del metaball (`BP_BreathStage_SC.BlobInSound`): una forma grande que nace |
| Alma: **salida** (cada vez que desaparece: despedida de cada etapa, Hall paso 27 al entrar al portal, resultados) | `Alma_Out_Exhale_t1`, con el volumen del laboratorio | `/Game/SoulCharger/AlmaLab/Audio/Alma_Out_Exhale_t1` | 2,2 | firma de Alma al cerrar cada encuentro (guion V5: `FX_ALMAOUT`), aprobada en Alma Lab. En la Obra ya se va después de su última voz, así que no pisa nada. **Regla: si en ese instante suena una voz de Alma, va muda** |
| Alma: **entrada** y **viaje** | **ninguno, como hoy** | (`Alma_In_ExhaleRev_t1`, `Alma_Move_Glide_t1` quedan sin asignar) | 2,2 · 2,5 | la entrada pisaría su primera voz: la Obra la hace hablar a 1,5 s (`Alma_VozRetardo`), y el sonido dura 2,2. Los viajes (unos 9 por recorrido) coinciden con voces: en el paso 12 del Hall con `VO_03`, y `AlmaAside` con las instrucciones. Ante la duda, mudo |
| Armado del portal del final | `VR_shep_scale_up_01` | `/SC_Base/Audio/VR_shep_scale_up_01` | — | el mismo del inicio |
| SHARE: el alma nada al portal | `FX_SOULSWIM` | `/Game/SoulCharger/Obra/Audio/Placeholder/FX_SOULSWIM` | 4,6 | es el de su nado de hoy (`BP_SoulFish_SC`): no se suma nada |
| Fundido a blanco (inicio y final) y blanco → noche | **ninguno** | — | — | en la Obra ni la salida del Hall ni la apertura de etapa tienen sonido propio: el cambio lo cuentan los ambientes (`AMB_03` se va con `DoorE`, `AMB_04` entra con Entering) |

- Los sonidos nuevos duran 2,75-3,5 s y el armado 1,5 s: arrancan juntos y el sonido sigue solo. Ninguna animación espera a un sonido.
- 🔴 **Un sonido por evento.** Donde un objeto ya suena al aparecer (sensor, paleta, contenedor, mando), el armado **no** agrega otro: el sonido de hoy queda donde está y el armado no tiene sonido propio. Solo el panel y el portal, que son nuevos, tienen sonido de armado.
- Ninguno se genera (D10, D18). No se usan los `SFX_V6_*` de la V6: no los aprobó Beltrán y la V6 se descartó.
- `VR_shep_*` no tienen el `.wav` de origen en el repo; su largo se lee en el editor si hace falta.

## 9. Voces: qué se usa y qué no

- **Del Hall se usan las de hoy**, en los mismos pasos: `VO_01a/b/c`, `VO_02`, `VO_03` (+ `VO_03h` si está conectada), `VO_04`, `VO_05`, `VO_06b..g` y `VO_07`; `VO_34a` ahora suena al abrirse el negro, y `VO_35a` la sigue diciendo la Obra al salir (`ShareExit`).
- **Sin uso, como hoy:** `VO_01d`, `VO_01h`, `VO_04b`, `VO_06a` (Hall) y `VO_24`, `VO_36` (Obra). No se borran.
- **De las etapas y el final:** todas las de hoy, sin cambios.
- **Voces nuevas: ninguna (D10).** No queda ningún hueco: `VO_07` (*"Follow me"*) invita al portal, y `VO_34a` acompaña el regreso directo.

## 10. Perillas nuevas (valores de partida; definición en `tools/unreal/partitura_v7_def.py`)

| Perilla | Valor | Qué hace |
|---|---|---|
| `Hall2_PausaPuerta` | 1,5 | Paso 6: quietos frente a la puerta iluminada |
| `Hall2_PuertaDur` | 2,0 | La puerta corre 370 cm en N s (smoothstep) |
| `Hall2_Ola1` · `Hall2_Ola2` | 0,0 · 2,4 | Las dos olas de luz, en s desde que se cruza la puerta (D8) |
| `Portal_ArmaRetardo` | 1,0 | El portal empieza a armarse N s después del comienzo de `VO_07` |
| `Portal_AlmaSale` | 1,5 | Paso 27: desde que Alma entra al portal hasta que empezamos a avanzar |
| `Portal_CaminataDur` | 8,5 | Caminata hasta la membrana (≈ 6,5 m a ≤ 1,2 m/s y ≤ 0,5 m/s²) |
| `Blanco_Ini` · `Blanco_Fin` | 4,5 · 7,5 | El fundido a blanco, en s desde que empieza la caminata |
| `Blanco_Sostiene` | 1,0 | Blanco pleno antes de pasar al color de la etapa |
| `Blanco_AColor` | 2,0 | El blanco pasa al color del velo de Entering |
| `Armado_Dur` · `Desarmado_Dur` | 1,5 · 1,2 | Armado y desarmado de todos los objetos (ANI; el panel aprobado arma en 1,6 s: ANI decide) |
| `Panel_Retardo` | 0,5 | El panel entra N s después de `StageBegin` |
| `Panel_Tope` | [20, 20, 0, 20, 20] | Se va a más tardar N s después de `StageBegin`; 0 = la etapa no tiene panel |
| `Panel_Fade` | 0,4 | Fundido del texto del panel al entrar y al salir (el `FadeTime` de `BP_InstrPanelV7_SC`; decisión del director 06:55) |
| `Regreso_VozA` | 1,6 | `VO_34a`, en PT de la fase 11 (con `Regreso_PezA`) |
| `Regreso_TrasVoz` | 0,5 | Desde el fin de `VO_34a` hasta `bReturnDone` (empiezan los resultados) |
| `Attr_*` (10) · `Etapa_Tope[3]` 95 | V6 | Attracting = el hang (§5.0) |
| `Lov_Voz22A` · `Lov_Voz23A` · `Lov_VozEspera` | 15 · 42 · 8 | Loving = La corriente: `VO_22` y `VO_23` en s de mecánica, y su espera si Alma no está libre (§5.0b). Los tiempos de la mecánica quedan en la instancia de `Test_Mind_Drift` |
| `SalidaP_PortalA` | 1,0 | Final: el portal empieza a armarse N s después de la elección (SHARE o DON'T SHARE) |
| `SalidaP_BlancoANoche` | 3,0 | Final: el blanco baja a la noche de la constelación |

Las 60 perillas de la Obra **no cambian**, salvo `Etapa_Tope[3]`, por el hang (§5.0). Tampoco cambian las del final: `Comp_Nado`/`Comp_Lejos` ahora llevan el alma al portal, con los mismos valores, y `Salida_HallA` marca el comienzo de la caminata al portal. Los ritmos del Hall que hoy son perillas de `BP_HallDirector_SC` (`IntroHold`, `JourneyTime`, `EnterTime`, `Pace*`, `VOAir`, cortafuegos) se conservan en la instancia de la copia.

## 11. Para quien construye (traspasos)

- **INT (V7-014, V7-106, V7-207):**
  - numeración de pasos conservada (§0);
  - `HallTiles` se sigue llamando aunque las baldosas estén ocultas (§3, pasos 17-23);
  - `hall_alma_exit` y el nuevo `hall_portal` (§4);
  - `HallReturn` de la hija: dice `VO_34a` y marca `bReturnDone` al terminar la voz + aire (§6.1);
  - el pez no queda en modo `LeadActor` hacia una puerta;
  - `hall_portal_final`, y `final_fish_door/away` a la membrana del portal final;
  - la salida final por el portal (§6.3): la espera de `DoorW` en SHARE sin mover la puerta y el salto a `StopExit` bajo el blanco;
  - el blanco nunca en la cámara (§4);
  - `FinalRing` adelanta el contenedor 1,4 m en 8 s, y el regreso ahora dura ≈ 6 s: mirar que no salte.
- **MEC (V7-301):** textos y vida del panel (§5.1). `bShowText` de los fantasmas sigue en false: el texto está en el panel, no en dos lugares.
- **ANI (V7-302):** tabla de armados (§5.2); el panel aprobado dura 1,6 s, no 1,5.
- **QA:** marcas del humo del Hall (el paso 6 ya no es el timbre; el Hall termina en el paso 30 sin cruzar la puerta Este); velocidades de la caminata al portal; prueba de cabeza del blanco y del panel. Dato: la caminata de entrada de hoy (`EnterTime` 7 s para ~6,8 m) llega a ~1,6 m/s. Es la de la Obra, aprobada en el visor: **se mide, no se cambia**.
