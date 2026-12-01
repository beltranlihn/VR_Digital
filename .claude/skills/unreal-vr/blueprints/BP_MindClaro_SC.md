# BP_MindClaro_SC — el claro de masas de Mind V7 + la ameba (Test_V7Mind)

- **Ruta:** `/Game/SoulCharger/ObraV7/Blueprints/BP_MindClaro_SC` · Actor · creado 2026-11-24 (INT, TK-51d).
- **Colocado en:** `ObraV7/Maps/Test_V7Mind` (`BP_MindClaro_SC_C_0`). Va **en la cabeza**: (0, 0, 122), es decir, la raíz del pawn (z 2) + 120. Rotación 0 y escala 1, porque los Custom restan la posición del objeto y trabajan en metros.
- **Paquete de origen:** `VR_Test/Saved/ClaudeScripts/ParaImportar/MindClaro/LEEME.md` (§4 el Tick, §5 perillas, §9.5 la ameba). Materiales de MAT en `ObraV7/Materials/MindClaro/`.
- **Fuentes:** `VR_Test/Saved/ClaudeScripts/ObraV7/src/tk51/` (`tk51_bp.py` por fases y `dsl/*.dsl.txt`).

## Componentes
Todos con Cast Shadow ✗ y sin colisión:
- `Near`, `NearBack`, `Floor`, `Mid`, `Drops`, `Far`, `Shell`: `SM_MindClaro_*_SC` con `M_MindClaro_SC`, Bounds Scale 1,2.
- `Sky`: `/Engine/BasicShapes/Sphere` ×300, con `M_MindClaroSky_SC`.
- `Ameba` y `AmebaMotes`: en (230, 0, −12), escala 1 (el tamaño es `ScaleCm` 14 en el material), Bounds Scale 3.
- `SkelHolder`: Plane oculto con `M_AmebaSkeleton_SC`. Solo sirve para tener un MID del esqueleto sin el nodo MID ambiguo (ver Trampas).

## Perillas (instance editable, defaults del LEEME)
- **3-Bruma:** `HazeGlow`, `FogDistCm`, `GlowAmt`.
- **4-Movimiento:** `SwellAmt`, `SwellSpeed`, `SwaySpeed`.
- **5-Avance:** `AdvanceSpeed` 70, `PulseAmt`.
- **6-Actividad:** `ActAdvance`, `ActGlow`, `ActFog`, `ActSwell`, `ActPulse`, `ActMotes`. Además, `Activity` (vista previa manual, 0,5), `RandomSignal` (el modo aleatorio: cada `RandMin`..`RandMax` s), `Smooth` 1,6.
- **7-Motas:** `Motes`, `MotesBase` (sin uso todavía).
- **8-Ameba:** `Tempo` 1,7, `RowFlip` (bool; se pone en 1 si la ameba sale revuelta), `ShapeClockStart` 40, `SkelRT`.
- **Z-Estado:** `AdvanceCm`, `PhA..D`, `Act`, `ActV`, `Target`, `Ca`, `Clock`, `NextRand`, `ShapeClock` y `Capas` (arreglo de MeshComponent).
- El resto del look (color, luz, bruma, oleaje) **es del material**: un solo escritor por parámetro.

## Grafos
- `BeginPlay` → `MCBoot`: resetea el estado y `ShapeClock` = 40, llama `MCCapas` (arma el arreglo de las 7 capas) y `MCWrite`.
- `Tick` → `MCTick(Dt)`, con dt topado en 0,05:
  - `MCRand` (si `RandomSignal`) o el objetivo = `Activity`;
  - el resorte crítico (w = 2/`Smooth`);
  - ca = clamp((act − 0,5)·2);
  - `AdvanceCm` y `Ph` (0,21 / 0,13 / 0,17 ·`SwellSpeed`; 0,16 ·`SwaySpeed`);
  - después `MCWrite` (`MCWriteMasas` + `MCWriteSky`), `MCAmeba(Dt)` (`ShapeClock`, `MCAmebaMotes`, `MCAmebaSkel` → Draw Material to Render Target) y `MCMotes` (vacío).

## Verificado (2026-11-24, PIE)
- A 4,8 s: `AdvanceCm` 336 (70 cm/s) y `ShapeClock` 48,16.
- Los MID se crean; el log queda limpio.
- La ameba se ve entera con `RowFlip` 0.
- Capturas: `out/caps/tk51_frente_motas2_vp.png` y `tk51_ameba_vp.png`.

## Trampas
- `Rendering|Material|SetScalarParameterValue :self <MID>` → el DSL toma la versión de **MPC** (gotchas 142/291). Por eso todo va con `Set{Scalar,Color}ParameterValueonMaterials` sobre los componentes.
- No hay nodo de color × color: `HazeGlow` × k = `Lerp(LinearColor)` (negro → color, alfa k).
- El sandbox no admite `.get(k, default)`.
- Un componente llamado `Mid` choca con una variable `MID`, porque UE no distingue mayúsculas.

## 2026-11-24 TK-52b
- `Ph` = fmod(·, 20π) en `MCTick`. Perilla `PerfNoAmeba` (9-Medicion): si está en true, `MCAmeba` no dibuja el RT. Solo la escribe `BP_MindPerf_SC` (el banco con `-MBPerf`, en el mismo nivel; 7 fases de 10 s que logean `MINDPERF fase=<n> <nombre> dt_ms= fps=`).

## 2026-11-24 TK-53d: la ameba del Quest (LEEME §10)
- **Componentes:** `AmebaQ_M` (Ligera/Completa por `MallaCompleta`), `AmebaQMotes` y `BakeHolder` (oculto, `M_AmebaBake_SC`).
- **Perillas:** `AmebaQ` (true = Q; false = la vieja con esqueleto en cada cuadro) y `BakeN` (8; también `-MindBakeN=<n>`). `PulseGapCm` 800 lo escribe solo el BP.
- **Horneado:** 3 RT rotando (`RTA/B/C`). Con fase 0: rota y dibuja el esqueleto. En cada cuadro, una franja de 128/N filas de C con `Canvas|DrawMaterial` (o entero con N = 1). `SurfA`/`SurfB` (MID por `SetTextureParameterValue`) y `Blend` = fase/N.
- **PIE:** N = 8 y N = 1 iguales, sin franjas.
- **Trampa:** un componente no puede llamarse igual que una variable aunque cambien las mayúsculas (`AmebaQ` → `AmebaQ_M`, getter `GetAmebaQM`).

## Pendiente
- `MCMotes`: la opacidad de las motas × `ActMotes`. Hay que elegir la perilla de `BP_FluidMedium_SC` (`nearAlpha`/`midAlpha`/`farAlpha` o `moteBright`) y un solo escritor.
- El viaje de las motas (`travelSpeed` 25) contra el `AdvanceSpeed` 70 del claro.
- Visor, las 6 miradas y el costo en el Quest.

## 2026-11-24 · TK-55 fase A (avance)
- Vars nuevas en 5-Avance: `MotasFactor` (1,0), `MotasViajan` (true). Defaults: `AdvanceSpeed` 90, `PulseGapCm` 450, `PulseAmt` 0,8, `SwellAmt` 2,0.
- `MCMotes`: cada cuadro `Class|BPFluidMediumSC|SetTravel :bTravel MotasViajan` + `SetTravelSpeed :TravelSpeed AdvanceSpeed*(1+ActAdvance*Ca)*MotasFactor` (fuente `src/tk55/dsl/MCMotes.dsl.txt`). Verificado en PIE: TravelVel (−90,0,0), en caliente ×2 → −180.
- En `Test_V7Mind` el fluido quedó con CurrentSpeed 1,0 y NearAlpha 0,6 (instancia).

## 2026-11-24 · TK-58b (flujo de MAT conectado)
- `MCHead` (nueva, desde `MCBoot` tras `MCCapas`): en las 7 capas `HeadCm` = GetActorLocation y `UseHeadCm` 1 (cabeza común; el material ya no usa el pivote de cada componente).
- 5-Avance: `FlowMix` 1, `FlowAmtCm` 30, `FlowSize` 0,8, `FlowSpeed` 1, `FlowTone` 0,25 → `MCWriteMasas` cada cuadro.
- `MCMotes`: además del viaje, escribe `LayerA` de `MotesNear` (cubo `MotasCercaCuboCm` 300, 7-Motas) y `MotesMid` (1200) del fluido con alfa × `MotesBase` × max(0, 1+ActMotes·ca). El claro es el escritor de esos `LayerA` (el `ApplyLayers` del fluido solo en BeginPlay).
- Trampa: `read_graph_dsl` muestra `SetTravelSpeed` como `Class|BPSoundOrbSC|...` (etiqueta ambigua del lector); el nodo real es el del fluido (verificado en PIE en TK-55).

## 2026-11-24 · TK-60b (túnel de tramos Rep)
- Componentes `RepNear/RepFloor/RepMid/RepFar/RepDrops` (`ObraV7/Modelos/MindClaroRep/SM_MindClaroRep_*_SC`, L 2400, 5 períodos horneados), ocultos en el CDO.
- `TunelRepetible` (5-Avance, true) y `SlideK` (5-Avance, 1). `MCTunel` (BeginPlay vía MCBoot y cada cuadro en MCTick antes de MCWrite) actúa solo al cambiar: visibilidad viejas/Rep, `SlideMix` 1 en las Rep, `Capas` = conjunto activo, `MCHead`; y el CPD[0] = `SlideK` en las 5 cuando cambia.
- `FlowMix` default 0 (MAT lo apagó); `FlowSize` ya no se escribe (variable sin uso).
- Trampa: `AdvanceCm` (Z-Estado, no editable) no se puede escribir con `set_properties` en PIE. Para posicionar el deslizamiento se cambia `SlideK` con el avance congelado. El CPD no se lee por propiedades (`CustomPrimitiveData` muestra el default vacío): se prueba por efecto.
- Nombres del SCS: `CustomPrimitiveData` leído = default del editor, no el runtime.

## 2026-11-24 · TK-61a (gotas)
- `MostrarGotas` (5-Avance, false) + `GotasEstado` (Z-Estado): `MCTunel` oculta `Drops`/`RepDrops` salvo que esté en true (en caliente). `BP_MindPerf_SC.MPApply` lo respeta.
- Quedan esferas chicas/tallos cortos dentro de Mid y Near (geometría de ART), no se tocan desde el BP.

## 2026-11-24 · TK-61d (morph de MAT)
- Defaults: FlowMix 0,6 · FlowAmtCm 15 · FlowSpeed 0 (el flujo va por tiempo en el material).
- `SmallHideR` (5-Avance, m, 0): "esconde las esferitas chicas: probar 0,15-0,30" (no hay tool para tooltip). Escrita en `MCWriteMasas` a `Capas` (conjunto activo).

## 2026-11-24 · TK-63 (Construction Script)
- CS = `MCCapas` → `MCTunel` → `MCWrite`: el viewport del editor muestra el túnel con visibilidad y parámetros (estado en reposo). BeginPlay/Tick sin cambios. No hay Tick en editor (arrastraría ameba RT y motas).
