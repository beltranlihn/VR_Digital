# BP_AttractWorld_SC — las versiones de Attracting (Mechanics/Harp/)

> **2026-11-17: segunda ronda, ahora son 8.** A, B y C (`Mode` 0-2, abajo) le parecieron a Beltrán *"bien horribles"*. Se rehizo el
> análisis con Fable y salieron D, E, F. Beltrán pidió además una que sorprenda (G) y una que envuelva en un espacio contenido (H).
> Ver **§ Segunda ronda** al final. Las 8 quedan para que Beltrán las juzgue en visor; no se borra ninguna.

- **refPath**: `/Game/SoulCharger/Mechanics/Harp/Blueprints/BP_AttractWorld_SC.BP_AttractWorld_SC` · parent Actor · creado 2026-11-16 (noche).
- **Origen:** revisión de Attracting con un agente Fable 5.2 (perfil director, guionista y jurado VR). Pedido de Beltrán: la etapa es **un instrumento**, libre, que suene hermoso, donde el usuario sienta que **construye un mundo** audiorreactivo que avanza; estética elegante, minimal pero impactante, "no partículas nomás". *"Construye las 3 y mañana probamos todo."*
- **Fuente:** `tools/bp_fuentes/AttractWorlds/`. El original está en `VR_Test/Saved/ClaudeScripts/AttractWorlds/`.
  - `aw_src.dsl` → `gen_aw_dsl.py` (grafos).
  - `build_aw.py` → `aw_spec.json` → `bp_builder.py` (variables y funciones).
  - `aw_defaults.py` (CDO).
  - `gen_materials.py` → `spec_*.json` → `mat_builder.py` / `upd_customs.py` (materiales).
  - `make_drones.py` (bordón).
  - `level_cfg.py` + `setup_level.py` (niveles).
  - 💡 Los scripts MCP **leen sus datos de disco** con `AssetTools.read_file`, así no se pegan textos largos en cada llamada. `exec()` no existe en ese sandbox.

## Los tres niveles (copias de `Test_AttractingHang`; el original no se tocó)
En cada copia se sacaron `BP_AttractCall_SC`, `BP_AttractStreams_SC` y la ameba (`BP_ProtoSoul_SC`). Quedan:
- el salar (`BP_ChladniFloor_SC`), el Ganzfeld y los `TargetPoint`;
- el instrumento (`BP_Harp_SC_C_0`);
- la voz del eco (`BP_Harp_SC_C_1`, oculta, `HapticScale` 0);
- `BP_AttractWorld_SC_C_0` en el `PlayerStart`.

17 actores por nivel. `bDebugNotes` queda en false en los tres.

| Nivel | `Mode` | Instrumento | El mundo |
|---|---|---|---|
| `Test_Attract_Ridge` | 0 **Cordillera** | arpa (`InstrumentType` 0, `SoundIndex` 1 Juno, 17 cuerdas). Voz: arpa, `RootNote` 38 (una octava abajo) | Cada cuerda levanta la cumbre de su azimut. 3 planos de montañas con niebla hacia el horizonte; la línea de la cresta se enciende con cada nota; las octavas suman `Sympathy` |
| `Test_Attract_Sun` | 1 **El sol** | hang con pad sostenido (`SoundIndex` 2) | Sostener un pad carga su banda (por el `Light` del instrumento, `HoldGain`). Un sol de 9 bandas (ding = núcleo) crece de `SunMinDeg` a `SunMaxDeg`; en la coda, campo ámbar total. Overrides: `HoldGain` 0,12 · `Gain` 0,12 · `FillFrac` 0,75 |
| `Test_Attract_Spiral` | 2 **La espiral** | hang golpeado (`SoundIndex` 3) | Cada golpe deja una perla (`M_MindMote_SC` en ámbar y coral) en una hélice al frente, que gira con el bucle. La perla nace volando desde el hang; cuando cruza la línea que mira al usuario, suena y se enciende. Overrides: `PearlSize` 0,085 · `SpiralR` 75 · `RisePerLoop` 26 · `SpiralZ0` −45 · colores |

## Lo común
- **Escucha sin tocar `BP_Harp_SC`** (`AwSense`): si `LastPluck[i]` es mayor que `Seen[i]`, llama a `AwNote(i, Energy[i])`.
- **Carga por nota:** `Charge += Gain·v·(1−Charge)`, que satura, más `Flash`.
  - `Shown` sigue a `Charge` con un resorte críticamente amortiguado (`SpringW`); `Flash` decae en `FlashDecay`.
  - **`Drift`** lleva despacio hacia un piso autoral (`FloorCharge` × patrón áureo): sin tocar, igual se llega.
  - `Progress` = Σ`Shown` / (voces × `FillFrac`).
- **El eco** (tipo *Bloom*):
  - cada nota se guarda (hasta `MaxEvents` 96, en reserva circular) con su fase en un bucle de `LoopLen` 8 s, cuantizada a 1/`Quant` (16);
  - `AwEcho` la toca con la voz oculta (`Pluck`, `EchoSpeed`) cuando la fase del bucle la cruza, durante `EchoLives` (3) vueltas;
  - en la coda las toca todas.
  - La voz no tickea: `AddTickPrerequisiteActor` en el arranque y `SetActorTickEnabled(false)` en cada cuadro (gotcha 635).
- **Bordón:** `SND_AttractDrone_A/B/C`, capas largas no-loop con fundido propio, solo Re, La y Mi.
  - A entra al empezar; B con `Progress` 0,35; C con 0,7 (`AwDrone`).
  - No se usa `SetVolumeMultiplier`: en el DSL se resuelve a otra clase.
- **Fases (`AwPhase`):**
  - 0: espera `StartDelay`;
  - 1: se toca;
  - 2 (coda), cuando `Progress` llega a 1 o pasa `StageTime` (150 s): el instrumento se oculta y el mundo repite todo;
  - 3: tras `EndHold` (16 s), `bStageDone`.
- **Prueba sin visor:** `bDebugNotes` (`Pluck` al azar del instrumento cada `DebugEvery` s). Se pone antes del Play.

## Materiales nuevos (`Mechanics/Harp/Materials/`)
- **`M_AttractRidge_SC`:** opaco, unlit, dos caras. Va sobre **`SM_HeartMembraneLite_SC`** (la malla polar de Heart, sin importar nada).
  - **WPO:** comprime la malla a un arco de ±`AzSpan` frente al usuario. La altura es Σ `Ch_i`·gauss(θ − θ_i, `PeakW`) × perfil radial (`R0` → `Rpk` → `R1`) × `Hmax`, con fundido en los bordes del arco. Fuera de la banda, bajo el piso.
  - **Píxel:** normal por `ddx`/`ddy`, degradado de `ShadowCol` a `CrestCol` por altura, línea de cresta `LineCol` (flash + `Prog`) y niebla hacia `FogCol` (el horizonte del salar).
  - Las cargas llegan en `Ch0..4` / `Fl0..4` (20 voces en 5 vectores **RGBA**). 🔴 Hay que conectar la salida `RGBA` del VectorParameter: la por defecto es RGB (float3).
- **`M_AttractSun_SC`:** opaco, unlit, dos caras, sobre `SM_GanzShell` × 180.
  - Cielo del salar (`HorizonCol` / `ZenithCol` / `BelowCol`, muestreados de la captura).
  - Sol de 9 bandas: mezcla gaussiana `BandSoft` 0,32, separación coseno, colores `CoreCol` → `MidCol` → `RimCol`, lóbulos con el flash (`RippleAmt`, `Lobes`), halo, `FieldAll` en la coda y tope de luminancia.

## Funciones (19)
`AwBoot` · `AwBootComps` (componentes del modo; al final el azimut de las cuerdas, `Az0`/`Az1`) · `AwStep` · `AwPhase` · `AwSense` · `AwNote` · `AwEcho` · `AwHit` · `AwShow` · `AwVal` · `AwFl` · `AwPush` (empaqueta a un material) · `AwRidge` · `AwSun` · `AwSpiral` · `AwDrone` · `AwDebug` · `AwSS`.

## Variables (categorías)
- `1-Modo`: `Mode`, `StageTime`, `StartDelay`, `EndHold`, `FillFrac`, `FloorCharge`.
- `2-Notas`: `Voices` (17 arpa / 9 hang), `SymStep`, `Gain`, `HoldGain`, `FlashDecay`, `SpringW`, `Sympathy`, `Drift`, `bDebugNotes`, `DebugEvery`, `DebugSpeed`.
- `3-Eco`: `LoopLen`, `Quant`, `EchoLives`, `EchoSpeed`, `EchoFlash`, `MaxEvents`.
- `4-Bordon`: `DroneA/B/C`, `DroneVol`.
- `5-Cordillera`: `RidgeMat`, `RidgeMesh`, `PeakDeg` 17, `PeakW` 2,8, `AzSpan` 80, `AzGain`, `bFlipAz`, y por capa (x, y, z = capa 0, 1, 2): `LayerR0` / `LayerRpk` / `LayerR1` (18-34 / 30-54 / 48-80 m), `LayerH` (0,55 / 0,9 / 1,25), `LayerFog` (0,12 / 0,42 / 0,7), `LayerShift`.
- `6-Sol`: `SunMat`, `SunMesh`, `SunScale`, `SunMinDeg` 3, `SunMaxDeg` 50, `SunElev` 7.
- `7-Espiral`: `PearlMat`, `PearlMesh`, `AxisMesh`, `SpiralOff` (300, 0, −20), `PearlCol/B`, `PearlRim`, `PearlGlow`, `SpiralR`, `RisePerLoop`, `PearlSize`, `SpiralZ0`.
- `8-Mundo`: `Harp`, `Voice`, `EyePos` (362700, 100000, 120).

## ✅ Verificado (2026-11-16, sin visor)
- **Simulate con `bDebugNotes`, las tres:**
  - **Cordillera:** `Progress` 0,62 a los 35 s, 63 notas guardadas; las crestas suben por cuerda (`ridge_pair3.png`).
  - **El sol:** las bandas se llenan, la coda pasa a campo ámbar (`sun_b_s.png`).
  - **La espiral:** perlas en hélice, la que suena se enciende (`spiral_pair2.png`).
  - 0 `Accessed None`.
- **PIE con pawn (Cordillera):** `HARP input ready` solo para el instrumento (la voz no monta mandos), `synth ready` en los dos, bordón A sonando, 0 errores.

## 🐛 Lo que costó
- **VectorParameter → Custom:** la salida por defecto es float3, y por eso el `.w` daba error. Se conecta `RGBA`.
- **`Audio|Components|Audio|SetVolumeMultiplier` / `FadeIn`** aparecen dos veces en `find_node_types` y el DSL elige la equivocada ("Could not connect pin Output to self"). Se evitó.
- **Un `write_graph_dsl` que falla dentro de un script levanta la excepción aunque haya `try`.** Los grafos anteriores quedaron escritos, pero conviene escribirlos de a uno.

## Pendiente
- ⬜ **Visor:** la escala, si emociona, si se mira al mundo o al instrumento, el mareo (no hay movimiento), la fatiga de sostener (el sol), el brillo y el bandeo.
- ⬜ **Sonido:** volumen del eco contra el instrumento y del bordón; sonidos definitivos (ElevenLabs).
- ⬜ **Costo en el Quest:** la cordillera son 3 × 32 mil vértices con 20 gaussianas por vértice; la espiral, hasta 96 esferas.
- ⬜ **La espiral se lee como "bolitas"** en foto.
- ⬜ Reescribir guion §7.4 cuando Beltrán elija.
- ⬜ **Sin commit.**

## Segunda ronda (2026-11-17): D, E, F, G y H
- **Análisis:** agente Fable 5.2 (director de arte, shader móvil y jurado) → `tools/bp_fuentes/AttractWorlds/ANALISIS-FABLE-2026-11-17.md`.
  - Diagnóstico de A, B y C: un gráfico encima de un escenario inerte, mapeos literales, bordes duros y series contables.
  - La gramática de lo bello de la obra en 10 reglas (G1-G10).
  - Attracting = salir a la superficie y amanecer: el aire y la luz; empieza en penumbra ciruela y termina en ámbar.
- **G** (Skyspace) y **H** (Capullo) no salen del análisis: los diseñé por pedido de Beltrán.
  - G: *"una extra que me sorprenda, técnicas o formatos distintos"*.
  - H: *"cada nota agrega elementos a una capa cercana que nos deja totalmente envueltos; un espacio contenido"*.
- **Todas usan el hang** (copias de `Test_Attract_Spiral`: `InstrumentType` 1, `SoundIndex` 3, 9 voces).
  - El color por nota se cerró a la familia ámbar: `NoteHueStart` 38, `NoteHueRange` −32.
  - El salar (`BP_ChladniFloor_SC`) queda con `bHidden` en los niveles nuevos. 17 actores por nivel; `bDebugNotes` false.
- **Esqueleto compartido:** los modos ≥ 3 van por `AwBootAir` / `AwAir`.
  - Arranque: suelo (`AirGroundMesh` = `SM_BreathValleyV2_SC`, 640 m, bajo los ojos) y cielo (`AirSkyMesh` esfera × `AirSkyScale`), los dos con **`AirMat`**.
  - Por cuadro reciben: `Ch0..2` (carga), `Fl0..2` (destello), **`Fa0..2`** (edad desde el último toque, `AwAge`, tope 8 s), `Az0..2`, `Prog` y **`Coda`**.
  - **`VoiceAz`** (azimut de mundo por voz, grados) es la "brújula": ding 0, después ±100/±72/±44/±16 en zigzag como los pads. **Verificar en visor de qué lado cae cada pad**; si va al revés, invertir signos en la instancia.
  - `LastT` se anota en `AwNote` y `AwHit`.

| Nivel | `Mode` | Material | Qué es |
|---|---|---|---|
| `Test_Attract_Contraluz` | 3 · **D Contraluz** | `MI_AttractContraluz_SC` (Style 0) | Mar de bruma de lomas que ruedan (WPO). Cada nota abre un pozo de luz detrás de la bruma en el azimut de su pad, la luz traza un camino sobre el suelo mojado hasta el usuario y las lomas de ese lado crecen |
| `Test_Attract_Velos` | 4 · **E Velos** | `MI_AttractVelos_SC` (Style 1) | Tres velos de luz sobre un espejo de agua. Cada nota levanta y pliega el velo de su registro (graves al fondo, agudos al frente); en la coda se cierran en cúpula. **El más flojo en foto: pliegues muy blandos** |
| `Test_Attract_Astro` | 5 · **F Astro** | `MI_AttractAstroAir_SC` (Style 2) + cuerpo `M_AttractAstro_SC` (raymarch, translúcido) | Nueve gotas metaball, una por voz, que se acercan y se funden en un cuerpo de luz a 11 m (`AwBall`: arco → lóbulo filotáctico); el cuerpo se refleja en el espejo y en la coda se disuelve |
| `Test_Attract_Skyspace` | 6 · **G Skyspace** | `M_AttractSkyspace_SC` sobre una esfera de 6 m (`AirSkyScale` 12, sin suelo) | Un recinto. Un óculo cobalto con borde de cuchillo (Turrell) cuyo contorno dibuja la melodía (un lóbulo por pad); una rendija de horizonte que se abre con el progreso; cada nota baja una cortina de luz por su pared y la luz del óculo dibuja su forma en el piso. En la coda la bóveda se disuelve |
| `Test_Attract_Capullo` | 7 · **H Capullo** | aire `MI_AttractCapulloAir_SC` (Style 2 sin cuerpo, sin suelo) + capa `MI_AttractCocoon_SC` (hijo de `M_AttractCocoon_SC`, enmascarado) en una esfera de 1,8 m (`CocoonScale` 3,6, `CocoonMat`) | Espacio contenido. Se empieza flotando en una noche abierta; cada nota hace crecer celdas de luz (Voronoi deformado, ~6°) en su lado, desde abajo hacia arriba, como un tejido vivo; al final cierra el cenit y el usuario queda dentro de una linterna |

- **Materiales:** `M_AttractAir_SC` (`Part` 0 suelo / 1 cielo / 2 capa, `Style` 0/1/2).
  - El cielo es analítico: el suelo lo refleja exacto, evaluando la misma función con la dirección reflejada (bucle de 2 pasadas en el Custom).
  - Unlit, opaco, `MFPM_Full`. Las perillas de cada versión van en su MI.
  - También `M_AttractAstro_SC`, `M_AttractSkyspace_SC` y `M_AttractCocoon_SC`.
  - Fuente: `gen_air.py` y `gen_cocoon.py` → `spec_*.json` → el constructor de materiales, que ahora soporta salidas extra de un Custom (`'extra'`: `Op` → `MP_Opacity` / `MP_OpacityMask`).
- ⚠ **`M_AttractSkyspace_SC` conserva parámetros huérfanos** de su primera versión (`ElLo`, `ElHi`, `R0`, `RGain`, `SpillGain`…): no se usan; el constructor no borra.

### ✅ Verificado (2026-11-17, sin visor)
- **Simulate con `bDebugNotes`, las cinco nuevas:** se ve lo esperado, fotos en `tools/bp_fuentes/AttractWorlds/fotos-2026-11-17/`.
- **La coda llega a ámbar total** en F, G y H (capturas).
- **PIE con pawn en Astro:** `HARP input ready` y `synth ready` en las dos voces, 0 errores.
- **Ridge (A) sigue funcionando** después del cambio de `AwBootComps` / `AwStep`: 3 capas y 0 errores.

### Pendiente
- ⬜ **Visor:** las 8, sobre todo la escala, el brillo, el lado de cada pad (`VoiceAz`), el mareo y si el recinto de G y H oprime o abraza.
- ⬜ **Costo en el Quest:**
  - D: 21,6 mil vértices con WPO y ~150 instrucciones por píxel.
  - F: raymarch translúcido.
  - H: enmascarado + Voronoi de 9 vecinos.
  - G: barato.
- ⬜ **E:** pliegues más definidos.
- ⬜ **H:** quizás menos densa.
- ⬜ Sonidos definitivos (ElevenLabs) · guion §7.4 · **sin commit**.
- **2026-11-17 (en prueba):** Beltrán en `Test_Attract_Contraluz`: *"está interesante"*, pero el eco sonaba a arpa, *"como si alguien más empezara a tocar"*.
  - La voz del eco (`BP_Harp_SC_C_1`) venía de `Test_AttractingHang` con `SoundIndex` 0 y `RootNote` 62.
  - Se le copió el sonido del hang (`SoundIndex` 3, `RootNote` 50, `HangSteps`/`HangDecay`/…) en los 5 niveles nuevos, con `fix_echo.py`.
  - A, B y C quedan como estaban.
- **2026-11-17 (en prueba):** Skyspace se veía negro en el visor: `WallDark` `#1E171D` era casi negro, y al principio el óculo apenas ilumina.
  - Nueva MI **`MI_AttractSkyspace_SC`** (hija de `M_AttractSkyspace_SC`), puesta como `AirMat` del nivel: `WallDark` `#5A4650`, `OcLight` 3,5, `WallSky` 0,8.
  - Ahora arranca como una sala malva en penumbra.
- **2026-11-17 (en prueba):** Beltrán: *"el capullo está interesante, pero la textura tiene mal el UV de la esfera, se ve cortada, no es seamless"*.
  - El Voronoi iba en (azimut × cos(el), el): costura en ±180° detrás del usuario y deformación hacia el cenit.
  - Ahora es un **Voronoi 3D sobre la dirección** (`n × 57,3 / CellDeg`, 27 vecinos, warp 3D): sin costura ni polos.
  - El rango de nacimiento usa la elevación del centro de la celda.
  - Verificado en captura mirando hacia atrás.
- **2026-11-17:** `fix_echo.py` también en **`Test_Attract_Ridge`**. Antes la voz era arpa `SoundIndex` 0 con `RootNote` 38 y el instrumento Juno 1; ahora son iguales (Juno 1, `RootNote` 50).
- **2026-11-17:** `fix_echo.py` en **`Test_Attract_Sun`**: la voz pasó a `SoundIndex` 2 (pad) y `RootNote` 50, igual que el hang.
- **2026-11-17:** `fix_echo.py` en **`Test_Attract_Spiral`**: la voz pasó a `SoundIndex` 3 (hang) y `RootNote` 50. Ahora los 8 niveles tienen el eco con el mismo sonido que el instrumento.

## Contraluz V2 (`Mode` 8, `Test_Attract_ContraluzV2`; 2026-11-17)
- **Origen:** devolución de Beltrán tras probar las 8 en visor.
  - Contraluz es la base estética; los shaders funcionan.
  - El eco es lo mejor; La espiral es la que mejor lo muestra.
  - Pidió: (1) ambientación con polvo que reaccione; (2) una trama de luz en la topografía, tipo salar o red neuronal, que se revela tocando y es el riel por donde vuelve el eco; (3) un cierre con el hang que se desarma, no se puede tocar, y un toro de polvo que envuelve.
- **Plan de Fable:** `tools/bp_fuentes/AttractWorlds/PLAN-CONTRALUZ-V2.md`.
- **Construido** (se saltó el paso 0 en numpy: se iteró por captura en Unreal):
  - **Datos del eco:**
    - `AwRailScan` = la prueba de cruce de `AwEcho` adelantada `RailBack` 2 s.
    - `AwRailLaunch` → `PulA`/`PulB` (llegada + `EchoLead` 0,08).
    - `LastU` = toque del usuario (en `AwNote`).
    - `Rv` = revelado (`AwReveal`, `RevTau` 2,5; en la coda va a 1).
    - `AwTramaPush` empuja `Fu`/`Ea`/`Eb`/`Rv`/`Tor` a todos los `AirComps`.
  - **Material** (`M_AttractAir_SC`, todo detrás de `RailMode` > 0,5, así V1 no cambia):
    - trama de sal en log-polar (Voronoi periódico, `LatCells` 72);
    - 9 rieles con meandro, pulso de ida (`Fu`), estela, pulso de vuelta (`Ea`/`Eb`) y pozo raíz bajo el hang;
    - en el cielo, el pozo florece al llegar el pulso y exhala al lanzar el eco.
    - MI **`MI_AttractContraluzV2_SC`**.
    - 🔴 `RailCore`/`RailHalo` van en **radianes** (0,006 / 0,035): con los valores del plan (0,22 / 1,4, pensados en grados) el riel era un aro naranja de todo el ancho.
  - **Polvo:** **`M_AttractDust_SC`** (nuevo, translúcido, sobre `SM_DrawDust_SC`; semillas en UV1/UV2), MI `MI_AttractDustNear_SC` (0,7-7 m) y `MI_AttractDustMid_SC` (6-70 m).
    - Se ve más contra los pozos encendidos.
    - Cada nota manda una onda de presión por su sector.
    - En la coda forma el **toro** (`Tor` = `TorAmt`, `TorA`, `TorB`, `TorGlow`; `TorGrow` 2 agranda las motas; radios 260/150 cm; 30 % en contracorriente).
  - **Cierre:**
    - `AwPhase` llama a `AwCodaBegin` en `Mode` 8 en vez de esconder el hang.
    - `AwCodaStep`: el Tick del hang se apaga cada cuadro (prerequisito, gotcha 635), así no se puede tocar.
    - `AwPadFly`: los pads se van por su riel, de agudos a graves; cada uno manda su pulso.
    - El cuerpo se hunde 90 cm y el hang se oculta.
    - Toro de 8 a 20 s; bruma y ámbar de `CodaFrom` 12 a `CodaTo` 26.
    - `EndHold` 30 y `StageTime` 120 en la instancia.
  - `VoiceAz` desparejado en la instancia (0, −104, 97, −70, 76, −47, 41, −19, 14).
- **Verificado sin visor:**
  - Simulate (fotos `fotos-2026-11-17/v2_*.jpg`): rieles con pulsos, trama revelada, polvo, desarme de los 9 pads, hundimiento, toro visto desde arriba y desde afuera, ámbar final, `bStageDone`.
  - PIE con pawn: `synth ready` en los dos y `input ready`; 0 errores.
- **Pendiente:**
  - Visor: la densidad de la trama, el grosor de los rieles y el polvo.
  - Confirmar que la sincronía pulso-sonido se siente (`EchoLead`).
  - Que nada se toque en la coda.
  - Comodidad del toro y costo en el Quest.
  - Paso N: pads que se encienden con el eco y velos en la coda.
- **2026-11-17 noche, V2 retocada** tras la prueba de Beltrán (*"está interesante"*):
  - **El trazo sale del patrón del piso:**
    - el riel ya no es una curva suave: se encienden las aristas de la trama dentro de una franja de ±`RailBand` 2,5° alrededor del riel (`lineR`, `RailLineW` 0,06, `RailLit` 1,8);
    - el pulso corre por los polígonos.
  - **Partículas más atmosféricas:**
    - motas finas y suaves + un 10-20 % de "bocanadas" grandes muy translúcidas (`BigFrac`, `BigMul`, `BigAlpha`, `BigSoft`, `SoftPow`);
    - **no reaccionan a los golpes** (`Kick` y `TwGain` en 0);
    - **aparecen con el progreso** (`DensMin` → todas);
    - mientras se toca empiezan a girar y a juntarse alrededor: el BP integra `TorA`/`TorB` con `SpinPlay` × Progress² y `TorAmt` = `TorPlay` × Progress² (las motas cercanas giran; las lejanas, solo al juntarse: `SpinR0`/`SpinR1`);
    - en la coda sigue hasta el toro sin salto.
  - **El cometa:** a pedido de Beltrán, *"que en este trazo viaje un punto de luz haciendo un trazo de partículas"*.
    - Es un tercer componente de polvo con **`MI_AttractDustComet_SC`** (`Comet` 1) y la variable `DustMatComet`.
    - Las 1.200 motas se reparten en 9 voces × (ida, vuelta A, vuelta B); cada una se ubica en el riel detrás de la cabeza del pulso (`TrailT`, `TrailJit`, `TrailRise`).
    - Cabeza suave (`HeadSoft`, `HeadMul`), cálida, translúcida.
  - Verificado en Simulate (fotos `cmg_sheet`, `v3_*`); falta visor.
- **2026-11-17 noche (2), V2:** Beltrán: *"va súper"*. Pidió:
  - *"más ambiente de partículas todavía"*;
  - *"la velocidad de las partículas envolviéndonos debe ir subiendo gradual"*;
  - *"mantené el hang hasta el final"*;
  - *"el glow que empieza a cegar todo, que se demore más"*.
- **Lo que se hizo:**
  - **Tercera capa de ambiente** `MI_AttractDustFar_SC` (2,5-25 m, variable `DustMatFar`, `Part` 5).
  - `DensMin` 0,5 en las tres capas; más `Base`; `SpinR0`/`SpinR1` 500/3000.
  - **Giro y reunión lineales con el avance de la etapa:** `pg` = máx(`Progress`, `PhaseT`/`StageTime`); `SpinPlay` 0,6 y `TorPlay` 0,45.
  - En la coda parte de `SpinEnd` (el avance al empezar), así no salta.
  - **El hang se queda:** el desarme pasó a `AwDismantle` / `AwCodaHang`, solo con **`bDismantle`** (apagado). Con él apagado, el hang sigue visible y se puede tocar en la coda.
  - **Menos quemado:**
    - en la instancia: `Gain` 0,12, `FillFrac` 0,95 (el progreso sube más lento), `EndHold` 36, `CodaFrom`/`CodaTo` 18/34, `TorFrom`/`TorTo` 6/26;
    - en la MI V2: `Glow` 0,65, `HorGlow` 0,25.
- **Verificado:** Simulate con notas cada 1,5 s; `Progress` 0,55 a los 112 s. Hoja `v4_sheet`.

### 📉 Frame rate medido en el Quest 3 (2026-11-17 noche, APK "Test Attracting")
- **Cómo se mide:**
  - Variante `testattracting` en `tools/unreal/empaquetar_obra.py`: paquete `com.almadigital.testattracting`, solo `Test_Attract_ContraluzV2`; cocina en 1 min.
  - `VR_Test/Saved/ClaudeScripts/AttractWorlds/instalar_medir.sh [s]` instala APK + OBB, abre la app y lee `FPS=` de `logcat VrApi`.
  - `bisect_fps.sh "cmd" ...` manda comandos de consola en vivo (`android.intent.action.RUN`); control positivo con `t.MaxFPS 5`, que funciona.
  - 🔴 En Git Bash, `adb push` a `/sdcard/...` se convierte en `C:/Program Files/Git/sdcard` y el OBB no llega: hay que usar `MSYS_NO_PATHCONV=1` y rutas locales con `cygpath -w`.
- **Resultados:** sin tocar, con el refresco a 72 Hz.

| Versión | FPS |
|---|---|
| Primera V2 | **14** |
| Cielo de una pasada, relieve una vez, recortes | 25 |
| La tierra no calcula el cielo dos veces, trama hasta 120 m | 34 |
| Trama por textura (`T_SaltCells_SC`) en lugar del Voronoi | 36 |
| Mitad baja del cielo plegada (`SkyCut`) | 37 |
| `[branch]` | 37 (sin cambio) |

- **Bisección con `DebugCut`** (perilla del material: 1 = color plano al empezar, 2 = después del relieve, 3 = después del cielo, 4 = después de la trama):
  - **cielo plano: 67-68**; tras el relieve: 66-70;
  - **tras el cielo: 47**; con todo: 36-37.
  - **El costo está en la función de cielo (~6,6 ms)**, que corre en todos los píxeles (cielo, y reflejo en el suelo), **y en la trama + suelo (~5,7 ms)**.
  - Aun con el shader plano el nivel queda en ~68: hang, polvo y geometría ya suman ~14,7 ms.
- `ShowFlag.Translucency 0` (polvo y cometa) casi no cambia nada.
- `xr.OpenXRFBFoveationLevel 2/3` y `HMDRenderTarget 100` en vivo no cambiaron nada; `HMDRenderTarget 70` → 57 y `HMDRenderTarget 20` → 72.
- **Pendiente:**
  - abaratar la función de cielo (sin `atan2`/`asin`/`pow`; pozos con direcciones precalculadas, o pasarla al vértice);
  - abaratar la trama;
  - decidir con Beltrán una resolución o foveación propia de la etapa, o Application SpaceWarp.
- **Pasada completa de Beltrán en el visor (2026-11-17, 20:23, log del juego bajado del Quest).** El log trae el número de cuadro en cada línea, así que da los FPS en el tiempo.
  - 1.229 toques en 3 min.
  - FPS: 35-37 al arrancar; ~30 entre 50 y 120 s; **13-15 desde la coda** (140-190 s).
  - "Las lomas pixeladas en los bordes": la normal por `ddx`/`ddy` de la altura analítica da bloques de 2 × 2 y la malla polar es gruesa lejos.
- **Diagnóstico frente a las etapas que andan a 72:**
  - Valle (Breath), mar (Draw) y membrana (Heart) calculan altura y **gradiente en el VERTEX shader** (`ValleyGradVS`, `DrawSeaGradVS`, `HeartHeightVS`) y los pasan por `VertexInterpolator`. Sus PS son cortos (21-94 líneas, 7-18 trascendentes, sin bucles por voz).
  - `AirE` de Attracting es un PS de ~200 líneas con bucles de 9 voces (pozos, rieles, trama), `atan2`/`asin`/`log` por píxel, y corre en cada píxel de cielo y suelo.
  - En la coda, el toro del polvo agranda las motas ×3 (`TorGrow`) y las bocanadas (`BigMul` 14-22) quedan a 1-4 m de los ojos: sobredibujo translúcido enorme.
  - Además, las motas invisibles (`vis` 0) siguen rasterizándose (`vis` solo está en el PS).

## Contraluz V3 (`Test_Attract_ContraluzV3`) = V2 optimizada para el Quest: 72 fps (2026-11-17 noche)
- **Material nuevo `M_AttractLite_SC`** (`gen_lite.py`), la receta de las etapas que andan:
  - **`LiteVS` en el VERTEX shader** calcula el cielo (en `SM_GanzShell_HD`, 18,7 mil vértices, ~2°), el suelo con lomas y gradiente por diferencias, el reflejo, la niebla, la raíz, y cuánto se encienden los rieles y la trama.
  - Lo pasa por **5 `VertexInterpolator`**: V1 color, V2 tinte y revelado, V3 rieles y cercanía, V4 halo, V5 coordenadas de la trama.
  - **`LitePS`** solo lee la textura de sal (`T_SaltCells_SC`) en log-polar, con un `atan2` por píxel, y mezcla.
  - Las lomas ahora se ven lisas (antes, bloques de 2 × 2).
- **Polvo:** las motas que todavía no aparecieron no se rasterizan (`vis` en el VS); tope de tamaño `MaxAng` 0,05 cerca de los ojos; las bocanadas no crecen en el toro.
- **Eco más corto:** `MaxEvents` 24 (antes 96) y `EchoLives` 2 (antes 3), a pedido de Beltrán (*"hagamos muchos menos"*).
- **`MsaaStage` 2:** `AwBoot` manda `r.MSAACount 2` y `AwPhase` lo devuelve a 4 al terminar.
  - 🔴 Medido: con MSAA 4x la escena queda en 57-60 fps; con 2x, **71-73 en toda la etapa y la coda** (69-71 en lo más denso del toro).
  - `ShowFlag.StaticMeshes 0` → 73, `HMDRenderTarget 50` → 72: con 4x el costo restante es por píxel.
- **Medido en el Quest:**
  - V2: 36 al arrancar, ~30 tocando, 14 en la coda.
  - **V3 con MSAA 4x: 57-60 estable** (sin caída en la coda).
  - **V3 con `MsaaStage` 2: 72.**
- **Herramientas:**
  - El APK de prueba `testattracting` ahora apunta a V3.
  - Para leer una pasada del visor: `adb pull /sdcard/Android/data/<paquete>/files/UnrealGame/VR_Test/VR_Test/Saved/Logs/VR_Test.log`.
  - El `[n]` de cada línea es el número de cuadro: FPS = Δcuadros/Δt (el buffer de `logcat` se pisa en minutos).
- **Pendiente:**
  - Que Beltrán juzgue en el visor el MSAA 2x (bordes).
  - En la Obra, devolver el MSAA si la etapa se corta antes de `bStageDone`.

## Contraluz V4 (`Mode` 9, `Test_Attract_ContraluzV4`) = Contraluz sobre el VALLE DE BREATH (2026-11-17 noche)
Beltrán sobre V3: *"Se ve horrible… ¿por qué las lomas de breath se ven súper y estas horribles?"*. Causa: V3 calculaba el **color final por vértice** (Gouraud) sobre mallas gruesas → manchas. El valle de Breath calcula **altura y pendiente por vértice** y **la luz por píxel** con un pixel shader corto. V4 usa ese valle tal cual y le suma una capa liviana.
- **Nivel:** copia de V3 + `BP_BreathValley_SC` puesto en (362700, 100000, 0), `bShadow` false. Director: `Mode` 9, `AirMat` = `MI_AttractValley_SC`, `MsaaStage` 0 (a decidir con la medición).
- **Material `M_AttractValley_SC`** (Harp/Materials) = duplicado de `M_BreathValley_SC` + 2 Custom: `AttractRailVS` (por vértice: tinte de la trama, revelado, color del riel, `nearF`, posición deformada) → 3 VertexInterpolators; `AttractAddPS` (por píxel, se suma a la salida de `ValleyPS`): pozos de luz en el cielo como lóbulos baratos (producto punto, saltea voces calladas `WA<0.003`), su reflejo en el suelo con la normal del valle × Fresnel × niebla, línea de la trama desde `T_SaltCells_SC`, rieles, coda hacia `FullCol`. 70 parámetros nuevos (grupo "Attract"). Generador: `tools/bp_fuentes/AttractWorlds/gen_avalley.py`.
- **`MI_AttractValley_SC`:** las 36 perillas del valle copiadas del CDO + paleta Attracting (ColLit, ColShadow, ColSheen, SkyZenith/Horizon/Glow, MoonColor; MoonOpacity 0, GlowAz 0, GlowEl 2, GlowAmt 0,6, ShadowStrength 0).
- **BP (`patch_v4.py`):** `AwBootAir` en Mode 9 **no crea suelo ni cielo**: `GetActorOfClass(BP_BreathValley_SC)` → recorre sus StaticMeshComponent y toma `Ground`/`Sky` por nombre → `SetMaterial(AirMat)` + `Part` 0/1 → los suma a `AirComps`. Nuevas `AwWellAmp(I)` (brillo de cada pozo por cuadro: carga, destello, exhalación del eco; lo que antes calculaba cada píxel) y `AwWellPush` (WA0..2); WX/WY (cos/sin de `VoiceAz`) una vez al arrancar. Todo lo de `Mode 8` pasa a `>= 8`.
- 🐛 **Referencias a componentes de OTRO actor (`ValleyGround`/`ValleySky` puestas en la instancia) llegan en None al PIE** → 40 000 "Accessed None". Se buscan en el arranque (arriba). Y el override de material en la instancia del valle no sirve: su Construction Script rehace el MID → material en runtime.
- 🐛 `(== nm "Ground")` con un String no conecta en el DSL → `Utilities|String|EqualExactly(String)`.
- ✅ Simulate 11-17: arranca sin errores; capturas suaves como Breath (trama que se enciende, punto de luz con estela, brillo de las notas en el horizonte y su reflejo). Falta: fps en el Quest y la pasada de Beltrán.
- 📉 **Frame rate en el Quest (11-17 noche), medido por partes con `DbgCut`** (variable del BP que `AwWellPush` empuja al material; en el visor: `set BP_AttractWorld_SC_C DbgCut N` por adb; 0 todo · 1 sin capa de píxel · 2 sin trama · 3 sin pozos · 5 sin vértice ni píxel). Control: `Test_Attract_ContraluzV4x` (= V4 con `MI_BreathValley_SC`) y `Test_Breath` dan 72.
  - V4 inicial: **57** (55 con notas). Sin pozos: 72. Sin trama: 59. → el costo eran **los pozos**.
  - La textura de la trama sin mipmaps NO era (copia `Harp/Textures/T_AttractCells_SC` con mips + `Texture2DSampleGrad` con la costura del ángulo corregida: igual 57; se queda igual por prolija).
  - 🔴 **Lazo con listas locales indexadas (`float WA[9]` … `WA[i]`) = 12 fps** en el Adreno: `[unroll]` + `[branch] if` por voz → **69** (sin notas) / 68–69 (con notas).
  - 🔴 Sacar del lazo lo uniforme (anchos, alturas, colores precalculados) lo **empeoró a 56**, y bajó también el camino que sale temprano (DbgCut 1: 72 → 63): más registros vivos = menos ocupación para TODO el shader. Revertido.
  - **Final: `MsaaStage` 2** → 72 sostenido 2 min con notas (MSAA 2x solo durante la etapa). APK "Test Attracting" con V4 (+ V4x y Test_Breath de control, se abren con `open`).
- **Pasada de Beltrán (11-17 noche): "corre súper bien". Tres arreglos:**
  1. *"Parte muy luminoso"* → `AttractAddPS`: `col = Base * lerp(StartDim, 1, smoothstep(0, DimRise, Prog))` (`Prog` = carga del usuario). MI: `StartDim` 0,65, `DimRise` 0,6: arranca al 65 % de luz y se aclara al tocar.
  2. *"Las notas de vuelta llegan más a mi izquierda que al centro"* → vista cenital: la trama termina a ~2 m (hueco `RootR`/`nearF`) y el cometa a ~0,8 m, cada uno **en la dirección de su voz**. `M_AttractDust_SC.DustW`: `CometHome` (0 por defecto: las otras versiones no cambian) + `HangOff` (33, 0, −28 cm desde `EyePos`): en el último 30 % de la vuelta el cometa se curva al hang. `AwWellPush` empuja `CometHome` 1 (solo Mode 9). La ida no se tocó.
  3. *"La punta de las montañas se ve geométrica"* → la silueta la dan los vértices (la altura ya es suave). Mallas nuevas con `gen_attract_valley_mesh.py` (envuelve el generador de la skill): **`SM_AttractValleyM_SC`** (192 sectores, aspecto 0,5, 41 281 vértices) = **la puesta** en el `Ground` de la instancia del valle en V4 (el Construction Script no la pisa). `SM_AttractValley_SC` (240 / 0,45, 67 921) se probó en `Test_Attract_ContraluzV4d`: 47 fps.
  - 📉 Con la malla densa apareció el costo de **`AttractRailVS`: 7,3 ms** (mismo problema de listas indexadas) → `[unroll]` + `[branch] if (live)` + **salida temprana más allá de `LatRMax`** (la trama no llega). Medición final V4 (malla media): **72 sostenido 2,5 min con notas**; baja a 66–69 al final (coda). GPU app ~9–11 ms. Herramientas: `medir_app.sh` (fps + `App=` ms de VrApi por nivel con `open`), `medir_vs.sh`.
- **11-18:** (a) *"la unión de los puntos de vuelta pasa a mi frente izquierdo arriba, no al centro abajo del hang"*: el cuerpo del hang está en `HangLoc` (12, 0, −12) dentro de su actor, inclinado 15°, y su origen es el centro de su base. `HangOff` fijo (33, 0, −28) quedaba 28 cm sobre la base → ahora `AwWellPush` lo calcula cada cuadro = base del hang (`GetHangBody`) − `EyePos` − `HangDrop` (variable nueva, 20 cm). Verificado en Simulate de costado; sin empaquetar. (b) Trama orgánica: `T_AttractOrganic_SC` (`gen_organic_cells.py`: Voronoi ponderado multiplicativo, bordes en arco, pesos lognormales, ondulación periódica; mismo formato que `T_SaltCells_SC`) puesta en `MI_AttractValley_SC.LatTex`. **Beltrán: no empaquetar ni instalar hasta que él diga.**
- **11-18 (foto de Beltrán en visor: "siguen llegando arriba a mi izquierda"):** la causa real era el material del cometa: **`ObjectPositionWS` devuelve el CENTRO DE LOS BOUNDS**, y `SM_DrawDust_SC` tiene el pivote en una esquina (bounds 0..100, −100..0, 0..100) → todo el circuito de cometas (ida y vuelta) corrido (+50, −50, +50) cm = adelante-izquierda. Era también el "llegan más a mi izquierda" del 11-17. `DustW`: `cw = OP − (50, −50, 50) + c`. Además: curva al hang desde t 0,6 (~14 m, `kb²`), la vuelta visible hasta eta 0,05 s, y la IDA también nace bajo el hang (`CometHome` sin `dirT`). Verificado cenital: entran al hang desde todas las direcciones. Sin empaquetar (esperar su orden).
- **11-18: la caída del final (65–69 fps) era el MSAA**: `AwPhase` lo devolvía a 4x en `StageDone` (fase 3) y en el nivel de prueba la escena sigue visible. Ahora vuelve a 4x en **`EventEndPlay`** (al descargar la etapa en la Obra). Medido en el Quest: 72 sostenido 3,5 min, cierre y espera incluidos, 0 errores.
