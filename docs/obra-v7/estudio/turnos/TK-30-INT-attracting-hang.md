# TK-30 · INT · Attracting pasa a ser el hang (D1 revocada para Attracting, Beltrán 13:25)

Pedido: *"el level de attracting es la versión nueva con el hang"*. Base: `Mechanics/Harp/Maps/Test_Attract_ContraluzV4`
(`BP_Harp_SC` + `BP_AttractWorld_SC` Mode 9, con sus valores de instancia). Receta: la de la V6 (`PLAN-DESARROLLO-V6` l.78,
`ANALISIS-V6` l.49/219/238, tracker `BP_StageAttracting_V6_SC`), sin repetir los errores de la V6 (memoria
`v6-errores-de-verificacion`: portar y no rehacer, nada pegado a la cámara, `bAuto` no prueba gestos, las copias traen sus sistemas).

## Lo que ya resolvió la V6 y se copia
- **Celda:** `V6_Attracting` = V4 sin quitar nada, más:
  - `BP_StageAttracting_V6_SC`;
  - `StartDelay` 99999 en `BP_AttractWorld_SC_C_0`;
  - el hang oculto y sin tick al nacer;
  - los TP `v6_start` y `sc3_*`;
  - `TP_sc3_melody`, fijo en el mundo 120 cm al frente, a la altura del ojo. Pasó la prueba de cabeza de CORR1: la casa de los cometas no sigue a la cabeza.
- **Receta del contrato (T24a/b + CORR1):**
  - Prepare: el hang oculto y sin tick.
  - Intro: el hang sube desde −90 cm en `Attr_HangSube` y se le prende el tick, que monta los mandos.
  - Begin: `AW.StartDelay` = 0.
  - RequestEnd: si `AW.Phase` = 1, `AW.StageTime` = `AW.PhaseT`.
  - Coda: `AwCodaHang` una vez; `AwDismantle(t)` en cada cuadro a `EndHold − Attr_HangSeVa`; `AddTickPrerequisiteActor(hang)`.
  - **`bStageDone` lo escribe SOLO el adaptador** (nota 2 de REV a D34; reemplaza a "`bStageDone` = el de `AW`"). Es su variable heredada del secuenciador, la que lee `ReadDone`. Se escribe al terminar la **coda corta** de la receta CORR1 (`SAtCodaC1` → `SAtCodaEnd`: el hang se fue y la imagen quedó quieta). El `bStageDone` de AW se **lee** como una señal más de la coda, nunca se copia.
  - Outro: `Harp.Release()`.
  - `Corte_Espera` 45 ≥ `EndHold` 36: la coda aprobada no se acorta.
- **Fuentes:**
  - `VR_Test/Saved/ClaudeScripts/ObraV6/src/b3/b3_dsl.py` (§T24b, l.389+);
  - `ObraV6/src/corr1/b/dsl/BP_StageAttracting_V6_SC/` (`SAtCodaC1`, `SAtRiseC1`, `SAtHome*`, `SAtLeave*`, `SAtMelodyCheck`);
  - `corr1/attracting/attracting_coda.dsl`.

## Lo que la V7 tiene distinto (por qué no alcanza con copiar la celda)
1. **El director V7 es el de la Obra.** Habla con Attracting por **clase**: `CallIntro/CallBegin/CallOutro/ReadDone/RequestEnd` hacen `GetActorOfClass(BP_Sequencer_SC)`, y el ensayo hace lo mismo. Además lee `Sequencer.Phase` (`CueAttract`, VO_28/VO_27b) y llama `Sequencer.ResultsShow/ResultsHide` en los resultados.
   - **Propuesta, sin cirugía en `BP_ObraV7_SC` ni en el ensayo:** un adaptador **`BP_AttractHangV7_SC`, hija de `BP_Sequencer_SC`**. `GetActorOfClass` devuelve también las hijas, así que la Obra lo encuentra igual.
   - `BeginPlay`/`Tick` sin `Parent` (el padre queda inerte; su único componente es `PadAudio`, sin autoactivar).
   - Sobreescribe `StageIntro/StageBegin/StageRequestEnd/StageOutro` con la receta V6 y escribe `Phase` y `bStageDone`, que hereda.
   - `ResultsShow/ResultsHide` quedan vacíos: nada de "melodía de muestra" (R11 de la V6: ningún dato simulado).
   - Es el mismo patrón que la marca `BP_ObraMarcaV7_SC` (I1), ya probado.
2. **🔴 La Obra carga las 6 celdas juntas al arrancar; la V6 cargaba una por vez.** Dos riesgos que la V6 no tenía:
   - **Valle equivocado:** `AwBootAir` (Mode 9) toma el suelo y el cielo con `GetActorOfClass(BP_BreathValley_SC)`. Con `V7_Entering` cargada, puede agarrar el valle de **Entering** y pintarlo con `AirMat`. Se mide en P5 (qué valle tomó `AirComps`). Si es el de Entering, el arreglo es una hija `BP_AttractWorldV7_SC` que elige el valle de **su** nivel. No se toca `BP_AttractWorld_SC` (R07).
   - **MSAA:** `AwBoot` manda `r.MSAACount 2` si `MsaaStage` = 2. Con todo cargado al arrancar, la obra entera quedaría en 2x. En P0 se lee `MsaaStage` de la instancia. Si es 2, el adaptador lo baja a 2 en `StageIntro` y lo devuelve a 4 en `StageOutro` y en el corte (la nota l.291 de AW).
3. **Láser de resultados y SHARE:** lo da el `BP_SeqRigV7_SC` de MEC, que hoy vive en la celda de Attracting (`GetActorOfClass(BP_SeqRig_SC)`). La celda nueva lo tiene que llevar, con los valores de instancia de `V7_Attracting`. En P5 se mide que no haya dos pares de mandos mientras se toca el hang: el rig dormido y el hang montando los suyos.
4. **Mando del hang:** `BP_Harp_SC.MountQCtrl` spawnea `BP_QuestCtrl_SC` por literal. Para el mando v2 hace falta una hija `BP_HarpV7_SC` con la receta de `BP_SeqRigV7_SC` (`V7SkinTick`, DECISIONES #11/#18). Es de **MEC**.
5. **Manos (TK-27, MEC):** el hang esconde las manos (`ConcealHands`) y `Release` las devuelve. Hay que ver con `BP_ManosV7_SC` que no se pisen. Es de **MEC**.
6. **Tiempos:** a `DA_PartituraV7` van las perillas de la V6 que usa la receta (`Attr_HangSube`, `Attr_HangSeVa`, `Attr_CodaCola`, `Attr_HangSaleA`, `Attr_HangSaleTope`, `Attr_Voz45A`), con los valores de `DA_Partitura_V6`. Las suma **NAR**; el adaptador las lee como `GetAttrX`. `Etapa_Tope[3]` y `Corte_Espera` (≥ `EndHold` 36) los revisa NAR.
7. **Voces y panel:** `CueAttract` dice VO_28/VO_27b al pasar `Sequencer.Phase`, y son voces del secuenciador. NAR decide si van, si van las del hang de la V6 (V6_41..45, D10) o ninguna. El adaptador no inventa `Phase`: 1 en las instrucciones, 2 tocando, 3 en la coda. El panel de Attracting de `V7Panel` (MEC/INT TK-21) muestra hoy el secuenciador y tiene que mostrar el hang (maqueta 6 de la V6): MEC.
8. **Alma:** la de la obra está en el persistente (`Obra_Alma`, pieles de ANI). En la celda va solo la del ensayo (`TestOnly`), copiada de `V7_Attracting`.

## Plan (scripts < 60 s, sin PIE adentro; PIE y `load_level` como llamadas sueltas, nunca con el humo `-game` de QA corriendo)
- **P0 · leer (riesgo C).** `load_level` suelto (con `is_dirty` antes) + `tk30_leer_nivel.py` en `V6_Attracting`, en `Test_Attract_ContraluzV4` y en `V7_Attracting`. Después `tk30_leer_director.py` en `L_SoulCharger_V7`.
  - Sale el inventario de cada celda, los valores de AW/hang (`MsaaStage` incluido) y las rutas y poses de celda del director.
  - **Base:** `V6_Attracting` si sus valores de AW y del hang son iguales a los de V4 y tiene `sc3_melody`; si no, V4 y se portan los TP.
- **P1 · celda nueva (riesgo B).** `tk30_duplicar.py` con `Test_QuestCtrl` abierto: base → `ObraV7/Maps/V7_AttractingHang`. **`V7_Attracting` queda intacta**, de respaldo.
- **P2 · contenido de la celda (riesgo B):**
  - `BP_StageAttracting_V6_SC` oculto con tag `V7Off`. Si en el PIE se ve que actúa solo, se pide quitarlo.
  - Se copian de `V7_Attracting`, con sus valores: `BP_SeqRigV7_SC`, el ensayo `BP_StageRunner_SC` (`TestOnly`/`TOUR`), `Alma_Ensayo` y `sc3_title`/`sc3_charge` (si los de la V6 no son los de la Obra, `ensayo_place_3`).
  - Censo antes y después.
  - Script en P2, con los nombres reales que dé P0.
- **P3 · adaptador `BP_AttractHangV7_SC` (riesgo B, `Test_QuestCtrl` abierto):** el DSL portado de las fuentes V6 con las perillas V7 y el log `V7 HANG: <paso>`. Se coloca en la celda. Script en P3, con los nombres reales.
- **P4 · el director carga la celda nueva (riesgo A).**
  - `tk30_director_celda.py`: `V7_Attracting` → `V7_AttractingHang` en `LevelPaths`/`LevelNames`, en la instancia y/o en el CDO, solo donde aparece.
  - `StartLoc[3]`/`StartYaw[3]` solo si P0 da otra pose de arranque (la de `v6_start`).
  - Vuelta atrás: `out/tk30_director.json`.
- **P5 · PIE corto (StartPIE suelto, lecturas sueltas):**
  - las tres medidas de arriba: valle, MSAA y mandos;
  - prueba de cabeza de `sc3_melody`, el hang y la casa de los cometas (que no se muevan con la cámara);
  - después, humo V7 (QA) con la celda nueva: Attracting llega a `bStageDone` por la coda, no por `Corte_Espera`.
- **Hecho cuando:**
  - en la obra V7 entera, Attracting es el hang;
  - el valle de Entering queda intacto;
  - el MSAA vuelve a 4 fuera de Attracting;
  - un solo par de mandos;
  - `bStageDone` llega por la coda;
  - el láser de los resultados anda;
  - humo V7 OK.
- **Fuentes listas y probadas en seco** (`src/seco.py`, OK en los 4 modos), en `VR_Test/Saved/ClaudeScripts/ObraV7/src/tk30/`: `tk30_leer_nivel.py`, `tk30_leer_director.py`, `tk30_duplicar.py`, `tk30_director_celda.py`. P2 y P3 se escriben con lo que lea P0, sin adivinar nombres.
- **Duración:** P0 10 min · P1+P2 15 · P3 30 · P4 5 · P5 15 + humo (QA).
- **Corte seguro:** después de cada parte. Hasta P4 la obra sigue cargando `V7_Attracting`.

## Condiciones de REV (13:34, notas/REV.md) incorporadas
- **C30-1 · inventario de entradas antes del adaptador.** El padre queda inerte **solo** en `BeginPlay`/`Tick`. P0 suma `tk30_inventario.py` (por tramos de 40 grafos, < 60 s cada uno). Vuelca los grafos de `BP_ObraV7_SC`, `BP_StageRunner_SC`, `BP_SeqRig_SC`, `BP_SeqRigV7_SC`, `BP_ResultsArt_SC`, `BP_JourneyContent_SC`, `BP_AttractWorld_SC` y `BP_Harp_SC` a `out/tk30_inv/`. Después, fuera del editor, un grep saca cada uso del secuenciador, también las lecturas `(|GetX ref)` sin nombre de clase.
  - Ya visto en la cosecha V6 (78 de los grafos de la Obra): `StageIntro/Begin/Outro/RequestEnd`, `bStageDone` (`ReadDone`), `ResultsShow` (`RunObra`, `ResultsShow`), `ResultsHide` (`RunObra`, `ShareResOut`) y **`ResultsPlay`** (`FlowFinal`).
  - No está en la cosecha y lo saca el inventario: `WakeObra` (de `EnterStage`) → `TourWake`/`TourSleep`, que re-siembran las 68 esferas; `CueAttract`, `StageCues`, `HandSeq` y `SimCut`.
  - Cada entrada queda **sobreescrita** en el adaptador (vacía o con su equivalente del hang) **o demostrada inofensiva** en PIE. La tabla va al acta antes de P3.
- **C30-4 · resultados.** `ResultsShow/Play/Hide` vacíos dejan vacía la ventana de la melodía en el cuadro de resultados. No se simula (R11). Va como duda **D34** en `DUDAS-BELTRAN.md`.
- 🔴 **C30-2 · el valle, por construcción.** La hija **`BP_AttractWorldV7_SC`** va desde el principio. Sobreescribe `AwBootAir` y elige el valle **con tag `attract_valle`**, que `tk30_p2_msaa.py` pone en el `BP_BreathValley_SC` de la copia. Se coloca en la copia en lugar de la instancia de AW, con todos sus valores. El inventario lista **cada** `GetActorOfClass`/`GetAllActorsOfClass` de AW y del hang, contra las clases que también están en otras celdas: valle, niebla, luces, `PlayerStart`, `BP_SeqRig_SC`. Cada coincidencia se resuelve igual.
- 🔴 **C30-3 · MSAA.** En la copia, `MsaaStage` de la instancia = **0** (`tk30_p2_msaa.py`; el valor de V4 va al acta y a DECISIONES). El adaptador lee `r.MSAACount` al arrancar, pone 2 en `StageIntro` y en `StageOutro`/corte devuelve **el valor leído**, no un 4 a mano.
- C30-5 · los fps se miden con el APK al final (V7-404). C30-6 · fila I7 en `DECISIONES.md`.
- **Fuentes nuevas en seco OK:** `tk30_inventario.py`, `tk30_p2_msaa.py`.

## D34 respondida por Beltrán (13:40): la melodía del hang en los resultados
*"Debiera guardar las últimas 8 notas del loop que ya va existiendo en la experiencia del hang".*
- **Qué es hoy "el dato de melodía" (leído en los trackers, no supuesto).** **No es un arreglo.**
  - Es el gusano 3D del secuenciador: 8 `BP_SeqSlot_SC`, cada uno con su `BP_SoundOrb_SC`, y el clip de cada esfera es un sample del secuenciador.
  - `ResultsShow(Xf)` lo lleva a la ventana `WinMelody` (lo desenrolla en recta, 90 cm, `ResultsUnhideAll` porque la celda está apagada).
  - `ResultsPlay()` lo toca con el pad del secuenciador, en bucle hasta `ResultsHide()`.
  - La tarjeta de `BP_JourneyContent_SC` solo pone el título ("♪ playing").
  - Escribir las notas del hang en "ese mismo dato" sería crear esferas del secuenciador con samples del secuenciador. Sonaría a secuenciador, no a hang.
- **Propuesta: el mismo lugar y las mismas llamadas, con el contenido del hang.** El adaptador ya sobreescribe `ResultsShow/Play/Hide` (C30-1), y la Obra los sigue llamando igual, sin cirugía.
  1. **Guardar** (`HangGuardar`), en `StageRequestEnd`, como el SAVE de hoy. También en el primer `bStageDone` si la etapa terminó sola, una sola vez.
     - Del eco de `BP_AttractWorld_SC` (reserva circular `EvV`/`EvPh`/`EvVel`/`EvBorn`, `EvCount` ≤ `MaxEvents` 96; `AwNote` escribe una nota por golpe), toma las **8 de `EvBorn` más reciente** con `EvBorn` > −1, o las que haya si son menos.
     - No usa `EvLast`: `AwHit` lo reescribe cada vez que el eco suena.
     - Las ordena por `EvPh` (el orden del bucle) y las guarda en `MelV`/`MelPh`/`MelVel` del adaptador.
     - Log `V7 HANG: melodia guardada N=<n>`.
  - 🔴 **Callar el AW antes de tocar (nota 1 de REV a D34).** La celda apagada sigue con su Tick, así que el AW podría seguir tocando su eco en los resultados y sonarían dos melodías. En `StageOutro` y otra vez en `ResultsShow`, antes de cualquier `ResultsPlay`:
    - `SetActorTickEnabled(AW, false)` y lo mismo cada cuadro mientras dure el modo resultados (gotcha 635: no confiar en un solo apagado);
    - la voz del eco no tickea por diseño (`AddTickPrerequisiteActor` + apagado por cuadro). Solo la llama el adaptador.
    - **Prueba en PIE** (`DebugStart` 62, lecturas sueltas): mientras suenan las notas del adaptador, `AW.Clock` no avanza y el contador de golpes de la voz del eco = el contador del adaptador (`V7 HANG: res nota i`). **0 notas del AW.**
  2. **`ResultsShow(Xf)`:**
     - prende el tick del adaptador y despausa los `AudioComponent` de la voz del eco (la celda está apagada);
     - **PUNTITOS, no el gusano** (Beltrán 13:55: *"la parte de la melodía no debiera mostrar el gusano, creo que son más puntitos sonando nomás"*). Nada de esferas, casillas ni trazo del secuenciador.
     - Las N notas = N puntitos en la zona de la melodía del cuadro, en fila en el orden del bucle (`MelPh`), con la altura por nota (`MelV`). Quedan tenues y se **encienden al sonar** su nota (`ResultsPlay`).
     - **Material: el que ya existe.** El destello del toque del propio hang: `SparkMesh` + `M_HarpSpark_SC` de `BP_Harp_SC`, la gota de luz que se prende cuando suena una nota del hang, `SparkSize` 4,5 cm. Se leen sus valores de la instancia del hang; no hay efecto nuevo.
     - `M_AttractDust_SC` (polvo y cometa) **no sirve para puntos sueltos**: es un campo de semillas en el shader sobre `SM_DrawDust_SC`, y su posición sale de `ObjectPositionWS`, que es el centro de los bounds (la trampa de 11-18). Los puntitos del aire de Breath (`BP_BreathAir_SC`) tampoco son actores sueltos. Si el director prefiere uno de esos dos, se pide a MAT una MI con `Comet`/semilla fija, pero ya no es "lo que existe".
     - **Dónde caen:** en la ventana de melodía del cuadro **nuevo** de resultados (TK-32 de MEC: la malla del panel de instrucciones). Pide a **MEC**: el centro y el ancho de la zona de melodía en coordenadas locales del panel, más la normal (de qué lado se ve). El adaptador los recibe por la `Xf` que ya le pasa la Obra (hoy, el centro de `WinMelody`) y por dos perillas de instancia (`MelAncho`, por defecto `ResultsWidth` 90 cm; `MelAlto` 9 cm). Los puntitos van a +0,6 cm delante de la lámina (como los contenidos de hoy, sort 3).
     - **Zona confirmada por MEC (TK-32):** en coordenadas **locales** de `BP_ResultsArtV7_SC`: centro **(0,6; 0; −38)**, ancho **±51,5** en Y, normal **+X**. El cuadro va escalado a **0,65**. El adaptador busca el cuadro (`GetActorOfClass(BP_ResultsArtV7_SC)`, uno solo en el persistente) y pone cada puntito con `TransformLocation(transform del cuadro, (0,6; Y_i; −38 + dZ_i))`. Así la escala 0,65 y el giro del cuadro entran solos (en mundo: ±33,5 cm).
       - Y_i: reparto en ±51,5 según el orden del bucle.
       - dZ_i: la altura por nota, dentro de ±9,5 (la franja de la melodía de hoy, −38 ± 9,5).
       - El tamaño del puntito se multiplica por la escala del cuadro.
       - `MelAncho`/`MelAlto` quedan como perillas de instancia con estos valores (51,5 y 9,5).
       - Si el cuadro no está, usa la `Xf` que pasa la Obra.
     - sin sonido.
  3. **`ResultsPlay()`:** toca las N notas **con el hang**: `Pluck` de la voz del eco con el mismo llamado que `AwHit` (`:I v :Speed EchoSpeed×(0,4+0,6·vel) :Right false`), en su fase del bucle (`MelPh × LoopLen`, 8 s). Repite hasta `ResultsHide` y el puntito de cada nota se enciende al sonar. **Sí suena con el instrumento del hang**: la voz del eco ya tiene el sonido del hang (`fix_echo.py`, `SoundIndex` 3, `RootNote` 50).
  4. **`ResultsHide()`:** se callan, se ocultan los puntitos, se apaga el tick y se vuelve a pausar el audio.
  - Con 0 notas (nadie tocó): no hay ventana de melodía; nada simulado (R11).
- **A confirmar en P0** (inventario + `list_variables` de AW): los nombres y tipos exactos de `Ev*`, de `Voice` (la voz del eco) y de `LoopLen`/`EchoSpeed`, `SparkMesh`/`SparkMat`/`SparkSize` de la instancia del hang. Las tres funciones van en el DSL de P3, con log y prueba en PIE de resultados (`DebugStart` 62): N notas colocadas y `Pluck` sonando (`V7 HANG: res nota i`).
- REV aprobó D34 (13:4x) con las notas 1 (callar el AW) y 2 (único escritor de `bStageDone`), ya incorporadas.
- **Coordinación con MEC (TK-32):** zona recibida (centro (0,6; 0; −38) local, ±51,5, normal +X, cuadro a 0,65). Si TK-32 la mueve, avisa MEC.
- **Pide a REV:** el cambio de "mismo dato" a "mismas llamadas con contenido del hang". El dato literal del secuenciador no sonaría a hang.

## Parte 2 · N17 de NAR (aprobado por el director y REV, 14:57): guardia de voces en `BP_ObraV7_SC`
- **Qué corta.** `StageCues` (lo llama `TickAll`) dice VO_27/VO_27d y llama `CueAttract` (VO_27h/27b/27c/28) en la etapa 3. Con el adaptador sonarían voces del secuenciador: VO_27h a los 20 s, "apunta a una esfera". Las voces del hang (V6_41/42/43, VO_27b y VO_28 en su momento) las dice **el adaptador**.
- **Cirugía de 1 nodo.** En `TickAll`, la llamada `StageCues` pasa a ser `CallFunction|V7Cues`, un grafo nuevo (`src/tk30/dir_V7Cues.dsl.txt`). Se reconectan su `execute` y su `then`, como en la cirugía de TK-11 (`job_p6`).
- `V7Cues` corta **solo** si `Stage == 3` **y** `GetActorOfClass(BP_Sequencer_SC)` es el adaptador (`Cast` a `BP_AttractHangV7_SC` válido; N17-a). En cualquier otro caso llama `StageCues` igual que hoy: Surrounding (etapa 4) y el secuenciador de respaldo corren como en la Obra. En la celda del hang hay **un solo** actor de esa familia: el adaptador. `BP_StageAttracting_V6_SC` no es `IsA BP_Sequencer_SC`.
- **`bInstrReady`** (N17-b): en el hang lo escribe **solo** `V7Cues`, con `adaptador.bV6_41Empezo` (el adaptador lo pone al empezar V6_41) **o** el tope de hoy (`PT ≥ InstrTime + Instr_EsperaMax`, el mismo término de `StageCues`). Nunca `true` fijo.
- **Prueba (N17-c):**
  - humo V7 con la celda del hang: 0 líneas de VO_27*/VO_28 del director y sí las voces del hang del adaptador;
  - otro humo con `V7_Attracting` (respaldo): las voces de hoy, como la Obra.
  - Se cambia `LevelPaths[3]` entre los dos con `tk30_director_celda.py`, y de vuelta.
- **Orden:** después de P3, porque `V7Cues` necesita que exista la clase del adaptador para el `Cast`. Va con `Test_QuestCtrl` abierto; después se compila, se relee `TickAll` (islas intactas, +1/−1 nodo) y se guarda `BP_ObraV7_SC`.

## Pide a otros
- NAR: las perillas `Attr_*` en `DA_PartituraV7`; las voces de Attracting.
- MEC: `BP_HarpV7_SC` (mando v2), manos (TK-27) con el hang, panel de Attracting.
- REV: el adaptador hija de `BP_Sequencer_SC` en vez de la cirugía en los 5 `switch` de la Obra y del ensayo.

## Acta (14:59, INT) · cortado en un punto seguro: P0 y P1/P2 parciales; la obra sigue con el secuenciador
- **P0 · inventario C30-1:** 461 grafos de 8 BPs volcados en `out/tk30_inv/` (5 tramos, < 60 s cada uno). Entradas al secuenciador, todas por `GetActorOfClass(BP_Sequencer_SC)`:
  | Quién | Qué llama | En el adaptador |
  |---|---|---|
  | `CallIntro/CallBegin/CallOutro/RequestEnd` (Obra) y `RIntro/RBegin/ROutro/RRequestEnd` (ensayo) | `StageIntro/Begin/Outro/RequestEnd` | sobreescritas: receta V6 |
  | `ReadDone` (Obra), `RRead` (ensayo) | `bStageDone` | la escribe solo el adaptador (nota 2 de REV a D34) |
  | `WakeStage`/`SleepStage` (K=3) | `TourWake`/`TourSleep` | **sobreescritas vacías**: el padre re-siembra 68 esferas |
  | `RunObra` (fases 11 y 12), `FlowFinal`, `ShareResOut` | `ResultsShow`, `ResultsPlay`, `ResultsHide` | sobreescritas: puntitos (D34) |
  | `GhostFirst` | `Phase ≥ 2` → `GDoneK 3` | inofensivo: el adaptador pone `Phase` 2 al tocar |
  | **`CueAttract`** | `Slots` → `Occupant` (cuenta esferas puestas) y `Phase ≥ 3` → VO_28; con 0 puestas a PT 20 → **VO_27h**; VO_27b y VO_27c | 🔴 **no se arregla desde el adaptador**: sin slots, `CuePlaced` = 0 y a los 20 s Alma diría la voz de "poné una esfera" (VO_27h). Decisión de **NAR**: un guardia en `CueAttract` (cirugía de 1 nodo en `BP_ObraV7_SC`) o voces del hang. Sin eso, la etapa del hang tendría una voz del secuenciador |
  - C30-2: en AW y en el hang, la **única** búsqueda por clase es `AwBootAir` → `GetActorOfClass(BP_BreathValley_SC)`, dos veces. 0 en `BP_Harp_SC`.
- **P1 hecho:** `V6_Attracting` → **`ObraV7/Maps/V7_AttractingHang`**, guardado. 21 actores:
  - 2 hang (`C_0` el instrumento, `C_1` el eco, en z −2000);
  - AW Mode 9 (`StartDelay` 99999, `StageTime` 120, `EndHold` 36, `MaxEvents` 24, `LoopLen` 8, `EchoSpeed` 80);
  - valle, `BP_StageAttracting_V6_SC`;
  - TP `v6_start` (362700, 100000, 0), `sc3_*`, `sc3_melody`;
  - Ganzfeld, ChladniFloor.
  - Inventario: `out/tk30_V7_AttractingHang.json`.
- **P2 (parte C30-3/C30-2) hecho:** en la copia, `MsaaStage` **2 → 0** (el 2 de V4 va a DECISIONES) y tag `attract_valle` en su `BP_BreathValley_SC`. Releído y guardado (`out/tk30_p2_msaa.json`).
- **Director:** `LevelPaths[3]` sigue en **`V7_Attracting`** (el secuenciador, que funciona). No se tocó. `StartLoc`/`StartYaw` están en 0 en la instancia y en el CDO (`out/tk30_director.json`).
- **Falta (próximo turno, ~45 min):**
  1. P2 resto: ocultar `BP_StageAttracting_V6_SC` y traer `BP_SeqRigV7_SC`, el ensayo y `Alma_Ensayo` con sus valores;
  2. P3: `BP_AttractWorldV7_SC` (valle por tag) y el adaptador `BP_AttractHangV7_SC` (DSL portado de la V6, más `ResultsShow/Play/Hide` con puntitos y el AW callado);
  3. P4: el director a la celda nueva;
  4. P5: PIE con las capturas;
  5. humo V7 (QA).
  - Y la decisión de NAR sobre `CueAttract`.

## Acta parte 2 (15:42, cortada por la prueba etapa por etapa)
- **Hecho:**
  - `BP_AttractWorldV7_SC`: `V7BootAir` porta la rama Mode 9 + el polvo + los azimuts de `AwBootAir`, con el valle de `GetAllActorsWithTag("attract_valle")[0]`. El override `AwBootAir` → `V7BootAir` compila y está guardado (C30-2 por construcción).
  - `BP_AttractHangV7_SC` (hija de `BP_Sequencer_SC`) creada con sus variables (`AW`, `Hang`, `MsaaPrev`, `Hold`, `Results`, `V6Empezo`, `DoneSent`). Sondas: `Phase` heredada = `Variables|Z-Estado`, `bStageDone` = `Variables|Default|StageDone`, el del AW = `Class|BPAttractWorldSC|GetStageDone`, cvar = `Development|GetConsoleVariableIntValue` (`out/tk30_sonda.json`). Guardada.
- **Falta:**
  - fase `hang` (las 13 funciones `V7H*` de `src/tk30/hang/`, con `__CATP__`=Z-Estado, `__CATD__`=Default, `__AWDONE__`, `__GETCVAR__`) y fase `eventos` de `tk30_p3_build.py`;
  - en la celda: AW → hija (`reponer_hija.py` de MEC), `BP_SeqRigV7_SC`, el adaptador y ocultar `BP_StageAttracting_V6_SC`;
  - el guardia N17 (`dir_V7Cues.dsl.txt`: `GetbV6_41Empezo` → `GetV6Empezo`);
  - el director a la celda nueva;
  - PIE y dos humos;
  - los puntitos (D34).

