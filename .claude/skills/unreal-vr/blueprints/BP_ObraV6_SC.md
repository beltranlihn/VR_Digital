# BP_ObraV6_SC — Soul Charger V6 · tracker

- **refPath**: `/Game/SoulCharger/ObraV6/Blueprints/BP_ObraV6_SC.BP_ObraV6_SC` · **parent**: Actor · **en nivel**: sí: `L_SoulCharger_V6`
- **Propósito**: el director de la V6: lleva el reloj y las fases (Hall → 5 etapas → carga final → viaje → resultados → constelación → fin), el velo, las celdas, Alma y la voz. Reemplaza a `BP_Obra_SC` solo en la V6 (la Obra original no se toca).
- **Estado (2026-11-21, T14 + B1)**: 🟢 **construido y probado en PIE** (fases 0–9 completas; 10–18 son stubs de T14 que reemplaza la B2). Columna con el stub: OK. Obra entera con los guiones mínimos (`bAuto`, `Speed` 3): llega a la fase 9 de K = 3 y a la fase 7 de K = 4, una celda a la vez, 0 errores de Blueprint. ⬜ Visor. Instancia `BP_ObraV6_SC_C_0` en `L_SoulCharger_V6`, dejada en `DebugStage` −1, `Speed` 1, `bAuto` false, `bUseStub` false.
- **Leer antes**: `docs/obra-v6/PLAN-DESARROLLO-V6.md` (las secciones que nombra la API), `docs/obra-v6/GUION-V6.md`, `docs/obra-v6/REGLAS-AGENTES-NOCHE.md`.

## Componentes (reales)
- `Veil`: esfera de 30 cm (`/Engine/BasicShapes/Sphere`) con `M_TourVeil_SC`, sort 32600, sin colisión. `SetAbsolute` en `V6Boot`; `V6VeilTick` es su único escritor (`Amount`, `Floor`, `CTop`, `CHor`).
- `Title`: plano 4 × 1 con `MI_TourTitle_<ETAPA>` (lo cambia la fase 3), sort 32700. 🔴 **En el CDO va `bHiddenInGame` false y `bVisible` false**: lo muestra `V6TitleTick` con `SetVisibility`. Con `bHiddenInGame` true (como lo dejó el spec) el título no aparece nunca (arreglado 2026-11-21).

## Variables
- Reloj: `Fase` (int), `PT` (float, tiempo de fase), `K` (etapa 0–4), `Dt = min(DeltaSeconds, 0,05) × Speed` (B13).
- Autor (instancia): `VoWelcome[5]`, `VoClose[5]`, `VoInvite[4]`, `VeilTop[6]`, `VeilHor[6]` (de los `CTop`/`CHor` de los `BP_StageRunner_SC` de cada `Test_*`; índice 5 = final), `StageColor[5]` y `CavParam[5]` (de `ChargeStart` de `BP_Obra_SC`), `RenderPct[7]`, `CellPath[6]`, `VoiceVol`, `SfxVol`.
- Debug: `DebugStage` (−1 normal · 0–4 etapa · 5 carga final · 6 resultados), `Speed`, `bAuto`; por línea de comandos `-V6Start=N`, `-V6Speed=N`, `-V6Auto` (y `-V6Smoke`, opcional: la prueba de humo corta el proceso al ver `V6 END`).
- Referencias: `Soul` (`BP_SoulV6_SC`), `Results` (`BP_ResultsV6_SC`), `Alma` (`BP_Alma_SC`), `Partitura` (`DA_Partitura_V6`).

## Variables reales (140; categorías sin espacios, el DSL las lee `Variables|<cat>|Get<Nombre>`)
- **A-Autor** (instancia): `VoWelcome[5]`, `VoClose[5]`, `VoInvite[4]`, `VeilTop[6]`/`VeilHor[6]` (5 = negro), `StageColor[5]`, `CavParam[5]` (name), `RenderPct[7]`, `CellPath[6]`/`CellName[6]` (string), `CellProbe[6]` (name: `hall_tiles`, `v6_start`×5 = el tag que prueba que la celda ya está en el mundo), `TitleMIs[5]`, `TpIn/TpSide/TpCharge[5]` (name `sc<K>_*`), `StartTag` `v6_start`, `AlmaTagA/B` `ObraAlmaA/B`, `AmbTag` `v6_amb`, `IntroTag`, `LeadTag` `V6LeadTP`, `LevelName`, `EyeRef` 120, `TitleDist` 300, `AlmaSclRate`, `AlmaVeloFrac` 0,6, `LogoStagger`, `PrewarmMats[]` (6: falta `M_V6TravelDust_SC`, B2), `PrewarmMesh/Frames/Dist`, `HandMeshR/L`, `HandMat`, `HandScale` 0,9, `HandCurlRate` 16, `VoiceVol`, `SfxVol`, `Partitura` = `DA_Partitura_V6`.
- **B-Debug** (instancia): `DebugStage`, `Speed`, `bAuto`, `bUseStub` (todo al `BP_StageStub_V6_SC`, que el director spawnea), `bSmoke`.
- **C-Partitura**: 48 copias locales de las filas del DA (sin guiones bajos: `TransVeloCierra`, `InstrTope[5]`, …) que llena `V6LoadPartitura`.
- **Z-Estado**: `Fase`, `FaseNext`, `K`, `Verb` (0 Prepare · 1 Intro · 2 Begin · 3 RequestEnd · 4 Outro), `CurIdx`, `NextIdx`, `LoadN`, `CellWait`, `PT`, `T`, `DtS`, `VoEndT`, `ReqAt`, `bFA…bFD` (cerrojos por fase), `bLoaded`, `bCellVis`, `bReady`, `bDone`, `bReq`, `bAlmaTalk/Talked/Gone`, `CurLS`/`KeepLS` (LevelStreamingDynamic), `UnloadTag`, `ChargeTP`, `Alma`, `Soul`, `Hall`, `Hud`, `Stub`, …

## Funciones reales (78, prefijo `V6` por la colisión de nombres)
`V6Boot` · `V6CmdLine` · `V6LoadPartitura` · `V6FindRefs` · `V6HudHide` · `V6HandsApply`/`V6HandsTick` · `V6PrewarmStart`/`V6PrewarmTick` · `V6Run(Dt)` (Tick: reloj + ticks + `switch` de 19 casos a `V6F00…V6F18`) · `V6GoFase` (lee `FaseNext`; marca `V6 FASE n K=k`) · `V6Mark` · `V6CellLoad` (lee `NextIdx`) / `V6CellUnload` / `V6UnloadKeep` / `V6CellTick` (marca `V6 CELL`) / `V6CellReady` / `V6CellFadeAudio` / `V6RenderPct` · `V6VeilTick` · `V6TitleTick` · `V6PawnTo` · `V6Recenter` · `V6AlmaTalkCalc`/`V6AlmaTick`/`V6AlmaPlace(Src,Dst)`/`V6AlmaIn`/`V6AlmaAside`/`V6AlmaBack`/`V6AlmaOut` · `V6Say(Clip)`/`V6SayAlma(Clip)` · `V6StageCall`/`V6StageRead` (lee `Verb`; `switch` por K a `V6Call0..4`/`V6Read0..4`, o `V6StubCall`/`V6StubRead`) · `V6HallPrep`/`V6HallIntro`/`V6FlowHall`/`V6HudBirth`/`V6IntroTitle`/`V6HallFlags`/`V6HallReturn`/`V6HallExit` · `V6Charge`/`V6SoulBusyCalc`/`V6FinalCharge`/`V6Depart` · `V6DebugJump`.
- Celdas: `LevelStreaming|LoadLevelInstance(byName)` (salidas `bOutSuccess`, `ReturnValue`: se bindean las dos) con nombre único `V6Cell<n>`; descarga con `LevelStreaming|SetIsRequestingUnloadAndRemoval(true)` sobre el `LevelStreamingDynamic`. La fase 3 espera a que no quede ningún actor con el tag de prueba de la celda anterior (≥ 3 cuadros) antes de cargar la siguiente: medido, una celda a la vez.
- `V6Charge` llama `Soul.Charge(Stage=K, Target=TP sc<K>_charge, Color=StageColor[K])`; `V6FinalCharge` → `FinalCharge(Target)` (API real de T12).

## API (según el plan)
- Funciones (§1.3, una por responsabilidad): `Boot` · `LoadPartitura` · `Prewarm` · `Run` (el `switch` de fases) · `GoFase(n)` · `CellLoad` / `CellReady` / `CellUnload` / `CellFadeAudio` · `VeilTick` · `TitleTick` · `PawnTo` · `AlmaTick` (única que escribe escala y tinte de Alma) · `Say` / `VoiceFree` · `StageCall(Verbo)` y `StageRead` (switch por K) · `AmbTick` · `HandsApply` / `HandsTick` · `FlowHall` · `FlowFinal` · `FlowTravel` · `FlowResults` · `FlowShare` · `FlowConst` · `DebugJump` · `Mark`.
- **Marcas de log** (las leen `tools/unreal/smoke_obra_v6.py` y `tools/obra_v6/medir_v6.sh`; no cambiar el formato): `V6 FASE <n> K=<K>` en cada `GoFase`; `V6 CELL <nombre>` al quedar visible cada celda; `V6 END` al terminar la fase 18 (antes del `OpenLevel`).

## Grafos
- **Event Tick**: `Run` (el `switch` de las 19 fases de §1.3; cada fase sale por su evento o su tope de la Partitura).
- Fases: 0 arranque · 1 Hall · 2 velo cierra · 3 velo pleno (carga de celda, título) · 4 bienvenida · 5 instrucciones · 6 práctica · 7 cierre · 8 carga · 9 invitación · 10 carga final · 11 viaje · 12 regreso · 13 resultados · 14 explorar · 15 compartir · 16 salida · 17 constelación · 18 fin.

## Hecho cuando (criterio del plan)
- T14: PIE de `L_SoulCharger_V6` con `DebugStage` 0 y `BP_StageStub_V6_SC`: `V6 FASE 2…9` en orden para K = 0…3, una sola celda a la vez, Alma dos veces por etapa, la carga corre.
- T26: desde `DebugStage` 5, tira de 10 capturas de F = 0 a 33 s sin alma faltante ni doble; marcas 10, 11, 12.
- T27: desde `DebugStage` 6, ramas SHARE y KEEP sin errores.
- T40: `python tools/unreal/smoke_obra_v6.py` en OK.

## Plan B
- Carga (R09): si `UnloadLevelInstance` deja algo vivo, descargar con el velo pleno y esperar 2 cuadros antes de cargar la siguiente.
- Celda del Hall lenta en el viaje: el viaje se alarga solo (sale por evento).

## Fuentes a cosechar
- De `BP_Obra_SC` (leer con `read_graph_dsl` a `src/harvest/`, no al contexto): `FlowVeil`, `TitleTP`, `AmbTick`/`AmbTo`, `HallStart`/`HallCheck`/`HudBirth`/`ApplySoulLook`, `RecenterSeated`, `ObraSay`, `FlowShare`/`ShareAnswer`, `FlowConst`/`CreditsShow`, `ObraDbgBoot` (lectura de `-ObraStart`/`-ObraSpeed`).
- `FHands` de `ic_flow2_dsl.py` (manos de Inner Canvas, escala 0,9) y `RenderPctStep` de la demo.

## Done ✅
- 2026-11-21 **T14**: estructura (job 02), CDO (job 03), grafos en 4 tandas (`out/06a…06d_t14_grafos_director.json`, 0 fallas, compila limpio). Prueba de la columna con el stub (`DebugStage` 0): `V6 FASE 3…9` para K = 0 (el arranque de debug salta la 2) y `2…9` para K = 1…3, `V6 CELL` de cada celda después de `descarga la celda` de la anterior, Alma `entra` y `vuelve` en cada etapa, `SOUL6 Charge`/`nested` en cada carga, 0 errores.
- 2026-11-21 **B1**: con los seis guiones mínimos colocados en sus celdas, `bAuto`, `DebugStage` −1, `Speed` 3: Hall completo (el `BP_HallDirector_SC` recorre sus pasos solo) → K = 0…3 hasta la fase 9 → K = 4 hasta la fase 7. 0 errores de Blueprint (solo avisos de `LogEnhancedInput` por mapeos vacíos).

## TODO / next
- (B2 hecha, ver abajo.)
- La fase 0 con `DebugStage` 0–4 salta directo a la 3 (no hay marca `V6 FASE 2` de K = 0): es a propósito.
- Alma en la bienvenida queda delante del panel en el primer segundo de la fase 5 (todavía no se movió a `alma_side`): mirarlo en visor.

## Open questions / risks
- No tocar los grafos de `BP_Obra_SC`: se leen, no se editan.
- Al cierre (T43) dejar `DebugStage` −1, `Speed` 1, `bAuto` false.

## Trampas encontradas (T14)
1. Los `type_id` del DSL distinguen mayúsculas a medias: el catálogo vivo dice `Actor|GetAllActorswithTag`, `Actor|GetAllActorsOfClasswithTag`, `Math|Float|FInterpEaseinOut`, `Set{Scalar,Color}ParameterValueonMaterials`, `LevelStreaming|SetIsRequestingUnloadandRemoval`. Se corrigieron en la fuente antes de escribir (chequeo de los 253 tipos con `find_node_types` → `out/types_check.json`).
2. `read_graph_dsl` rotula mal las llamadas del contrato (`Class|BPBreathStageSC|StageIntro` sobre un `BP_StageEntering_V6_SC`): `get_node_infos` muestra el `self` del tipo correcto. No es colisión; es el read.
3. Un componente con `bHiddenInGame` true no se muestra con `SetVisibility`: para un componente que se prende y apaga por grafo, el CDO va con `bHiddenInGame` false y `bVisible` false.
4. `Class|SoundBase|GetDuration` se escribe como un `VariableGet` de la propiedad `Duration` (no es un `CallFunction`); funciona igual.

## Session log
- 2026-11-21 (noche, agente Unreal): T14 construido y probado; B1 probada. Ver `VR_Test/Saved/ClaudeScripts/ObraV6/out/informe_T14_B1.md`.
- 2026-11-21: esqueleto creado desde el plan (P5, pista paralela, sin Unreal). Nada construido.

## B2 (2026-11-21, agente Unreal): fases 10-18 construidas y probadas en PIE
- **Fuentes**: `VR_Test/Saved/ClaudeScripts/ObraV6/src/b2/` (`spec_b2.py`, `b2_dsl.py`, con `.bak_pre_unreal`) y el runner de esta tanda en `src/b2u/` (`tpl_*.py`, `split.py`: `read_file` no lee mas de 80 KB, el json del director va partido por BP).
- **Nuevo**: componentes `Dust` (polvo de viaje, `M_V6TravelDust_SC`, sort 32650, `BoundsScale` 200) y `EndText` (`MI_V6Text_Headset_SC`, 133,6 x 12 cm, sort 32800); ambos con `bHiddenInGame` false y `bVisible` false (los prende `SetVisibility`). 70 variables y 41 funciones de la B2 (`V6Dust*`, `V6Res*`, `V6Btn*`, `V6Soul*`, `V6Sketch*`, ...), mas `V6SoulOverVeil` y `AsideAt`.
- **Reemplazados** (grafo vaciado y reescrito): `V6F04`, `V6F05` (arreglo de UX), `V6F07`, `V6F10`...`V6F18`, `V6Say`, `V6FindRefs`, `V6Run`, `V6VeilTick`, `V6DebugJump`, `V6LoadPartitura`.
- **Arreglo de UX de la fase 5**: Alma se corre a `sc<K>_alma_side` `Alma_AlLadoDur` (fila nueva de la Partitura, 3 s = `TravelTime` de Alma) antes del fin de la bienvenida (`V6F04`, guarda `AsideAt`); `V6F05` abre el panel (`StageCall(Intro)`) recien en `AsideAt + Alma_AlLadoDur`. Verificado en captura (K = 0 y 1: panel limpio, Alma al costado).
- **Carga final**: `V6F10` llama `Soul.OverVeil` (el alma pasa a los materiales sin prueba de profundidad y sube su sort por encima del velo). `V6HideCell` tambien excluye los `BP_SeqRig_SC` (el laser de resultados vive en V6_Surrounding).
- **DebugStage 6**: salta a la 12 y ademas hace `V6HudVanish`, `V6SoulOverVeil` y `Soul.RingS = 0,001` (imita el estado posterior a la carga final).
- **Arreglos de la prueba**: `V6ResCues` leia `Res_Voz63_Cues[5]` (el `and` del BP no corta: indice con `Min(LightN, 4)`); `V6ResHover` leia `Seen[-1]` (indice con `Max(_h, 0)`).
- **Probado**: T26 desde `DebugStage` 5 (10 capturas, marcas 10-11-12, 0 errores); T27 desde `DebugStage` 6 ramas SHARE y KEEP hasta `V6 END` (0 errores); obra entera `bAuto`, `Speed` 3, `DebugStage` -1: Hall -> K 0-4 -> 10-18 -> `V6 END` en 9 min 14 s reales, 0 errores de Blueprint.
- **Surrounding**: a `Speed` 1 cierra solo 15,9 s despues del pedido (dentro de `Corte_Espera` 45); a `Speed` 3 corta por tope porque la presentacion del dibujo va en tiempo real. No se toco.
- Instancia dejada en `DebugStage` -1, `DebugShare` -1, `Speed` 1, `bAuto` false, `bUseStub` false.

## Fase C (2026-11-21)
- T30, Alma: `V6AlmaTint`, llamada desde `V6Run`, mezcla `AlmaTint` (35 %, A-Autor) del `CoreColor`/`RimColor` de Alma hacia `VeilHor[K]` en el MID de su `Body`. Solo con K 0-4; escribe una vez por cambio de K (`TintK`). `M_Alma` no se edita. En la instancia del persistente: `EdgeIntensity` 0,70 (ya era <= 1), `VOReactBright` 0,49 -> 0,35, `AuraAlpha` 0,35 -> 0,245.
- Revision a Speed 1 de las 5 etapas y del Hall: `VR_Test/Saved/ClaudeScripts/ObraV6/out/revision_etapas.md`.

## CORRECCIONES-1, ítems 1 y 6 (2026-11-21, agente Unreal)
Fuentes en `VR_Test/Saved/ClaudeScripts/ObraV6/src/corr1/`: `gen1.py` genera `spec_corr1.json` y `dsl_corr1_dir.json`. `pie_test.py` es la prueba de cabeza en PIE. `lado_a_lado.py` saca las capturas de la Obra y de la V6 con procesos `-game`.

### 1. El velo es el de la Obra
- **Velo**: `Veil` es una esfera de escala 100 (radio 50 m), como en la Obra. `V6Boot` la fija con `SetWorldScale3D`.
  - Queda **fija en el mundo**, en `VeilLoc`:
    - al arrancar, el pawn + 120;
    - en `V6PawnTo`, `v6_start` + 120 (el `EnterStage` de la Obra);
    - en el viaje, el punto de partida + 120.
  - `V6VeilTick` se reescribió compacto, con los mismos tiempos y el mismo material, y ya no lee la cámara.
- **Título**:
  - `V6TitlePlace` lo coloca **una sola vez**, al entrar en la fase 3 (velo cerrado), frente al yaw de la cámara de ese momento.
  - `V6TitleTick` ya no lo recoloca; solo maneja `LT`, `Reveal`, `Out` y la visibilidad.
  - En `V6PawnTo`, el título viaja rígido con el pawn (`TitleRel`, con `MakeRelativeTransform` y `ComposeTransforms`): bajo el velo cerrado, el teletransporte no se ve.
- **Recentrado**: `V6PawnTo` recentra solo en la fase 0 (Hall), como la Obra, que recentraba solo en `HallStart`. Antes recentraba en cada etapa: el mundo giraba alrededor del usuario.
- La apertura sigue esperando `bCellVis` y `Trans_VeloMinimo`, con el tope de seguridad de siempre (`Trans_CargaTope`, aviso en el log).

### 6. La secuencia final
- **Fuera**:
  - `V6DustTick`: ya no se llama desde `V6Run`. El componente `Dust` queda oculto.
  - `V6Depart`: el cometa pegado a la cámara ya no se usa en la fase 11.
- **`OverVeil` fuera** (revisión de Fable): `V6F10` ya no llama a `V6SoulOverVeil`. El alma sale del HUD con su aspecto de HUD (`bFinalHud` en `BP_SoulV6_SC`) y lo mantiene todo el final: nunca cambia de material. Se ve sobre el negro porque sus componentes de HUD tienen prioridad de translucidez por encima del velo. `V6DebugJump` (solo depuración, caso 6) todavía la llama.
- **Fase 11 (viaje)**:
  - `V6TravPrep`:
    - el líder (`TargetPoint_7`, tag `V6LeadTP`, ahora Movable) se pone en el alma;
    - el alma lo sigue (`Follow`, modo 9, ley √d con estela);
    - `AddTickPrerequisiteActor`: el alma ticks después del director.
  - Se carga el Hall bajo el velo negro.
  - `V6TravStart`, cuando el Hall está listo:
    - lleva al pawn al punto de partida, `StopReturn` − `TravLen` sobre el eje del Hall;
    - traslada rígido el alma, el líder y el título (invisible bajo el velo);
    - apaga el Hall (`HallLight false`);
    - suelta 3 `NS_SpaceDust_SC` (el polvo del viaje a oscuras de la Obra) fijos en el mundo, a lo largo del camino.
  - `V6TravTick`:
    - el líder arranca primero hacia `StopReturn` + `TravAhead` (+`TravUp`);
    - el pawn sale `Final_SigueRetardo` después;
    - los dos usan la misma ley: v = min(v + a·dt, vmax, max(√(2·a·d), vmin)). Es la frenada física.
  - El velo se abre en el viaje, de `Final_VeloAbreIni` a `Final_VeloAbreFin`, tomados de `TravT`, y el polvo se devela de a poco.
  - Al llegar, en el log: `V6 VIAJE fin t=… pawn vmax … amax … alma vmax … amax`.
- **Fase 12**:
  - `HallReturn` de la Obra, sin cambios. El teletransporte a `StopReturn` cae donde ya está el pawn (diferencia de 0,5 cm o menos).
  - `HallTickLead` lleva al líder al mismo punto en que lo dejó el viaje.
  - Las luces del Hall se encienden, la puerta abre y se entra.
- **Perillas** (A-Autor, de instancia): `TravLen` 800, `TravVMax` 120, `TravAcc` 30, `TravMinV` 3, `TravAhead` 250, `TravUp` 110.
  - Medido en `-game` a 72 fps: viaje de 11,25 s; pawn 1,2 m/s y 0,31 m/s²; alma 1,2 m/s y 0,44 m/s².
  - La aceleración del alma sale ~1,45 veces la del líder, por la ley √d de `Follow`. Por eso `TravAcc` quedó en 30.
  - La aceleración se mide con un suavizado de 0,1 s.
  - `V6TravMeas` deja en el log `V6 VIAJE alma tiron` si un cuadro pasa de 150 cm/s².
- **Partitura**:
  - filas nuevas en `BP_PartituraV6_SC` y `DA_Partitura_V6`: `Final_VeloAbreIni` 1,5, `Final_VeloAbreFin` 6, `Final_SigueRetardo` 0,8;
  - `Final_Viaje` pasó a 12 y ahora es el **tope** del viaje;
  - las lee `V6LoadPartFinal`.
- **Funciones nuevas**: `V6TitlePlace`, `V6LoadPartFinal`, `V6TravPrep`, `V6TravStart`, `V6TravCarry`, `V6TravCarrySoul`, `V6TravTick`, `V6TravLead`, `V6TravMeas`.

## CORRECCIONES-1, resto (2026-11-21, agente Unreal)
- **Audio (2)**:
  - camas `AmbClips` de `BP_Obra_SC` (9) en la instancia y en el CDO;
  - `V6AmbPick`, `V6AmbTick` y `V6SfxTick` insertados después de `V6TitleTick` en `V6Run`;
  - 16 funciones y 27 variables nuevas (fuente: `src/corr1/b`).
