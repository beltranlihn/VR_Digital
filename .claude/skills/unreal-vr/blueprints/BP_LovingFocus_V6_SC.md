# BP_LovingFocus_V6_SC — Soul Charger V6 · tracker

- **refPath**: `/Game/SoulCharger/ObraV6/Blueprints/BP_LovingFocus_V6_SC.BP_LovingFocus_V6_SC` · **parent**: Actor · **en nivel**: sí: `V6_Loving` (en T23b, en lugar de `BP_MindDirector_SC_C_0`, con sus valores de instancia)
- **Propósito**: la mecánica de foco de Loving: mirar la ameba central y estar quieto la enciende, aquieta la escena y atrae a las amebitas, que se funden de a una; sin foco, la luz se apaga, el ruido sube y aparece un punto guía (guion §7.1).
- **Estado**: 🔴 **por construir** (esqueleto de P5, 2026-11-21). Lo construye la tarea **T23b** de `docs/obra-v6/PLAN-DESARROLLO-V6.md`.
- **Leer antes**: `docs/obra-v6/PLAN-DESARROLLO-V6.md` (las secciones que nombra la API), `docs/obra-v6/GUION-V6.md`, `docs/obra-v6/REGLAS-AGENTES-NOCHE.md`.

## Componentes
- Copia recortada de los de `BP_MindDirector_SC` (Mode 1, Still): estelas `NS_ThoughtMotes_SC`, punto guía `M_FocusDot_SC`, palabra central. Lista real al construir.

## Variables
- `Focus` (0–1, salida), `GazeDeg` 10, `GazeOut` 14, `FocusNeed` 0,6, `FocusLight` 0,6, `NoiseStir`, `Merged`, `FocusGainN`, `FocusLostN`, `bStageDone`.
- Heredadas de la instancia de Still: `FillMotes` 6, `ApproachTime` 7, `MergeTime` 1,2…; del 11-20: `RecvScale` 0, `PulseScale` 0, fluido sin sus amebas. `EndHold` ← `Loving_CierreQuieto`.
- Resultados: `ResFocusSec`, `ResFocusTotal`, `ResMerged`.

## API (según el plan)
- `LfEye` (= `MdEye`) · `LfGaze` (= `MdGaze` hacia la célula central, cono `GazeDeg`/`GazeOut`) · `LfFocus` (`FInterpTo` hacia `mirando ? q : 0`; sube en 0,7 s, baja 4 × más rápido) · `LfStill` (= `MdStill` con `cf ← SS(FocusNeed−0,15, FocusNeed+0,15, Focus)`) · `LfDeliver` · `LfMain` · `LfLook` (luz += `FocusLight` × `Focus`; `Agitation` = lerp(1 → 0,35, `Focus`); `NoiseAmount` × (1 + `NoiseStir` × (1 − `Focus`)); fluido `SetEEG(Focus)`) · `LfDot` (visible con `Focus` < 0,5) · `LfWord` (palabra en el centro, 2,5 s) · `LfSound` (`SFX_V6_FocusStir` ∝ 1 − `Focus`; `SFX_V6_FocusOn` al recuperar) · `LfHaptic` · el contrato de etapa (lo usa `BP_StageLoving_V6_SC`).

## Grafos
- **Event Tick**: `LfEye` → `LfGaze` → `LfFocus` → `LfStill` → `LfMain`/`LfDeliver` → `LfLook` → `LfDot` → `LfWord` → `LfSound` → `LfHaptic`.
- Un solo escritor del `EEG` del fluido: si `StageCouple` de la célula lo escribe (T01-5), dejar en None la referencia `Fluid` de la célula **en la copia**.

## Hecho cuando (criterio del plan)
- En Simulate, par de capturas con `Focus` forzado a 1 y a 0 (diferencia de luz y de ruido a simple vista) y el log de una pasada con `bAuto` (foco intermitente): 6 fusiones, cierre, 0 errores.

## Plan B
- Si no queda estable a tiempo: Loving mínimo de T23a (`BP_MindDirector_SC` Mode 1 sin modificar) y el guion de etapa le escribe `EEGIn` = foco calculado en el guion.

## Fuentes a cosechar
- `mind_src.dsl` y el constructor de `tools/bp_fuentes/MindVersions/`; `BP_MindDirector_SC.md`.

## Done ✅
- (nada todavía)

## TODO / next
- Construir según la tarea T23b; al terminar, actualizar este tracker (componentes y variables reales, funciones, trampas) y su entrada en `_INDEX.md` (T43).

## Open questions / risks
- `GazeDeg`/`GazeOut` son valores para que Beltrán los mire en el visor (informe de la noche).

## Session log
- 2026-11-21: esqueleto creado desde el plan (P5, pista paralela, sin Unreal). Nada construido.

## B3 (2026-11-21, agente Unreal): construido y probado en PIE
- Duplicado de `BP_MindDirector_SC` (llamada directa). Antes de la estructura se vacio su EventGraph, que llamaba a los `Md*` borrados (29 funciones). +35 variables, 33 funciones `Lf*` y del contrato, y el EventGraph de `b3_dsl.py`. Compila limpio.
- VERIFICAR 1: `Audio|Components|Audio|SetVolumeMultiplier` es de `SynthComponent`. Para un `AudioComponent` va `Class|AudioComponent|SetVolumeMultiplier :VolumeMultiplier` (corregido en `LfSound` y `StageOutro`).
- Faltan `SFX_V6_FocusStir` y `SFX_V6_FocusOn` (no estan en `Recursos/Audio/V6/SFX`): el murmullo y el toque no suenan hasta T31.
- **V6_Loving**: colocado `LovingFocus` (Mode 1, FillMotes 6, StageTime 90, StartDelay 99999, RecvScale 0, PulseScale 0, Main = la celula, Fluid = el fluido, ApproachTime 7 y MergeTime 1,2, iguales a la instancia vieja: VERIFICAR 6 cumplido). Se quito `BP_MindDirector_SC_C_0` y la celula subio a z 120. La celula ya tenia `Fluid` en None. Actores: 18 -> 18.
- **PIE** con `DebugStage` 2 y `bAuto`: el foco sube y baja (0,80 -> 0,10 -> 0,81) y el punto guia aparece al distraerse. Hay `primera mirada: la ameba despierta` y 0 errores. Captura en `caps/B3_loving_foco.png`. Con bAuto el foco es simulado (`bLooking` false): la mirada real queda para el visor.

## CORRECCIONES-1, resto (2026-11-21, agente Unreal)
- **Loving (8)**:
  - `LfFocusFx` después de `LfStep`: el foco multiplica, y `LightTol` 9999.
  - `LfDotC1`: el punto guía queda fijo en el mundo, a `DotNear` 60 cm.
  - `bWords` false; `FarCellCount`/`MidCellCount` 0 en el fluido.
  - `MergeGap` 110: los bounds de la célula no se leyeron, así que quedó el respaldo.
- **PIE con `bAuto`**:
  - par foco sí / no capturado (`Focus` 0,83 a los 14,9 s y 0,08 a los 24,5 s);
  - `DotFix` igual con la cabeza a ±40°;
  - ⚠ `Merged` 0 en toda la etapa: las amebitas no se fundieron. Falta revisarlo; la distancia mínima no se pudo medir (`MPos` no se leyó).
- **Revisión**: `MergeGap` 60 en la instancia de `V6_Loving` (medido desde el centro, como la perilla original). Falta verificar con PIE que las amebitas lleguen y que `Merged` suba.

## Cierre CORR1 (2026-11-21, agente Unreal)
- **Verificado en PIE** (`DebugStage` 2, `bAuto`, Speed 1; `src/corr1/pie_loving_merge.py`, `out/pie_lov2.json`, `pie_lov4.json`): las 6 amebitas llegan y se paran exactamente a `MergeGap` (mínimo 59,9-60,0 cm con 60; 109,8-110,0 con 110), lanzan 12 paquetes y se apagan; la central carga 0 → 1,0.
- **Arreglo `LfCount`** (cirugía): contaba `MState == 2`, pero `LfMote` pasa 2 → 0 a los 0,8 s, así que `Merged` volvía a 0 (y `ResMerged` quedaba en 0). Ahora cuenta las vacías: `MEnergy[i] <= 0`. Medido: `Merged` 1, 2, 3, 4, 6 (monótono).
- **Arreglo `LfStill`** (cirugía): `fin` era `Phase == 2`; en la fase 3 las que faltaban retrocedían a medio entregar. Ahora `Phase >= 2`: terminan de entregar en el cierre (carga final 1,0).
- **`MergeGap` 60 → 110** en la instancia de `V6_Loving`: con 60 (desde el centro) la amebita toca la membrana (radio de la central ≈ 50 cm); con 110 queda a ~60 cm de la superficie y se ve el chorro (`caps/CORR1_8.png`). Es la fórmula de la spec (radio + 60).
