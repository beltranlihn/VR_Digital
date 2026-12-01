# BP_MindDirector_SC — las tres versiones de Mind (Mechanics/Mind/)

- **refPath**: `/Game/SoulCharger/Mechanics/Mind/Blueprints/BP_MindDirector_SC.BP_MindDirector_SC` · parent Actor · creado 2026-11-16.
- **Origen:** revisión de Mind con un agente Fable 5.2 (perfil de jurado de festivales VR) y pedido de Beltrán (11-16): *"Construye las 3 versiones. Así puedo elegir la mejor."*
- Lo que Beltrán criticó de Feed, y cómo se resolvió aquí:
  - **"Tosca":** las partículas llegaban y la ameba crecía de golpe al final. → **Carga gradual:** cada paquete que llega suma un poco, y la ameba lo sigue con un resorte.
  - **Protoamebas de otros colores:** → **Amebitas lilas**, hermanas de la célula (`M_MindMote_SC`).
  - **Mirar fijo es aburrido:** → **Tres mecánicas** distintas para comparar.
- **Fuente:** `tools/bp_fuentes/MindVersions/` (`mind_src.dsl` → `gen_mind_dsl.py`; `build_mind.py` = variables y funciones; `setup_level.py` = cómo se armó cada nivel; `mote_material.py`; `make_mind_sounds_v2.py`; `cap.py`; `wipe.py`). El original de trabajo está en `VR_Test/Saved/ClaudeScripts/MindVersions/`.

## Los tres niveles (copias de `Test_Feed`; `Test_Feed` no se tocó)
En cada copia se hizo lo mismo:
- se sacaron el director de Feed y sus 6 protoamebas;
- la ameba se movió a (195, 0, 82), unos 11° bajo los ojos (0, 0, 120), escala 0,7, giro 180;
- se colocó `BP_MindDirector_SC_C_0` en el origen.

Quedan 16 actores por nivel.

| Nivel | `Mode` | Qué es | Overrides de instancia |
|---|---|---|---|
| `Test_Mind_Drift` | 0 | **La corriente:** el mundo avanza (el `TravelStep` del fluido). Las amebitas vienen hacia ti; al mirar una se enciende y se vacía en tu ameba; las que no miras pasan y quedan atrás. Cada una entregada deja su palabra. | `FillMotes` 10 |
| `Test_Mind_Still` | 1 | **Aguas quietas:** las manos revuelven el agua (`bHandStir`). Con quietud, las amebitas tímidas se acercan de a una y se funden; con movimiento brusco se apartan. Se cierra antes si ya se fundieron todas. | `StageTime` 90 · `FillMotes` 6 |
| `Test_Mind_Lantern` | 2 | **La linterna:** penumbra. La mirada es un cono suave de luz; lo que alumbras despierta, suena (una nota de la escala pentatónica) y gotea luz a tu ameba. El fluido se aclara con lo encendido. Sin palabras. | `MoteCount` 10 · `MoteDark` 0,22 · `ShrinkBy` 0,15 · `bWords` false · `FillMotes` 10 · `MoteSize` 0,16 · `DripGap` 0,9 |

## Lo común
- **La carga:** cada amebita vale 1 y entrega `Packets` (12) paquetes.
  - Cada paquete es una estela de `NS_ThoughtMotes_SC` que viaja por una curva de Bézier, con arco `FlyArc`, en `FlyTime` s; acelera al final.
  - **Al llegar** un paquete:
    - `ChargeT` sube 1/(`Packets`×`FillMotes`);
    - `Pulse` sube `PulseKick` (tope 1,5);
    - suena `SND_MindBead`, cuya nota sube con la carga;
    - hay un toque háptico de escala 0,25.
  - `Charge` sigue a `ChargeT` con un **resorte críticamente amortiguado** (`SpringW`): sin escalones y sin pasarse.
- **La ameba con `Charge`:**
  - escala de `MainScaleLo` a `MainScaleHi` (smootherstep), más `PulseScale` por latido;
  - luz L = `Charge` + `PulseLight`×`Pulse`;
  - color de apagado (`SleepTint`/`SleepMix`/`SleepDim`) a original, y a tibio (`WarmCol`, `WarmMix`);
  - vida y brazos más vivos (`AwakeLife`, `AwakeCurl`, en escalones `LifeSteps`).
- **`Calm` (0-1):** quietud de la cabeza (grados/s entre `CalmLoDeg` y `CalmHiDeg`) × quietud de las manos (velocidad que calcula el fluido, `HandVL`/`HandVR`, entre `HandLo` y `HandHi`).
  - **`EEGIn` ≥ 0 lo mezcla con el sensor** (`EEGWeight`). Es la entrada para Muse/PiEEG: escribirle 0-1 desde afuera.
  - `Calm` maneja el `GlobalState` de la célula (×`StateCalm`), su `Agitation` y el `EEG` del fluido.
- **Final por reloj:**
  - fase 1 dura `StageTime` s;
  - fase 2 (cierre): la carga sube al menos a `FloorCharge`, suena `FinaleSound`, se apaga el viaje; en la linterna todo se enciende solo y en aguas quietas llegan todas;
  - después de `EndHold` s, `bStageDone`.
- **Palabras** (`bWords`): al terminar de entregarse una amebita, su palabra (`WordMats`: TRUST, PATIENCE, GRATITUDE, CLARITY, PRESENCE, JOY, CALM) emerge sobre la ameba (`WordOffset`) con el barrido líquido.

## Funciones (23)
- **`EventGraph`:** `BeginPlay → MdBoot` · `Tick → MdStep(min(dt, 0,05))`.
- **Arranque:**
  - `MdBoot`: las amebitas (componentes esfera + `M_MindMote_SC`, ocultas), con su lugar según el modo; el pool de estelas; la palabra; el fluido.
  - `MdBootMain`: la ameba.
- **`MdStep`:** fases → `MdEye` → modo (`MdDrift` / `MdStill` / `MdLantern`) → `MdMote` por amebita → `MdPackets` → `MdMain` → `MdWord` → `HandV` y `EEG` del fluido.
- **Mirada:**
  - `MdEye`: el ojo simulado; la cámara real va por `MdCam` si no está `bDebugAuto`; calcula `Calm`.
  - `MdCam`: la cámara del jugador.
  - `MdGaze`: el cono de La corriente (`GazeDeg`/`GazeOut`).
- **Amebitas:**
  - `MdSpawn`: un carril de La corriente.
  - `MdDeliver(I, Dt, Rate)`: vacía y lanza un paquete en cada 1/`Packets`.
  - `MdDone`: se va y deja la palabra.
  - `MdMote(I)`: aparece, se encoge con lo entregado, ondula, `Lit`, penumbra.
- **Carga:** `MdLaunch(I)` (toma una estela libre) · `MdPackets(Dt)` (vuelo y llegada).
- **Ameba:** `MdMain(Dt)` · `MdLook(L)` · `MdMix(C, L)`.
- **Utilidades:** `MdSS` (smoothstep) · `MdWord` · `MdSound(Snd, Vol, Pitch)` · `MdTravel(On)` (prende o apaga el viaje del fluido).

## Variables por categoría (las perillas; las de estado en `Z-Estado`)
- `1-Modo`: `Mode` · `StageTime` 80 · `StartDelay` 2 · `RevealTime` 2,5 · `EndHold` 10 · `FillMotes` (cuántas amebitas completas llenan la ameba) · `FloorCharge` 0,4.
- `2-Amebitas`:
  - `MoteCount` 6 · `MoteMesh` (esfera del motor) · `MoteMat` · `BodyA`/`BodyB` (lila, por semilla) · `RimCol` · `GlowCol`;
  - `MoteSize` 0,2 (= 20 cm) · `MoteSizeVar` 0,3 · `MoteWob` 0,6 cm · `AppearTime` 1,4;
  - `LitBase` 0,12 · `LitSpeed` 7 · `MoteDark` (1 = sin penumbra) · `ShrinkBy` 0,55.
- `3-Mirada`: `GazeDeg` 12 · `GazeOut` 15 · `DeliverTime` 2,5 · `Packets` 12.
- `4-Corriente`: `TravelSpeed` 40 (también va al fluido) · `SpawnDist` 600 · `SpawnGap` 4 · `LaneWide` 220 · `PassMin` 70 · `LaneLo` −40 / `LaneHi` 90 · `Swim` 15 · `SwayAmp` 8 · `EyePos` (0, 0, 120).
- `5-Quietud`: `StillRadius` 320 · `StillYaw` 50 · `CalmNeed` 0,6 · `ApproachTime` 7 · `ScatterTime` 2,5 · `JoltCm` 45 · `MergeTime` 1,2 · `MergeGap` 30.
- `6-Linterna`: `LanternDeg` 22 (+8 con calma) · `LanternYaw` 70 · `LitHold` 9 · `DripGap` · `LanternDark` 0,35 (luz del fluido a oscuras).
- `7-Carga`: `SpringW` 2,5 · `PulseKick` 0,25 · `PulseDecay` 0,5 · `MainScaleLo` 0,45 / `MainScaleHi` 0,75 · `PulseScale` 0,03 · `PulseLight` 0,5 · `WarmCol` / `WarmMix` 0,35 · `SleepTint` / `SleepMix` 0,5 / `SleepDim` 0,55 · `AwakeLife` 1,35 · `AwakeCurl` 1,5 · `LifeSteps` 24 · `StateCalm` 0,8 · `AgitActive` 1 / `AgitCalm` 0,35 · `PulseAgit` 0,6 · `DriftAmp` 8 · `DriftHz` 0,045 · `WanderRot` 6.
- `8-Particulas`: `PacketSystem` = `NS_ThoughtMotes_SC` · `PacketPool` 8 · `FlyTime` 1 · `FlyArc` 18 · `FlyRate` 160 · `FlyLife` 0,7 · `FlySize` 0,3 · `FlyPush` 40 · `FlyNoise` 8 · `FlyRadius` 3 · `FlyAlpha` 0,9.
- `9-Sonido`: `BeadSound` = `SND_MindBead` · `NoteSound` = `SND_MindNote` · `FinaleSound` = `SND_MindAppear` · `HapticEffect` = `GrabHapticEffect` · `Notes` (multiplicadores pentatónicos 1 … 3,36) · `BeadVol` 0,35 · `NoteVol` 0,5 · `SfxVol` 0,8 · `HapticScale` 0,25.
- `A-Palabras`: `bWords` · `WordMats` · `WordMesh` (plano) · `WordOffset` (0, 0, 72) · `WordScale` 0,18 · `WordIn` 1,4 · `WordHold` 2 · `WordOut` 1.
- `B-Calma`: `CalmLoDeg` 3 · `CalmHiDeg` 15 · `HandLo` 4 · `HandHi` 35 · `CalmSmooth` 0,7 (baja 4× más rápido) · `EEGIn` −1 · `EEGWeight` 0,6.
- `C-Mundo`: `Main` · `Fluid`.
- `D-Prueba`: `bDebugAuto`. Simula el ojo:
  - en la corriente, mira la amebita más cercana el 75 % del tiempo;
  - en la linterna, barre ±60°;
  - en aguas quietas, simula calma con un sobresalto cada 20 s.

  🔴 Se pone **antes** del Play (gotcha 628). Queda en **false** en los tres niveles.

## Assets nuevos
- **`Mind/Materials/M_MindMote_SC`:** opaco, unlit.
  - Sombreado perla: `Body`, `Rim` en la silueta, la luz de Loving.
  - Brillo interno `Glow`×`Lit`.
  - La superficie ondula por WPO (`Wob` cm, fase `Seed`).
- **`Mind/Audio/SND_MindBead`** (cuenta de vidrio, A5, 0,45 s) y **`SND_MindNote`** (campana C5, 3,2 s): sintetizados, de prueba. Beltrán ofreció la API de ElevenLabs para los definitivos.

## ✅ Verificado (2026-11-16)
- **Simulate con `bDebugAuto`, las tres:**
  - **La corriente:** nacen, se cargan, se despiden, aparece la palabra; la carga sube sin escalones.
  - **Aguas quietas:** se acercan de a una y se funden.
  - **La linterna:** se encienden, suenan y gotean.
  - Sin `Accessed None`.
  - Capturas en `Saved/ClaudeScripts/MindVersions/{drift,still,lantern}_pair.png`.
- **PIE con pawn (La corriente):** `Calm` responde, sin errores.

## 🐛 Lo que costó (queda escrito)
1. **En el DSL, una rama que termina en `Utilities|IsValid` NO vuelve al flujo.** Si está dentro de un `if` y después hay más instrucciones, esas instrucciones no corren.
   - En `MdEye` la calma no se actualizaba con el pawn; el modo de prueba lo escondía porque no entraba en esa rama.
   - **Arreglo:** la rama va en su propia función (`MdCam`, `MdTravel`), porque un `CallFunction` sí vuelve.
2. **Una amebita vacía no se despedía:** `MdDone` solo se pedía desde la rama que lanzaba, y al vaciarse dejaba de ser `Target`. Ahora son dos `if` seguidos.
3. **`bind` de un `RandomFloatInRange` se re-sortea en cada uso.** En `MdBoot` se lee del arreglo después de guardarlo.

## Pendiente
- ⬜ **Visor**, las tres:
  - el mareo del avance (probar `TravelSpeed` 25/40/60);
  - si se leen las amebitas a 6 m;
  - el tamaño de la palabra;
  - la intensidad de `Lit`.
- ⬜ **Costo en el Quest:** hasta 10 esferas opacas, 8 estelas y la ameba.
- ⬜ Sonidos definitivos (ElevenLabs) y la música.
- ⬜ Lo que la revisión propuso y no se construyó todavía:
  - en La corriente, que lo dejado pasar te alcance y suba en espiral al final;
  - el piso autoral (las que pasan cerca de la ameba le dejan un 25 %).
- ⬜ **Sin commit.**

## 2026-11-20 · Beltrán eligió **La corriente** (Mode 0) y pidió ajustes (`patch_drift_1120.py`; respaldo `mind_src_pre_1120.dsl`)
- **Palabra en cada amebita** (`MWComp`, plano `WordMesh` + `WordMats[MWord]`): `MdPick` le da la siguiente palabra no recogida; aparece **solo dentro del rango seleccionable** (`SelDist` 420 cm, ya aparecida) con el barrido (`MdMoteWord`, `MWVis`); se borra al salir del rango. Instancia: `MoteWordScale` 0,32 (a 4 m la de 0,12 no se leía), `MoteWordUp` 8.
- **Primero se lee, después se elige:** `MdGaze` solo toma una amebita con su palabra visible (`MWVis` ≥ 0,8); cono más fino para el punto de mira (instancia `GazeDeg` 6, `GazeOut` 9).
- **Punto de mira** (`Reticle`: esfera `MoteMesh` + `MoteMat` lila, `ReticleDist` 100 cm, `ReticleSize` 0,012; crece y brilla con una amebita apuntada; solo en la fase 1; `bShowReticle`).
- **Al seleccionar** (primer paquete, `MdTake`): la palabra se disuelve en la amebita y **reaparece fija bajo la ameba** (`CollComp`/`CollPos`/`CollAt`/`CollW`): grilla de 3 por fila (centro, izquierda, derecha), `CollDown` 50, `CollColW` 58, `CollRowH` 16, `CollScale` 0,13 (instancia); sin repetir.
- **Mientras llegan partículas** (`InFlight` o una amebita apuntada): `Recv` sube en 1/`RecvRise` s y baja en 1/`RecvFall` s → escala +`RecvScale` 0,1, ruido ×(1+`RecvNoise` 0,5), movimiento ×(1+0,25), luz +`RecvLight` 0,3. **Vibración continua** (`MdHaptic`: `SetHapticsByValue` en las dos manos, `HapAmp` 0,25 × Recv, `HapFreq` 0,3, reenviada cada 0,08 s); el toque por paquete queda solo en Aguas quietas y La linterna (`MdPulseHaptic`).
- **Sin saltos:** el latido sube suave (`PulseS`, FInterp 9); vida y brazos ya no van en 24 escalones (siguen la carga continua; lo que va al shader se redondea a 1/`LifeSteps`, CDO 120); la luz sin los 48 escalones (empuja cuando cambia más de `LightTol` 0,006).
- **Fluido sin amebas propias:** en `Test_Mind_Drift`, `BP_FluidMedium_SC` `MidCellCount` 0 y `FarCellCount` 0 (Beltrán: "solo quiero la principal").
- **Manos de Inner Canvas** (`MdHands`, al pasar a la fase 1, las 3 versiones): `SKM_ICMano8_R/L` + `MI_Hand_SC` + escala 0,9 en `HandRight/HandLeft` del pawn (copia de `BP_ICFlow_IC.FHands`; crédito CC-BY de PolyOne en el cartel).
- ✅ Simulate con `bDebugAuto`: nacen, la palabra aparece en rango, se elige, la palabra baja a la ameba (TRUST, PATIENCE, GRATITUDE, CLARITY), estelas, 0 errores. PIE con pawn: manos nuevas puestas, 0 errores. ⬜ visor (tamaño de las palabras, vibración en el Quest, mareo).
- **2026-11-20 b (`patch_drift_1120b.py`):** palabra de la amebita del mismo tamaño que las de abajo (instancia `MoteWordScale` 0,13 = `CollScale`) · **crecimiento por partícula**: cada estela recuerda su amebita (`PSrc`), al llegar cuenta en `MArrived[i]`; `Recv` = llegadas/`Packets` de la amebita en curso (`RecvI`): parte con la primera y llega a 1 con la última, se sostiene `RecvHold` 1 s y baja con `RecvFall`; `RecvRise` (8) es ahora la velocidad de seguimiento; `RecvScale` 0,15 (CDO) · la carga permanente sigue de cerca (instancia `SpringW` 6) · rango más lejos (instancia `SelDist` 650, `SpawnDist` 900) · **repartidas**: el lado alterna y la distancia lateral y la altura siguen secuencias áureas de `Spawned` (no al azar). Medido en Simulate: Recv 0,07 → 0,98 en las 12 llegadas; ChargeT y Charge a menos de 0,01.
- **2026-11-20 c:** *"que se quede de ese tamaño y con cada palabra se agrande más; se ve feo que vuelva a achicarse"* → el tamaño es solo la carga permanente, **lineal** (`MdMain`: `Lerp(MainScaleLo, MainScaleHi, Charge)`, antes smootherstep): cada amebita suma lo mismo (~7 % con `FillMotes` 10) y queda. Instancia: `RecvScale` 0 y `PulseScale` 0 (luz y ruido al recibir siguen, el tamaño no se infla ni se desinfla). Medido en Simulate: 0 bajadas de escala. · *"la ameba está muy baja"* → `BP_LovingCell_SC_C_0` de z 82 a **120** (altura de los ojos), en `Test_Mind_Drift`; las palabras quedan 50 cm debajo.
