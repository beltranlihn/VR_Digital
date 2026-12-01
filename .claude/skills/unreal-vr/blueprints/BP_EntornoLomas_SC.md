# BP_EntornoLomas_SC + BP_Loma_SC + BP_LomasPanel_SC — Entorno Lomas (prueba de entorno tipo SixNFive)

- **Rutas**: `/Game/SoulCharger/EntornoLomas/` (Blueprints, Materials, Meshes, Textures, Maps). Nivel `Maps/Test_EntornoLomas`
  (duplicado de `Test_AlmaLab`: PlayerStart, GameMode `BP_XRGameMode`, `BP_SeqRig_SC` y los botones; sin Alma ni su panel).
- **Pedido** (Beltrán, 2026-11-21): lomas surreales y orgánicas, con variación de color y textura en paletas trabajadas, que ondulan y
  hacen morphing despacio, vastas, y que corran bien en el Quest. Solo el entorno (sin metaball ni respiración).
- **Plan**: `docs/entorno-lomas/PLAN-ENTORNO-LOMAS.md` (Fable). Paletas: `docs/entorno-lomas/paletas.json`. Capturas: `docs/entorno-lomas/caps/H0..H7.png`.
- **Fuentes**: `tools/entorno_lomas/` (HLSL en `hlsl/`, `build_codes.py` arma y compila los Custom fuera de Unreal con dxc/fxc/glslc,
  `lomas_model.py` = H0, `lomas.json` = composición, `paleta_datos.py`, `gen_loma_meshes.py` (Blender), `gen_loma_textures.py`,
  `gen_labels.py`, `hoja_comparacion.py`, `medir_lomas.sh`; `unreal/` = specs, DSL, colocación y capturas).
- **Estado**: 🟢 construido H0–H7, compila, PIE sin errores (`LOMAS PERF` cada segundo) · ⬜ visor · ⬜ medición en el Quest (APK sin hacer: lo hace Beltrán).

## Arquitectura (qué hace cada pieza)
| Pieza | Qué es |
|---|---|
| `BP_Loma_SC` | Una loma = un actor. Componentes `Real` (malla por `Lod`), `Mirror` (escala Z −1, malla `Lod+2`), `Tufts` (flecos). Sin Tick. El Construction Script (`ApplyLook`) elige malla y MI por `Family` y empuja 10 vectores al MID de cada componente. **La huella es el transform del actor**: posición, yaw y escala X/Y (×100 cm = semiejes). Se ve en vivo al mover/escalar. |
| `BP_EntornoLomas_SC` | El director (1 por nivel). Componente `Sky` (esfera ×2000, `M_LomaSky_SC`, `bTreatAsBackgroundForOcclusion`). Escribe los 30 vectores de `MPC_EntornoLomas` (paleta con fundido, sol, niebla, agua, tiempo, DbgCut). Banco de medición. |
| `BP_LomasPanel_SC` | 6 `BP_ShareButton_SC` (PALETTE 1-4, MORPH, GRASS) + láser de `BP_SeqRig_SC` (patrón de `BP_AlmaLabPanel_SC`). Los botones se ubican UNA vez respecto del actor del panel (puesto en el ojo del asiento, z 300): no siguen a la cabeza. |
| `MPC_EntornoLomas` | 30 parámetros, todos vectores: 22 colores + `SunDir`(xyz, Wrap) `SkyP`(MidEl, GlowAmt, GlowH, CloudAmt) `SkyP2`(CloudScale, WindSpeed, Dither, BankAmt) `FogP`(inicio cm, distancia cm, máx, caída cm) `WaterP`(MinRefl, ReflKeep, RippleAmt, RippleSize) `WaterP2`(RippleFade, ShallowW, ShallowAmt, Wobble) `Isle`(cx, cy, 1/rx, 1/ry) `TimeP`(TimeOfs, DbgCut). Sus valores por defecto = P1. |
| `M_LomaArena/Saten/Pasto/Veta_SC` | Opacos, unlit, una cara, `MFPM_Full_MaterialExpressionOnly`. Mismos Custom de vértice (`LomaWPO` → WPO; `LomaNrm` → normal + `Qh` por dos VertexInterpolator), distinto Custom de píxel (`LomaPS`). Los 3 últimos son duplicados del de arena con otro código de píxel y otros nombres en `C0..C5`. |
| `M_LomaTuft_SC` | Flecos (H6): duplicado de pasto, dos caras, `TuftWPO` arma 3 hojas por mechón sobre la misma altura; color A/B por `LDet.z` = Family. |
| `M_LomaSky_SC` | Cielo (mitad alta) + agua espejo (mitad baja) en la esfera: degradado de 3 colores, resplandor, cirros (`T_LomaSky2_SC`.R), banco de nubes (.G), ondas (.BA) cerca, bajío junto a la isla, Fresnel, niebla. |
| MI | `MI_LomaSaten/PastoA/PastoB/Veta/Arena_SC` (PastoB = `FamB.w` 1). `FamA`/`FamB` = perillas de la familia (ver la cabecera de cada `hlsl/ps_*.hlsl`). |

**Espejo (mundo espejo, plan W2):** sin plano de agua. Cada loma tiene un `Mirror` con escala Z −1: el WPO la dibuja hacia abajo y la
escala negativa invierte el culling sola. El agua es la mitad baja del cielo. Una sola capa opaca por píxel.

## Registro de variables
**BP_Loma_SC** (instance-editable salvo 8-Datos)
| Cat. | Variable | Rol |
|---|---|---|
| 1-Forma | `Family` | 0 satén · 1 pasto A · 2 pasto B · 3 veteado · 4 arena (elige `Mats[i]`) |
| | `Lod` | 0=97 · 1=65 · 2=49 · 3=33 (lado de la grilla; el espejo usa Lod+2) |
| | `Height` | alto en **cm** (el WPO no escala con el actor, gotcha 166) |
| | `Apex0` | (x, y) cima corrida · (z, w) deriva de la cima con el tiempo |
| | `Shape` | (campana 0..1, curva de la cresta, filo de la cresta, cuánto de arista 0..1) |
| | `Rim` | huella orgánica (a2c, a2s, a3c, a3s) |
| | `Seed` | desfase de todas las ondas |
| 2-Movimiento | `UndA`/`UndB` | onda viajera / estacionaria (kx, ky, –, amplitud) |
| | `UndT` | (período A s, período B s, período de la orilla s, 1 = se mueve) |
| | `bStatic` | quieta (la isla) |
| 3-Detalle | `UVMul` | escala de la textura en esta loma · `Tone` (±, aclara/oscurece) · `bMirror` · `bTufts` · `TuftDensity` (0..1) · `TuftH` (cm) |
| 8-Datos | `Meshes`(6) `Mats`(5) `TuftMesh` `TuftMat` | en el CDO |
Parámetros del MID: `LC`(centro, alto con signo) `LU`(semieje U, signo) `LV`(semieje V, semilla) `LApex` `LShape` `LUndA` `LUndB` `LRim` `LT` `LDet`(UVMul, Tone; en flecos: densidad, alto, Family).

**BP_EntornoLomas_SC** (instance-editable)
| Cat. | Variables |
|---|---|
| 1-Paleta | `Palette` (0..3), `PaletteFade` (s, 6), `bCycle`, `CycleEvery` (s, 40) |
| 2-Luz | `bSunFromPalette` (true: azimut/elevación de la paleta), `SunAz`, `SunEl`, `Wrap` |
| 3-Cielo | `MidEl` `GlowHeight` `CloudScale` (0,12) `WindSpeed` `DitherAmt` (1,5) |
| 4-Niebla | `FogStart` (cm) `FogMax` `HFogFall` (cm) — `FogDist` viene de la paleta |
| 5-Agua | `ReflKeep` `RippleAmt` `RippleSize` `RippleFade` `ShallowW` `ShallowAmt` `Wobble` `Isle` (cx, cy, rx, ry en cm) |
| 6-Movimiento | `MorphSpeed` (1 = lo autorado), `bMorph` |
| 9-Medicion | `DbgCut`, `MsaaStage` (2 = MSAA 2x mientras vive el nivel), `bNoMirror`, `bNoTufts`, `bPerfLog` |
| 8-Datos | `PalData` (4 × 24 LinearColor: 22 colores + (SunAz, SunEl, GlowAmt, FogDist) + (CloudAmt, MinRefl, BankAmt, –)), `MpcNames` (30) |
| Z-Estado | `Vals` `PalFrom` `PalTo` `FadeT` `CycleT` `TimeOfs` `RefreshT` `LogT` `LogN` `DtMax` `AppliedCut` `Lomas` |

## Grafos
- **Director**: `BeginPlay → ElBoot` (`ElCmdLine` → `Lomas` = todas las `BP_Loma_SC` → estado → log `LOMAS PERF config` → MSAA 2x si `MsaaStage` 2).
  `Tick → ElTick(min(dt, 0,1))`: `TimeOfs += dt·(MorphSpeed·bMorph − 1)` → `ElPerf` (log 1/s) → `ApplyCut` (si cambió `DbgCut`: `SetCut` en cada loma, cielo oculto en 7) → ciclo → fundido → cada 0,5 s (o cada cuadro durante el fundido) `BuildVals` + `PushAll`; si no, solo `TimeP` (`PushOne`).
  `EndPlay → ElEnd` (vuelve a MSAA 4x). Construction Script: `BuildVals(Palette)` + `PushAll` (la paleta se ve en el editor sin Play).
  `PushOne(Idx)` es el **único** nodo que escribe la MPC (overload de KismetMaterialLibrary, elegido con `:Collection` en el DSL).
- **Loma**: Construction Script → `ApplyLook`. `SetCut(Cut, HideMirror, HideTufts)`.
- **Panel**: `Tick → PanelTick` → `PanelStart` (una vez, a `StartDelay` s) → `PanelHover` → `PanelClick` → `PanelDo`
  (0-3 `Palette`; 4 `MorphMode` 1 → 2 → quieto; 5 `bNoTufts` + `AppliedCut` −1).

## Medición (banco)
- `DbgCut` 0 todo · 1 sin lomas · 2 sin espejos · 3 píxel de lomas plano · 4 vértice barato · 5 sin flecos · 6 cielo y agua planos · 7 todo oculto.
- En vivo: `adb shell "am broadcast -a android.intent.action.RUN -e cmd 'set BP_EntornoLomas_SC_C DbgCut 3'"`.
- Banderas en `UECommandLine.txt`: `-LomasNoMorph -LomasNoMirror -LomasNoTufts -LomasMsaa2 -LomasCycle -LomasCut=N -LomasPal=N`.
- Log: `LOMAS PERF config: lomas=10 cut=.. pal=.. msaa=.. morph=..` y `LOMAS PERF fps=.. dtmax=..ms cut=.. pal=..` cada segundo.
- Script: `bash tools/entorno_lomas/medir_lomas.sh [seg] ["cortes"] ["banderas"]` (control t.MaxFPS 30, dos bases, tabla App=).

## Costo estimado (sin medir; fxc SM5 "instruction slots", cota de las dos ramas)
Vértice: `LomaWPO` 94 · `LomaNrm` 205 (3 evaluaciones) · `TuftWPO` 117. Píxel: cielo+agua 146 (2 muestras) · satén 112 (1) · pasto 113 (2) ·
arena 102 (1) · veteado 96 (1) · flecos 72 (0). Incluyen la cola común (tramado, niebla, rama del espejo ≈ 30). Vértices: 46.548 (+36.000 con flecos en 2 lomas).

## Trampas de esta construcción
- `ObjectTools.set_properties` de las `inputs` de un Custom **con** las conexiones (`input.expression` + `outputIndex`) anda, pero solo desde un arreglo vacío: primero `{"inputs":[]}`, después el arreglo completo (si cambia el tamaño y los elementos a la vez: "ArrayAdd … insertion points are ambiguous"). Ahorra un `connect_expressions` por entrada.
- En el DSL, `Rendering|Material|SetVectorParameterValue` con **argumentos por palabra clave** (`:Collection … :ParameterName … :ParameterValue`) crea el nodo de la MPC (`K2Node_CallMaterialParameterCollectionFunction`) sin cirugía.
- `set_properties` de un SceneComponent con `RelativeLocation` + `RelativeRotation` + `RelativeScale3D` en la misma llamada aplica solo la primera: una por llamada.
- `CaptureViewport` durante PIE dibuja el mundo del EDITOR (con `DbgCut` 1 las lomas seguían visibles): las capturas de H1-H7 son del editor (el Construction Script del director escribe la MPC; el tiempo corre en el viewport). Un bucle de espera activa dentro del script (time.time) deja correr el tiempo entre capturas.
- El DSL no tiene `%`. Un pin entero conectado a uno float con `connect_pins` inserta solo el nodo de conversión.
- Un `set_properties` de una variable no instance-editable en una instancia falla y el error sale del script aunque esté en `try` (no hubo Undo).
- glslang ve "recursion" en los métodos de un struct declarado dentro de la función; en Unreal (DXC → SPIR-V) anda. `build_codes.py` sube el struct al ámbito global solo para el control.

## v2 (2026-11-21/22): desierto mate de lomas, UNA sola superficie
Plan `docs/entorno-lomas/PLAN-V2.md` (Fable) + tres correcciones de Beltrán en el camino: (1) "los entornos se funden, no un shader
encima de otro con cortes duros"; (2) sin laguna: "un desierto de lomas, mate, con la composición de paletas surreales, niebla,
partículas, elegante"; (3) probar en VR Preview antes de empaquetar. Respaldo de la v1: `VR_Test/Saved/ClaudeScripts/EntornoLomas/backup_v1/`.

| Pieza v2 | Qué es |
|---|---|
| `Lomas_Terreno` (StaticMeshActor en 0,0,0 sin rotar, sin colisión ni sombra) | `SM_LomasTerreno_SC` (duplicado de `SM_AttractValleyM_SC`, 41.281 vértices) + `MI_LomasValle_SC` |
| `M_LomasValle_SC` | Duplicado de `M_BreathValley_SC`. VS: `ValleyHeightVS`/`ValleyGradVS` de Breath **+ `FLand`** (los 10 héroes como bultos del MISMO campo de alturas + llano ondulado) con el tiempo de `TimeP` (botón MORPH). `ValleyGradVS` saca además `FamW` (pesos de familia por vértice) por `VertexInterpolator_2`. PS `LomasTerrenoPS_v3`: mate, niebla de altura integrada con bancos, zonas de color del llano, familias (duna mate / terciopelo A-B / veta = curvas de nivel / arena con rizaduras). Fuentes `tools/entorno_lomas/hlsl/v2/` (`land_struct.hlsl`, `ValleyHeightVS_v3.hlsl`, `ValleyGradVS_v3.hlsl`, `LomasTerrenoPS_v3.hlsl`); `build_codes.py` los compila fuera de Unreal (dxc/fxc/glslc) |
| Bultos (héroes) | **Se editan en `MPC_EntornoLomas`** (defaults, se ven en vivo en el editor): `Lump<i>A` = (cx, cy, semieje x, semieje y) cm · `B` = (yaw, alto cm, apex u, apex v) · `C` = (rim2, rim3, ondulación, familia + semilla). Familia 0 duna (colores Satin) · 1 terciopelo A · 2 terciopelo B · 3 veta · 4 arena. `LumpG` = (alto del llano cm, ruido de la transición, ancho de la banda de fundido, -). `LumpF` = (-, brillo de la duna, paso de las vetas cm, borde del terciopelo). Modelo de referencia y chequeos: `tools/entorno_lomas/lumps_v3.py` (mirador: superficie 400 cm, pendiente 0,8°, borde delantero 17 m, pendiente máx. 20°; velocidad vertical ≤ 0,23°/s) |
| Lectura de la MPC dentro del Custom | `MaterialCollection0.Vectors[i]` (nombre que emiten los dos traductores de UE 5.8, `HLSLMaterialTranslator.cpp:2408` y `MaterialIRToHLSLTranslator.cpp:2763`). Requiere que el material ya referencie la MPC (lo hace por los CollectionParameter). Índices = posición en `vectorParameters` (la MPC no tiene escalares) |
| `MI_LomaSkyV2_SC` / `M_LomaSkyV2_SC` | Cielo sin agua: `abs(z)` bajo el horizonte, cordilleras pintadas (`AtmP.w`). Va como override del componente `Sky` de la instancia del director |
| `BP_LomaLife_SC` | **Copia** de `BP_ValleyLife_SC` (el original no se toca) con `DustMesh` → `MI_LomaDust_SC` en la plantilla del componente. Colocada dos veces en el ojo (0, 0, 520): `Lomas_Polvo` (malla de Breath) y `Lomas_Polen` (`SM_LomaPollen_SC`, 160 motas 2-14 m, `tools/entorno_lomas/gen_pollen.py`; sin ráfagas: `bGusts`/`bBreathGusts` false, `GustAmount` 0) |
| `M_LomaDust_SC` / `MI_LomaDust_SC` | Duplicado del polvo de Breath: `ColLit`/`ColDim` ← MPC `SunGlow`/`CloudCol` (CollectionParameter + máscara RGB). El sol del polvo queda en `SunAz` 75 / `SunEl` 18 del MI (P1) |
| Director | Nuevas perillas `AtmP` = (HFogRatio 0,4 · BankAmt 0,3 · RayAmt 0 · SilAmt 1) y `LandP` (FamK, FamR, FamLen, ShoreH) en `4-Niebla`; `BuildVals` las agrega como Vals 30-31 (`MpcNames` +AtmP, LandP); `ElTick` empuja `TimeP` con `PushOne 29` (antes Length−1). Instancia: `FogStart` 2500, `FogMax` 0,92, `HFogFall` 1400, `Wrap` 0,3. `PalData` FogDist 45000/24000/60000/36000 |
| Panel | Botón 6 = **ATMOS** (DbgCut 0 ↔ 5: con y sin bruma). Placa `MI_Lomas_PlateTopGrass_SC` ahora con `T_Lomas_Atmos_Text` |
| Héroes v1 | Los 10 `BP_Loma_SC` siguen en el nivel **ocultos** (`bHidden`, `Real`/`Mirror`/`Tufts` invisibles, `bMirror`/`bTufts` false): sin borrar |

**Dudas de Fable confirmadas (V1-V2):** `BP_ValleyLife_SC` arranca sin rig ni valle (PIE: `VIDA: lista`, sin Accessed None). El override de
`DustMesh` en la instancia **no** sobrevive al Construction Script (vuelve a `MI_ValleyDust_SC`: las llamadas
`SetColorParameterValueonMaterials` del CS lo marcan como modificado por el UCS) → resuelto con la copia `BP_LomaLife_SC`.

**DbgCut v2** (lo aplica el shader por `TimeP.y`): 0 todo · 2 terreno de píxel plano · 3 sin familias (píxel barato de héroes) ·
5 sin bruma (botón ATMOS) · 6 cielo plano · 7/8 terreno colapsado (7 oculta además el cielo). 1 y 4 ya no hacen nada (las lomas v1 están ocultas).
El polvo no responde a DbgCut.

**Costo (fxc SM5, cota de las dos ramas, sin medir en el Quest):** PS del terreno 352 slots (la v1 tenía 4 materiales de 96-113 + flecos);
VS 1.001 + 4.123 slots estáticos (10 bultos desenrollados, con salida temprana por caja: por vértice corren 1-2), 41k vértices (antes 46k-82k).
Sin flecos ni espejos: menos vértices y una sola capa opaca. Polvo 5.120+1.024 quads (Breath) + polen 160.

**Trampas de v2:**
- `set_properties` de `vectorParameters` de la MPC falla con *"ArrayAdd: elements changed alongside the size change"* si un elemento
  existente no coincide **bit a bit** (p. ej. 0.35 contra 0.3499999940395355): reenviar los existentes como float32 exactos y solo agregar.
- `remove_function_graph` + `add_function_graph` del mismo nombre puede devolver `<Nombre>_0` (el grafo viejo aún vivo): borrar el `_0` y
  volver a agregar; la segunda vez sale con el nombre limpio. Los nodos que llaman a la función conservan sus cables.
- `CaptureViewport` en el editor muestra el polvo con `VidaPreview` (sin Play).

**Sin hacer:** V7 (sombra larga: el terreno único la pide en el VS, quedó afuera), V8 time-lapse con capturas (se verificó por modelo:
≤ 0,23°/s), las capturas finales con `AtmP` 0,4 y rizaduras de 40 cm (las de `caps/V6*` son de un paso antes: bruma algo más espesa).
Assets v1 sin uso (no se borran, decide Beltrán): `M_LomaPasto_SC`, `M_LomaTuft_SC`, `SM_LomaTufts_SC`, `T_Lomas_Grass_Text`,
`M_LomaSky_SC`, los 5 `M_Loma*`/`MI_Loma*` de héroes, `SM_LomaDisc_*`.

## Session log
- 2026-11-21 (noche): construido H0–H7 en una sesión.
  - H0: `lomas_model.py` (borde en z = 0 ±2e-12 cm; pico 0,56°/s; isla quieta; 46.548 vértices). Se giraron L1/L2/L3/L6 para que las lomas crucen la vista (el yaw del plan las ponía de punta).
  - H1-H2: cielo, agua espejo y las 10 lomas; time-lapse 10 × 4,6 s: lomas 38 % de píxeles cambian, isla 0 %, cielo alto 1-2 % (deriva de cirros).
  - Ajustes mirando: cirros v2 (`T_LomaSky2_SC`, la v1 parecía "salto al hiperespacio"), lóbulo del satén por la pendiente (con la tangente del cepillado tapaba toda la loma), rizaduras de la isla a 0,08.
  - H6: flecos en L2 y L3 (2.000 mechones × 3 hojas). H7: panel de 6 botones.
  - No hecho: la sombra larga (opcional H5), la composición seca (opcional H7), los cascarones y el plano translúcido (experimentos A/B de H6: piden número del Quest), el control `DitherAmt` 0 de H1.

- 2026-11-21/22: v2 (arriba). Capturas `docs/entorno-lomas/caps/V0..V6, V_final_P1-4, V2_comparacion, V_contacto_*`.

## TODO
- v2: pasada de Beltrán en VR Preview (en curso). Medición en el Quest con DbgCut v2.
- Pasada de Beltrán en el visor y medición (`medir_lomas.sh`, dos poses). Si no entra, el orden de cortes del plan §5.
- Juzgar en el visor: aliasing de estrías y flecos con la cabeza en movimiento, bandas del cielo, confort del morphing, escala.
