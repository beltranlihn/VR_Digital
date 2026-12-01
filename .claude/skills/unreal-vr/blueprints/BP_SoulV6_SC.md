# BP_SoulV6_SC — Soul Charger V6 · tracker

- **refPath**: `/Game/SoulCharger/ObraV6/Blueprints/BP_SoulV6_SC.BP_SoulV6_SC` · **parent**: Actor · **en nivel**: `L_SoulCharger_V6` (`Soul_V6`, en el origen; nace oculto) y `ObraV6/Maps/Test_SoulV6` (`SoulV6_Test`, con la prueba automática)
- **Propósito**: el alma del usuario y su anillo, **un solo actor** para lo que hacían `BP_ChargeFx_SC` y `BP_SoulFish_SC` (B01, B07–B09): nace en el Hall, vive en el HUD, carga cada etapa, se suelta del anillo, viaja como cometa, se posa en resultados y va a la constelación (plan §1.5).
- **Estado (2026-11-21, T12)**: 🟢 **construido y probado en PIE** (`Test_SoulV6`): `Charge(0)`, `Charge(1)`, `FinalCharge`, `Depart` en orden, 0 errores de Blueprint. ⬜ `Born`, `GoHud`, `Blink`, `Follow`, `RestAt`, `ToConst`, `KeepTo`: compilan, **sin probar en PIE** (los usa el director, T14/T20/T26). ⬜ Visor.
- Fuentes: `VR_Test/Saved/ClaudeScripts/ObraV6/src/t12/` (`soul_spec.py` → estructura, `soul_src.dsl` → grafos, `gen_soul_dsl.py` → `soul_dsl.json`; constructor `../build_v6.py`, escritor `../writer_v6.py`).

## Componentes (todos colgados de `DefaultSceneRoot`, sin colisión ni sombra)
| Componente | Qué es |
|---|---|
| `BodyN` | `SM_AlmaSphere` + `MI_ChargeSoul_SC` (M_ProtoSoul), escala 0,15. Cuerpo "normal" |
| `BodyH` | igual con `MI_HUDRingSoul_SC` (M_ProtoSoul_HUD, sin prueba de profundidad). Cuerpo "de HUD" |
| `RingN` / `RingH` | `SM_ChargeRing_SC` con `MI_ChargeRing_Frame/Light_SC` / `MI_ChargeRing_FrameHUD/LightHUD_SC` |
| `Halo` | Plane, `M_ChargeHaloTint_SC`, (−15, 0, 0), pitch −90, 1,1 |
| `PopCore` / `PopWave` | Plane, `M_ChargeHalo_SC`, prioridad 210 / 211 (destellos) |
| `Essence` / `Trail` | Niagara `NS_ThoughtMotes_SC`, sin auto-activar (esencia que fluye a la cavidad / estela del cometa) |

**Los dos MID del plan = dos componentes**: cada cuerpo y cada anillo crea su MID una sola vez (`SetScalarParameterValueOnMaterials`); el relevo de material es un **cambio de visibilidad en el mismo cuadro** (`bHudLook`), sin reasignar materiales.

## Variables
- **1-Partitura**: `Partitura` = `DA_Partitura_V6` (todas las duraciones salen de ahí).
- **2-Perillas** (instancia): `BigScale` 1 (× escala del TP) · `Speed` 1 · `ArcCm` 8 (arco del vuelo) · `BodyBig` 0,15 (cuerpo/anillo en grande) · `RestS` 1,07 (escala al posarse en resultados) · `FollowK` 60 / `FollowMin` 30 (frenada física v = K·√d con piso) · `CamFwd` 600 / `CamUp` 60 / `CamSway` 40 (cometa) · `TrembleCm` 0,3 (aviso) · `LookFresnel`/`LookEdge`/`LookBright` (0 = el del material; si > 0 pisan `FresnelPower`/`EdgeIntensity`/`Brightness` de los dos cuerpos) · `LookRimSat` (⬜ sin efecto todavía, T30) · `HaloSat`/`HaloGlow`/`HaloOpacity` (0 = material; si > 0 pisan `HaloSat`/`HaloGlow`/`HaloMaxOpacity`) · `Ess*` (esencia y estela: Rate 160, Life 0,7, Size 0,6, Push 40, Noise 8, Radius 3, Alpha 0,9, From 250 cm detrás del alma, Loop 0,8 s) · `bMuteFeel`.
- **3-Sonido** (placeholders de `SC_Base/Audio` hasta T31): `SndOut` `SndFill` `SndSet` `SndBack` `SndFinal` `SndBurst` `SndRelease` `SndBorn` `SndHud` · `FinalVoice` = `V6_61` (su duración es la espera entre el estallido y el desprendimiento del anillo: "fin de V6_61").
- **4-Prueba**: `AutoTest` (1 = Charge(0) a `TestStart`, Charge(1), FinalCharge, Depart, cada `TestGap` después de quedar libre), `TestTP`, `TestCols` (= `StageCols` de la Obra; `FinalCharge` toma el índice 4 como color).
- **Z-Estado** (salidas: `Mode`, `bBusy`): `Mode` 0 oculto · 1 nace · 2 quieto (Hall) · 3 al HUD · 4 en el HUD · 5 carga · 6 carga final · 7 libre · 8 cometa · 9 sigue · 10 posado · 11 constelación · 12 al pecho. `OT` reloj de la orden · `P0`/`B0` pose y cuerpo al empezar la orden · `bP0Set` · `K` cavidad · `Col` color · `TP`/`Tgt` · `CavOn[5]` cavidades encendidas (acumuladas, nunca se apagan) · `Fill` · `BlinkK`/`BlinkT` · `Spin`/`SpinV` · `RingS` · `Hud` · `HudRest` (transform relativa del anillo del HUD en reposo) · `HudSoulRest` · `HudRatio` (cuerpo/anillo del HUD = 0,153) · `bAway` (el HUD escondió los suyos) · `bHudLook` · `CoreC/EdgeC/GradA/GradB` · `PopT/PopK` · `HaloAmt` · `EssOn/TrailOn` · `Haptic/HapticLast` · `CurS/CurB` · `Vel` (destino cacheado de `Follow`) · `CamXf` (cámara del jugador, para depurar y capturar) · `Clock`, `LastDt`, `TestStep`, `TestT`.

## API (públicas)
`Born(Chosen)` · `Blink(Cav)` (5 = todas) · `GoHud()` · `Charge(Stage, Target, Color)` · `FinalCharge(Target)` · `Depart()` · `Follow(Target)` · `RestAt(Target)` · `ToConst(Target)` · `KeepTo(Camera)` · salidas `bBusy`, `Mode`.
**Llamar con valores cableados** (variables, parámetros): un literal pasado a una función propia se pierde (dsl.md trampa 4). Por eso la prueba pasa `Stage` desde `TestStep`.

## Grafos
- **EventTick**: `Dt = min(Δ, 0,05) × Speed` → `TestTick` → `SoulStep` → `RingStep` → `FxStep` → `SoulPush`.
- `SoulStep`: reloj, `CamXf`, parpadeo; modo 5/6 → `ChargeStep`, el resto → `MoveStep`.
- `ChargeStep`: t1 = `Carga_Aviso` (tiembla en el HUD) · t2 = +`Carga_Vuelo` (vuela con `Fly`: P0 = pose del HUD al salir, destino = `BigXf(TP)` vivo; material de HUD hasta la mitad) · t3 = +`Carga_Dur[K]` (llenado, esencia, halo) · luego `BackStep` (asiento `Carga_Asienta` → vuelta `Carga_Vuelta` con destino `HudXf` vivo → nido `Carga_Nido` → `HudIn`, oculto, Mode 4) o `FinalStep` (giro `Final_Giro` → estallido → espera `FinalVoice` → se desprende `Final_AnilloSuelta` → `Final_Pausa` → Mode 7).
- `HudXf`: pose de mundo del anillo del HUD **en reposo** = `HudRest` compuesta con el padre vivo (sigue a la cabeza aunque el anillo del HUD esté achicado). Sin HUD: 40 cm al frente de la cámara.
- `HudOut`/`HudIn`: el HUD esconde su anillo y su ameba **por escala 0,001** (su `SyncEntrance` reescribe la visibilidad cada cuadro, la escala no) y los repone.
- `Place` es la única que escribe la pose del actor; `Fly(A, Bx, U, BA, BB)` = posición lineal + arco, giro por el camino corto, **escala exponencial**, cuerpo lineal.
- `RingStep`: visibilidad de `RingN`/`RingH`, escala, giro, y las 5 cavidades (max de `CavOn`, `Fill` de la que carga y el parpadeo) en los dos anillos propios **y en el del HUD**, cada cuadro.
- `SoulPush`: cuerpo visible según `bHudLook`, escala (respira en los modos 2/7/10) y `FloatScale` = mapa del tamaño de mundo del cuerpo (0,0066 → 0,05 · 0,3 → 0,5).
- `FxStep`: destellos (`PopT` 0,6 s, `PopK` tamaño), halo, esencia (Bezier desde detrás del alma), estela, háptica en los dos mandos (solo si cambia).

## Medidas que valen
- Anillo del HUD: escala de mundo 0,043 (0,098 × `HudScale` 0,44); cuerpo del HUD 0,0066 (0,015 × 0,44); **cociente 0,153 ≈ `BodyBig` 0,15**, así que el cuerpo no cambia de proporción en el vuelo.
- Carga completa = 0,35 + 1,2 + 3,5 + 0,6 + 1,2 + 0,3 = **7,15 s** (medido en el log: `Charge K=0` 02:44:12,06 → `nested` 02:44:19,20).

## Trampas encontradas (T12)
1. **`writer` que borra el `FunctionResult`** al vaciar un grafo deja la función sin `ReturnValue`, y un `(return …)` posterior **no lo recrea**: el grafo "se escribe" vacío. Al vaciar, conservar `FunctionEntry` y `FunctionResult`.
2. **`remove_function_graph` + `add_function_graph` con el mismo nombre** en la misma llamada crea `Nombre_0`. Usar otro nombre (aquí `HudPose`→`HudXf`, `BigPose`→`BigXf`, `Edge`→`Crossed`, `Ease`→`EaseT`).
3. `select` evalúa las dos ramas: `(select (== m 8) ck (GetActorLocation Tgt))` leía `Tgt` vacío en modo 8 (Accessed None en `MoveStep`). Arreglo: cachear el destino en `Vel` dentro de un `if`.
4. El hijo `BP_HUDRingSoul_SC` tiene raíz `DefaultSceneRoot` (escala 1) y el cuerpo es `Body` (0,015): la escala del actor hijo NO es la del cuerpo; leer el `StaticMeshComponent`.
5. Rotación por JSON (`{"pitch":…}`) sí se aplica en `relativeRotation`; el texto `(Pitch=…)` dentro del mismo `set_properties` junto a la posición NO se aplicó (HUD de `Test_SoulV6`). Releer siempre.

## TODO / next
- Director (T14): `FinalCharge` toma el color de `TestCols[4]`: si hace falta otro, pasar `Col` antes. `KeepTo` usa la cámara del jugador aunque reciba otro actor.
- ⬜ La esencia y la estela (Niagara) no se distinguen en las capturas de PIE: revisar tamaño y color con el visor (T32 / T26).
- ⬜ `LookRimSat` sin efecto; T30 fija los valores de aspecto.
- ⬜ Sonidos: reemplazar los placeholders por `SFX_V6_*` (T31).

## Session log
- 2026-11-21: esqueleto (P5).
- 2026-11-21 (agente Unreal, T12): construido; `Test_SoulV6` creado; tira de 8 capturas de `Charge(0)` + carga final + cometa en `VR_Test/Saved/ClaudeScripts/ObraV6/caps/` (`T12_tira_Charge0.png`, `T12_final_y_nido.png`, `T12_hud_antes_despues.png`). El vuelo desde el HUD quedó limpio al primer intento: no hizo falta el plan B.

## B2 (2026-11-21, agente Unreal)
- **Funcion nueva `OverVeil()`** (sin parametros, la llama el director al empezar la carga final): `BodyN`/`RingN` toman los materiales de `BodyH`/`RingH` (sin prueba de profundidad; el anillo normal era OPACO y el velo negro lo tapaba) y todos los componentes suben su `TranslucencySortPriority` (32655-32663) por encima del velo (32600) y del polvo (32650). No tiene vuelta: el final reinicia con `OpenLevel`.
- Ejercitados en PIE: `FinalCharge`, `Depart`, `Follow`, `RestAt`, `KeepTo` (rama KEEP), `ToConst` (rama SHARE). Cometa y estela visibles sobre el velo negro en las fases 11 y 12.

## Fase C · T30 (2026-11-21)
- Perillas de aspecto en el CDO **y** en las instancias (`Soul_V6` de `L_SoulCharger_V6` y la de `Test_SoulV6`; el cambio del CDO no paso solo a las instancias): `LookFresnel` 2,2, `LookEdge` 0,7, `LookBright` 0,8, `HaloSat` 1,0, `HaloGlow` 0,8, `HaloOpacity` 0,4. Par antes/despues en `caps/T30_alma_antes_despues.png`.
- El rim desaturado x0,55 se hizo en las 5 `BP_ProtoSoul_SC` de V6_Hall (`rimColor` = el `edgeColor` de cada una, desaturado), y el alma lo hereda en `Born`. `LookRimSat` sigue sin efecto.

## CORRECCIONES-1 (2026-11-21, agente Unreal)
- **`bFinalHud`** (Z-Estado):
  - `FinalCharge` lo prende;
  - `SoulStep`, al final, fuerza `HudLook` mientras esté prendido.
  - Así el alma sale del HUD con `BodyH`/`RingH` y los conserva durante la carga final, el viaje, los resultados y la constelación: **sin relevo de material**.
- **Prioridad de translucidez**, en el CDO y en la instancia de `L_SoulCharger_V6`, por encima del velo (32600):
  - `Halo` 32655, `BodyH` 32656, `RingH` 32657, `Essence` 32658, `Trail` 32659, `PopCore` 32661, `PopWave` 32662.
  - Es una propiedad fija, no un cambio en tiempo de ejecución.
- **`OverVeil` ya no la llama el final** (solo `V6DebugJump`, para depurar).
- **Instancia**: `FollowMin` de 30 a 3, para que el alma no arranque ni frene de golpe al seguir al líder del viaje.
- Los grafos anteriores de `FinalCharge` y `SoulStep` están en `ObraV6/out/corr2_backup_soul.json`. La fuente es `src/corr1/gen2.py`.

## CORRECCIONES-1, resto (2026-11-21, agente Unreal)
- **Hall (4)**: `BornObra(Chosen)` con la fórmula de la Obra y la perilla `HallRingFit` 1,0 (CDO, `Soul_V6`, `SoulV6_Test`).
  - En `-game`: `SOUL6 BornObra S=2.06`; la spec preveía 4,667 con `Size` 0,7. Sale del `Size` y la escala reales de la elegida.
  - Al lado de la Obra (`caps/CORR1_4.png`), el anillo de la V6 queda ≈ 0,8 veces el tamaño y más bajo. Pendiente de la pasada de Beltrán (`HallRingFit`).
