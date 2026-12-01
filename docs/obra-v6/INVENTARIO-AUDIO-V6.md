# Inventario de audio de fondo: Obra original contra V6

> 2026-11-21. Corrección 2 de `CORRECCIONES-1.md`. Solo lectura: rutas leídas como texto de los `.umap`/`.uasset`, más los trackers de `blueprints/`. Los sonidos que viven **dentro** de un Blueprint (componentes de audio) no aparecen en el `.umap`: se cruzaron con el `.uasset` del BP y con los trackers.
> Ninguna propuesta toca los assets originales: todo es **colocar un actor** o **llenar una variable de instancia** en la celda V6.

## 1. Cómo sonaba la Obra original

El director `BP_Obra_SC` lleva **una sola cama** a la vez (`AmbTo(K)` / `AmbTick`, crossfade consigo mismo de 3 s, volumen 0,8, 2D). Los 9 clips son `Core/Audio/AmbientClips/Ambient_Clip_1..9` (`AmbClips[9]`). Tabla de `AmbPick` (tracker `BP_Obra_SC`, 2026-10-01 noche):

| Momento | Clip |
|---|---|
| Arranque / título | 1 Intro, luego 2 Start |
| Hall (`DoorW` > 0,3) | 3 Hall (silencio con `DoorE` > 0,05) |
| Entering | 4 Breath |
| Recognizing | 5 Heart |
| Loving | 6 Mind |
| Attracting | 8 Salida |
| Surrounding | 7 Surrounding (el `AmbientSound` de `Test_Draw` es `TestOnly`) |
| Hall de salida, resultados, créditos (fases 11-14) | 9 Credits |

Aparte de la cama, la Obra tenía sonidos puntuales: `FX_DISCLAIMER`, `FX_SOULSWIM`, `FX_SOULVANISH`, `FX_RINGVANISH`, `FX_SHAREAPPEAR`, `FX_SHARESELECT` (`Obra/Audio/Placeholder`), `Charge1`/`ChargeFinal` (`SC_Base`), y en el Hall `Bell`, `DoorOpen`, `Pasos` (`BP_HallDirector_SC`).

## 2. Cómo está la V6

- El director V6 (`BP_ObraV6_SC`) **no reproduce ninguna cama**. Solo funde (`V6CellFadeAudio`, `AmbTag` = `v6_amb`) los `BP_DemoAmb_SC` que haya en la celda; cada uno se reproduce solo y con su propio bucle.
- Conteo del tag `v6_amb` en los `.umap` V6: **Entering 1, Recognizing 1, Surrounding 1; Hall 0, Loving 0, Attracting 0**.
- Los `BP_DemoAmb_SC` de Entering/Recognizing/Surrounding usan `SND_Demo_AmbBreath` / `AmbHeart` / `AmbSurrounding` (mezclas de Beltrán de la demo, `Demo/Audio/Mix`). Existen además `SND_Demo_AmbIntro` y `SND_Demo_AmbStart`, sin uso en la V6.
- Los `.umap` de las fuentes Mind Still y Attract ContraluzV4 no traen ningún `AmbientSound` ni `BP_DemoAmb_SC`.

## 3. Etapa por etapa

### Hall
- **Original**: cama 1 → 2 → 3 desde `BP_Obra_SC`; `BP_HallDirector_SC` reproduce `Bell`, `DoorOpen`, `Pasos` y las VO 01a..07, 34a, 35a. `BP_HallRunner_SC` repite los 3 primeros clips en el ensayo.
- **V6_Hall**: tiene las VO (`VO_01d`, `VO_01h`, `V6_01..V6_08`), `BP_HallAmbience_SC` (solo visual: arquitectura y luz) y `SND_Demo_Silence`. **Sin ningún ambiente.**
- **Falta**: Intro (1), Start (2) y Hall (3). Es el tramo más largo sin cama (título, bienvenida, caminata, puerta).
- **Propuesta**: en `V6_Hall` colocar **un** `BP_DemoAmb_SC`, tag `v6_amb`, `Clip` = `Ambient_Clip_1_-_Intro` (o `SND_Demo_AmbIntro`, la mezcla de Beltrán) y usar el `Switch(NewClip)` del propio BP (crossfade de 2,5 s) para pasar a `Ambient_Clip_2_-_Start` y a `Ambient_Clip_3_-_Hall`. El pase lo da el guion del Hall (`BP_StageHall_V6_SC`) con `GetActorOfClass`/tag en los mismos momentos que la tabla: fin del título, `DoorW` > 0,3. Volumen 0,8.

### Entering (Breath)
- **Original**: cama 4. Mecánica: `SND_PacerPad*`/`PacerPluck*`/`PacerPulse` (plugin `SC_Breath`, dentro del pacer).
- **V6_Entering**: `BP_DemoAmb_SC` (`v6_amb`) con `SND_Demo_AmbBreath`; pads `SND_PacerPadInhale/Exhale_Demo`; `SC_Breath` pacer; `SND_Demo_Silence`.
- **Falta**: nada de cama. Solo verificar que `Clip` y `Volume` de la instancia estén llenos.

### Recognizing (Heart)
- **Original**: cama 5; el latido lo da el sensor o el respaldo.
- **V6_Recognizing**: `BP_DemoAmb_SC` con `SND_Demo_AmbHeart`.
- **Falta**: nada de cama. Verificar `Volume`.

### Loving (Mind)
- **Original**: cama 6 (`Ambient_Clip_6_-_Mind`). Sonidos de mecánica: `SND_MindAppear/Bead/Note/Vanish`.
- **V6_Loving**: sin `BP_DemoAmb_SC`, sin cama. Solo los efectos de `BP_LovingFocus_V6_SC` (`SFX_V6_FocusOn/FocusStir`, `SND_MindAppear/Bead/Note`).
- **Falta**: **la cama completa.** No hay mezcla de la demo para Mind.
- **Propuesta**: colocar un `BP_DemoAmb_SC` en `V6_Loving`, tag `v6_amb`, `Clip` = `Ambient_Clip_6_-_Mind`, `Volume` 0,8, `FadeIn`/`FadeOut` 3.

### Attracting
- **Original**: cama 8 (`Ambient_Clip_8_-_Salida`) desde el director, más el pad `PadM1` y los samples `M1S*` del secuenciador (dentro de `BP_OrbDirector_SC`/`BP_Sequencer_SC`).
- **V6_Attracting**: sin cama. `BP_AttractWorld_SC` trae sus bordones `SND_AttractDrone_A/B/C` (instrumento, no fondo). Los hang suenan por `BP_Harp_SC`.
- **Falta**: la cama. Con solo los bordones, la entrada y la salida del hang quedan secas.
- **Propuesta**: `BP_DemoAmb_SC` en `V6_Attracting`, tag `v6_amb`, `Clip` = `Ambient_Clip_8_-_Salida`, `Volume` 0,5-0,8 (probar en visor: no debe tapar los bordones). Decisión de Beltrán: la cama 8 se ha usado en la Obra para este tramo; si prefiere el pad del secuenciador, `Clip` = `SC_Sequencer/Audio/PadM1`.

### Surrounding (dibujo)
- **Original**: cama 7 (`Ambient_Clip_7_-_Surrounding`); pinceles `SND_Demo_Pincel1..4` y `SND_IC_DrawIn/Out` vienen de la demo / Inner Canvas.
- **V6_Surrounding**: `BP_DemoAmb_SC` con `SND_Demo_AmbSurrounding`, pinceles y `SND_IC_DrawIn/Out`. (`BP_ICAmb_IC` con `SND_IC_PadFondo` en `L_InnerCanvas` no está en la celda V6: bien, duplicaría la cama.)
- **Falta**: nada de cama; verificar `Volume`.

### Final: Hall de salida, resultados, créditos
- **Original**: cama 8 al regreso y 9 (`Ambient_Clip_9_-_Credits`) en fases 11-14; fundido a 0 en la fase 15. Efectos `FX_SHAREAPPEAR/SELECT/SOULVANISH/RINGVANISH`.
- **V6**: `BP_ResultsV6_SC` (`SND_Demo_HoverOn`, `InOut`, `SFX_V6_ResultTick`) y `BP_SoulV6_SC` (`SFX_V6_ChargeFill/Set/FinalCharge/FinalBurst/RingRelease/SoulOut/SoulBack`). **Ninguna cama** en la vuelta ni en los créditos (los créditos viven en el persistente `L_SoulCharger_V6`, sin `BP_DemoAmb_SC`).
- **Falta**: cama de regreso/resultados y de créditos.
- **Propuesta**: un `BP_DemoAmb_SC` en el persistente `L_SoulCharger_V6`, tag `v6_amb`, `Clip` = `Ambient_Clip_9_-_Credits`, que arranque en la fase de regreso (el director llama `Switch`) y se funda con `FadeAll()` al ir a negro. Si se quiere separar, `Ambient_Clip_8_-_Salida` para el regreso y `Clip_9` desde créditos. Ojo: el persistente nunca se descarga; el `CellFadeAudio` de las celdas no lo toca, hay que llamarle `FadeAll` explícito.

## 4. Resumen de lo que falta

| Etapa | Cama original | Cama V6 | Estado |
|---|---|---|---|
| Hall | 1, 2, 3 | ninguna | falta |
| Entering | 4 | `SND_Demo_AmbBreath` | OK |
| Recognizing | 5 | `SND_Demo_AmbHeart` | OK |
| Loving | 6 | ninguna | falta |
| Attracting | 8 | ninguna (solo bordones) | falta |
| Surrounding | 7 | `SND_Demo_AmbSurrounding` | OK |
| Final / créditos | 8, 9 | ninguna | falta |

Notas técnicas para quien lo coloque (del tracker `BP_DemoAmb_SC`): los clips `Ambient_Clip_*` **no hacen loop**; el BP ya lo resuelve con crossfade consigo mismo. Cambios de estructura del BP (no hace falta aquí) con un nivel neutro abierto. Colocar un actor en una celda es **editar el `.umap` de la celda** (binario, un solo editor a la vez; no hacerlo con otro agente en el editor). Probar en el visor volúmenes de camas 6, 8, 9, que nunca se ensayaron en la V6.

## 5. Los 7 SFX sin variable

Archivos existentes en `ObraV6/Audio/SFX/`. Ninguno está referenciado hoy por ningún Blueprint. Descripción de `GUION-V6.md` §SFX.

| SFX | Qué es | Dónde iría | Cómo |
|---|---|---|---|
| `SFX_V6_VeilClose` | velo cierra, 2,5 s | `BP_ObraV6_SC`, al iniciar la fase del velo que cierra (fase 2 del plan: `Trans_VeloCierra`, junto a `CellFadeAudio`) | variable nueva `SfxVeilClose` (A-Autor) + `PlaySound2D` una vez por cierre |
| `SFX_V6_VeilOpen` | velo abre, 2,5 s | `BP_ObraV6_SC`, al iniciar la apertura del velo en cada etapa (misma función que el cierre, rama contraria) | variable `SfxVeilOpen` + `PlaySound2D` |
| `SFX_V6_Title` | campanita del título, 3 s | `BP_ObraV6_SC.V6TitleTick`, al encender el título (`SetVisibility` true) | variable `SfxTitle` + `PlaySound2D`; con ataque duro (está en la lista `ATAQUE_PEDIDO` de `gen_sfx_v6.py`) |
| `SFX_V6_Comet` | viaje del cometa, 10 s | `BP_ObraV6_SC.FlowTravel` (fase 15,7: parte el cometa), 3D en el cometa o 2D bajo | variable `SfxComet`; hacerlo seguir al cometa (`SpawnSoundAttached`) para que no se sienta pegado a la cabeza (CORRECCIONES-1 punto 6) |
| `SFX_V6_Arrive` | el cometa frena y se posa, 2,5 s | `BP_ObraV6_SC.FlowTravel`, al terminar la frenada, junto al hand-off a la celda de Surrounding / final | variable `SfxArrive` |
| `SFX_V6_HangRise` | sube el hang, 2,5 s | `BP_StageAttracting_V6_SC`, al paso donde el hang emerge (inicio del instrumento) | variable `SfxHangRise` (guion) + 3D en el hang |
| `SFX_V6_HangLeave` | el hang se desarma, 5 s | `BP_StageAttracting_V6_SC`, a la salida del hang (plan B del tracker: hundimiento de 2,4 s) | variable `SfxHangLeave`; duración 5 s: extender el hundimiento o arrancarlo antes del cierre del velo |

Convención: las variables van en la categoría de sonidos del director o del guion (A-Autor), `SfxVol` 0,6 de partida (T31 del plan). Las variables se crean con un nivel neutro abierto (regla de oro 3).
