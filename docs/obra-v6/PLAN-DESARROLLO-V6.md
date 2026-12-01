# Soul Charger V6 · Plan de desarrollo

> Fable 5.2, 2026-11-21. Lo ejecuta el agente de desarrollo (Opus 5.5, esfuerzo alto) en una noche, sin Beltrán presente.
> Qué tiene que pasar en la obra: `GUION-V6.md`. Por qué: `ANALISIS-V6.md` (códigos B, C, R).
> Este plan se ejecuta **en orden** y **sin preguntar**: cada tarea trae su criterio de hecho y su plan B.

---

## 0. Cómo se ejecuta este plan

### 0.1 Reglas duras (no negociables)
1. **La V6 vive en assets nuevos** bajo `/Game/SoulCharger/ObraV6/`. No se modifica ningún asset de la Obra, la demo ni Inner Canvas, con **una sola excepción prevista**: una función nueva en `BP_Harp_SC` (T24), con respaldo.
2. **Un solo agente le habla al editor a la vez.** Los subagentes solo hacen trabajo sin Unreal (§4.2).
3. **Antes de cada `load_level`**: `AssetTools.is_dirty` del nivel actual. Si está sucio y no lo ensució esta sesión, **no se carga**: se sigue con otra tarea y se anota.
4. **Duplicar niveles y crear o editar materiales: siempre en llamadas directas** `call_tool`, nunca dentro de `execute_tool_script` (gotcha 588: el Undo de un script fallido tumba el editor).
5. Todo `execute_tool_script` va con `try/except BaseException`, escribe su resultado a un json en `VR_Test/Saved/ClaudeScripts/ObraV6/out/` y lleva un **canario** (lee un valor conocido antes y después).
6. **Contar actores** del nivel antes y después de cada tanda (`SceneTools.find_actors` → largo de la lista → al json).
7. **Guardar con rutas explícitas** después de cada tanda que ande (`save_assets([rutas])`, nunca `[]`).
8. **StopPIE → compilar → guardar → StartPIE.** Nunca compilar con PIE corriendo. Con PIE, solo lecturas livianas.
9. **Estructura de un BP (variables, funciones, componentes) con `Test_QuestCtrl` abierto**, no con un nivel donde esté colocado. Los BP nuevos de V6 se crean y completan **antes** de colocarlos.
10. **Grafo nuevo = `write_graph_dsl`; grafo existente = cirugía de nodos.** Un BP nuevo de V6 que haya que corregir a fondo: borrar la función y volver a escribirla en un grafo vacío.
11. **Ningún tiempo narrativo como número en un grafo**: sale de `DA_Partitura_V6` (§1.7). Ninguna animación dura "lo que dura el sonido"; solo la voz marca su duración.
12. **Los valores de instancia de los niveles de origen son finales**: se heredan al duplicar el nivel. Lo que este plan cambia en las copias está escrito con su valor.
13. **Nunca** hablarle al MCP por HTTP propio. Si el editor se cae: parar, dejar el informe de estado (§7.1) y no intentar recuperarlo con atajos (protocolo `unreal-crash-protocolo`).
14. **Sin commit.** Queda para Beltrán.
15. Textos dentro del visor en inglés, **como textura** (atlas o Canvas a render target), nunca `TextRender` ni UMG.

### 0.2 Prioridades y regla de corte
- **P0**: sin esto no hay V6 (columna vertebral y etapas). **P1**: lo que la hace "película" (final, resultados, look). **P2**: pulido que puede quedar para Beltrán.
- Cada tarea tiene un **tiempo estimado**. Si se pasa de **1,5 ×**, se aplica su **plan B** y se sigue. Nada bloquea la noche.
- **Línea de corte**: desde el final de la Fase B1 la V6 corre siempre de punta a punta. Si la noche se acaba, se cierra con lo último que quedó en OK (§3 y §7). Los últimos 90 minutos son siempre para la prueba de humo y el cierre.

### 0.3 Lectura previa y carpeta de trabajo
- **Antes de T00, leer**: `BRIEF-BELTRAN-2026-11-21.md`, `ANALISIS-V6.md`, `GUION-V6.md`, `CLAUDE.md`, `.claude/skills/unreal-vr/SKILL.md`, `docs/REGLAS-DE-ORO.md`. Antes de cada tarea, el tracker de los BP que nombra.
- Dos reglas de la memoria que este trabajo matiza, por el brief: se puede empaquetar e instalar **solo** la variante `v6`, como app aparte (§5.2); y se pueden usar subagentes **solo** para lo que no toca Unreal (§3.1).
- Fuentes y salidas: `VR_Test/Saved/ClaudeScripts/ObraV6/` (`src/`, `out/`, `caps/`). Al cierre se copian a `tools/bp_fuentes/ObraV6/`.
- Respaldos: `_Deprecated/respaldo-v6-2026-11-21/` (ignorada por git; verificar con `git check-ignore`).
- Constructor de BP: copiar como plantilla `tools/bp_fuentes/AttractWorlds/bp_builder.py` + `build_aw.py` (spec json de variables y componentes + un `.dsl` por grafo). Es el patrón con el que se hicieron `BP_AttractWorld_SC`, `BP_MindDirector_SC`, `BP_ICFlow_IC` y `BP_DemoFlow_SC`.

---

## 1. Arquitectura

### 1.1 Mapa de assets de la V6

```
/Game/SoulCharger/ObraV6/
├─ L_SoulCharger_V6                 el nivel persistente (arranque del APK v6)
├─ Maps/        V6_Hall · V6_Entering · V6_Recognizing · V6_Loving · V6_Attracting · V6_Surrounding
├─ Blueprints/  BP_ObraV6_SC              director (reloj, fases, velo, celdas, Alma, voz)
│               BP_SoulV6_SC              el alma del usuario y su anillo (carga, cometa, reposo)
│               BP_InstrPanel_V6_SC       panel de instrucciones (modelo Inner Canvas)
│               BP_StageHall_V6_SC        guion del Hall (pistas, paneles, nacimiento del alma)
│               BP_StageEntering_V6_SC    guion de Entering
│               BP_StageRecognizing_V6_SC guion de Recognizing
│               BP_StageLoving_V6_SC      guion de Loving
│               BP_LovingFocus_V6_SC      la mecánica de foco
│               BP_StageAttracting_V6_SC  guion de Attracting
│               BP_StageSurrounding_V6_SC guion de Surrounding
│               BP_ResultsV6_SC           panel de resultados
├─ Partitura/   BP_PartituraV6_SC (clase PrimaryDataAsset) · DA_Partitura_V6
├─ Materials/   M_V6Panel_SC · M_V6Text_SC · M_V6Mantle_SC · M_V6InstrFig_SC · M_V6TravelDust_SC
├─ Textures/    T_V6Texts (atlas) · T_V6Instr_Torso
└─ Audio/       VO/V6_*  ·  SFX/SFX_V6_*
```

### 1.2 El persistente y las celdas

**Una celda cargada a la vez** (`LoadLevelInstance` / `UnloadLevelInstance`), siempre debajo del velo pleno. Excepción: en el final conviven `V6_Surrounding` (el dibujo) y `V6_Hall` hasta los créditos.

| Nivel V6 | Se duplica de | Se quita en la copia | Se agrega o cambia |
|---|---|---|---|
| `L_SoulCharger_V6` | `Obra/L_SoulCharger_Obra` | `BP_Obra_SC`, `BP_ChargeFx_SC` ("AnilloCarga"), `BP_SoulFish_SC` ("Final_AlmaPez"), `BP_ResultsArt_SC` ("Final_Cuadro"), `BP_JourneyContent_SC` | `BP_ObraV6_SC`, `BP_SoulV6_SC`, `BP_ResultsV6_SC` (oculto), 2 × `BP_SeqRig_SC` (láser, con los valores de `DemoRig` / `DemoRigL` de `L_Demo_Menu`), 1 × `BP_UserTool_SC`, TargetPoints `V6LeadTP`, `V6SketchTP`, `V6SoulRestTP` |
| `V6_Hall` | `Hall/Maps/Test_Hall` | todo actor con tag `TestOnly` (incluye `BP_HallRunner_SC`) | `BP_StageHall_V6_SC`; valores de instancia de T20b |
| `V6_Entering` | `Demo/Maps/L_Demo_Breath` | `BP_DemoFlow_SC`, `BP_DemoCard_SC`, `BP_ShareButton_SC`, `BP_BioSensorArt_SC`, `BP_SeqRig_SC`, `BP_DemoVoice_SC`, `BP_DemoHudKit_SC`, `BP_SoulHUD3D_SC` (y sus actores hijos), `BP_FaceAnchor_SC`, `BP_BioHub`, `BP_DemoResults_SC`, `BP_DemoExit_SC`, `BP_DemoShots_SC`, `BP_MirrorLink_SC`, `BP_UserTool_SC`, fantasmas | `BP_StageEntering_V6_SC`; TP `v6_start` (en el `PlayerStart`), `sc0_alma_in`, `sc0_alma_side`, `sc0_charge`, `sc0_title`; tag `v6_amb` en `BP_DemoAmb_SC` |
| `V6_Recognizing` | `Demo/Maps/L_Demo_Heart` | lo mismo | `BP_StageRecognizing_V6_SC`; TP `v6_start`, `sc1_*`; tag `v6_amb` |
| `V6_Loving` | `Mechanics/Mind/Maps/Test_Mind_Still` | nada en T10; en **T23b** se quita `BP_MindDirector_SC_C_0` | `BP_StageLoving_V6_SC`; en T23b, `BP_LovingFocus_V6_SC` (con los valores de la instancia quitada); `BP_LovingCell_SC_C_0` a z 120; TP `v6_start`, `sc2_*` (ya existen) |
| `V6_Attracting` | `Mechanics/Harp/Maps/Test_Attract_ContraluzV4` | nada | `BP_StageAttracting_V6_SC`; `StartDelay` 99999 en `BP_AttractWorld_SC_C_0`; hang oculto y sin tick al nacer; TP `v6_start`, `sc3_*` |
| `V6_Surrounding` | `InnerCanvas/Maps/L_InnerCanvas` | `BP_ICFlow_IC`, `BP_ICLink_IC`, `BP_ICSpace_IC`, `BP_ICKeyboard_IC`, `BP_ICVoice_IC`, `BP_ICTutor_IC`, `BP_ICHudKit_IC`, `BP_ICAmb_IC`, `BP_SoulHUD3D_SC` (y sus hijos), `BP_FaceAnchor_SC`, `BP_BioHub`, `BP_DemoExit_SC`, los 3 `BP_ShareButton_SC`, los 2 `BP_SeqRig_SC`, `BP_QuestCtrl_SC_C_0` | `BP_StageSurrounding_V6_SC`; un `BP_DemoAmb_SC` con `SND_Demo_AmbSurrounding` (copiar los valores del de `L_Demo_Draw`), tag `v6_amb`; `HoldTime` 9 en `BP_TBDirector_NC_C_0`; TP `v6_start`, `sc4_*`, `v6_sketch_home` |

Posición por defecto de los TP que falten, relativa a `v6_start` (X adelante, Y derecha, Z arriba; son los desfases que usa la Obra): `sc<K>_alma_in` (220, 0, 125) escala 1 · `sc<K>_alma_side` (140, −300, 140) escala 0,6 · `sc<K>_charge` (253, 0, 157) escala 2,115 · `sc<K>_title` = el de la Obra para esa etapa (leerlo de `tools/bp_fuentes/obra/ensayo_place_<K>.py`).

### 1.3 El director `BP_ObraV6_SC`

Actor nuevo, escrito de cero con el constructor. Corre por **`Event Tick`** con `Dt = min(DeltaSeconds, 0,05) × Speed` (B13). Un solo reloj de fase `PT` y una función `GoFase(n)` que pone `Fase = n`, `PT = 0` e imprime la marca `V6 FASE <n> K=<K>`.

| Fase | Qué hace | Sale con |
|---|---|---|
| 0 Arranque | velo negro pleno · `LoadPartitura` · `HandsApply` · `Prewarm` (§T14) · carga `V6_Hall` | celda visible |
| 1 Hall | `HallIntro`; `FlowHall` (título, velo, nacimiento del alma, HUD) | `bHallDone` del `BP_HallDirector_SC` |
| 2 Velo cierra | velo al color de la etapa K (`Trans_VeloCierra`); `CellFadeAudio`; Alma `Disappear` al 60 % | velo pleno |
| 3 Velo pleno | descarga la celda anterior, carga la K, `RenderPct[K]`, título (`Trans_TituloRevelaA`, `Trans_TituloDur`); al estar visible: `PawnTo("v6_start")`, `StageCall(Prepare)` | celda visible **y** `PT ≥ Trans_VeloMinimo` (tope `Trans_CargaTope`) |
| 4 Abre y bienvenida | velo abre (`Trans_VeloAbre`); Alma `AppearAt("sc<K>_alma_in")` a `Alma_EntraTrasVelo`; `Say(VoWelcome[K])` a `Alma_VozRetardo` | fin de voz − `Instr_SolapeVoz` |
| 5 Instrucciones | `StageCall(Intro)`; Alma `MoveTo("sc<K>_alma_side")` | `bInstrReady` (tope `Instr_Tope[K]`) |
| 6 Práctica | `StageCall(Begin)`; Alma `Disappear` cuando deja de hablar por primera vez; a `Etapa_Tope[K]` → `StageCall(RequestEnd)` | `bStageDone` (tope: pedido + `Corte_Espera`) |
| 7 Cierre | `StageCall(Outro)` + lee los resultados de la etapa; Alma `AppearAt("sc<K>_alma_side")` a `Cierre_AlmaA`; `Say(VoClose[K])` a `Cierre_VozRetardo` | fin de voz − `Carga_SaleAntesFinVoz` |
| 8 Carga | K < 4: `Soul.Charge(K, sc<K>_charge, StageColor[K])` | `Soul.bBusy` false |
| 9 Invitación | `Say(VoInvite[K])` a `Invita_Retardo`; a fin de voz − `Invita_VeloAntesFinVoz` → K+1, fase 2 | — |
| 10 Carga final | (K = 4, viene de la fase 7) `Soul.FinalCharge`; `TB.SketchVanish`; entorno a oscuro (`Final_NegroRampa`); `Say(V6_61)` en el estallido | `Soul.Mode` = libre |
| 11 Viaje | `Soul.Depart`; polvo de viaje; oculta el entorno de `V6_Surrounding`; carga `V6_Hall`; `PawnTo(StopReturn)`; `Results.Build` por pasos; `TB.PlaceSketch` oculto | celda visible **y** `PT ≥ Final_Viaje` |
| 12 Regreso | `HallReturn` (`LeadActor` = `V6LeadTP`); `Soul.Follow(V6LeadTP)` | `bReturnDone` |
| 13 Resultados | `Soul.RestAt(V6SoulRestTP)`; `Results.Show`; Alma; `Say(V6_63)` con `Res_Voz63_Cues` → `Results.Light(k)`; `TB.SketchAppear` | fin de voz |
| 14 Explorar | láser; `Say(V6_64)`; `Results.Hover` | `Res_Explorar` o los 6 vistos + 3 s |
| 15 Compartir | botones; `Say(V6_65)`; ayuda `V6_66`; elección (tope `Res_Cortafuegos` → KEEP) | elección |
| 16 Salida | SHARE: `Soul.Follow(V6LeadTP)` + `HallExit`; KEEP: `Soul.KeepTo(cámara)` + `HallExit` | `bExitDone` |
| 17 Constelación | `Constellation`, `Soul.ToConst` (SHARE), voces, créditos | `Creditos_Dur` |
| 18 Fin | texto final + `Say(V6_71)`; fundido; a `Fin_Espera` → `OpenLevel(L_SoulCharger_V6)` | — |

**Funciones** (una por responsabilidad): `Boot` · `LoadPartitura` · `Prewarm` · `Run` (el `switch` de fases) · `GoFase` · `CellLoad` / `CellReady` / `CellUnload` / `CellFadeAudio` · `VeilTick` · `TitleTick` · `PawnTo` · `AlmaTick` (única que escribe la escala y el tinte de Alma) · `Say` / `VoiceFree` · `StageCall(Verbo)` y `StageRead` (el `switch` por K) · `AmbTick` · `HandsApply` / `HandsTick` · `FlowHall` · `FlowFinal` · `FlowTravel` · `FlowResults` · `FlowShare` · `FlowConst` · `DebugJump` · `Mark`.

**Se cosecha de `BP_Obra_SC`** (leer cada función con `read_graph_dsl` **a un archivo** en `src/harvest/` y adaptarla; no traerla al contexto entera): el manejo del velo (`FlowVeil`, parámetros de `M_TourVeil_SC`), el título (`TitleTP` y los `MI_TourTitle_*`), `AmbTick` / `AmbTo`, `HallStart` / `HallCheck` / `HudBirth` / `ApplySoulLook`, `RecenterSeated`, `ObraSay`, `FlowShare` / `ShareAnswer`, `FlowConst` / `CreditsShow`, el arranque de debug (`ObraDbgBoot`, lectura de `-ObraStart` y `-ObraSpeed`).

**Variables de autor** (instancia): `VoWelcome[5]`, `VoClose[5]`, `VoInvite[4]`, `VeilTop[6]`, `VeilHor[6]` (copiados de los `CTop` / `CHor` de los `BP_StageRunner_SC` de cada `Test_*`; índice 5 = final), `StageColor[5]` y `CavParam[5]` (copiados de `ChargeStart` de `BP_Obra_SC`), `RenderPct[7]`, `CellPath[6]`, `VoiceVol`, `SfxVol`.
**Debug**: `DebugStage` (−1 normal · 0–4 arranca en esa etapa · 5 carga final · 6 resultados), `Speed`, `bAuto` (simula al usuario; lo pasa a los guiones de etapa), y por línea de comandos `-V6Start=N`, `-V6Speed=N`, `-V6Auto`.

### 1.4 El contrato de etapa en la V6

El director solo conoce al **guion de etapa** (`BP_Stage<Etapa>_V6_SC`), y el guion es el único que conoce a las mecánicas. Mismo contrato de la Obra, con dos agregados:

| Llamada | Qué hace el guion |
|---|---|
| `StagePrepare(bRight, bAuto)` | recién cargada la celda y bajo el velo: mano, valores de la Partitura que empuja a la mecánica, oculta lo que no debe verse todavía |
| `StageIntro()` | **instrucciones**: abre el panel, dice sus voces, espera el gesto del usuario. Pone **`bInstrReady`** al confirmarse (o al tope) |
| `StageBegin()` | **práctica**: dice la frase que entrega el turno, arranca la mecánica y sus voces intermedias |
| `StageRequestEnd()` | pide a la mecánica que cierre por su camino. **Siempre** termina en `bStageDone` |
| `bStageDone` | lo pone el guion cuando la mecánica cerró y su imagen final está quieta |
| `StageOutro()` | las herramientas dejan las manos; deja listos los resultados (`Res*`) |

- El director los llama con un `switch` por K y un `GetActorOfClass` de la clase del guion (el patrón de `CallIntro` / `ReadDone` de la Obra). El guion nunca llama al director.
- Las voces de bienvenida, cierre e invitación las dice el director. Las de instrucción y las intermedias las dice el guion, todas por `BP_Alma_SC.SayClip` (el guion la busca por clase).
- Cada guion tiene `bAuto`: simula al usuario (zona forzada, notas automáticas, foco forzado, trazo sintético) para la prueba de humo y la medición sin nadie.

### 1.5 El alma `BP_SoulV6_SC`

Un solo actor, en el persistente, para todo lo que hoy hacen `BP_ChargeFx_SC` y `BP_SoulFish_SC` (B01, B07–B09).

- **Componentes** (copiar mallas, materiales y valores de `BP_ChargeFx_SC`; leer su lista de componentes y `chargefx_all.txt`): `Body` (la malla de `BP_ChargeSoul_SC`) · `RingPivot` → `Ring` (`SM_ChargeRing_SC` con sus dos materiales) · `Halo` (`M_ChargeHaloTint_SC`) · `PopCore` / `PopWave` (`M_ChargeHalo_SC`) · `Trail` (la estela de `BP_SoulFish_SC`) · `Essence` (`NS_ThoughtMotes_SC`, como lo usa `MdDeliver`).
- **Dos MID del cuerpo creados una sola vez**: normal (`M_ProtoSoul`) y sin prueba de profundidad (`M_ProtoSoul_HUD`). Una única función `SoulPush` escribe los mismos parámetros en los dos. `FloatScale` se interpola con la escala del actor (0,05 en el HUD → 0,5 en grande) para que no haya salto.
- **En reposo, el HUD muestra su propio anillo y su propia ameba** (`Ring` y `RingSoul` de `BP_SoulHUD3D_SC`), como hoy. El relevo se hace **en el mismo cuadro, en el mismo lugar, al mismo tamaño y con el mismo material**: el actor aparece sobre el `RingSoul` del HUD, el HUD oculta los suyos, y recién entonces vuela. A la vuelta, al revés. Es invisible porque no cambia nada de lo que se ve.
- **Ley de movimiento**: nunca se le asigna una pose. Cada orden guarda la pose actual `P0` y avanza un parámetro por tiempo (ease in-out) hacia un destino **que se vuelve a leer cada cuadro** (el HUD se mueve con la cabeza). El seguimiento del cometa usa frenada física (velocidad ∝ √distancia, con piso).
- **Cavidades acumuladas**: al cerrar la carga K, la cavidad K queda encendida en el anillo grande y en el del HUD (hoy `ResetRings` las apaga).

| Orden (función pública) | Qué hace | Tiempos (Partitura) |
|---|---|---|
| `Born(Chosen)` | Hall: aparece sobre el alma elegida con su aspecto (`ApplySoulLook`), que se oculta en ese cuadro; el anillo se forma | `Hall_AnilloForma` |
| `Blink(k)` | parpadea la cavidad k (k = 5: todas) | `Hall_Parpadeo` |
| `GoHud()` | vuela al lugar del `RingSoul` del HUD achicándose; al llegar, relevo y rebote | `Hud_Vuelo` |
| `Charge(K, TP, Color)` | relevo en el HUD → aviso → vuelo al TP → llenado con esencia → asiento → vuelta → nido | `Carga_Aviso`, `Carga_Vuelo`, `Carga_Dur[K]`, `Carga_Asienta`, `Carga_Vuelta`, `Carga_Nido` |
| `FinalCharge(TP)` | relevo → vuelo → llenado de la quinta → giro creciente → estallido → el anillo se desprende → queda libre | `Carga_Dur[4]`, `Final_Giro`, `Final_AnilloSuelta`, `Final_Pausa` |
| `Depart()` | anticipo, estela, y pasa a ir **pegada a la cámara** (adelante 6 m, arriba 0,6 m, con vaivén) | `Final_Anticipo` |
| `Follow(Actor)` | sigue a un actor con frenada física (regreso, SHARE) | — |
| `RestAt(TP)` | se posa y queda respirando | `Res_AlmaPosa` |
| `ToConst(TP)` / `KeepTo(Camera)` | llega a la constelación / va al pecho y se disuelve con pulso háptico | `Const_AlmaLlega`, `Comp_Guarda` |

Salidas: `bBusy`, `Mode`. Sonidos: variables de `SoundBase` disparadas en los instantes de la tabla (nunca al revés).
Perillas de aspecto (instancia; valores de partida en T30): `LookFresnel`, `LookEdge`, `LookRimSat`, `LookBright`, `HaloSat`, `HaloGlow`, `HaloOpacity`.

### 1.6 El panel `BP_InstrPanel_V6_SC`

Se construye desde una copia de `ic_tutor2_dsl.py` + `ic_spec_tutor.py` con las rutas de V6. Los guiones lo **spawnean** al abrir y lo destruyen al cerrar (evita la trampa de los componentes vacíos en instancias colocadas).

- **Geometría** (copiada de la instancia de Inner Canvas): `Dist` 150, `Below` 2, `FrameW` 137, `FrameH` 75, radio 6, borde 0,45, opacidad de fondo 0,272, entrada 0,5 s, salida 0,45 s. Se orienta con el yaw de `v6_start` (no con el de la cabeza): siempre queda frente al asiento.
- **Texto**: atlas `T_V6Texts` (Avenir Book, generado con una copia de `tools/innercanvas/gen_texts_ic.py`): título de etapa a 6 cm, línea de paso a 4,4 cm, etiquetas a 4 cm, pistas a 3,6 cm.
- **API**: `PanelOpen(TitleKey, Steps)` · `PanelLine(LineKey)` · `PanelLabel(k, bOn)` · `PanelDemo(DemoId)` · `SetLive(float)` (radio del aro que respira o late) · `PanelStepOk()` (borde 0,3 s + `SFX_V6_StepOk`) · `PanelClose(bGiveOut)` (con `bGiveOut`, el aro sale hacia `GiveTarget` mientras el marco se funde) · `bOpen`.
- **Maquetas** (`DemoId`), todas con actores reales animados por script, como `DemoStep` de Inner Canvas:

| Id | Maqueta | Piezas |
|---|---|---|
| 1 | el mando va hacia una luz y la toca | `BP_QuestCtrl_SC` propio (escala 1,8) + un plano con `M_V6InstrFig_SC` (disco de luz) |
| 2 | apuntar y gatillar | el mando con `SetTrigger(0,5 + 0,5·sin(5T))` + línea fina + disco; etiquetas *Point*, *Pull the trigger* |
| 3 | sensor al abdomen | plano con `T_V6Instr_Torso` + el mando que se desliza y se apoya plano + punto de luz que después es aro (`SetLive`) |
| 4 | sensor al corazón | lo mismo, con el punto a la izquierda del pecho; el aro late |
| 5 | foco | una esfera chica con `M_MindMote_SC` + 6 puntos + línea de mirada que se posa y se va (ciclo de 8 s) |
| 6 | golpear el hang | el mando baja y toca un disco: onda chica, onda grande (ciclo de 4 s) |
| 7 | dibujo | la maqueta de Inner Canvas tal cual: `BP_DrawPalette_SC` a 0,91, mando a 1,8, etiquetas, mantos y `DemoStep` |

- Al esconderse apaga su colisión (R17).

### 1.7 La Partitura V6 (`DA_Partitura_V6`)

Clase nueva `BP_PartituraV6_SC` (no se agregan filas a `BP_Partitura_SC`). La leen el director y los guiones de etapa al arrancar. Definición en `tools/unreal/partitura_v6_def.py` → `docs/obra-v6/PARTITURA-V6.md` (copias de `partitura_def.py` y `gen_partitura_doc.py`).

| Grupo | Fila | Valor | Qué hace |
|---|---|---|---|
| Inicio | `Titulo_RevelaIni/Fin` · `Bajada_RevelaIni/Fin` · `Logos_RevelaIni/Fin` | 3 / 6,5 · 5 / 7,5 · 6 / 8 | iguales a la Obra |
| | `Titulo_SaleIni` · `Titulo_SaleFin` · `Titulo_Fin` | 10 · 12,5 · 13 | el título sale antes (C01) |
| | `Hall_VeloAbreIni/Fin` · `Hall_IntroA` | 3,5 / 5,5 · 3 | iguales |
| | `Hall_AnilloForma` · `Hall_Parpadeo` · `Hud_Vuelo` · `Hall_AyudaA` | 1,2 · 0,5 · 1,6 · 10 | el alma en el Hall; cuándo suenan las ayudas `V6_04h` y `V6_05h` |
| Transición | `Trans_VeloCierra` · `Trans_TituloRevelaA` · `Trans_TituloDur` · `Trans_VeloMinimo` · `Trans_VeloAbre` · `Trans_CargaTope` | 2,5 · 0,6 · 1,2 · 3,0 · 2,5 · 8 | §3.1 del guion |
| Alma | `Alma_EntraTrasVelo` · `Alma_VozRetardo` · `Instr_SolapeVoz` | 1,0 · 1,0 · 1,5 | bienvenida |
| | `Cierre_AlmaA` · `Cierre_VozRetardo` | 0,2 · 0,8 | cierre |
| | `Invita_Retardo` · `Invita_VeloAntesFinVoz` | 0,3 · 1,2 | invitación |
| Etapa (×5) | `Instr_AyudaA` | [12, 12, 0, 10, 12] | cuándo suena la ayuda |
| | `Instr_Tope` | [45, 40, 30, 22, 45] | tope de instrucciones |
| | `Etapa_Tope` | [110, 105, 90, 95, 135] | pedido de cierre |
| | `Corte_Espera` | 45 | tope de seguridad tras el pedido |
| Carga | `Carga_SaleAntesFinVoz` · `Carga_Aviso` · `Carga_Vuelo` | 1,0 · 0,35 · 1,2 | |
| | `Carga_Dur` | [3,5, 3,5, 3,5, 3,5, 4] | llenado |
| | `Carga_Asienta` · `Carga_Vuelta` · `Carga_Nido` | 0,6 · 1,2 · 0,3 | |
| Entering | `Entering_Explora` · `Entering_Ciclos` · `Entering_CuentaAntes` | 20 · 5 · 0,2 | exploración; ciclos del pacer (3 + largo + suspiro); margen entre "one" e "Inhale" |
| Recognizing | `Recog_Poema1A` · `Recog_Poema2Min` | 40 · 10 | |
| Loving | `Loving_Tut` | [0,5, 6,5] | pasos del panel narrativo |
| | `Loving_InicioTope` · `Loving_Gracia` · `Loving_Voz36A` · `Loving_Voz37A` · `Loving_CierreQuieto` | 10 · 35 · 40 · 62 · 4 | |
| | `Loving_DistraeA` · `Loving_DistraeEntre` | 3 · 20 | ayuda por distracción |
| Attracting | `Attr_HangSube` · `Attr_PoemaA` · `Attr_PoemaTope` · `Attr_AyudaInactivo` · `Attr_FraseSola` · `Attr_Voz45A` · `Attr_HangSeVa` | 2,4 · 35 · 50 · 15 · 35 · 6 · 6 | |
| Surrounding | `Surr_Tut` | [0,8, 4,6, 9,4, 13,6, 21,8] | tutorial |
| | `Surr_AyudaA` · `Surr_Poema1A` · `Surr_Poema2A` · `Surr_AvisoAntes` · `Surr_Presenta` | 12 · 35 · 80 · 20 · 9 | |
| Final | `Final_Giro` · `Final_NegroRampa` · `Final_AnilloSuelta` · `Final_Pausa` · `Final_Anticipo` · `Final_Viaje` | 3 · 3 · 1,2 · 0,8 · 0,3 · 9 | §10 del guion |
| Resultados | `Res_PanelA` · `Res_AlmaA` · `Res_AlmaPosa` · `Res_Voz63_Cues` · `Res_Explorar` · `Res_AyudaA` · `Res_Cortafuegos` · `Res_Tope` | 0,6 · 1,2 · 1,5 · [5 marcas del clip] · 18 · 8 · 25 · 120 | |
| Compartir | `Comp_Nado` · `Comp_Guarda` · `Salida_HallA` | 4 · 0,9 · 0,5 | |
| Cierre | `Const_AlmaLlega` · `Const_Voz` · `Const_TrasVoz` · `Creditos_Dur` · `Fin_Espera` · `Fundido_Dur` | 5 · 6 · 0,6 · 45 · 20 · 3,5 | |

Los tiempos internos de las mecánicas (fases del pacer, `ApproachTime`, coda del hang) siguen siendo perillas de su instancia, como en la Obra.

### 1.8 Variante de APK y prueba de humo
- `tools/unreal/empaquetar_obra.py`: variante **`v6`** → `pkg="com.almadigital.soulchargerv6"`, `nombre="Soul Charger V6"`, `carpeta="Android_ObraV6"`, `maps` = el persistente + las 6 celdas, `mapa_inicio="/Game/SoulCharger/ObraV6/L_SoulCharger_V6.L_SoulCharger_V6"`. Sigue el camino de las variantes de Quest (sin los cambios de PICO).
- `tools/unreal/instalar_quest.ps1`: aceptar `-Variante v6`.
- `tools/unreal/smoke_obra_v6.py`: copia de `smoke_obra.py` con el mapa V6, `-V6Auto -V6Speed=4` y las marcas `V6 FASE 0…18` en orden, `V6 CELL <nombre>` seis veces y `V6 END`; falla ante cualquier error de Blueprint.

---

## 2. Tareas

Formato: **objetivo · toca · pasos · hecho · riesgo / plan B · respaldo**. (min) = tiempo estimado.

### Fase 0 · Preparación (serie)

**T00 · Estado y respaldos** (P0, 15 min)
- Pasos: `SceneTools.get_current_level` y `is_dirty` · `git status --porcelain > out/git_antes.txt` · crear `_Deprecated/respaldo-v6-2026-11-21/` y copiar, con su ruta relativa: `BP_Harp_SC.uasset`, `BP_AttractWorld_SC.uasset`, `BP_MindDirector_SC.uasset`, `Test_Attract_ContraluzV4.umap`, `Test_Mind_Still.umap`, `L_InnerCanvas.umap`, toda `Content/InnerCanvas/Blueprints/`, `Plugins/SC_*/Content/Blueprints/`, `tools/unreal/empaquetar_obra.py`, `tools/unreal/instalar_quest.ps1`, `VR_Test/Config/DefaultEngine.ini` (mucho de esto **no tiene commit**: git no lo recupera).
- Hecho: la carpeta existe, `git check-ignore` la reconoce, y hay un `manifest.txt` con tamaños y fechas.

**T01 · Lecturas en vivo que faltan** (P0, 25 min) — solo lectura, con filtros, resultados a `out/t01.json`
1. ¿`L_SoulCharger_Obra` tiene subniveles registrados? `get_properties` sobre `…L_SoulCharger_Obra:LevelStreamingDynamic_0` (si existe, anotar cuántos).
2. `CTop` / `CHor` de los `BP_StageRunner_SC` de `Test_Breath`, `Test_Heart`, `Test_Mind`, `Test_Sequencer`, `Test_Draw` (buscar primero en `VR_Test/Saved/ClaudeScripts/Obra/ensayo_export.json`; si no están, cargar cada nivel con `is_dirty` limpio y leer).
3. De `BP_Obra_SC`: `StageColor` y `CavParam` por etapa, y `read_graph_dsl` a archivo de las funciones de §1.3 (`src/harvest/*.dsl`).
4. De `Test_Attract_ContraluzV4`: lista de actores; de `BP_AttractWorld_SC_C_0`: `StageTime`, `EndHold`, `StartDelay`, `CodaFrom`, `CodaTo`, `TorFrom`, `TorTo`, `Mode`, `MsaaStage`, `EyePos`; transform del hang.
5. De `Test_Mind_Still`: propiedades con valor distinto del CDO en `BP_MindDirector_SC_C_0`, `BP_FluidMedium_SC_C_0`, `BP_LovingCell_SC_C_0`.
6. De `BP_Harp_SC`: nombres de las funciones que montan los mandos, esconden las manos y agregan el contexto de input (`get_node_infos` filtrado por función).
7. De `BP_TBDirector_NC`: cómo queda el dibujo al terminar la presentación (visible o no) y las firmas de `SketchVanish`, `SketchAppear`, `PlaceSketch`.
- Hecho: `out/t01.json` completo. Lo que no se pueda leer se anota y la tarea que lo usa aplica su plan B.

### Pista paralela (sin Unreal; hasta 2 subagentes a la vez)

**P1 · Voces** (P0, 40 min)
- Script `tools/obra_v6/gen_vo_v6.py` (copia de `tools/bp_fuentes/vo_final/gen_vo.py`) con la lista de `GUION-V6.md` §12 en `tools/obra_v6/vo_v6.json`.
- Receta única del guion §12. Clave en `~/.secrets/elevenlabs.txt` (no copiarla ni imprimirla). Salida `pcm_24000` → wav mono en `Recursos/Audio/V6/VO/`. **Ningún proceso** (ni normalización, ni filtros, ni recortes de silencio).
- `V6_07` y `V6_63` con el endpoint `with-timestamps`: cortar `V6_07` en `a…e` en el punto medio de cada pausa; escribir en `vo_v6.json` las marcas de inicio de *breath, heartbeat, focus, melody, what you carry* (→ `Res_Voz63_Cues`) y la duración de cada clip.
- Hecho: 86 wav + `vo_v6.json` con duraciones. Escuchar 3 al azar (o medir que no estén vacíos ni saturados).
- Plan B: si la API falla o se acaba la cuota, las líneas con origen `=` usan el asset existente indicado en §12 del guion; las `≈` usan el asset de origen aunque el texto difiera; las `nueva` quedan mudas y **se anota en el informe**.

**P2 · Efectos de sonido** (P1, 30 min)
- `tools/obra_v6/gen_sfx_v6.py`: `POST /v1/sound-generation` con los prompts y duraciones de `GUION-V6.md` §13, `prompt_influence` 0,4. Convertir a wav (solo cambio de formato) en `Recursos/Audio/V6/SFX/`. Dos tomas de cada uno; elegir la que no tenga golpes ni cortes al final.
- Plan B: placeholders actuales (`Charge1`, `ProtoSelect`, `SBubbleHoverOn/Out`) hasta que existan.

**P3 · Atlas de textos y figura** (P0, 40 min)
- `tools/obra_v6/gen_texts_v6.py` (copia de `tools/innercanvas/gen_texts_ic.py`): atlas `T_V6Texts.png` 2048² + `texts_rects_v6.json`. Textos exactos:
  - Títulos: `CHOOSE YOUR HAND` · `CHOOSE YOUR SOUL` · `ENTERING` · `RECOGNIZING` · `LOVING` · `ATTRACTING` · `SURROUNDING`
  - Líneas: `Touch the light with the hand you want to use` · `Point at a soul and pull the trigger` · `Rest your sensor on your belly` · `Breathe slowly. The circle follows you` · `Place your sensor on your heart` · `Look at the light and stay with it` · `If you drift away, just come back` · `Strike a note with the tip of your controller` · `This is your palette and your brush` · `Touch the palette to choose` · `Hold the trigger and draw`
  - Etiquetas: `Point` · `Pull the trigger` · `Color` · `Brush` · `Size` · `Undo` · `Redo`
  - Pistas: `Touch the bell and hold` · `Point to look closer`
  - Final: `You can take off your headset now.`
- `T_V6Instr_Torso.png` (1024², fondo transparente): torso de frente en **línea blanca fina** (hombros, costados, línea de las costillas), sin rostro ni detalle, hecho con PIL (curvas Bézier). Dos anclas documentadas en un json: abdomen y corazón.
- Hecho: los PNG abren, el texto no se corta, y cada clave tiene su rectángulo.

**P4 · Herramientas** (P0, 30 min)
- `tools/unreal/partitura_v6_def.py` (tabla de §1.7), `tools/unreal/smoke_obra_v6.py`, variante `v6` en `empaquetar_obra.py` (probar `--variante v6 --en-seco`), `-Variante v6` en `instalar_quest.ps1`, `tools/obra_v6/medir_v6.sh` (copia de `medir_v4.sh` / `medir_app.sh` de `VR_Test/Saved/ClaudeScripts/AttractWorlds/`).

**P5 · Esqueletos de documentación** (P2, 15 min): trackers vacíos de cada BP nuevo en `.claude/skills/unreal-vr/blueprints/` y `docs/obra-v6/GUIA-V6.md`.

### Fase A · Columna vertebral (serie)

**T10 · Niveles de la V6** (P0, 50 min)
- Pasos:
  1. Siete `AssetTools.duplicate` **directos** (tabla §1.2), con el nivel de origen **no** abierto en el editor. Después de cada uno, `save_assets([nuevo])`.
  2. Por cada copia: `is_dirty` del actual → `load_level` → contar actores → quitar lo de la columna "se quita" (en las copias está previsto; **en los originales no se quita nada**) → agregar los TP → contar → guardar.
  3. En `L_SoulCharger_V6`, si T01 encontró subniveles registrados: poner `bInitiallyLoaded` y `bInitiallyVisible` en false en cada `LevelStreamingDynamic_N` de la copia (gotcha 106–107).
- Hecho: los 7 niveles abren sin errores en el log; conteos en `out/t10.json`; los niveles de origen siguen sin cambios (`git status` no los marca).
- Riesgo: R02. Plan B si un duplicado falla dos veces: no insistir. Usar como celda el nivel de la Obra equivalente (`Test_Breath`, `Test_Heart`, `Test_Mind`, `Test_Draw`) **sin modificarlo**: el director descarta al cargar los actores con tag `TestOnly` (como hace `DestroyTestOnly` en la Obra) y el guion de etapa de V6 se spawnea en runtime en vez de estar colocado. Anotarlo en el informe.

**T11 · Partitura V6** (P0, 30 min)
- `BP_PartituraV6_SC` (PrimaryDataAsset, mismas opciones que `BP_Partitura_SC`: leer su tracker) con las filas de §1.7 → compilar → `DA_Partitura_V6` con los valores → `gen_partitura_doc` → `docs/obra-v6/PARTITURA-V6.md`.
- Hecho: `get_properties` del DA devuelve las filas. Trampa conocida: el DSL quita los guiones bajos (`Carga_Dur` se lee `GetCargaDur`).

**T12 · El alma `BP_SoulV6_SC`** (P0, 80 min)
- Pasos: leer `BP_ChargeTest_SC.md`, `chargefx_all.txt` y los componentes de `BP_ChargeFx_SC` y `BP_SoulFish_SC` → spec de componentes y variables → funciones de §1.5 (una por orden + `SoulStep` + `SoulPush` + `RingStep` + `FxStep`) → compilar → colocarla en `L_SoulCharger_V6` → nivel de prueba `ObraV6/Maps/Test_SoulV6` (duplicado de `Shared/QuestController/Test_QuestCtrl` + HUD + un TP) con un evento de teclado que llame `Charge(0)`, `FinalCharge`, `Depart`.
- Hecho: en PIE de `Test_SoulV6`, serie de 8 capturas de `Charge(0)` (una cada 0,9 s): no hay cuadro sin alma ni cuadro con dos; la cavidad 0 queda encendida en el HUD; `FinalCharge` deja el alma libre y sin anillo. 0 errores.
- Plan B (si el vuelo desde el HUD no queda limpio en 2 intentos): el alma nace a escala 0 en el lugar del HUD con un destello de `PopWave` y crece mientras vuela (sigue siendo un solo actor, sin la coreografía vieja de colapso y renacimiento).

**T13 · El panel `BP_InstrPanel_V6_SC`** (P0, 80 min)
- Pasos: importar `T_V6Texts` (grupo UI, sin streaming, con mips: copiar los ajustes de `T_ICTexts`) y `T_V6Instr_Torso` · `duplicate` directo de `M_ICPanel_IC`, `M_ICText_IC`, `M_ICMantle_IC` a `ObraV6/Materials/` y repuntar el atlas · `M_V6InstrFig_SC` (unlit, translúcido: disco, aro y onda por parámetros `Radius`, `Width`, `Fill`, `Fade`; copiar el Custom de `M_ChargeHalo_SC`) · construir el BP desde la copia recortada de `ic_tutor2_dsl.py` (fuera: cartas, pistas de idioma, aviso de borde, `FrameShow`) · maquetas 1–7.
- Hecho: en `Test_SoulV6`, abrir por teclado y capturar las maquetas hechas; el texto se lee entero y el marco mide 137 × 75 a 150 cm (medir con `get_actor_bounds`).
- En esta tarea se hacen el marco, el texto, `SetLive`, `PanelStepOk`, `PanelClose` y las maquetas **2, 3 y 7** (las que más pesan). Las maquetas 1, 4, 5 y 6 se hacen en la Fase B3, cada una con su etapa.
- Plan B por maqueta: si una no queda en 15 min, el panel va con el título y la línea de texto, sin maqueta; el avance por gesto no depende de ella.

**T14 · El director `BP_ObraV6_SC`** (P0, 110 min)
- Pasos:
  1. Spec + fases 0–9 de §1.3 con las funciones cosechadas.
  2. `Prewarm`: bajo el velo negro del arranque, mostrar 2 cuadros, a 30 cm de la cámara y a escala 0,01, un plano con cada material translúcido de la V6 (panel, texto, manto, figura, halo, estela, ventanas de resultados) y destruirlos (B10).
  3. `HandsApply`: copiar `FHands` de `ic_flow2_dsl.py` (malla `SKM_ICMano8_R/L`, `MI_Hand_SC`, escala 0,9) y, en `HandsTick`, `PoseAlphaIndexCurl` ← `IA_Shoot_*` con `FInterpTo` 16.
  4. `RenderPct` por etapa con `xr.SecondaryScreenPercentage.HMDRenderTarget` (como `RenderPctStep` de la demo), aplicado con el velo pleno.
  5. Guion de etapa **de prueba** `BP_StageStub_V6_SC` (cumple el contrato con esperas de 3 s) para probar la columna antes de tener las etapas.
- Hecho: PIE de `L_SoulCharger_V6` con `DebugStage` 0 y el stub: marcas `V6 FASE 2…9` en orden para K = 0…3, una sola celda cargada a la vez (censo de niveles en el log), Alma aparece dos veces por etapa, la carga corre. Captura del velo con el título y de la apertura.
- Riesgo: R09. Plan B de carga: si `UnloadLevelInstance` deja algo vivo, descargar con el velo pleno y esperar 2 cuadros antes de cargar la siguiente.

**→ Hito H1** (fotos): velo con título, Alma en bienvenida, el alma saliendo del HUD, la carga con dos cavidades.

### Fase B1 · Primera pasada: la obra entera con guiones mínimos (serie)

Objetivo: **que la V6 corra de punta a punta lo antes posible**, con las mecánicas reales y los paneles en su forma más simple. Cada guion mínimo es el esqueleto del guion completo de la Fase B3 (se amplía, no se tira).

Forma común del guion mínimo: `StagePrepare` (mano) · `StageIntro` (abre el panel con el título y **una** línea, dice la voz de instrucción, y a los 8 s pone `bInstrReady`) · `StageBegin` (arranca la mecánica por su contrato) · `StageRequestEnd` · `bStageDone` (el de la mecánica) · `StageOutro`.

| Tarea | Guion mínimo | Mecánica y cómo se la maneja | min |
|---|---|---|---|
| **T20a · Hall mínimo** (P0) | `BP_StageHall_V6_SC`: mano elegida → `UserTool.ShowMando` + `ToSensor`; alma elegida → `Soul.Born`; `bHudBorn` → `Soul.GoHud`. Voces del Hall reemplazadas en la instancia (lista en T20b). Sin paneles todavía | `BP_HallDirector_SC` de la copia, sin tocar | 35 |
| **T21a · Entering mínimo** (P0) | línea *Rest your sensor on your belly*, `V6_11` | `BP_BreathStage_SC`: `StageIntro` / `StageBegin` / `StageRequestEnd` / `bStageDone` / `StageOutro` | 25 |
| **T22a · Recognizing mínimo** (P0) | línea *Place your sensor on your heart*, `V6_21` | `BP_HeartManager_SC`, mismo contrato | 25 |
| **T23a · Loving mínimo** (P0) | línea *Look at the light and stay with it*, `V6_31` | `BP_MindDirector_SC` Mode 1 **tal cual** en la copia (arranca solo al cargar; el guion solo lee `bStageDone`). En esta pasada **no** se quita ese actor de `V6_Loving`: se quita en T23b | 20 |
| **T24a · Attracting mínimo** (P0) | línea *Strike a note with the tip of your controller*, `V6_41` | `BP_AttractWorld_SC`: `StartDelay` 99999 en la instancia y `StageBegin` lo pone en 0; `StageRequestEnd` → `StageTime` = `PhaseT`; `bStageDone` el suyo. Sin salida del hang todavía | 30 |
| **T25a · Surrounding mínimo** (P0) | línea *Hold the trigger and draw*, `V6_54` | `BP_TBDirector_NC`: su contrato + `SetHandedness` | 30 |

- Hecho (toda la fase): PIE de `L_SoulCharger_V6` con `bAuto` y `DebugStage` −1 llega a la fase 9 de K = 3 y a la fase 7 de K = 4 con las marcas en orden y **una celda a la vez**. 0 errores de Blueprint.

**→ Hito H1c** (fotos): una captura por etapa con su panel mínimo.

### Fase B2 · El final y los resultados (serie)

Es **el glitch más importante del pedido**: va antes de completar las etapas.

**T26 · El final continuo** (P0, 90 min)
- Toca: `FlowFinal` y `FlowTravel` del director; `BP_SoulV6_SC`; `M_V6TravelDust_SC` (copia de `MI_AttractDustComet_SC` / `M_AttractDust_SC` sobre `SM_DrawDust_SC`, pegado a la cámara, velocidad por parámetro).
- Pasos: secuencia de `GUION-V6.md` §10. El oscuro del entorno es el velo en modo "solo entorno" (como `FinalLook` de la Obra: el alma y su anillo se dibujan por encima). En el viaje: ocultar y apagar el tick de los actores de `V6_Surrounding` salvo `BP_TBDirector_NC` y su mesa; `CellLoad(V6_Hall)`; `PawnTo(StopReturn)`; `HallReturn` con `LeadActor` = `V6LeadTP`; el alma pasa de "pegada a la cámara" a `Follow(V6LeadTP)` **interpolando**.
- Hecho: PIE desde `DebugStage` 5: **tira de 10 capturas** de F = 0 a F = 33 s. En ninguna falta el alma, en ninguna hay dos, no hay velo que cierre y abra, el Hall no se ve apagado con el oscuro ya levantado. Marcas `V6 FASE 10, 11, 12` en orden.
- Plan B: si la celda del Hall tarda más que `Final_Viaje`, el viaje se alarga solo (sale por evento). Si el polvo de viaje no queda, viaje solo con el cometa y su estela sobre negro.

**T27 · Resultados, SHARE, constelación y créditos** (P0, 100 min)
- `BP_ResultsV6_SC` desde `results_dsl.py` con las mallas `SM_DemoResults_*`: ventanas BREATH (`WinBreath`), HEART (`WinPulse`), FOCUS (`WinEEG`), MELODY (`WinCalm`, la alta). Canvas a 2 px/mm reducido a 1 px/mm, Quicksand, rótulos de 24–26 mm. `Build(step)` arma **una ventana por cuadro**, oculto, durante el viaje. Franja de texto al pie del marco (letra de 26 mm) con los seis pares de `GUION-V6.md` §11.2, horneados en el Canvas una vez.
- Composición de §11.1 del guion, relativa a `StopCard`: panel a 160,95 cm y 8 cm abajo (valores de la demo) · `V6SoulRestTP` a 27° izquierda, 1,5 m, alma de 16 cm · `V6SketchTP` a 27° derecha, 1,5 m, dibujo en esfera de 36 cm a 12°/s · Alma a 45° izquierda, 2,2 m, escala 0,5 · botones a 1,5 m, 42 cm abajo, ±16 cm, inclinación 15°.
- Apuntar: planos de colisión por ventana y dos esferas invisibles (alma, dibujo), tag `Aimable`, tipo `ECC_Destructible`; `SeqRig.ResultsBeam(true)` solo en la mano elegida; `Results.Hover(id)`.
- SHARE / KEEP: `FlowShare` cosechado, con `BP_ShareButton_SC` (texturas de botón: `SHARE` existe; `KEEP` → generar su textura con el generador de botones de la demo, `tools/bp_fuentes/Demo/gen_text.py`). Cortafuegos → KEEP. `bExitDone` en false antes de `HallExit` (B19).
- Constelación y créditos: `FlowConst` cosechado; el alma llega con `ToConst` (sin teleport); `Creditos_Dur` 45; texto final + `V6_71`.
- Si una etapa todavía no entrega su dato (guiones mínimos de la Fase B1), su ventana muestra `--`, como hace la demo sin señal.
- Hecho: PIE desde `DebugStage` 6, las dos ramas (SHARE y KEEP): capturas de la composición completa, de un hover (con la frase legible) y del final. Sin errores.
- Plan B: si el panel nuevo no queda, usar `BP_DemoResults_SC` **sin modificar** con sus tres ventanas (respiración y pulso reales; la tercera oculta) y la composición nueva.

**→ Hito H2**: la V6 completa y continua corre en PIE con `bAuto`. **Prueba de humo (T40) y primera medición en el visor (T41) aquí**, antes de seguir: los números de rendimiento deciden cuánto se le puede pedir a cada etapa en la Fase B3.

### Fase B3 · Segunda pasada: cada etapa completa (serie, en este orden)

Cada tarea amplía el guion mínimo de la Fase B1 hasta lo que dice `GUION-V6.md`. Después de cada una, la V6 sigue corriendo de punta a punta.

**T21b · Entering completo** (P0, 60 min)
- `BP_StageEntering_V6_SC` desde `flow_dsl.py` (`BreathTick`, `BreathCue`, `BreathSay`, `HandsBack`): sin `GrabStep`, sin resultados, sin `OpenLevel`. Secuencia de `GUION-V6.md` §5. `StagePrepare` empuja `Entering_Explora` → `BP_BreathStage_SC.ExploreTime` y `Entering_Ciclos` → `Cycles` del pacer, y la mano → `BreathRig.SetHandedness`.
- `V6_15b` se dispara en el arranque del pacer; `V6_15a` a ese instante − (duración + `Entering_CuentaAntes`).
- Resultados: `ResScores` = `GetCycleScores`.
- Hecho: PIE con `bAuto`: panel 2 pasos → esfera → 5 ciclos con su voz → `bStageDone` → carga. Capturas del panel (pasos 1 y 2) y de la esfera.

**T22b · Recognizing completo** (P0, 45 min)
- `BP_StageRecognizing_V6_SC` desde `HeartTick` y `HeartFig`. Secuencia de §6 del guion. `HM.SetAutoHand(false)` + `SetRightHand`. Resultado: `ResBeats` = `BeatCount`.
- Hecho: PIE con `bAuto`: aro que late en el panel, sube la esfera, tres voces, cierre solo.

**T23b · Loving de foco** (P0, 110 min)
- `BP_LovingFocus_V6_SC`: copia recortada de `mind_src.dsl` con el constructor de `MindVersions`. Funciones: `LfEye` (= `MdEye`) · `LfGaze` (= `MdGaze` apuntado a la célula central, `GazeDeg` 10, `GazeOut` 14) · `LfFocus` (`Focus` = `FInterpTo` hacia `mirando ? q : 0`, sube en 0,7 s, baja 4 × más rápido) · `LfStill` (= `MdStill` con `cf ← SS(FocusNeed−0,15, FocusNeed+0,15, Focus)`, `FocusNeed` 0,6) · `LfDeliver`, `LfMain`, `LfLook` (luz += `FocusLight` 0,6 × `Focus`; `Agitation` = lerp(1 → 0,35, `Focus`); `NoiseAmount` × (1 + `NoiseStir` × (1 − `Focus`)); fluido `SetEEG(Focus)`) · `LfDot` (punto `M_FocusDot_SC`, visible con `Focus` < 0,5) · `LfWord` (palabra en el centro, 2,5 s) · `LfSound` (`SFX_V6_FocusStir` en bucle con volumen ∝ 1 − `Focus`; `SFX_V6_FocusOn` al recuperar) · `LfHaptic` · el contrato.
- Valores heredados de la instancia de Still (`FillMotes` 6, `ApproachTime` 7, `MergeTime` 1,2…) y del 11-20 (`RecvScale` 0, `PulseScale` 0, fluido sin sus amebas). `EndHold` ← `Loving_CierreQuieto`.
- Un solo escritor: si `StageCouple` de la célula escribe el `EEG` del fluido (T01-5), dejar en None la referencia `Fluid` de la célula **en la copia**.
- `BP_StageLoving_V6_SC`: secuencia de §7 del guion; lee `Focus`, `Merged`, y los contadores `FocusGainN` / `FocusLostN` para las voces.
- Resultados: `ResFocusSec`, `ResFocusTotal`, `ResMerged`.
- Hecho: en Simulate, **par de capturas** con `Focus` forzado a 1 y a 0 (se tiene que ver la diferencia de luz y de ruido de un vistazo) y el log de una pasada con `bAuto` (foco intermitente): 6 fusiones, cierre, 0 errores.
- Plan B: si el BP nuevo no queda estable en el tiempo, se queda el Loving mínimo de T23a (`BP_MindDirector_SC` Mode 1 sin modificar) y el guion de etapa le escribe `EEGIn` = foco calculado en el propio guion (cono de mirada × quietud): se pierde el punto guía y la luz de foco, se conserva que solo carga cuando se mira y se está quieto.

**T24b · Attracting completo** (P0, 80 min)
- Respaldo: `BP_Harp_SC.uasset` (T00). Con `Test_QuestCtrl` abierto: agregar a `BP_Harp_SC` la función **`Release()`** (deshace lo que hacen las funciones de T01-6: destruye los `BP_QuestCtrl_SC` montados, muestra las manos, quita el contexto de input). Nadie más la llama: no cambia nada existente. Compilar, guardar, y **probar `Test_Attract_ContraluzV4`** en Simulate con `bDebugNotes` (tiene que comportarse igual que antes).
- `BP_StageAttracting_V6_SC` (maneja `BP_AttractWorld_SC` y los dos `BP_Harp_SC` desde afuera):
  - `StagePrepare`: hang oculto, sin tick; `StartDelay` ya está en 99999 en la instancia.
  - `StageIntro`: sube el hang (interpola su Z desde −90 cm en `Attr_HangSube`), activa su tick (monta los mandos), panel 6, cuenta 3 notas (`LastPluck`).
  - `StageBegin`: `AW.StartDelay` = 0 (entra la fase 1), `V6_42`.
  - Inactividad: `V6_43` a `Attr_AyudaInactivo`; a `Attr_FraseSola`, `AW.bDebugNotes` = true hasta la primera nota del usuario.
  - `StageRequestEnd`: si `AW.Phase` = 1 → `AW.StageTime` = `AW.PhaseT`.
  - Coda: `V6_45` a `Attr_Voz45A`; a `EndHold − Attr_HangSeVa`: `AddTickPrerequisiteActor(hang)`, `AW.AwCodaHang()` una vez y `AW.AwDismantle(t)` cada cuadro con reloj propio.
  - `bStageDone` = el de `AW`. `StageOutro`: `Harp.Release()`; resultados `ResNotesV`, `ResNotesPh`, `ResNotesVel` (de `EvV`, `EvPh`, `EvVel`).
- `Corte_Espera` 45 ≥ `EndHold` (36): la coda aprobada no se acorta.
- Hecho: Simulate con `bAuto`: el hang sube, 3 notas, 95 s, coda, desarme, manos de vuelta; marca `V6 CELL V6_Attracting` y MSAA de vuelta a 4 al descargar (buscar `r.MSAACount` en el log). Serie de 5 capturas de la salida del hang.
- Plan B de la salida: si las teclas "pelean" con el tick del hang, el hang entero se hunde 90 cm en 2,4 s con `SFX_V6_HangLeave` y se oculta.

**T25b · Surrounding completo** (P0, 60 min)
- `BP_StageSurrounding_V6_SC` desde `ic_flow2_dsl.py` (`GuideTick`, `DrawTick`, `TutAct`, `TrigApply`): sin idioma, nombre, espacio, enlace, PICO ni reinicio. Panel 7 con la tabla `Surr_Tut`. `TB.SetHandedness(LeftHanded = !bRight)`. Gatillo animado por `IA_Shoot_*` → `TB.TrigApply` (con `AddTickPrerequisiteActor(TB)`).
- El reloj de la etapa arranca con el primer trazo (o a `Surr_AyudaA`). Cierre por `Etapa_Tope[4]` o tinta.
- La presentación deja el dibujo **visible y chico** frente al usuario (`v6_sketch_home`); si la de `BP_TBDirector_NC` lo oculta al terminar (T01-7), llamar `SketchAppear` al final.
- Resultado: `ResInk`.
- Hecho: PIE con `bAuto` (trazo sintético `DbgDrawSynth`): tutorial de 22 s, herramientas en la mano correcta, presentación, `bStageDone`. Capturas del panel con etiquetas y de la demostración del trazo.

**T20b · Hall completo** (P1, 60 min)
- Toca: `V6_Hall` (valores de instancia), `BP_StageHall_V6_SC` (se amplía el de T20a), maqueta 1 del panel.
- Valores de instancia de `BP_HallDirector_SC` en la copia: `IntroHold` 10 · `JourneyTime` 20 · `BellHold` 1,5 · `FW_Bell` 12 · `FW_Tool` 15 · `FW_Choose` 20 · `EnterTime` 6 · `PaceReturnDark` 0 · `ReturnTime` 6. Voces: reemplazar, **sin cambiar el largo del arreglo**, cada entrada por su `V6_*` (01a→`V6_01`, 01b→`SND_Demo_Silence`, 01c→`V6_02`, 02→`V6_03`, 03→`V6_04`, 04→`V6_05`, 05→`V6_06`, 06a→`SND_Demo_Silence`, 06b…f→`V6_07a…e`, 06g→`V6_07f`, 07→`V6_08`, 34a→`V6_62`, 35a→`SND_Demo_Silence`).
- `BP_StageHall_V6_SC` **observa** el paso del director del Hall (no lo modifica): paso 6 → pista del timbre; paso 12 → panel 1 + ayuda `V6_04h`; mano elegida → `UserTool.ShowMando(bRight)` + `ToSensor` + `SeqRig.Pulse` 0,12 s después + `SFX_V6_HandChosen`; paso 14 → panel 2; alma elegida → `Soul.Born`; pasos 17–22 → `Soul.Blink(k)`; `bHudBorn` → `Soul.GoHud`.
- Las cinco almas del Hall: aplicar por instancia los valores de aspecto de T30.
- Hecho: PIE con `bAuto`: el Hall completo en ≤ 2:15, marcas en orden, capturas de los dos paneles y del alma con su anillo y las baldosas.
- Plan B: si el Hall no admite algún valor por instancia, se deja el del original y se anota (no se toca el grafo de `BP_HallDirector_SC`).

### Fase C · Pulido (serie)

**T30 · Aspecto del alma, de las protoamebas y de Alma** (P1, 60 min)
- Alma del usuario (perillas de `BP_SoulV6_SC`) y las 5 del Hall (instancias en `V6_Hall`), valores de partida: `FresnelPower` 0,2 → **2,2** · `EdgeIntensity` 1,4 → **0,7** · `RimColor` → el color del alma elegida **desaturado ×0,55** (hoy queda el azul saturado) · `Brightness` 1 → **0,8** · halo: `HaloSat` 1,6 → **1,0**, `HaloGlow` 1,1 → **0,8**, `HaloMaxOpacity` 0,6 → **0,4**.
- Alma (`BP_Alma_SC` del persistente V6, por instancia y por parámetros en runtime desde `AlmaTick`; **`M_Alma` no se edita**): intensidad de borde ≤ 1,0 (1,2 recorta a blanco) · reacción a la voz `Bright` 0,49 → 0,35 · tinte por etapa: 35 % de mezcla hacia `VeilHor[K]` · densidad del aura −30 %.
- Hecho: **pares antes / después** en tres fondos (valle, océano, Hall) → fotos a Beltrán. Son valores de partida: la decisión final es suya, mirando.

**T31 · Sonido** (P1, 50 min): importar voces y efectos (`loadingBehavior = ForceInline`, como las VO de la Obra) · asignarlos a las variables del director, del alma, del panel y de los guiones · `CellFadeAudio` sobre los actores con tag `v6_amb` · `VoiceVol` 1 y `SfxVol` 0,6 de partida · tono de `SFX_V6_ChargeFill` × 1,00 / 1,06 / 1,12 / 1,19 / 1,26 por etapa.

**T32 · La esencia de cada etapa** (P2, 40 min): el chorro genérico de motas ya está en T12; aquí, el gesto propio: la esfera de respiración se encoge hacia el TP de carga, una onda de la membrana, la luz de la ameba central, los cometas del hang.

**T33 · La melodía en resultados** (P2, 40 min): un `BP_Harp_SC` oculto en `V6_Hall` (config de `fix_echo.py`: `SoundIndex` 3, `RootNote` 50, `HapticScale` 0, bajo el piso) que toca `ResNotes*` con *"your melody"* y con el gatillo sobre MELODY. Plan B: solo el dibujo de los puntos.

**T34 · Subtítulos** (P2, solo si sobra tiempo): no forman parte del pedido; queda anotado como pendiente.

### Fase D · Verificación y cierre (serie)

**T40 · Prueba de humo** (P0, 30 min por corrida): `python tools/unreal/smoke_obra_v6.py` → OK. Además `python tools/unreal/smoke_obra.py` (la Obra original tiene que seguir en OK) y una corrida `-game` de `L_Demo_Breath` y de `L_InnerCanvas` (`probar_nivel.py`) para confirmar que nada compartido se rompió. `python tools/unreal/verificar_plugins.py`.

**T41 · APK y medición en el visor** (P0 la primera vez, en el hito H2; P1 la segunda, al final) (75 min): §5.

**T42 · Ajustes por presupuesto** (P1, 45 min): §5.3.

**T43 · Cierre** (P0, 45 min): §7.

---

## 3. Orden y dependencias

```
T00 → T01 → T10 → T11 → T12 → T13 → T14 ───────────────────────→ H1
 (P1 P2 P3 P4 P5 en paralelo, sin Unreal)
B1:  T20a → T21a → T22a → T23a → T24a → T25a ──────────────────→ H1c  (la obra entera, mínima)
B2:  T26 → T27 → T40 → T41 ────────────────────────────────────→ H2   (completa, continua y medida)
B3:  T21b → T22b → T23b → T24b → T25b → T20b
C :  T30 → T31 → (T32, T33)
D :  T40 → (T41 → T42) → T43
```

- **T13 necesita P3** (atlas). Las etapas necesitan **P1** para sonar; mientras no esté, usan los assets del plan B de P1 (son variables: se cambian después sin tocar grafos).
- **T31 necesita P1 y P2.** **T41 necesita P4.**

**Estimación honesta** (±50 %): Fase 0 y A ≈ 6 h · B1 ≈ 3 h · B2 ≈ 3,5 h · primera prueba de humo y medición ≈ 2 h · B3 ≈ 7 h · C ≈ 3 h · cierre ≈ 1 h. **Total ≈ 25 h: no cabe en una noche.** El orden está pensado para eso:
- **Lo que una noche sí alcanza** (≈ 12–14 h): Fases 0, A, B1 y B2 + prueba de humo + medición + cierre. Es una V6 completa, con carga por etapa, transiciones solapadas, un solo alma, el final continuo y los resultados nuevos; las instrucciones en su forma mínima (panel con una línea) y Loving todavía como Still.
- **Lo que queda para la sesión siguiente**: B3 (instrucciones interactivas, foco, salida del hang, tutorial de dibujo, Hall apretado) y C (aspecto, sonido).
- Si el agente va más rápido que la estimación, sigue con B3 y C en el orden escrito.
- **Pase lo que pase, los últimos 90 minutos de la noche son para T40 y T43** (prueba de humo y cierre). Una V6 a medias pero documentada y en OK vale más que una tarea más sin cerrar.

### 3.1 Qué va en paralelo
Solo lo que **no** toca el editor: **P1** (voces), **P2** (efectos), **P3** (atlas y figura), **P4** (herramientas), **P5** (documentos). Máximo dos subagentes a la vez, con la lista exacta de archivos que pueden escribir (`Recursos/Audio/V6/`, `tools/obra_v6/`, `tools/unreal/*_v6*`, `docs/obra-v6/`). Ninguno usa el MCP de Unreal. Importar sus resultados al proyecto es trabajo del agente principal, en serie.

---

## 4. Hitos y fotos para Beltrán

Capturas con `EditorAppToolset.CaptureEditorImage` (o `adb exec-out screencap -p` en el visor), reducidas, enviadas con `SendUserFile` y una línea de qué se ve.

| Hito | Después de | Qué se manda |
|---|---|---|
| H0 | T13 | el panel de instrucciones con sus primeras maquetas |
| H1 | T14 | velo con título · Alma en la bienvenida · el alma saliendo del HUD (tira de 4) |
| H1c | T25a | una captura por etapa con su panel mínimo |
| H1b | T20b | el Hall: panel de la mano, el alma con su anillo y las baldosas |
| H2a | T23b | Loving: el par foco / distracción |
| H2b | T24b | Attracting: el hang subiendo y la tira de la salida |
| H2c | T26 | el final: tira de 10 cuadros |
| H2d | T27 | la composición del hall de resultados y un hover legible |
| H3 | T30 | antes / después del alma, las protoamebas y Alma |
| H4 | T41 | tabla de rendimiento del visor y 4 capturas tomadas en las gafas |

---

## 5. Rendimiento

### 5.1 Presupuesto (72 Hz = 13,9 ms)

Objetivo por tramo: **≥ 71 fps promedio**, tiempo de GPU de la app (`App=` de VrApi) **≤ 11,5 ms**, sin cuadros perdidos fuera del velo pleno.

| Tramo | Resolución | MSAA | Base medida | Lo que agrega la V6 | Si no llega |
|---|---|---|---|---|---|
| Hall (inicio) | 100 % | 4x | 62,5 fps a 125 % | paneles 1 y 2, alma con anillo | apagar `BP_LightShaft_SC` en la copia; después 95 % |
| Entering | 100 % | 4x | GPU 0,94 a 100 % | panel (solo antes de la mecánica), Alma (fuera durante la práctica), alma en la carga | 95 % |
| Recognizing | 100 % | 4x | GPU 0,92 | lo mismo | 95 % |
| Loving | 100 % | 4x | **sin medir** | punto guía, sonido | `FillMotes` 6 → 5; fluido `ActiveBoost` menor; 95 % |
| Attracting | 100 % | 2x | 72 fps, GPU 9–11 ms | panel al inicio, Alma, carga | Alma con aura reducida en esta etapa |
| Surrounding | 115 % | 4x | demo Draw GPU 0,57 (máx. 0,72) | tutorial al inicio | 100 % |
| Carga final y viaje | 100 % | 4x | — | polvo de viaje (≤ 1.200 quads), estela | menos polvo |
| Resultados | 100 % | 4x | Hall 62,5 fps a 125 % | panel (5 capas translúcidas), dibujo girando, alma, Alma, 2 botones | haz apagado; dibujo sin girar al apuntar |
| Transición (velo pleno) | — | — | — | carga de la celda: se permiten cuadros repetidos **solo aquí** | — |

Reglas de material para todo lo nuevo (`references/materials-vr.md`, `lighting-quest.md`): unlit; nada de luces dinámicas ni sombras; translúcidos chicos en pantalla y pocos apilados; sin `SceneColor` ni profundidad de escena; `[unroll]` y `[branch]` en cualquier lazo de Custom (gotchas 645–646); parámetros por MID, nunca switches estáticos nuevos (cada uno es un shader más que precalentar).

### 5.2 Plan de prueba en las gafas (T41)
El brief autoriza probar en el visor conectado, **como app aparte**. No se desinstala ni se pisa ninguna app.
1. `git diff VR_Test/Config/DefaultEngine.ini` y `python tools/unreal/ini_respaldo.py` (R13). Guardar todo. Cerrar PIE.
2. `python tools/unreal/empaquetar_obra.py --variante v6 --en-seco` → revisar mapas → sin `--en-seco` (≈15–20 min, Development). "Cook failed" con exit 1 no siempre es un fallo: leer el log (memoria `packaging-cook-exit-code`). Al terminar, verificar que el MCP volvió (`bAutoStartServer`).
3. **Antes de instalar**: `adb devices` y `adb shell dumpsys activity activities | grep mResumedActivity`. Si hay una app en primer plano que no sea el inicio de Meta, **alguien está usando el visor: no instalar ni lanzar**; dejarlo anotado y pasar a T43.
4. `powershell -File tools/unreal/instalar_quest.ps1 -Variante v6`.
5. Visor sin nadie: `adb shell am broadcast -a com.oculus.vrpowermanager.prox_close`. Lanzar con `-V6Auto` (línea de comandos por `UECommandLine.txt`, como hacen los scripts de medición de Attracting).
6. `tools/obra_v6/medir_v6.sh`: `adb logcat -s VrApi` + las marcas `V6 FASE` → por tramo: fps promedio y mínimo, `App=` en ms, cuadros perdidos. Dos pasadas (una sola no es línea de base). `adb shell dumpsys meminfo com.almadigital.soulchargerv6` en Attracting y en resultados.
7. Capturas `adb exec-out screencap -p` en: panel de Entering, Loving con foco, hang, resultados.
8. `adb shell am broadcast -a com.oculus.vrpowermanager.prox_open` y cerrar la app.
- Hecho: `docs/obra-v6/MEDICION-V6.md` con la tabla por tramo y el veredicto contra §5.1.

### 5.3 Ajustes (T42)
Aplicar, en este orden y solo donde la tabla no cumpla: la columna "si no llega" de §5.1 → volver a empaquetar **una** vez → volver a medir solo los tramos tocados. Lo que siga sin cumplir se informa con su número; no se sigue iterando.

---

## 6. Qué no hace este plan (y queda dicho)
- No toca `L_SoulCharger_Obra`, `BP_Obra_SC`, `DA_Partitura_Obra`, los niveles `Test_*`, `L_Demo_*`, `L_InnerCanvas*`, ni sus Blueprints (salvo `Release()` en `BP_Harp_SC`).
- No cambia `DefaultEngine.ini` ni `DefaultGame.ini`.
- No agrega nada a los créditos.
- No hace commit ni push.
- No instala en el visor si alguien lo está usando.

---

## 7. Plan de cierre (T43)

1. **Trackers**: uno por BP nuevo en `.claude/skills/unreal-vr/blueprints/` (qué es, funciones, variables, trampas encontradas) y la entrada en `_INDEX.md`. Actualizar `BP_Harp_SC.md` (función `Release`).
2. **Fuentes**: copiar `VR_Test/Saved/ClaudeScripts/ObraV6/src/` a `tools/bp_fuentes/ObraV6/`.
3. **Documentos**: `docs/obra-v6/GUIA-V6.md` (qué se cambia dónde en la V6, cómo probar, `DebugStage`, checklist de build), `docs/obra-v6/PARTITURA-V6.md` (generado), `docs/obra-v6/MEDICION-V6.md`, y una sección "V6" en `docs/MAPA-DEL-PROYECTO.md` y en `CLAUDE.md` §3.b (una fila en la tabla de proyectos). Gotchas nuevas a `references/gotchas.md`.
4. **Informe de la noche** `docs/obra-v6/INFORME-NOCHE-2026-11-21.md`:
   - qué tareas quedaron hechas, cuáles con plan B y cuáles sin hacer;
   - resultado de las pruebas de humo (V6 y Obra) y de la medición;
   - desvíos respecto del guion, con el motivo;
   - valores que Beltrán tiene que mirar en el visor: cono de foco (`GazeDeg` / `GazeOut`), aspecto del alma y de Alma, volúmenes (`VoiceVol`, `SfxVol`), distancias del hall de resultados;
   - lista de assets nuevos y del único asset compartido modificado, con la ruta de su respaldo.
5. **Estado del editor**: todo guardado con rutas explícitas; el editor abierto en `L_SoulCharger_V6`; `DebugStage` −1, `Speed` 1, `bAuto` false; PIE detenido.
6. **Git**: `git status` a `out/git_despues.txt`. **No se commitea.**
7. **Memoria de sesión**: actualizar `soul-charger-v6-reconstruccion.md` con el estado real.
8. Última foto a Beltrán: la composición de resultados y la tabla de medición, con el enlace al informe.

### 7.1 Si algo sale mal
- **El editor se cae**: no reabrirlo a ciegas ni usar HTTP. Escribir el informe con el último paso guardado y seguir solo con la pista sin Unreal (voces, documentos). Lo guardado con rutas explícitas no se pierde.
- **Un asset compartido quedó distinto**: restaurar su `.uasset` desde `_Deprecated/respaldo-v6-2026-11-21/` **con el editor cerrado** y anotarlo.
- **La prueba de humo de la Obra original deja de pasar**: es prioridad sobre cualquier tarea de la V6. Encontrar qué asset compartido cambió (`git status`), restaurarlo y seguir.
