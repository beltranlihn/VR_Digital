# Fuentes de T14 (director) y B1 (guiones mínimos) · Soul Charger V6

> Las escribió la pista paralela de la noche del 2026-11-21, **sin tocar Unreal**. Nada de esto está construido ni probado
> en el editor: son fuentes listas para que el agente de Unreal las construya. Todo lo dudoso lleva `;; VERIFICAR` en el
> `.dsl` y figura en la lista de abajo.

## Cómo se usan

```
cd VR_Test/Saved/ClaudeScripts/ObraV6/src/t14
python make_jobs.py        # regenera specs y dsl, y arma src/jobs/01..07_*.py
```

Cada `jobs/NN_*.py` es `t14/build_obrav6.py` con las rutas puestas. Se manda **entero** a
`ProgrammaticToolset.execute_tool_script`. El script:

- escribe el resultado completo en `out/NN_*.json`;
- devuelve solo `err`, `mode`, `nivel` y `canario_nivel_igual`;
- **nunca guarda**: el agente guarda después con `save_assets([rutas])` explícitas.

Si se cambia un `.py` de fuente, se vuelve a correr `make_jobs.py`; no hay que editar los jobs a mano.

| Archivo | Qué es |
|---|---|
| `t14/spec_obrav6.py` → `spec_obrav6.json` | estructura de `BP_ObraV6_SC` y de `BP_StageStub_V6_SC`: variables (nombre, tipo, categoría, instancia, arreglo), componentes (`Veil`, `Title`), funciones con parámetros y valores del CDO |
| `t14/obrav6_dsl.py` → `obrav6_dsl.json` + `t14/dsl/<BP>/<Función>.dsl` | los grafos: 78 funciones del director y 6 del stub, más su EventGraph. Los `.dsl` llevan comentarios `;;`; el json va sin ellos |
| `b1/spec_b1.py` → `spec_b1.json` | estructura de los seis guiones |
| `b1/b1_dsl.py` → `b1_dsl.json` + `b1/dsl/<BP>/<Función>.dsl` | los grafos de los seis guiones (18 a 21 funciones cada uno, más su EventGraph) |
| `t14/build_obrav6.py` | el constructor genérico, con tres modos: `estructura` (exige `Test_QuestCtrl` abierto), `cdo` y `grafos`. Es una adaptación de `build_aw.py` + `bp_builder.py`; los arreglos de struct y los componentes vienen de `build_ic.py`, y los grafos de `writer_mcp.py` |
| `t14/make_jobs.py` | arma los siete jobs en el orden de construcción |

Las categorías van sin espacios (`A-Autor`, `B-Debug`, `C-Partitura`, `Z-Estado`, `0-Contrato`). En el DSL se leen
`Variables|<categoría>|Get<Nombre>`. Los bool pierden la `b` (`bAuto` → `GetAuto`).

## Orden de construcción

**Antes de empezar** tienen que existir: T11 (`BP_PartituraV6_SC` + `DA_Partitura_V6`, ya hecho), T12 (`BP_SoulV6_SC`) y
T13 (`BP_InstrPanel_V6_SC`). Las variables tipadas y las llamadas `Class|BPSoulV6SC|…` y `Class|BPInstrPanelV6SC|…`
necesitan esas clases. Si T12 o T13 no están, se puede construir igual cambiando en el spec el tipo de `Soul` o de `Panel`
a `obj:/Script/Engine.Actor`, y quitando esas llamadas.

1. **`jobs/01_b1_estructura`**, con `Test_QuestCtrl` abierto: crea los seis guiones con sus variables y las firmas del
   contrato. Va **primero** porque el director llama a `Class|BPStage<Etapa>V6SC|StagePrepare`/`GetStageDone`, y esas
   funciones y variables tienen que existir cuando se escriben sus grafos.
2. **`jobs/02_t14_estructura`**, con `Test_QuestCtrl` abierto: el stub y el director, con sus componentes.
   - Si las variables `name` fallan con `add_variable`, ver VERIFICAR 17.
3. **`jobs/03_t14_cdo`** y **`jobs/04_b1_cdo`**: los valores por defecto.
   - Saltan las referencias a assets que todavía no existen y las listan en `faltan_assets` (por ejemplo los `M_V6*`
     antes de T13). Cuando existan, se vuelve a correr el job.
   - Después, compilar y guardar los ocho BP.
4. **`jobs/05_t14_grafos_stub`**: los grafos del stub.
   - Compilar y leer `StagePrepare`, por la trampa de los literales.
5. **`jobs/06_t14_grafos_director`**: los grafos del director.
   - Mirar `fallaron` en `out/06_t14_grafos_director.json`.
   - Leer con `read_graph_dsl` como mínimo: `V6CellLoad`, `V6CellUnload`, `V6Call0`, `V6StageRead` y `V6F06`. Si aparece
     `Class|OtroBP|...` donde se escribió `CallFunction|V6...`, es una colisión de nombres.
6. **Prueba de T14**:
   - en el `BP_ObraV6_SC` colocado en `L_SoulCharger_V6`: `bUseStub` true y `DebugStage` 0;
   - PIE: marcas `V6 FASE 2…9` para K = 0…3 y una sola celda a la vez;
   - al terminar, volver a `bUseStub` false y `DebugStage` −1.
7. **`jobs/07_b1_grafos`**: los grafos de los seis guiones.
   - Colocar cada guion en su celda (`V6_Hall`, `V6_Entering`, etc.).
   - Prueba de la Fase B1: PIE con `bAuto` y `DebugStage` −1.

Colocación en `L_SoulCharger_V6`:
- **`BP_ObraV6_SC`**: un solo actor, en cualquier lugar. El velo y el título se pegan solos a la cámara.
- **`BP_StageStub_V6_SC`**: no se coloca. Lo spawnea el director cuando `bUseStub` es true.

## BP_ObraV6_SC (el director, T14)

**Funciones**: las de §1.3, con el prefijo `V6`, porque `Boot`, `Run`, `Say` y `Mark` ya existen en otros BP (gotcha de
colisión de nombres).

- **`V6Run`**: lo llama el Tick. Calcula `DtS = min(Dt, 0,05) × Speed` y llama a `V6PrewarmTick`, `V6CellTick`,
  `V6VeilTick`, `V6TitleTick`, `V6AlmaTalkCalc`, `V6AlmaTick` y `V6HandsTick`. Termina en un `switch` de 19 casos que
  despacha a una función por fase, `V6F00` a `V6F18`.
- **`V6GoFase`** (= `GoFase(n)` del plan): **no lleva parámetro**, porque un literal pasado a una función propia se pierde
  (`dsl.md` §4). Quien la llama pone `FaseNext` antes. Imprime `V6 FASE <n> K=<K>` con `V6Mark`.
- **`V6StageCall`** y **`V6StageRead`** (el `switch` por K): `V6Call0..4` / `V6Read0..4` buscan el guion con
  `GetActorOfClass`. El verbo va en `Verb` (0 Prepare, 1 Intro, 2 Begin, 3 RequestEnd, 4 Outro). Con `bUseStub`, todo va
  al stub.
- **Celdas**:
  - `V6CellLoad` usa `LoadLevelInstance`, con un nombre único por carga.
  - `V6CellUnload` descarga la celda.
  - La celda está «visible» cuando ya hay en el mundo un actor con su tag de prueba (`CellProbe`: `hall_tiles` en
    V6_Hall, `v6_start` en las etapas). Así no hace falta ningún nodo de visibilidad sin verificar.
  - La fase 3 espera a que el tag de la celda anterior desaparezca (y 2 cuadros) antes de cargar la siguiente. Es el
    plan B de R09.
  - `V6CellTick` imprime `V6 CELL <nombre>`.
- **Velo**: `V6VeilTick` es su único escritor. Velo negro (índice 5 de `VeilTop`/`VeilHor`) en el arranque, en el Hall y
  en el final. Los demás colores son los `CTop`/`CHor` de los `Test_*` (sacados de `t01.json`).
- **Partitura**: `V6LoadPartitura` copia 48 filas del DA a variables locales sin guiones bajos (categoría `C-Partitura`),
  con la convención `Class|BPPartituraV6SC|GetCargaDur` de `gen_obra_part.py`. Si falta el DA, quedan los valores de
  creación.
- **Sin `DestroyTestOnly`**, como se pidió.
- **Fases 10–18**: stubs que avanzan con la Partitura y dejan las mismas marcas.
  - Se cargan V6_Hall sin descargar V6_Surrounding (`KeepLS`, que se descarga en la 17).
  - Se llaman `HallReturn` y `HallExit`. Antes de `HallExit`, `bExitDone` se pone en false (B19).
  - En la 18 se imprime `V6 END`, y después `QuitGame` (con `-V6Smoke`) u `OpenLevel`.
- **Línea de comandos**: `-V6Start=N`, `-V6Speed=N`, `-V6Auto` y `-V6Smoke` (que implica `-V6Auto`).

## BP_StageStub_V6_SC (guion de prueba)

- Cumple el contrato. `StageIntro` espera `StubWait` (3 s) y pone `bInstrReady`; `StageBegin` espera otros `StubWait` y pone
  `bStageDone`.
- `StageRequestEnd` pone `bStageDone` en el acto.
- Escribe `V6 STUB: …` en el log.

## Los seis guiones mínimos (B1)

Forma común:

- **`StagePrepare(bRight, bAuto)`**: guarda los parámetros en `bRightUse` y `bAutoSim` (los parámetros no pueden
  llamarse igual que las variables), busca las referencias y prepara la mecánica.
- **`StageIntro`**: hace spawn del panel (`PanelOpen` + `PanelLine`, con las claves cableadas desde variables de
  instancia) y dice `VoInstr` por `Alma.SayClip`.
- **`bInstrReady`**: se pone **al terminar la voz de instrucción**.
- **`StageBegin`**: cierra el panel (`PanelClose`) y arranca la mecánica.
- **`bStageDone`**: copia el de la mecánica, con cerrojo (una vez en true no vuelve a false).
- **`StageOutro`**: suelta las herramientas y devuelve las manos.

| Guion | Mecánica y cómo se la maneja |
|---|---|
| `BP_StageHall_V6_SC` (T20a) | **Observa** al `BP_HallDirector_SC` y no lo modifica. Paso ≥ 13 del modo 1: `UserTool.ShowMando` + `ToSensor` y oculta el `hall_sensor`. `ChosenSoul` ≥ 0: `Soul.Born(Souls[ChosenSoul])`. `bHudBorn`: `Soul.GoHud`. No usa el contrato completo: el director solo le manda `StagePrepare` |
| `BP_StageEntering_V6_SC` (T21a) | `BP_BreathStage_SC`. Prepare: metaball y pacer ocultos, `StageEnv`, `BreathRig.SetHandedness`. Begin: los muestra y llama `StageIntro` + `StageBegin`. RequestEnd y Outro: los del contrato, más `UserTool.Release` |
| `BP_StageRecognizing_V6_SC` (T22a) | `BP_HeartManager_SC`. Prepare: `SetAutoHand(false)`, `SetRightHand`, `TourSleep`, `ScapeGo(0)`. Intro: el sensor rojizo. Begin: `StageIntro` + `StageBegin`. RequestEnd y Outro: los del contrato |
| `BP_StageLoving_V6_SC` (T23a) | `BP_MindDirector_SC` Mode 1, sin tocar su grafo. Prepare: si todavía está en su fase 0, lo retiene con `StartDelay` = `HoldDelay`. Begin: lo suelta. RequestEnd: `StageTime` = `PhaseT` |
| `BP_StageAttracting_V6_SC` (T24a) | `BP_AttractWorld_SC` y su `Harp`. Hasta Intro, el hang queda oculto y sin tick (`AddTickPrerequisiteActor` + `SetActorTickEnabled(false)` en cada cuadro, por la gotcha 635). Intro: lo muestra y activa su tick. Begin: `StartDelay` 0 (y `bDebugNotes` con bAuto). RequestEnd: `StageTime` = `PhaseT`. Outro: oculta el hang y los mandos montados |
| `BP_StageSurrounding_V6_SC` (T25a) | `BP_TBDirector_NC`. Prepare: `SetHandedness(LeftHanded = !bRight)`. Begin: `StageIntro` del dibujo y, cuando queda listo, `StageBegin` + `SetInkUsed 0` (+ `DbgSynth` con bAuto). RequestEnd y Outro: los del contrato. El dibujo queda visible al terminar |

## Desvíos respecto del plan (a propósito)

1. **`bInstrReady` al terminar la voz, no «a los 8 s»**: 8 s sería un tiempo narrativo escrito como número (regla 12). El
   director igual corta en `Instr_Tope[K]`.
2. **`GoFase`, `StageCall` y `CellLoad` sin parámetro**: leen `FaseNext`, `Verb` y `NextIdx`, por la trampa de los
   literales.
3. **`Prewarm` oculta los planos en vez de destruirlos**: `DestroyComponent` no aparece en ninguna fuente que compiló, y un
   componente oculto no cuesta nada.
4. **Loving retiene al MindDirector hasta `StageBegin`**: el plan dice «tal cual, arranca solo al cargar», pero así su reloj
   de 90 s correría bajo el velo y durante las instrucciones. Es un valor de runtime, no del asset; si molesta, se borran
   dos `if` (`SLoPrep` y `SLoBeginMech`).
5. **Alma se retira en la fase 6** cuando termina de hablar por primera vez. Si nunca habló, se retira a `Instr_Tope[K]`.
6. **Las fases 10–12 son stubs**: el velo negro tapa el viaje y la carga del Hall. T26 reemplaza esto por el oscuro «solo
   entorno».

## Lista de VERIFICAR (19)

En el código hay 31 marcas `;; VERIFICAR`. Varias se repiten en los seis guiones, y abajo quedan agrupadas en 19 puntos.

**Del director**

1. **`LevelStreaming|LoadLevelInstance(byName)`**: el nodo existe (está en el grafo leído de `BP_StageTour`), pero solo
   se conoce su forma de lectura, con cuatro posicionales. Confirmar los pines con `get_node_type_pins` (`V6CellLoad`).
2. **La descarga** (`V6CellUnload`, `V6UnloadKeep`): se escribió
   `Class|LevelStreaming|SetIsRequestingUnloadAndRemoval`. Si no existe, buscar con `find_node_types`
   `UnloadLevelInstance` (es el nombre que da la gotcha). **Es el punto más dudoso.**
3. **`BPVRPawnSC|RecenterSeated`** con el cast puro (`V6Recenter`).
4. **El HUD oculto al arrancar** (`V6HudHide`): ver si hacen falta además `SetBirthT 0` / `PushBirth`, como en la Obra.
5. **`IA_Shoot_*`** con `EnhancedActionValues` (`V6HandsTick`): necesita `EnableInput` (ya está en `V6Boot`) y que el IMC
   de IA_Shoot esté activo.
6. **La API de `BP_SoulV6_SC`** (T12): `Charge(K, TP, Color)`, `GetBusy`, `FinalCharge(TP)`, `Depart()`, `Born(Chosen)` y
   `GoHud()`.
7. **`V6LeadTP` tiene que tener el TAG `V6LeadTP`** (`V6HallReturn`): T10 lo nombró así, pero no consta que tenga el tag.
8. **`TranslucencySortPriority`** como nombre de la propiedad del componente (en el builder; sort del velo 32600, del
   título 32700).

**De los guiones**

9. **La API del panel** (T13): `PanelOpen(TitleKey, Steps)`, `PanelLine(LineKey)` y `PanelClose(bGiveOut)`; el tipo de
   las claves (aquí son `Name`); y que el panel se destruya solo al cerrar. Aparece en los 12 `*PanelUp` / `*PanelDown`.
10. **`BP_BreathRig_SC.bFakeBreath`** (`SEnPrep`).
11. **Las voces internas de `BP_BreathStage_SC`** en la instancia de V6_Entering (`ClipInstr`, `CountSound`, etc.): si son
    las VO de la Obra, suenan encima de `V6_11`.
12. **`BP_HeartManager_SC.bFakeBeat` / `bForceZone`** (`SRePrep`).
13. **El número de paso** del Hall en que la mano ya quedó elegida: `>= 13` (`SHaMech`).
14. **`BPHallDirectorSC|GetSouls`** (`SHaBorn`).
15. **`Transformation|GetAttachParentActor`** (`SAtHideCtrls`).
16. **`BPTBDirectorNC|GetIntroPending` / `GetReady`** (`SSuMech`).

**Del spec o de los niveles** (no tienen marca en el código)

17. **`add_variable` con `type_name: 'name'`**: si falla, hay que poner `string` en `CavParam`, `CellProbe`, `Tp*`,
    `*Tag` y `UnloadTag`. El DSL convierte string → Name, como el `OpenLevel(byName)` de la demo con un string.
18. **Los TP `v6_start` de cada etapa tienen que llevar el tag `v6_start`**, y V6_Hall tiene que conservar el actor con tag
    `hall_tiles`. Si no, la celda nunca queda «visible» y el velo abre por tope. Confirmado solo para los `sc<K>_*`: en
    V6_Loving `TP_sc2_alma_in` tiene el tag `sc2_alma_in`.
19. **`ObraAlmaA` / `ObraAlmaB`** (los TP de Alma de la Obra) tienen que seguir en el persistente `L_SoulCharger_V6`. Si
    faltan, `V6AlmaPlace` avisa en el log y Alma no aparece.

## Riesgos conocidos

- **Literales perdidos (`dsl.md` §4)**: no se pasa ningún literal a una función propia. Los setters de otra clase sí llevan
  literales (`SetInkUsed :InkUsed 0.0`, como la demo). Igual conviene leer los grafos después de escribirlos.
- **Colisión de nombres**:
  - todo lleva prefijo: `V6*` en el director; `SHa`, `SEn`, `SRe`, `SLo`, `SAt` y `SSu` en los guiones;
  - las funciones del contrato se llaman siempre calificadas (`Class|BPStage…|`);
  - aun así, conviene correr `find_node_types` con `V6Boot` y `V6Say` antes de escribir.
- **`Attempted to access` en arreglos**: la prueba de humo la cuenta como error. Todos los `Get` de un arreglo encontrado
  por tag van protegidos por su largo. `VoInvite` tiene 4 entradas, y solo se lee con K < 4.
- **Los subniveles heredados**: `L_SoulCharger_V6` arrastra 6 `LevelStreamingDynamic` de la Obra (T01). El director no
  depende de ellos, pero **el cocinado de la variante v6 los va a incluir** si no se sacan a mano en el panel Levels.
- **La velocidad**: `Speed` acelera el reloj del director (las voces también se «acortan» para él, como en la Obra), pero
  no el Hall, que tiene su propio reloj y sus cortafuegos. Con `-V6Speed=4`, el Hall sigue tardando unos 2 minutos.
- **Alma**: `AppearAt` / `MoveTo` buscan su TP por tag y solo ven lo cargado. Por eso el director copia el TP de la celda a
  `ObraAlmaA/B` del persistente, corrigiendo la altura, como hacía `TPOverA` en la Obra.
- **Attracting sin `Release`** (hasta T24b): los mandos que monta el hang solo se ocultan, no se sueltan.
- **Panel**: si `PanelClose` no destruye el actor, quedan paneles invisibles acumulados (uno por etapa).

---

# Fase B2: el final continuo (T26) y los resultados (T27)

> También escrito sin Unreal, y no está construido ni probado. Las APIs de `BP_SoulV6_SC` (PLAN §1.5) y del panel (§1.6) se
> usan con los nombres del plan y van marcadas VERIFICAR, porque el agente de Unreal las está construyendo ahora.

## Archivos (`src/b2/`)

| Archivo | Qué es |
|---|---|
| `spec_b2.py` → `spec_b2.json` | lo que **agrega** la B2. El builder solo crea lo que falta. Cubre cuatro cosas, en las cuatro entradas de abajo |
| — BP_ObraV6_SC | 68 variables, los componentes `Dust` (polvo de viaje) y `EndText` (texto final) y 40 funciones nuevas |
| — BP_ResultsV6_SC | duplicado de `BP_DemoResults_SC`: le quita las 18 funciones de la demo y le agrega las suyas, los datos, los textos, `Strip` (la franja), `PanelHit`, `SoulHit` y `SketchHit` (lo que ve el láser) |
| — los seis guiones | sus variables `Res*` y la función `<p>Res` |
| — la Partitura | seis filas nuevas que copia el director (`Res_Voz63_Cues`, `Res_AyudaA`, `Salida_HallA`, `Const_AlmaLlega`, `Const_Voz`, `Const_TrasVoz`) |
| `b2_dsl.py` → `b2_dsl.json` + `b2/dsl/<BP>/<Función>.dsl` | los grafos. Se detallan en las tres entradas siguientes |
| — del director: 56 | las funciones nuevas y los **reemplazos** de T14 (`V6F07`, `V6F10`…`V6F18`, `V6Say`, `V6FindRefs`, `V6Run`, `V6VeilTick`, `V6DebugJump`, `V6LoadPartitura`). Cada reemplazo es un archivo aparte que se escribe en el grafo vaciado |
| — de BP_ResultsV6_SC: 17 | la API del plan: `Build(Step)`, `Show`, `Hide`, `Light(K)`, `Hover(Id)` y `HoverAt(Loc, bHit)`. El Canvas viene de `Demo2/results_dsl.py` (se importa: `TEXT`, `LINE`, `BEGIN`/`END`, `DOWN`, `target`, `work`) |
| — de cada guion: 2 | `StageOutro` (que ahora llama a `<p>Res` antes de soltar la mecánica) y `<p>Res` |
| `gen_traveldust.py` → `traveldust_pasos.json` | **`M_V6TravelDust_SC`**: 68 pasos, todos **llamadas directas** (`call_tool`, nunca en script: gotcha 588). Más detalle en las tres entradas siguientes |
| — los pasos | duplicar `M_AttractDust_SC`, `bDisableDepthTest`, 7 parámetros nuevos (`Fwd`, `Speed`, `Len`, `Swirl`, `Flat`, `Amount`, `TwSpd`) y los valores de 10 que ya existen; código nuevo de los dos Custom (`DustW` → WPO, `DustE` → Emissive + `Op` → Opacity), entradas, conexiones, recompilar, revisar el log y guardar |
| — el código | sin lazos: es una corriente de puntos en un tubo alrededor de la cámara, que viene hacia el usuario |
| — `MI_AttractDustComet_SC` | no se usa: su cometa viaja por los rieles del hang. Del cometa solo se copia la cabeza blanda |
| `make_jobs_b2.py` | arma `jobs/08..12_b2_*.py` |

`t14/build_obrav6.py` ahora acepta además:
- `remove_funcs`: las funciones de la demo en el duplicado;
- componentes con `coll`: la colisión que ve el láser de `BP_SeqRig_SC`, la de los botones de Inner Canvas;
- `bounds` (`BoundsScale` del polvo) y `sort`.

## Orden

Después de T14 y B1 (jobs 01–07 ya corridos):

1. **Llamadas directas**, con `Test_QuestCtrl` abierto:
   - `AssetTools.duplicate` de `/Game/SoulCharger/Demo/Blueprints/BP_DemoResults_SC` a
     `/Game/SoulCharger/ObraV6/Blueprints/BP_ResultsV6_SC`, y `save_assets` de la copia;
   - los pasos de `traveldust_pasos.json` (crea `M_V6TravelDust_SC`).
2. **`jobs/08_b2_estructura`**, con `Test_QuestCtrl` abierto: los cuatro grupos.
3. **`jobs/09_b2_cdo`**: los valores por defecto. Se saltan los assets que falten: `MI_V6Btn_Keep_SC`, `MI_V6Text_Headset_SC`,
   `SFX_V6_StepOk` y el material del polvo si el paso 1 no corrió.
4. **`jobs/10_b2_grafos_resultados`** → compilar y guardar.
   - Leer `Build`, `RVDrawStrip` y `HoverAt`: el `DOWNX` y el `TransformLocation` son lo nuevo.
5. **`jobs/11_b2_grafos_guiones`** → compilar y guardar. Reemplaza `StageOutro` en los seis guiones.
6. **`jobs/12_b2_grafos_director`** → compilar y guardar. **Va después del job 06 de T14**: reemplaza sus stubs.
7. **Colocar** un `BP_ResultsV6_SC` en `L_SoulCharger_V6` (lo busca `V6FindRefs` por clase). Nace oculto y sin colisión.
8. **Prueba**:
   - PIE desde `DebugStage` 5: la tira de 10 capturas del final de T26 (marcas 10, 11, 12);
   - desde `DebugStage` 6, con `DebugShare` 0 y 1: las dos ramas de T27;
   - prueba de humo `python tools/unreal/smoke_obra_v6.py --start 5`.

## Qué hace cada fase (resumen)

| Fase | Qué hace | Sale con |
|---|---|---|
| **10** | `Soul.FinalCharge(sc4_charge)`. A `Carga_Aviso + Carga_Vuelo`: `TB.SketchVanish`. Al llenarse la quinta cavidad: `HUDVanish`, se funde la música y el velo va a negro «solo entorno» en `Final_NegroRampa`, con Alma disolviéndose. A `+ Final_Giro`: `V6_61` sobre el estallido | `Soul.Mode` libre o, de respaldo, fin de `V6_61` + `Final_AnilloSuelta` + `Final_Pausa` |
| **11** | `Soul.Depart`, el polvo sube y `V6HideCell` oculta lo de V6_Surrounding salvo el dibujo. Carga `V6_Hall` sin descargar Surrounding, le pasa los datos al panel (`V6ResPush`) y lo arma de a un paso por cuadro (`Build`) | el Hall visible, `Final_Viaje` cumplido y el panel armado |
| **12** | `HallReturn` (LeadActor `V6LeadTP`) + `Soul.Follow(V6LeadTP)`. El velo abre y el polvo ralea | `bReturnDone` |
| **13** | Los TP a la altura de los ojos, `Soul.RestAt` y `TB.PlaceSketch`. `Results.Show` a `Res_PanelA`; Alma a −45°, 2,2 m, escala 0,5 a `Res_AlmaA`; `V6_63`. Con cada `Res_Voz63_Cues` llama `Results.Light(k)`, y con la quinta, `TB.SketchAppear` | fin de la voz |
| **14** | El láser de la mano elegida y `V6_64`. `HoverAt` elige el elemento más cercano: 4 ventanas por su centro local, más el alma y el dibujo por sus esferas; la franja muestra su frase | `Res_Explorar`, o los seis vistos + `ResTrasVerTodo` |
| **15** | Los botones `share_yes`/`share_no` del persistente, en la composición de §11.1 (KEEP con su placa); `V6_65`; `V6_66` a `Res_AyudaA`. Se elige con el patrón `FinPick` de la demo | la elección. El cortafuegos `Res_Cortafuegos` elige **KEEP**; `DebugShare` ≥ 0 elige solo |
| **16** | Se van el panel, el láser y el dibujo. SHARE: `Soul.Follow` + `V6_67`. KEEP: `Soul.KeepTo(cámara)` + `V6_68`, y Alma a `hall_alma_exit`. `HallExit` a `Salida_HallA`, con `bExitDone` en false antes | `bExitDone` |
| **17** | Descarga Surrounding, `BP_Credits_SC` frente a la cabeza, `V6LeadTP` vuelve a su casa. SHARE: `Soul.ToConst` a `Const_AlmaLlega`. `V6_69`/`V6_69k` a `Const_Voz` y `V6_70` después | `Creditos_Dur` |
| **18** | `EndText` sobre el velo + `V6_71`; fundido; a `Fin_Espera`, `V6 END` + `OpenLevel` (o `QuitGame` con `-V6Smoke`) | — |

**Los datos de resultados**:
- en la fase 7 el director lee los `Res*` del guion (`V6ResRead`);
- cada guion los llena en su `StageOutro`, con la mecánica todavía viva:
  - Entering: `GetCycleScores`;
  - Recognizing: `BeatCount × BeatDiv`;
  - Attracting: las `EvCount` notas de `EvV`/`EvPh`/`EvVel`;
  - Surrounding: tinta y trazos;
  - **Loving mínimo: −1**, porque no mide foco. Lo llena T23b;
- sin dato, la ventana muestra `--`.

**Cambios de T14 que hace la B2**:
- `V6DebugJump`: con 6 salta a la fase **12** (regreso), no a la 13, para que el usuario quede en StopCard;
- `V6Say` guarda `VoStartT`, porque las marcas de `V6_63` se cuentan desde el arranque de la voz.

## VERIFICAR de la B2 (16)

1. **La API del alma** (T12):
   - `FinalCharge(TP)`, `Depart()`, `Follow(Actor)`, `RestAt(TP)`, `KeepTo(Camera)` (aquí se le pasa el
     `PlayerCameraManager`) y `ToConst(TP)`;
   - `GetMode` y el valor de «libre» (`SoulFreeMode`, aquí 3);
   - **que durante `FinalCharge` y el viaje use el MID sin prueba de profundidad**, para dibujarse sobre el velo negro.
2. **El velo en el viaje** (la decisión visual más importante): en la fase 11 el velo está pleno (tapa el Hall que se
   carga). El polvo va con `bDisableDepthTest` y sort 32650 para quedar encima. Mirarlo.
3. **`TB.PlaceSketch(Xf, Size)`**: la unidad de `Size` (aquí 36; la Obra pasaba 55 × la escala del TP) y cómo se fija el
   giro de 12°/s.
4. **`Utilities|Array|Contains`** (`V6HideCell`): no aparece en ninguna fuente que compiló.
5. **`Math|Transform|TransformLocation`** (`HoverAt`): la Obra usaba `InverseTransformLocation`.
6. **Las posiciones en el panel**: medir los centros locales `HoverLoc` de las cuatro ventanas (y `HoverR`), y la
   orientación de `Strip` (Pitch 90) y `PanelHit` (caja fina en X). Los valores puestos son una estimación del panel de la
   demo.
7. **Los nombres heredados del duplicado**: que el duplicado conserve `RTs`, `MIDs`, `Dist`, `Drop`, `BodyMat`, `RingMat`,
   `bShown` y los componentes `Base`, `Sheet`, `Win*`, `AppearLuz`, `Lbl*`, `Big` y `Note`.
8. **`BP_Credits_SC`**: el nombre de la función que lo muestra (aquí `Show`; el tracker viejo dice `ShowCredits`/`HideCredits`).
   Los créditos no se ocultan en la 18: los tapa el fundido.
9. **Los botones**: `share_yes`/`share_no` tienen que seguir en `L_SoulCharger_V6`, y hay que crear
   `MI_V6Btn_Keep_SC` (textura KEEP con `tools/bp_fuentes/Demo/gen_text.py`).
10. **`MI_V6Text_Headset_SC`**: el material de texto de T13 con el rectángulo `f_headset`, sin prueba de profundidad y sort
    32800.
11. **Los TAGS** `V6SoulRestTP`, `V6SketchTP` y `V6LeadTP` en sus TP (T10 puso los nombres, pero no consta que tengan el
    tag), y `hall_alma_exit` en V6_Hall.
12. **El material del polvo**: la firma de `AssetTools.duplicate`, `BoundsScale` en el componente, y revisar el log del
    compilador (no llega a `LogsToolset`).
13. **`V6_62`**: la dice el director del Hall (su VO 34a cambiada en la instancia, T20b). Si T20b no está, suena `VO_34a`.
14. **`GetBeamHit` / `GetBeamHitLoc` / `GetRightHanded`** de `BP_SeqRig_SC`, y que `DemoRig`/`DemoRigL` tengan `bRightHanded`
    distinto.
15. **Dos filas propuestas para la Partitura**: `Res_V64Retardo` 0,5 y `Res_TrasVerTodo` 3 (GUION §11.2). Por ahora son
    perillas de instancia del director (`ResV64Retardo`, `ResTrasVerTodo`).
16. **Las marcas de `V6_63`**: `Res_Voz63_Cues` se cuenta desde `VoStartT` (el instante del `SayClip`), no desde que el
    audio empieza a sonar.

## Riesgos y pendientes de la B2

- **Pendientes**:
  - el hover del alma y del dibujo solo cambia la franja (no hay brillo del objeto);
  - volver a tocar la melodía con el gatillo sobre MELODY es T33 (P2).
- **`V6HideCell` depende del censo del arranque** (`Known`): un actor del persistente que aparezca después (un spawn)
  también se ocultaría. Se excluyen el pawn, el director del dibujo, sus trazos y la mesa.
- **Datos de FOCUS**: hasta T23b, la ventana FOCUS sale con `--`.
- **El panel se arma con 14 render targets** (4 ventanas, 2 de trabajo, 7 franjas y 1 de trabajo de la franja), una sola
  vez, durante el viaje. Memoria: unos 14 MB. Se puede bajar quitando las franjas de trabajo si hace falta.

---

# Fase B3: las etapas completas (prioridades 1 y 2, más los valores del Hall)

> Sin Unreal, y no está construido ni probado.
> - **Hecho**: T23b (Loving de foco + su plan B), T24b (Attracting completo + `BP_Harp_SC.Release`) y los valores de nivel de
>   T23b y T20b.
> - **Pendiente**: T21b (Entering), T22b (Recognizing) y T25b (Surrounding) con sus maquetas 3, 4 y 7, y el guion completo
>   del Hall con su maqueta 1 (T20b). Hasta entonces, esas etapas corren con el mínimo de b1.

## Archivos (`src/b3/`)

| Archivo | Qué es |
|---|---|
| `spec_b3.py` → `spec_b3.json` | la estructura. Cubre cuatro BP, en las cuatro entradas de abajo |
| — BP_LovingFocus_V6_SC | **duplicado de `BP_MindDirector_SC`**: hereda sus variables, el CDO y los componentes; se le quitan **todas** sus funciones `Md*` y se le agregan 35 variables de foco y 33 funciones `Lf*` + contrato |
| — BP_StageLoving_V6_SC | variables nuevas y 5 funciones nuevas |
| — BP_StageAttracting_V6_SC | variables nuevas y 7 funciones nuevas |
| — BP_Harp_SC | solo la función nueva `Release` |
| `b3_dsl.py` → `b3_dsl.json` + `b3/dsl/<BP>/*.dsl` | los grafos. Se detallan en las dos entradas siguientes |
| — BP_LovingFocus_V6_SC | los bloques de `MindVersions/mind_src.dsl` (fuente que compiló) que usa Aguas quietas, renombrados `Md*` → `Lf*` (`MdSound` → `LfPlay`), con **parches marcados** en `LfStill` y `LfMain` y `LfEye` reescrita. Más las funciones nuevas `LfStep`, `LfGaze`, `LfFocus`, `LfDot`, `LfDotBoot`, `LfSound`, `LfFluid`, `LfCount` y `StageIntro` / `StageBegin` / `StageRequestEnd` / `StageOutro` |
| — los guiones y Release | los dos guiones completos y `Release` |
| `planB_loving/` | el plan B de T23b: `SLoPrep` + `SLoMech` para el guion de Loving **de b1**. Le escribe `EEGIn` a `BP_MindDirector_SC` Mode 1 sin modificar, con el cono de mirada hacia la ameba; el MindDirector lo mezcla con su quietud |
| `reemplazos_b1.json` | qué funciones de b1 reemplaza cada guion |
| `gen_niveles_b3.py` → `niveles_b3.json` | los pasos de nivel, en las dos entradas siguientes |
| — T23b | quitar `BP_MindDirector_SC_C_0` (previsto en el plan), colocar `BP_LovingFocus_V6_SC` con sus valores y `Main`/`Fluid`, la célula a z 120, un solo escritor del EEG del fluido |
| — T20b | los 9 valores de instancia de `BP_HallDirector_SC_C_0` y el **mapa de voces** (por nombre de asset, sin cambiar el largo del arreglo) |
| `make_jobs_b3.py` | arma `jobs/13…16_b3_*.py` |

## Cómo funciona el foco (T23b, GUION §7.1)

- **`LfEye`**: la cámara y la calma (quietud de la cabeza y de las manos) de Aguas quietas. Después llama a `LfGaze`.
- **`LfGaze`**: `bLooking` = la dirección de la cabeza cae dentro del cono de la ameba central. El cono mide `GazeDeg` 10°
  para entrar y `GazeOut` 14° para salir; con gracia, `GraceDeg` / `GraceOut` 14° / 20°.
- **`LfFocus`**: `Focus` = mirar × calma. Sube a `FocusRise` y baja `FocusFallMul` (4×) más rápido.
  - Con bAuto (`bAutoFocus`) el foco es intermitente.
  - Lleva los contadores para el guion: `FocusHighT`, `FocusLowT`, `FocusGainN` y `FocusLostN`.
  - Lleva los datos para resultados: `FocusSec` y `FocusTotal`.
  - Al recuperar el foco suena `SFX_V6_FocusOn`.
- **Con foco**:
  - `LfStill`: las amebitas llegan según el foco (`FocusNeed` 0,6), y solo después de `StageBegin`;
  - `LfMain`: `GlobalState`, `Agitation` y el ruido siguen al foco, y la luz suma `FocusLight` × `Focus`;
  - `LfFluid`: el fluido recibe `SetEEG(Focus)`;
  - `LfHaptic`: vibración suave, proporcional al foco.
- **Sin foco**:
  - el ruido sube (`NoiseStir`);
  - el murmullo sube (`LfSound`, volumen ∝ 1 − Focus);
  - aparece el punto guía (`LfDot`);
  - la vibración se corta.
- **El contrato**:
  - `StageIntro`: las seis amebitas aparecen;
  - `StageBegin`: empiezan a llegar;
  - `StageRequestEnd`: las que faltan llegan solas en 2 s;
  - `bStageDone`: después de `EndHold`, que el guion pone en `Loving_CierreQuieto`.
- **El guion de Loving**:
  - panel narrativo con la maqueta 5 y la tabla `Loving_Tut` (V6_31, la segunda línea, V6_32 → `bInstrReady`);
  - `StageBegin` dice V6_33;
  - la primera mirada sostenida (`FocusHold` 1,5 s, tope `Loving_InicioTope`) arranca la mecánica y suena V6_34;
  - V6_36 y V6_37 por fusiones o por tiempo;
  - V6_35a y V6_35b por distracción (`Loving_DistraeA` / `Loving_DistraeEntre`, máximo 2);
  - gracia a `Loving_Gracia`;
  - `Res*` desde la mecánica.

## Attracting completo (T24b, GUION §8)

- **Prepare**: el hang retenido, sin tick y oculto, y su altura de reposo.
- **Intro**:
  - el hang sube `HangDrop` 90 cm en `Attr_HangSube` y empieza a tickear (monta los mandos);
  - panel con la maqueta 6;
  - V6_41, y V6_41h a `Instr_AyudaA[3]` si no hubo nota;
  - **3 notas del usuario** (cuenta los cambios de `LastPluck`) → `PanelStepOk` + `bInstrReady`.
- **Begin**: `StartDelay` 0 y V6_42.
- **Práctica**:
  - V6_43 por inactividad (`Attr_AyudaInactivo`, máximo `HelpMax` 2);
  - a `Attr_FraseSola` el mundo toca solo (`bDebugNotes`) hasta la próxima nota del usuario;
  - V6_44 con 8 notas después de `Attr_PoemaA` (tope `Attr_PoemaTope`).
- **Coda**:
  - V6_45 a `Attr_Voz45A`;
  - a `EndHold − Attr_HangSeVa`: el guion pasa a tickear después del hang, llama `AwCodaHang` una vez y `AwDismantle(t)` en
    cada cuadro.
- **Outro**: `BP_Harp_SC.Release()` + el hang oculto.
- **`Release()`**, función nueva que no toca ninguna de las existentes:
  - apaga el tick (así `CtrlTick` no vuelve a montar los mandos);
  - quita `IMC_Weapon` R/L;
  - vuelve a mostrar las manos (lo contrario de `ConcealHands`);
  - destruye `QCtrlR` / `QCtrlL`.

## Qué reemplaza de b1

Los grafos de b3 se escriben en el grafo vaciado de la función de b1 con el mismo nombre (`reemplazos_b1.json`).

- **BP_StageLoving_V6_SC**: `StageIntro`, `SLoTick`, `SLoFind`, `SLoPrep`, `SLoPanelUp`, `SLoIntroMech`, `SLoBeginMech`,
  `SLoEndMech`, `SLoOutroMech`, `SLoMech` y `SLoRes` (el de b2). Siguen los de b1: `StagePrepare`, `StageBegin`,
  `StageRequestEnd`, `StageOutro` (el de b2), `SLoSay`, `SLoSayAlma`, `SLoPanelDown` y `SLoHandsBack`.
- **BP_StageAttracting_V6_SC**: `SAtTick`, `SAtPrep`, `SAtIntroMech`, `SAtBeginMech`, `SAtOutroMech`, `SAtMech` y
  `SAtPanelUp`. `SAtHideCtrls` queda sin uso (Release lo reemplaza). Siguen los de b1: `SAtHold`, `SAtEndMech`, `SAtFind` y
  el contrato común.

## Orden

Después de B2:

1. **Llamada directa**, con `Test_QuestCtrl` abierto: `AssetTools.duplicate` de `BP_MindDirector_SC` a
   `/Game/SoulCharger/ObraV6/Blueprints/BP_LovingFocus_V6_SC`, y `save_assets`.
2. **`jobs/13_b3_estructura`**, con `Test_QuestCtrl` abierto. Incluye la función vacía `Release` en `BP_Harp_SC`, que va con
   respaldo previo (T00 ya lo hizo).
3. **`jobs/13b_b3_cdo`**.
4. **`jobs/14_b3_grafos_lovingfocus`** → compilar.
5. **`jobs/14b_b3_grafos_guiones`** → compilar.
6. **`jobs/15_b3_grafos_harp_release`** → compilar `BP_Harp_SC` y **probar `Test_Attract_ContraluzV4` en Simulate con
   `bDebugNotes`**: tiene que comportarse igual que antes.
7. **Pasos de nivel** de `niveles_b3.json`: V6_Loving y V6_Hall, contando los actores y guardando con rutas explícitas.
8. **Plan B de Loving**: si LovingFocus no queda estable, `jobs/16_b3_planB_loving` sobre el guion de b1. En ese caso no se
   corre el 14b para Loving, ni el paso 7 de V6_Loving.

## VERIFICAR de la B3 (11)

1. **`Audio|Components|Audio|SetVolumeMultiplier`** (`LfSound`, `StageOutro`): no aparece en las fuentes que compilaron. Ver
   la alternativa en el `.dsl`. `SFX_V6_FocusStir` tiene que estar marcado como *Looping*.
2. **`M_FocusDot_SC`**: si no existe, usar `M_MindMote_SC`, y comprobar que tenga un parámetro `Fade`.
3. **`Input|RemoveMappingContext`** y la categoría de `bHandsHidden` en `Release` (la lectura la muestra sin categoría).
4. **El desarme del hang**: que `BP_AttractWorld_SC` en Mode 9 no desarme el hang por su cuenta (`bDismantle`); si lo hace,
   se quitan las dos llamadas de `SAtCoda`.
5. **La API del panel**: `PanelDemo(DemoId)`, `PanelLine` y `PanelStepOk` (T13).
6. **Los valores de la instancia** del LovingFocus (`ApproachTime` 7, `MergeTime` 1,2) contra los de Test_Mind_Still.
7. **`SND_Demo_Silence`**: confirmar la ruta, y que existan los cortes `V6_07a…e` (vo_v6.json lista `V6_07` entero).
8. **Un solo escritor del EEG del fluido**: el `StageCouple` de la célula contra el `LfFluid`.
9. **El literal `0.6` del escalonado de las amebitas** en `StageIntro`, copiado de MdStep: confirmar que sobrevive al write
   (es un nodo nativo, no una función propia).
10. **Dos filas propuestas para la Partitura**: `FocusHold` 1,5 s («F > 0,8 durante 1,5 s», GUION §7.2 L4) e `InstrNotes`
    3. Por ahora son perillas de instancia.
11. **El plan B usa `GetMain` / `GetGazeOut`** de `BP_MindDirector_SC`: son variables que existen, pero el getter de otra
    clase no se probó en esta etapa.

---

# B3 (segunda parte): Entering, Recognizing, Surrounding, el Hall, maquetas 1 y 4, y el parche contra la API real

> Sin Unreal, y no está construido ni probado. La API real sale de `out/informe_T12_T13_voces.md` y de los trackers
> `BP_SoulV6_SC.md` y `BP_InstrPanel_V6_SC.md`.

## El parche de t14/ y b1/ (`src/parches_b1/`)

**t14/ y b1/ no se tocaron**, porque ya están en los jobs 01–07. Después de esos jobs se corre `python gen_parche_b1.py`, que
arma `jobs/07b_parche_estructura`, `07c_parche_cdo` y `07d_parche_grafos`. Corrige cuatro cosas:

1. **`V6Charge`**: llama a `Charge(Stage, Target, Color)`. Antes llamaba con `:K :TP :Color`.
2. **`V6FinalCharge`**: llama a `FinalCharge(Target)`. Antes, con `:TP`.
3. **Los seis guiones, `<p>PanelUp`**: las claves del panel son **STRING**. Se agregan las variables string `TitleS` y
   `LineS` (instancia, con los mismos valores que `TitleKey`/`LineKey`) y se cablean a `PanelOpen` / `PanelLine`.
4. **Los seis guiones, `<p>PanelDown`**: el parámetro es `PanelClose(GiveOut)`, no `bGiveOut`.

Dos aclaraciones:
- El panel se destruye solo al cerrar (`bAutoDestroy`): queda resuelto ese VERIFICAR de b1.
- Los comentarios copiados en los `.dsl` del parche todavía dicen «VERIFICAR»: son de b1, no son pendientes nuevos.

## Lo corregido en b2/ y b3/ (no están en jobs todavía)

- **b2**:
  - `Follow(Target)`, `RestAt(Target)` y `ToConst(Target)` (antes `:Actor` / `:TP`);
  - `SoulFreeMode` **7** (Mode 7 = libre según el tracker; antes 3).
- **b3**:
  - las claves del panel cableadas desde string (`TitleS`, `LineS`, `Line2S`);
  - `PanelDemo(Demo)` (antes `:DemoId`).

## Archivos nuevos (`src/b3/`)

| Archivo | Qué es |
|---|---|
| `panel_b3.py` → `spec_panel_b3.json` + `panel_b3_dsl.json` | **las maquetas 1 y 4** del panel, en el lenguaje de `t13/panel_src.dsl`. Cuatro funciones nuevas: `Demo1`, `Demo1Tick`, `Demo4`, `Demo4Tick`. `PanelDemo` y `DemoTick` se **reescriben**: se leen de `t13/` sin tocarlo y se les agregan las ramas 1 y 4 |
| — maqueta 1 | el mando se acerca a la luz y la toca, y la luz se enciende al contacto (ciclo de 4 s) |
| — maqueta 4 | la 3 con el punto en el corazón: (y, z) = (−9,31, 11,19) cm desde `torso_anclas_v6.json`, con el torso de 46 cm. El aro **late** a 1 Hz, o con `SetLive(R)` |
| `b3_etapas.py` → `spec_b3e.json` + `b3e_dsl.json` | los cuatro guiones completos de abajo. Qué reemplaza de b1: `reemplazos_b1.json` |
| `make_jobs_b3.py` | además arma `jobs/17` y `17b` (el panel; la estructura con `Test_QuestCtrl` abierto) y `jobs/18`, `18b` y `18c` (los cuatro guiones) |

| Guion | Qué hace |
|---|---|
| **T21b Entering** | panel de 2 pasos (maqueta 3). **Paso 1**: el sensor apoyado `ZoneHold` 1,5 s; ayuda V6_11h a `Instr_AyudaA[0]`. **Paso 2**: 2 respiraciones (`BreathCount` de la demo, con el aro de `SetLive` respirando) → `bInstrReady`. Al cerrar, el aro sale hacia la esfera (`GiveTarget` = el metaball). **Begin**: V6_13; `Entering_Explora` → `ExploreTime`, `Entering_Ciclos` → `Cycles`. **Voces**: V6_14 antes del fin de la exploración, V6_15a en la cuenta, V6_15b al arrancar el pacer, y V6_16a…i por fase con el ciclo largo y el suspiro (port de `BreathCue` / `BreathSay` de la demo) |
| **T22b Recognizing** | panel de 1 paso (maqueta 4, con el aro que late con `BeatEnv` real). El latido corre ya en la instrucción; ayuda V6_21h. **3 pulsos** → `bInstrReady`. **Begin**: el aro al mar, la esfera sube (`StageIntro` del manager) y `RiseWait` después vuelve el latido. **Voces**: V6_22 en el primer pulso, V6_23 a `Recog_Poema1A`, V6_24 en la vuelta (≥ `Recog_Poema2Min` después) |
| **T25b Surrounding** | el tutorial con la tabla `Surr_Tut` en el panel (maqueta 7): V6_51 → V6_52 + línea → V6_53 → V6_54 + línea → `bInstrReady`. **Begin**: V6_55. El reloj del dibujo arranca con el **primer trazo** (tinta > 0). **Voces**: ayuda V6_55h; los poemas V6_56/V6_57 sin hablar sobre un trazo (espera hasta 4 s); V6_58 antes del tope. **Cierre**: V6_59 + `TimeUp`, una vez, lo pida el guion o el director |
| **T20b Hall** | observa los pasos del director del Hall. Paso 12: panel 1 (maqueta 1) + ayuda V6_04h a `Hall_AyudaA`. Paso ≥ 13: la mano elegida (b1) + ok + cierre + `SFX_V6_HandChosen` + `SeqRig.Pulse` 0,12 s después. Paso 14: panel 2 (maqueta 2) + V6_05h. Alma elegida: `Born` + cierre. Pasos 17–22: `Blink(Cav)` (5 en el último). `bHudBorn`: `GoHud`. Valores de instancia y voces: `niveles_b3.json` |

## Orden

1. Después de los jobs **01–07**: `07b`, `07c`, `07d` (el parche).
2. Los jobs de B2 (08–12) y de la primera parte de B3 (13–16).
3. `17` y `17b`: el panel.
4. `18`, `18b` y `18c`: Entering, Recognizing, Surrounding y el Hall.

## VERIFICAR nuevos (5)

1. **`SetExploreTime`** (BP_BreathStage_SC) y **`SetCycles`** (BP_Pacer_SC; `Cycles` es int: va con `Truncate`).
2. **Las voces internas** de `BP_BreathStage_SC` en V6_Entering: hay que silenciarlas, porque si no suenan sobre las V6.
3. **Los números de paso del Hall** (12 / 13 / 14 / 17–22).
4. **`SetGiveTarget`** del panel, y que `GiveTime` exista en su CDO.
5. **`GetReady` / `GetIntroPending`** del director del dibujo (ya estaba marcado desde b1).

## Pendientes

- **La pista «Touch the bell and hold»** (paso 6 del Hall): no es un panel, y el panel de T13 no tiene un modo «solo pista».
- **El gatillo animado** de Surrounding (`IA_Shoot` → `TB.TrigApply`, del `ic_flow2_dsl.py`).
- **El aviso por tinta ≤ 15 %** de Surrounding: falta saber qué getter da la fracción de tinta.
