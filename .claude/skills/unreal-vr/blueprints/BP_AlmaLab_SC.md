# BP_AlmaLab_SC — la Alma del laboratorio web en VR (AlmaLab/)

- **Ruta**: `/Game/SoulCharger/AlmaLab/Blueprints/BP_AlmaLab_SC` (+ `BP_AlmaLabPanel_SC`, los botones) · nivel `/Game/SoulCharger/AlmaLab/Maps/Test_AlmaLab` · APK `python tools/unreal/empaquetar_obra.py --variante almalab` (`com.almadigital.almalab`, "Alma Lab").
- **Pedido** (Beltrán, 2026-11-21): recrear en VR la Alma del Alma Lab (`web/alma-lab/`), propuesta **A · Membrane**, con sus valores (`web/alma-lab/presets/alma-lab-settings_Beltran_2026-11-21.json`, `P[1]` + `G` + `S`; matte.js desde `presets/TestAlma.json`), para mirarla en el visor y ajustar las animaciones.
- **Plan y costos**: `docs/alma-lab/PASO-A-UNREAL.md`. Fuentes de todo (HLSL, DSL, generadores): `tools/alma_lab/unreal/`.
- **Estado**: 🟢 construido, compila; PIE con la demo automática (capturas en `docs/alma-lab/caps/`) · ⬜ visor.

## Qué se reusó y qué es nuevo
| Reusado tal cual | Nuevo |
|---|---|
| Duplicado de `BP_Alma_SC` (Body/DefaultSceneRoot; el original no se tocó) | `M_AlmaLab_SC` (opaco, unlit, una cara), `M_AlmaLabMote_SC`, `SM_AlmaLabSphere_SC` (icoesfera nivel 5), `SM_AlmaLabMotes_SC` (700 quads) |
| Botones `BP_ShareButton_SC` (bStay, `TopShare` = placa propia por botón, copia de `MI_DemoBtn_PlateTopEnglish_SC`, textos con `gen_text.py` de la demo) | Curvas Bloom/Exhale/Glide + resortes (anim.js), reactividad (audio.js), anillos |
| Láser `BP_SeqRig_SC` en `ResultsBeam`, `bMountButton` false; clic = Pick del menú BDW (`BeamHitActor`, `AppearT ≥ 0,999`, `ResPressN`, `Pulse`) | `BP_AlmaLabPanel_SC` (solo une botones → Alma, ~40 nodos) |
| Voz 2D (`SpawnSound2D`) + fundido `FadeOut` del AudioComponent (receta de `BP_Alma_SC.StopSpeaking`) | Rasgos de voz precalculados (`precalc_voz.py`) en arreglos del BP |
Se SACÓ del duplicado: `Speak`/`SayClip`/envelope follower (solo da volumen y en PIE sin foco llega en 0), `StepAppear` (escala lineal = el estilo "Current"), `BootAura`, `FindPoint`/TargetPoints, y el arreglo de 34 VO (metería todos los clips viejos en el APK).

## Componentes
| | |
|---|---|
| `DefaultSceneRoot` | el origen = el CENTRO de la cabeza, fijado UNA vez a 0,6 s (`LabAnchor`, `bAnchorToHead`). Después Alma no sigue a la cabeza. |
| `Body` | `SM_AlmaLabSphere_SC` + `M_AlmaLab_SC`, BoundsScale 1,6, sin colisión ni sombra. El BP lo mueve en mundo cada cuadro (flotar + balanceo + escala). |
| `Motes` | `SM_AlmaLabMotes_SC` + `M_AlmaLabMote_SC`, BoundsScale 2. Sigue al Body con escala `size·PScale` (no la de aparición, igual que el web). |

## Registro de variables (instance-editable, NOMBRE EXACTO del preset)
| Categoría | Variables |
|---|---|
| 1-Forma | `size` `shapeAmp` `shapeFreq` `shapeSpeed` `detail` `warp` `seed` `floatAmt` (cm) `floatSpeed` `rotAmt` (°) `rotSpeed` |
| 2-Luz | `lightAz` `lightEl` `wrap` `midPos` `termPos` `termWidth` `termStr` `cavity` `rimPow` `rimStr` `ambAmt` `sheen` (0,1 = lo que guardó Beltrán; Mesh 3D sugiere 0) `dither` · matte.js: `rough` `normalSoft` `shadowLift` `velvet` `grain` `grainScale` · colores lineales `cLight` `cMid` `cShadow` `cTerm` `cRim` `cAmbTop` `cAmbBot` |
| 3-Voz | `react` `speedBoost` `voiceTint` `cVoice` `voiceRim` `rippleAmp` `rippleSpeed` `rippleWidth` `rippleDecay` `frontBulge` `bodySwell` `shiver` `shiverFreq` |
| 4-Motas | `moteCount` `moteSize` (m) `moteAlpha` `moteVoice` `moteSpeed` `moteSpread` `cMote` `cMote2` |
| 5-Movimiento | `stretchGain` `stretchMax` `lagAmt` `springFreq` `springDamp` `exciteAmt` `inDur` 2,2 `outDur` 1,8 `moveDur` 2,4 |
| 6-Audio | `attack` `release` `gain` `highGain` `onsetThresh` `onsetGap` `master` `voVol` `sfxVol` `sfxDrive` · `vo` (V6_03) · `sfxIn`/`sfxOut`/`sfxMove` (+`…Vol`) = `Alma_In_Bloom_t1`/`Alma_Out_Exhale_t1`/`Alma_Move_Glide_t1` |
| 7-Puntos | `points` (cm, relativos a la cabeza: front, left, right, high, close, side de schema.js) · `pointScales` · `bAnchorToHead` · `bStartPresent` |
| 8-Datos (no editables) | `featSounds` `featStart` `featFrames` `featData` (4 floats por cuadro a 60 Hz: rms, low, mid, high crudos) |
| Z-Estado | relojes `ShapeT` `Clock` `PtT` `FloatT`; audio `Env` `Fast` `Slow` `High` `SfxEnv` `VoT` `VoIdx` `VoFade` `VoFadeRate` `SfxT` `SfxIdx` `SfxGain` `LastOnset` `VoComp`; anillos `RipAge/Str/Ox/Oy/Amp[8]` `RipHead`; animación `Task` (0/1 in/2 out/3 move) `TaskT` `NextTask` `bPresent` `Pos` `From` `To` `S0` `S1` `PScale` `PointIdx` `Scale` `Excite` `Lift` `Presence`; resortes `Prev` `K` `KV` `LagA` `LagV` `SDir` `LDir`; `VdirW`; `Tmp*` (temporales: un bind puro se re-evalúa en cada uso) |
Los valores se cargan al CDO con `tools/alma_lab/unreal/cargar_rasgos_mcp.py` (`PERILLAS = True` → también `almalab_defaults.json`, que sale de `build_almalab.py defaults`).

## API pública
`Appear()` · `Disappear()` · `MoveNext()` (siguiente punto; si no está, aparece ahí) · `Speak()` (voz `vo`; funde la anterior) · `StopVoice()` (fundido 0,25 s). Si hay una animación en curso, la acción queda en cola (`NextTask`), como el web. Appear con Alma presente = Exhale y después Bloom.

## Grafos (fuente: `tools/alma_lab/unreal/almalab_src.dsl`)
- `BeginPlay → LabBoot` · `Tick → LabTick(min(dt, 0,05))` → `LabAnchor` → `LabAudio` (+`LabSpawn`, `LabClipEnd`) → `LabAnim` (+`LabFinish`/`LabQueued`) → `LabMotion` → `LabPlace` → `LabPushStatic` → `LabRipples` → `LabRipA`.
- Construction Script: `LabPushStatic` + Body/Motes en `points[0]` (se ve en el editor, quieta).
- **Parámetros del material** (float4, todos con `SetColorParameterValueonMaterials`):
  - `Shape` (amp, freq, detail, warp) · `ShapeB` (seed) · `VA` (rippleAmp, 1/rippleWidth, frontBulge, bodySwell) · `VA2` (shiver, shiverFreq, normalSoft);
  - `DynA` (ShapeT, Clock, excite + sfx·0,8, flatten 1) · `DynB` (lift, rough, shadowLift, grain);
  - `Audio` (env, velvet, –, high) · `Vdir` (dir local a la cabeza, grainScale) · `Stretch` (dir, k) · `Lag` (dir, amt);
  - `RipO0..7` (origen local, frente) · `RipA0/1` (8 amplitudes ya decaídas);
  - `LightDir` (dir, wrap) · `Ramp` · `Surf` · `Surf2` · 8 colores.
  - Motas: `Mote` · `MoteB` (reloj, Clock, presencia, count) · `BillR`/`BillU` (derecha/arriba de la cabeza en local, por metro).

## Trampas de esta construcción
- `get_node_type_pins` CREA nodos en el grafo que se le pasa (quedaron 8 sueltos en el EventGraph; el writer los borró al limpiar).
- Un componente agregado con `add_component` no aparece en `find_node_types("Variables|Default|")` hasta otra compilación + otra consulta; el getter `Variables|Default|GetMotes` igual existe.
- `Audio|Components|Audio|FadeOut` y `SetVolumeMultiplier` están duplicados (Synth/Audio): el FadeOut va por `create_node` con `declaring_class AudioComponent` (cirugía en `StopVoice`, pines 1 self, 2 0,25, 3 0).
- Los ids de las variables se piden al editor (`almalab_ids_raw.json`) y se mapean sin mayúsculas: `size` → `GetSize`.
- `AssetTools.write_file` con una ruta relativa (`/Game/../Saved`) falla y el error sale como error del script aunque esté dentro del try (no hubo Undo).

## Session log
- 2026-11-21: construido entero (material, motas, BP, panel, nivel, variante de APK). matte.js integrado sin tocar las entradas de los Custom: `normalSoft` en el vertex, el resto en componentes libres de `DynB`/`Audio`/`Vdir`.
- 2026-11-21 (tarde, pedido de Beltrán): la cáscara de motas sigue el CONTORNO de la ameba.
  - Qué cambió en el shader: `MoteVS` evalúa el mismo `shapeAt` + `place` del cuerpo (anillos, hinchazón, temblor, estiramiento y gota) en la dirección de cada mota del flujo. El radio del flujo (`1,08 + moteSpread…`) multiplica ese contorno.
  - Qué cambió en el material: `M_AlmaLabMote_SC` recibe los mismos parámetros del cuerpo (`Shape`, `ShapeB`, `VA`, `VA2`, `DynA`, `Vdir`, `Stretch`, `Lag`, `RipO0..7`, `RipA0/1`). El BP los empuja también al componente `Motes` (`LabPushStatic`, `LabPlace`, `LabRipples`, `LabRipA`), sin lógica nueva.
  - Costo: 2.800 vértices × un `shapeAt` completo ≈ 0,4 M de ALU por cuadro; despreciable al lado del cuerpo.
  - Verificación: en PIE se ve la cáscara estirada en el Glide y que acompaña los bultos al hablar (`docs/alma-lab/caps/motas_contorno.jpg`), sin errores.
- 2026-11-21 (noche, Beltrán vio el APK):
  - Motas: `moteSize` 0,00425 y `moteAlpha` 0,3, en el CDO y en la instancia.
  - Entrada = el Exhale al revés, con `inStyle` = "exhale_rev"; "bloom" vuelve a la de antes.
    - Toma la x de 1 a 0 en `outDur`, por `TmpXe`/`bOutCurve` en `LabAnim`.
    - Sonido `sfxInRev` = `Alma_In_ExhaleRev_t1`: el Exhale invertido muestra por muestra, sin proceso. También tiene rasgos precalculados.
    - Captura que compara entrada y salida: `docs/alma-lab/caps/entrada_salida_espejo.jpg`.
  - La comparación de strings va con `Utilities|String|EqualExactly(String)`: con `==` el DSL elige otra variante y falla con "Could not connect pin … to A".
- 2026-11-21 (noche): medición y optimización sin cambiar la imagen (`docs/alma-lab/caps/opt_antes_despues.jpg`).
  - **Banderas** (`LabCmdLine`, con `GetCommandLine` + `ParseParam`, igual que `-V6Auto`): `-AlmaSpeakLoop`, `-AlmaMoveLoop`, `-AlmaHidden`.
    - Las mismas perillas existen en la instancia: `bPerfSpeak`, `bPerfMove`, `bPerfHidden` (H-Test).
    - `LabPerf` escribe en el log `ALMA PERF config: …` al arrancar y `ALMA PERF state=<idle|speak|move|hidden>` cada segundo.
  - **Shader del cuerpo y de las motas**, ramas UNIFORMES que dan el mismo resultado:
    - la voz (8 anillos) solo si alguna amplitud es mayor que 0; la hinchazón solo si env es mayor que 1e-4;
    - `place()` saltea aplanado, estiramiento y gota cuando son la identidad;
    - el BP pone a 0 los resortes `K`/`KV`/`LagA`/`LagV` cuando bajan de 1e-4, así esas ramas se saltean en reposo.
  - **Motas:** `shapeAt(..., det = false)`, sin la octava de detalle.
  - **Píxel:**
    - Oren-Nayar sin `acos`/`sin`/`tan` (identidades exactas con `sqrt`);
    - `pow(x, 6)` → 3 productos; `L` ya llega unitaria;
    - el dither usa `sqrt(c)` en lugar de `c^0,545` (ruido de 1 LSB);
    - deshacer el estiramiento y el aplanado solo cuando hacen falta.
  - Fuentes anteriores: `tools/alma_lab/unreal/*_v1.hlsl`.
