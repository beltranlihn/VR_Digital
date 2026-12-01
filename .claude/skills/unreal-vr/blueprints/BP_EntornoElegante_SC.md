# BP_EntornoElegante_SC — Entorno Elegante (el valle de Breath elevado, composición A)

- **Ruta**: `/Game/SoulCharger/EntornoElegante/Blueprints/BP_EntornoElegante_SC`, colocado en `Maps/Test_EntornoElegante` en (0,0,0) sin rotar.
- **Plan**: `docs/entorno-breath-elegante/PLAN.md` (Fable). Inventario de partida: `docs/entorno-breath-elegante/B0-INVENTARIO.md`. Capturas: `docs/entorno-breath-elegante/caps/` (B0, E1, E2, E3).
- **Estado (2026-11-22)**: E0-E4 hechos (E4 = la pasada de arreglos tras las fotos E2: `docs/entorno-breath-elegante/E4-NOTAS.md`). 🟢 PIE en viewport y PIE en VR sin errores (RIG instalado, sin Accessed None) · 🟡 VR Preview de Beltrán (E4) · ⬜ Quest/APK.

## Nivel
Duplicado de `Test_Breath` sin la mecánica: PlayerStart en (0,0,0), GameMode `BP_XRGameMode` (World Settings), `Elegante_Rig` = `BP_SeqRig_SC` (`bMountButton` false), `EntornoElegante`.
Base de comparación (B0) OCULTA, no borrada: `B0_ValleBreath_Oculto` / `B0_CieloBreath_Oculto` (StaticMeshActor, copia del valle de Breath con `MI_ValleElegante_SC`, niebla 0) y `B0_VidaBreath_Oculta` (`BP_ValleyLife_SC` original, `DustMesh` invisible, `bGusts`/`bBreathGusts` false). Se ocultan con `bVisible` del COMPONENTE (`bHidden` del actor no oculta en el editor y `bHiddenEd` no se puede escribir por MCP).

## Piezas
| Asset | Qué |
|---|---|
| `Meshes/SM_ElegA_SC` | 97.921 v / 195.200 t. Malla polar conforme (640 sectores, 153 anillos; los anillos pasan por las 10 crestas). FBX de `tools/entorno_elegante/gen_eleg_mesh.py` (Blender en segundo plano) desde `out/eleg_A_640.npz` (`eleg_model.py`). Normales importadas (`FBXNIM_ImportNormals`). `positive/negativeBoundsExtension` Z 1500 |
| `M_ElegTerreno_SC` + `MI_ElegTerreno_SC` (P1) + `_P2/_P3/_P4_SC` | Unlit, opaco, UNA cara, `MFPM_Full_MaterialExpressionOnly`. Custom `ElegWPO`→WPO, `ElegVS`→VertexInterpolator_0→`VI0`, `Append(PreSkinnedPos.xy, TexCoord0)`→VertexInterpolator_1→`LPS`, `ElegPS`→Emissive. Código: `tools/entorno_elegante/hlsl/*.hlsl` + preludio de `build_codes.py` (out/codes.json) |
| `M_ElegCielo_SC` + `MI_ElegCielo_SC` (P1) + `_P2/_P3/_P4_SC` | Unlit, opaco, dos caras; `ElegSkyPS`. Esfera ×2000, `bTreatAsBackgroundForOcclusion` |
| `Textures/T_ElegGrano_SC` | 512², R grano / G moteado, sin sRGB, `TEXTUREGROUP_World`, `TF_Trilinear`. `gen_grano.py` |

**Canales horneados (en UV, NO en color de vértice: precisión completa, sin la duda sRGB del importador)**: UV0 (Str, StrMask) · UV1 (Dz cm, Ph) · UV2 (Mv, Tone) · UV3 (Sun, Occ) · UV4 (Tuck, Line). En el material `VC = Append(TexCoord3, TexCoord4)` = (Sun, Occ, Tuck, Line) como en el borrador. `gen_eleg_mesh.py` escribe `1 − v` porque el FBX de Unreal invierte la V.
**Parámetros empaquetados** (cada escalar del borrador es un componente de un VectorParameter; el preludio del Custom los desempaqueta con su nombre): `PLuz`(Wrap, TermSoft, ShadowAmt, OccAmt) · `PSombra`(TuckAmt, DeepAmt, RimAmt, CreaseAmt) · `PBrillo`(Sheen, SheenW, SheenBack, ToneAmt) · `PGrano`(GrainTile, GrainAmt, GrainFar, GrainMidRatio) · `PGrano2`(GrainMidAmt, StrataN, StrataAmt, AerialAmt) · `PSalida`(AerialDist, Exposure, DitherAmt, PerfMode) · `PMov`(MorphAmt, MorphSpeed, TimeOfs, ReliefScale) · `PSwell`(SwellSlope, SwellScale, SwellSpeed, SwellNear) · `PSwell2`(SwellFull) · cielo `PCielo`(SkyGradTop, GlowPow, GlowHeight, GlowAmt) · `PSalidaC`(Exposure, DitherAmt, PerfMode). Colores sueltos: `LightDir`, `ColLit/Mid/Shadow/Deep/Rim/Sheen`, `SkyHorizon`, `SkyZenith`, `SkyGlow`, `GlowDir`. Los VectorParameter entran al Custom por la salida 5 (RGBA); los colores por la 0 (RGB).
fxc SM5: ElegWPO 26 · ElegVS 68 · ElegPS 120 (2 muestras) · ElegSkyPS 52.

## Registro de variables (instance-editable salvo Z-Datos)
| Cat. | Variable | Rol (valor en la instancia) |
|---|---|---|
| 1-Composicion | `ReliefScale` | escala del relieve de cada cresta (1; 0,75-1,25) |
| 2-Luz | `SunAzOfs` | gira la luz ±20° respecto del sol horneado (la sombra horneada NO gira) |
| | `Wrap` `TermSoft` `ShadowAmt` `OccAmt` `TuckAmt` `DeepAmt` | 0,35 · 1 · 0,85 · 0,7 · 0,85 · 0,9 |
| 3-Lineas | `RimAmt` `CreaseAmt` `StrataAmt` `Sheen` | 0,55 · 0,5 · 0 · 0,10 |
| 4-Color | `Palette` (0-3 = P1 Porcelana, P2 Arena, P3 Alba, P4 Seda) · `Exposure` | 0 · 1 |
| 5-Grano | `GrainAmt` `GrainMidAmt` | 0,12 · 0,02 (instancia; el CDO dice 0,05: el grano de la textura tiene desvío 0,16 y a 0,05 casi no se ve) |
| 6-Cielo | `GlowAmt` | 0,8 |
| 7-Movimiento | `MorphAmt` `MorphSpeed` `SwellSlope` `bMove` | 0,10 · 1,5 · 0,035 · true |
| 8-Aire | `AerialAmt` | **0 (niebla apagada)** |
| 9-Medicion | `PerfMode` | 0 (1 vértice barato, 2 píxel barato, 3 los dos) |
| Z-Datos | `SunAz` 40 · `SunEl` 18 (con los que se horneó) · `GroundMats`/`SkyMats` (4 MI, uno por paleta) | — |

## Grafos
- **Construction Script** → `ApplyLook`.
- **ApplyLook**: `SetMaterial` de `Ground`/`Sky` con `GroundMats[Palette]`/`SkyMats[Palette]` (clamp) → `φ = Yaw − (SunAz + SunAzOfs)` → `LightDir` = (cos el·cos φ, cos el·sin φ, sin el), `GlowDir` igual a 3° → `SetColorParameterValueonMaterials` (LinearColor: no pierde el alfa) de los packs. `bMove` multiplica `MorphAmt` y `SwellSlope`. Sin Tick (el tiempo es `View.GameTime` en el Custom).
- 🔴 La izquierda del modelo (+Y de numpy/Blender) llega a Unreal como −Y (izquierda): verificado contra el horizonte del modelo. Por eso φ lleva signo menos.

## Verificado (2026-11-22)
- `eleg_check.py A --controles`: 7/10 en verde y los dos controles positivos fallan como deben. Fuera de tope: 4 (pendiente máxima 72,7° en el barlovento de las crestas 3 y 4, del modelo), 5 (penumbra en el límite, 0,40) y 9 (4 quiebres chicos en Sun).
- Silueta ×2 sin facetas (`E1_silueta_*_x2.png`). Paletas (`E2_hoja_paletas.png`). Grano con y sin (`E2_grano_x2_con_sin.png`, efecto chico: ~0,4 niveles de desvío).
- E3: control `MorphAmt` 0 + `SwellSlope` 0 → dos capturas idénticas byte a byte. Con movimiento: 2-3 % de píxeles cambian cada 4,6 s y la hondonada 0 % (`E3_timelapse.gif`). Prueba de cabeza (ojo corrido 40 cm): el horizonte lejano se corre 0,39 px y lo cercano cambia (paralaje): nada sigue a la cámara.

## Trampas de esta construcción
- `StaticMeshTools` no expone los build settings de la malla (ni `sourceModels`): quedan normales de 8 bits y UV de media precisión (para estos canales alcanza; la normal puede escalonar un degradado casi blanco).
- `ComponentMask.input` no se escribe con `set_properties`; sí con `connect_expressions(..., to_input_name "None")`.
- `bHidden` no oculta en el editor (las capturas del viewport lo siguen mostrando).
- Cambiar defaults del CDO y compilar NO actualizó la instancia ya colocada: hay que escribir los valores en la instancia.


## E4 (2026-11-22): lo que cambió (detalle y números en `docs/entorno-breath-elegante/E4-NOTAS.md`)
- **Malla en uso: `SM_ElegE2_SC`** (composición "E" de `tools/entorno_elegante/comps_e4.py`; 108.161 v / 215.680 t; sectores por
  curvatura; sol horneado az −135 el 13). `SM_ElegA_SC` y `SM_ElegE_SC` (E con sol de frente) quedan sin uso, no se borran.
  🔴 La instancia guarda su propia malla en `Ground`: cambiar la plantilla del CDO no la actualizó; se escribió en la instancia.
- **UV5 = normal (x, y) en ejes de Unreal** → Custom `ElegNrm` → Transform local→mundo → `ElegPS.Nw` (la de 8 bits escalonaba).
- **`ElegPS`**: línea de luz/grieta antialiasada por `fwidth` y perspectiva tonal por capa (`PCapas`). **`ElegWPO`/`ElegVS`**:
  `Tt = View.GameTime·(1 − TimeFreeze) + TimeOfs` (para grabar a tiempo real). fxc: 27 / 69 / 134 / Nrm 7 / cielo 52.
- **Variables nuevas**: `DepthAmt` 0,55 y `DepthLift` 0,45 (4-Color) · `bFreezeTime` y `FrozenT` (9-Medicion, solo para el reel;
  dejar false/0). Función nueva **`ApplyExtra`** (CS, después de `ApplyLook`): empuja `PCapas`, `PSwell2` (800, freeze, 0, 0) y
  vuelve a empujar `PMov` con `TimeOfs = FrozenT·freeze`.
  🔴 `bFreezeTime` y una var `FreezeTime` tienen el MISMO getter (`GetFreezeTime`): por eso el float se llama `FrozenT`.
- **Instancia (valores E4)**: Wrap 0,12 · ShadowAmt 1 · OccAmt 0,8 · TuckAmt 1 · DeepAmt 1 · RimAmt 0,6 · CreaseAmt 0,5 · Sheen 0,12
  · Exposure 1,05 · Grain 0,12/0,02 · Morph 0,10 a 1,5 · Swell 0,035 · AerialAmt 0. CDO: SunAz −135, SunEl 13.
- **P1 nueva** en `MI_ElegTerreno_SC`/`MI_ElegCielo_SC` (luz cálida `#FBF6EC`, medio `#E3DFD9`, sombra `#8C9AAE`, profundo `#4F6079`).
- Reel: `docs/entorno-breath-elegante/reel/E4_reel_entorno_elegante.mp4` (cuadro a cuadro con `bFreezeTime` + `FrozenT`).
- Trampa: `eleg_model.py` corrido como `__main__` no ve lo que `comps_e4` ajusta (son dos módulos); el `main` usa la copia importada.

## E5 (2026-11-22): tres poses que se funden + crestas que viajan (detalle en `docs/entorno-breath-elegante/E5-NOTAS.md`)
- **Malla en uso: `SM_ElegE5_SC`** (pose A = E de E4 + UV6 = texel del vertice). Poses B y C en **`T_ElegPosesPos_SC`** (RGBA32F 1024x256: dr, dz cm, Nx, Ny; B izquierda, C derecha) y **`T_ElegPosesLuz_SC`** (RGBA8: Sun, Occ, Tuck, Line). Fuentes: `tools/entorno_elegante/comps_e5.py`, `e5_build.py`, `gen_exr.py`, `hlsl/ElegWPO5.hlsl`, `ElegPoseVS.hlsl`, `_pose_w.inc`.
- **Material `M_ElegTerreno_E5_SC`** (copia del de E4): `Custom_0` = ElegWPO5 -> `Transform_1` (local->mundo) -> WPO; `Custom_4` = ElegPoseVS (salida = SOTL -> `VertexInterpolator_2` -> `ElegPS.VC`; salida extra `NOut` -> `VertexInterpolator_3` -> `Transform_0` -> `ElegPS.Nw`). `ElegNrm` (Custom_3) queda sin uso. `MI_ElegTerreno_SC` (y con el P2-P4) tiene como padre este material.
- **Variables nuevas (7-Movimiento)**: `PoseBlendSpeed` 1 · `PoseMix` -1 (0/1/2 fija A/B/C) · `TravelAmt` 0,12 · `TravelSpeed` 1. Funcion **`ApplyPose`** (CS, despues de `ApplyExtra`) empuja `PPose`. Las variables nuevas nacieron en 0 en la instancia: se escribieron.
- 🔴 Pesos solo por azimut (con pesos por capa los anillos se cruzaban) y normal con el termino dw/dtheta (sin el, luz despegada p99 15-27 grados).
- Vuelta a E4: `MI_ElegTerreno_SC.parent = M_ElegTerreno_SC` + `Ground` de la instancia = `SM_ElegE2_SC`.
- 🔴 Los cambios de estructura del BP se hicieron con el nivel de Beltran abierto (no se cambio de nivel: estaba sucio con sus valores). Antes se guardo su nivel; actores 13 -> 13.

## TODO
- E4: VR Preview con Beltrán (lista del plan §7.3).
- E5: composiciones B y C, estratos, polvo, `AerialAmt`. Mallas M y L (`gen_eleg_mesh.py` con S 448 / 320).

- **E5b (2026-11-22)**: malla `SM_ElegE5b_SC` + `T_ElegPosesPos5b_SC`/`T_ElegPosesLuz5b_SC` (primera cresta a 13 m en las 3 poses, planicie del asiento 0-6 m, horizonte 760 m; B y C con otra primera linea; la onda de crestas desde 7-13 m). Detalle en E5-NOTAS.md, seccion E5b. Valores de la instancia de Beltran intactos.
- **E5c (2026-11-22)**: malla `SM_ElegE5c3_SC` (126.081 vertices) + `T_ElegPosesPos5c3_SC`/`T_ElegPosesLuz5c3_SC`. Primera fila = 3-4 lomas sueltas a 30-58 m con pasos (61-67 % del azimut); capas hasta un horizonte a 3 km; `Sky` a escala 10000; `ApplyExtra` DepthStart/End 2,0/11,0. `SM_ElegE5c_SC`/`5c2` quedan sin uso (pasos intermedios). Detalle en E5-NOTAS.md, seccion E5c. Valores de la instancia de Beltran intactos.
- **E5d (2026-11-22)**: malla `SM_ElegE5d_SC` + `T_ElegPosesPos5d_SC`/`T_ElegPosesLuz5d_SC`: filas 1-4 a 8-14 grados (escalonadas), 5-8 un poco mas, horizonte igual; planicie sube desde ~18 m; ladera recta en los pasos (horizonte p99 <= 0,044 px). Detalle en E5-NOTAS.md, seccion E5d.
- **E5e (2026-11-22)**: malla `SM_ElegE5e_SC` (fila 1 -2 grados) + `T_ElegPosesPos5e_SC`/`Luz5e`. Perillas nuevas (categoria **8-Textura**): `RippleAmt` 0,06 · `RippleScale` 0,8 m · `RippleFar` 4000 cm · `WindDir` 35 · `ContactAmt` 0,06 · `LayerSep` 0,5. Funcion **`ApplyTexture`** (CS, despues de `ApplyPose`) empuja `PRipple` (RippleAmt, RippleFar, cos/sin(WindDir)/(RippleScale*100)) y `PContacto` (ContactAmt, LayerSep, 0, 0). `ApplyExtra` DepthStart 2,0 -> 0,0. Las variables nuevas nacieron en 0 en la instancia: se escribieron. Actores 13 -> 13.
- **E5f (2026-11-22)**: malla `SM_ElegE5f_SC` (filas 1-4 -1,8 grados, lejanas mas altas, horizonte 13 grados). **Perillas de color** (4-Color): `bCustomColors` + `ColLit` `ColMid` `ColShadow` `ColDeep` `ColRim` `ColSheen` `ColFar` (= SkyHorizon del terreno) `SkyZenith` `SkyHorizon` `SkyGlow`; arrays `PalCol*`/`PalSky*` (Z-Datos, 4 paletas, leidos de las MI). Funcion **`ApplyColors`** al final del CS: true -> SetColorParameterValueOnMaterials al Ground/Sky; false -> copia la paleta `Palette` a las perillas (apagar y prender = recargar). Sin tooltips: el MCP no los escribe. Gotcha: el getter de un bool `bX` en el DSL es `Variables|<cat>|GetX` (sin la b).
- **E6 (2026-11-22) polvo**: componente **`Dust`** (`SM_ElegPolvo2_SC` + `M_ElegPolvo_SC`, copia del material del terreno con `PolvoVS`/`PolvoPS`); funcion **`ApplyDust`** al final del CS (empuja LightDir, PMov, PSwell2, PPose, PSalida, PDust1-3, ColSheen, SkyGlow al Dust). Perillas **A-Polvo**: DustAmtFine 0,8 · DustAmtMid 0,4 · DustAmtBokeh 0,06 · SpindriftAmt 0,35 · DustSize 1 · WindSpeed 40 · SunGlintAmt 1 · GustRate 1; `DustPxPerRad` (9-Medicion, 0 = Quest). Detalle en `docs/entorno-breath-elegante/E6-POLVO.md`. `SM_ElegPolvo_SC` (la primera, 2500 finas en +-8 m) queda sin uso. Gotcha: `add_component` por MCP + instancia: escribir malla/material/visible tambien en la instancia (gotcha 320).
- **E6b (2026-11-22)**: polvo visible en 360 (brillo base + contraluz como plus, polvo en sombra mas oscuro/calido); perillas `DustContrast` 0,8 / `DustTint` 0,5 (A-Polvo); `PDust3` = (WindDir grados, DustTint, px/rad, DustContrast) -- en `ApplyDust` se borraron los Cos/Sin y se conectaron getters. Malla `SM_ElegPolvo3_SC` (4000/2500/40/600). OJO: el sol de la escena esta en yaw 45 (no 135).
- **E6c (2026-11-22)**: sin velos (malla `SM_ElegPolvo4_SC`, 6540 quads; el VS ya no usa ElegWPO5); motas siempre mas claras que el aire (DustContrast = cuanto mas claras, DustTint = tinte calido de la luz); valores: Fine 1,5 · Mid 1,2 · Bokeh 0,25 · Spindrift 0 · Size 1,6 · Contrast 0,4 · Tint 0,5 · WindSpeed 25 · SunGlint 0.
- **E6d (2026-11-22)**: motas de Mind portadas: componentes `MotesFar/Mid/Near` (`SM_ElegMotes*_SC` + `M_ElegMotes_SC`, copia de `M_FluidMotes_SC` apuntando a `MPC_ElegMotes_SC`); funcion **`ApplyMotes`** (CS + BeginPlay; LayerA/B por componente + MPC Mote/FTop/FMid/FBot/DriftVel). Perillas **B-Motas**: MoteBright 2,2 · MoteAlpha 1,5 · MoteCurrent 2,9 · MoteSize 1. `Dust` (E6c) oculto. Absorb de la MPC 3000 (Mind 695). Live 0, Head fijo (0,0,120).
- **E6e (2026-11-22)**: curl suave + capa muy lejana.
  - Función **`ApplyMotes2`** (CS + BeginPlay, después de ApplyMotes):
    - `MotesVFar` LayerA = (40000, 6·MoteSize, 12·MoteSize, 1·MoteAlpha); LayerB = (1500, 3500, 12000, −1). El −1 es el flag de capa muy lejana.
    - MPC Flow = (CurlAmt, CurlScale, 0, 0,545); Phase.z = CurlSpeed; Absorb = (MoteFarDist, 0,95, 0,6, 4).
  - Perillas B-Motas: CurlAmt 60 · CurlScale 70 · CurlSpeed 0,12 · MoteFarDist 40000; MoteSize 0,67 (Beltrán).
  - VS de `M_ElegMotes_SC`: piso de 1,25 px (MPC `StirK.w` = px/rad de captura, 0 = Quest) y clamp del offset a 1500 m. Fuente en `Saved/ClaudeScripts/EntornoElegante/out/motes_vs_e6e2.txt`.
- **E7 (2026-11-22)**: la respiración maneja el entorno (detalle: `docs/entorno-breath-elegante/E7-RESPIRACION.md`).
  - **Señal y rig:**
    - Lee `MPC_Breath` (`Signed`, `On`), igual que el metaball.
    - `Elegante_BreathRig` (`BP_BreathRig_SC`) colocado con los valores de instancia de Test_Breath (solo `bShowControllers`/`bShowSensors`/`bHideHands` false).
    - `BreathBegin` (BeginPlay) lo encuentra con `GetActorOfClass` y llama `SetRigActive(true)`.
  - **Pesos y salidas:**
    - Pesos `Inhale = On·smoothstep(S)`, `Exhale = On·smoothstep(−S)`, `Rest = 1 − los dos`.
    - Seguidor de frenada física (`WeightRiseTime` 1,5 / `WeightFallTime` 2).
    - `MorphAmt`/`MorphSpeed`/`ReliefScale` pasaron a ser SALIDA (`Z-Respiracion`, no editables): las perillas son `*Inhale/*Exhale/*Rest` en `C-Respiracion`.
    - Colores: `Col*`/`Sky*` de `4-Color` = Rest; `*Inhale`/`*Exhale` en `C-Respiracion Inhale/Exhale`.
  - **Fase de la ondulación INTEGRADA** (`MorphPhase += MorphSpeed·dt`, vuelta en 3337) → `PSwell2.z`, con `PSwell2.w` = 1 en Play. Shader `mph = w > 0,5 ? z : MorphSpeed·Tt`, así el editor sigue animando.
  - **Simulación:** `C-Simulacion` (`bSimBreath` false al entregar).
  - **Funciones:**
    - Lectura y pesos: `BreathSense`, `BreathTargets`, `BreathFollowIn/Ex`, `BreathMix`.
    - Empuje al material: `BreathPushMov`, `BreathPushColors` (solo si los pesos cambian > 1e-4).
    - Llamadas: `BreathEditor` (al inicio del CS), `BreathBegin`, `BreathTick` (EventTick).
  - **Trampas pagadas:**
    - `GetScalarParameterValue` del MPC por DSL agarra el de `MaterialInstanceConstant`: crear con `create_node` + `declaring_class` `KismetMaterialLibrary`. Es impuro: va en la cadena de exec.
    - Una función borrada y recreada con el mismo nombre nace `_0`: usar otro nombre (`BreathSense`).
    - `%` no existe para float en el DSL.
- **E7b (2026-11-22)**: la sincronía es la del metaball.
  - **Mapeo:** `BreathTargets` ahora solo llama a **`BreathMap`**: `wI = On·S·a`, `wE = −On·S·(1−a)`, con `a = smoothstep((S+1)/2)` (el mapeo del blob).
  - **Sin seguidor extra:** `WeightRiseTime`/`WeightFallTime` 0.
  - **Mismo cuadro que el rig:** `AddTickPrerequisiteActor(rig)` en `BreathBegin`.
  - **Medido en PIE con `bFakeBreath`:** `ReliefScale` = fórmula(`Signed` del mismo cuadro), desfase 0. Antes: 472 ms con 1,5/2 s.
- **2026-11-23 — metaball de malla en el entorno + medición en el Quest** (no se tocó ningún valor ni la lógica del entorno):
  - **`Elegante_Metaball`** (`BP_BreathBlobMesh_SC`, `M_BreathBlobMesh_Opt_SC` + `SM_BreathBlobMesh_Opt_SC`) en (380, 0, 162,18): la misma posición relativa al PlayerStart (z 5) que en Test_Breath.
    - Los mismos valores de instancia que `Entering_Blob`, con `bAutoAppear` true. Lee `MPC_Breath`, que escribe el único rig (`Elegante_BreathRig`).
  - **`Elegante_Perf`** (`BP_EntPerf_SC`) solo actúa con **`-MBPerf`**:
    - Apaga el rig y fija `MPC_Breath` (`On` 1, `Signed` 0; −1 en la fase de exhalar).
    - Cada 25 s alterna todo / sin_metaball / sin_motas / sin_aire / terreno_cielo / solo_cielo / todo_exhalando, con `SetVisibility` de los componentes `Motes*`, `Ground` y `AirMesh`, más `BlobAppear`/`Disappear`. Pone el blob a 3,8 m delante de la cámara.
  - **App** `com.almadigital.entornoelegante` (variante `entornoelegante`).
  - **Medición:** `docs/metaball-optimizado/medicion_quest_entorno_elegante.txt`.
    - Todo: 10,6 ms a 72 fps estables, con la GPU subida a nivel 4 (545-599 MHz).
    - Normalizado a 456 MHz: unos 12,7 ms. Terreno ≈ 4,5-5,8 · metaball ≈ 2-3 · motas ≈ 0,8-2 · aire ≈ 0 · cielo + base de la app ≈ 3,2.
- **E9 (2026-11-23)**: detalle en `docs/entorno-breath-elegante/E9-VELOCIDAD-Y-TERRENO.md`.
  - **El "cambio de seed" no era la fase.** La fase integrada es continua: medido por cuadro en PIE. Era la AMPLITUD (MorphAmt ×6 y ReliefScale ×2) respirando.
    - Perilla `BreathShapeAmt` (C-Respiracion, 0) + función `BreathShape` después de `BreathMix`: con 0 solo respira la velocidad.
  - **Terreno en 9 componentes** `GroundS0..S7` (sectores de 45°) + `GroundSC` (asiento), mallas `SM_ElegE9S*_SC`.
    - Densidad por azimut: frente idéntico, costados ½, atrás ¼.
    - Bounds por envolvente del VS.
    - `ApplySectors` (CS + BeginPlay) esconde `Ground` y les pone el MID de `Ground`.
    - Perilla `bTerrainSectors` (9-Medicion, true).
  - **Medidor** `BP_ElegTerrPerf_SC` (`-TerrPerf`).
  - **Trampa:** `BP_EntPerf_SC` (del metaball) usa `SetVis("Ground", on)` por prefijo. Ahora también prende la `Ground` vieja oculta: en sus fases con terreno se dibujarían los dos.
