# Cuaderno de ANI · V7

> La primera sección se **reescribe**; las demás solo crecen.

## Dónde quedé (19:00)
- Última tarea: control causal de los morphs de la paleta. 0 vs 1 = misma imagen (0 píxeles distintos) → los deltas no están en `SK_PaletteTerr4_SC`; reimportar la malla es de MEC. `ArmadoT` llega en segundos: el componente no cambia (falla la herramienta de QA, `hasta`).
- En cola: TK-05b, TK-25, V7-302, lectura en vivo de ToolApply (TK-33), sonidos de la paleta cuando exista `BP_DrawPaletteV7_SC`.
- Para borrar cuando el director diga: `ObraV7/Maps/Test_V7Morph` y `ObraV7/Blueprints/Lab/BP_PruebaMorphV7_SC`.
- Bloqueos: ninguno.

## 1. V7-012 · Plan de Alma

### 1.1 Cuántas Almas hay (corrige el PLAN §4.1)
🔴 `ObraAlmaA` y `ObraAlmaB` **no son Almas**: son los **tags de dos TargetPoints** del persistente. El director los mueve a los puntos de cada etapa (`TPOverA/B`) y después llama `AppearAt("ObraAlmaA")` / `MoveTo("ObraAlmaB")` (volcado `VR_Test/Saved/ClaudeScripts/obra/dump/obra.txt`, grafos `AlmaIn`, `AlmaAside`; `round2.txt`, `AlmaResults`).
Instancias reales de `BP_Alma_SC` (una por nivel, leído en los `.umap` con un barrido de nombres):

| Nivel (origen → copia V7) | Instancia | Rol |
|---|---|---|
| `L_SoulCharger_Obra` → `L_SoulCharger_V7` | `Obra_Alma` (`BP_Alma_SC_C_0`) | **la única que se ve en la obra entera** (Hall, 5 etapas, final) |
| `Test_Hall` → `V7_Hall` | `Alma_HallTest` | `TestOnly`: solo en el ensayo del Hall |
| `Test_Breath/Heart/Mind/Sequencer/Draw` → `V7_Entering…V7_Surrounding` | `Alma_Ensayo` | `TestOnly`: solo en el ensayo de cada etapa |

→ **7 pieles**, una por instancia. En la obra, al arrancar, el director destruye las 6 `TestOnly`; queda una.

### 1.2 Todas las llamadas a `BP_Alma_SC`
Todos la buscan con `GetActorOfClass(BP_Alma_SC)` o la guardan en una variable `Alma`. Fuente: volcados del 10-01/02 en `Saved/ClaudeScripts/obra/dump/` y `Hall/dsl/`; se confirma en el turno con `find_nodes` (las fuentes pueden tener cambios posteriores).

| Quién | Función | API de Alma | Cuándo |
|---|---|---|---|
| `BP_Obra_SC` | `AlmaIn(K)` | `AppearAt("ObraAlmaA")` + `AlmaSpeak` | fase 4 de cada etapa (Alma recibe) |
| | `AlmaSpeak` → `ObraSayLater` / `ObraSay` | `SayClip(VO_10/15/20/26/31)` con 1,5 s de retardo (`Alma_VozRetardo`) | al aparecer |
| | `AlmaAside` | `MoveTo("ObraAlmaB")` | fin de la bienvenida (`AlmaTime`) → instrucciones |
| | `AlmaCharge(K)` → `ObraSay` | `SayClip(VO_13/18/23b/29)` | fase 6, antes de la carga |
| | `AlmaOut` | `Disappear()` | fase 7, con `ChargeStart` |
| | `FlowBye` | `AppearAt("ObraAlmaA")` + `ObraSay(VO_14/19/25/30)` + `AlmaOut` | despedida después de cada carga |
| | `AlmaResults` | lee `AppearT` (< 0,5 → `AppearAt`, si no `MoveTo("ObraAlmaB")`) | resultados, PT 0,5 |
| | `FlowShare` / `ShareAnswer` | `ObraSay(VO_34b, 36b, 36p…)` · `Disappear()` | final |
| | `AlmaSclIn` / `AlmaSclAside` / `AlmaSclTick` · `AlmaHallScl` / `AlmaHallTgt` | `SetActorScale3D` del actor (la escala de cada punto, suave) · lee su posición | cada cuadro |
| | `ObraDbgFF` · `ObraDbgHallPost` | `FadeVoice(0,2/0,3)` · ubica a Alma para `DebugStart` | solo depuración |
| `BP_HallDirector_SC` (y su hija V7) | `HallBoot` | `GetActorOfClass` → variable `Alma` | arranque del Hall |
| | `HallAlmaAppear` / `HallAlmaMove` / `HallAlmaHide` | `AppearAt` / `MoveTo` / `Disappear` (`hall_alma_center`, `_side`, `_exit`) | pasos 10, 12, 26, 27 |
| | `HallSay(I)` | `SayClip(VO[I])` (sin Alma: 2D) | cada voz del Hall |
| | `HallGrab` · `HallTickPick` · `HallTickTouch` | `FadeVoice(0,3)` | cortafuegos (interacción antes del fin de la voz) |
| `BP_StageRunner_SC` (ensayos) | `RAlmaIn` · `RStep` · `RSay` | `AppearAt(TagIn)` · `MoveTo(TagSide)` · `Disappear` ×2 · `SayClip` | lo mismo que la Obra, en cada nivel de test |
| `BP_BreathStage_SC` | `StageSay(Clip)` | lee `AppearT` (> 0,5) y `bLeaving` → `SayClip` (si no, 2D) | VO_11, 11b, 12, 12c, 12f1/f2 |
| `BP_HeartManager_SC` | `AlmaCheck` · `SayNext` | lee `AppearT` (≥ 0,99), `bLeaving`, `VOComp.IsPlaying` → `SayClip` | VO_16, 16h, 17a, 17c |
| `BP_LovingCell_SC` | `LovAlmaFree` · `LovCueVO22/23` | lee `AppearT` (≥ 0,95), `bLeaving`, `VOComp` → `SayClip` | VO_22, VO_23 |
| `BP_AlmaAura_SC` | `AuraDrive` | lee `VOEnvSmooth`, `VOReact`, `AppearT` del dueño | cada cuadro (es parte del cuerpo viejo) |

Notas de lectura: `ApplySoulLook` y `HallHudBirth` aparecen "llamando" a `BP_Alma_SC` en los volcados, pero es la colisión de nombres del DSL con `BP_ProtoSoul_SC` (`_asbp_proto_soul_sc`): no son Alma.

### 1.3 Decisión: PIEL (peldaño 2), no hija
Por qué la piel y no una hija de `BP_Alma_SC`:
1. **Todo lo que la obra pide a Alma sigue igual**: tiempos, voces, `OnVOFinished`, `AppearT`/`bLeaving`/`VOComp` que leen Heart, Loving y Breath para saber si Alma está libre. Cero líneas tocadas en el director, el Hall, los ensayos o las etapas.
2. **`GetActorOfClass(BP_Alma_SC)`** lo usan ~15 funciones. Una hija también es `BP_Alma_SC`: en los niveles de prueba convivirían dos y la búsqueda podría devolver la equivocada. La piel no es de esa clase: nadie la encuentra por error.
3. Una hija tendría que reconstruir dentro de `BP_Alma_SC` toda la maquinaria de Alma Lab (30 funciones, 2 materiales, motas) y sobreescribir `Appear`/`Disappear`, que en el padre son **eventos custom**, no funciones (sobreescribirlos desde una hija no está probado en este proyecto).
4. La piel es un **duplicado del laboratorio aprobado** (`BP_AlmaLab_SC`): se porta lo que Beltrán vio en el visor, no se reinventa.

La alternativa (hija) queda descartada salvo que la piel falle dos veces en el turno (regla de corte); entonces se para y se mide.

### 1.4 Cómo es `BP_AlmaV7_SC`
`/Game/SoulCharger/ObraV7/Blueprints/BP_AlmaV7_SC` = duplicado de `BP_AlmaLab_SC`, con una referencia **`Driver`** (instance-editable) a su `BP_Alma_SC`.

**La fase no tiene reloj propio: es la del Driver.**
- `x = 1 − Driver.AppearT` con las **curvas de salida** de `LabAnim` copiadas tal cual. La entrada aprobada (`inStyle = exhale_rev`) es justo la salida al revés, así que una sola función de `AppearT` da la entrada y la salida, y una salida que interrumpe una entrada se da vuelta sin salto (igual que el `StepAppear` bidireccional de la Alma de hoy).
- Resultado: la piel aparece, viaja y se va **en el mismo cuadro** en que el director cree que lo hace Alma. No hay desfase posible.
- El lugar es el del **cuerpo del Driver** (`Body.GetWorldLocation`, fijo en el mundo). La escala, la del actor del Driver (la lleva el director con `AlmaSclTick`) × su `Size`, × el `size` de la piel (0,8, el del laboratorio: con `Size` 1 da lo mismo que el laboratorio en sus 6 puntos, que copiaban los de la Obra).
- El estiramiento y la gota del laboratorio (resortes de `LabMotion`) salen de la velocidad real del Driver. Un teletransporte (`AppearAt` con Alma oculta, o un salto de más de `V7JumpCm` 30 cm en un cuadro) reinicia el resorte: no hay latigazo.

**La voz la sigue reproduciendo el Driver** (`SayClip` → `CreateSound2D` → `VOComp`). La piel mira `Driver.VOComp`: si es un componente nuevo y suena, busca su `Sound` en `featSounds` y arranca su reloj; si deja de sonar, funde los rasgos en 0,25 s (`VoFadeRate` 4, como `StopVoice`). Un clip sin rasgos lo dice en el log (`ALMA V7 AVISO: voz sin rasgos …`).
- Precisión: el reloj de los rasgos arranca el cuadro en que la piel ve el componente nuevo (un cuadro, 14 ms, de atraso como máximo).
- `FadeVoice(0,3)` del Driver no se detecta: los rasgos siguen 0,3 s a pleno mientras la voz baja. Aceptado.

**Sonidos de Alma** (NAR N15, GUION-V7 §8, 04:00): **solo suena la salida**, `Alma_Out_Exhale_t1` con el volumen del laboratorio, cuando `bLeaving` del Driver se prende, y **nunca encima de una voz** (`bVozSuena`: el `VOComp` del Driver suena en ese cuadro; `V7Voice` corre antes que `V7Read` para que esté al día). La entrada y el viaje quedan **sin clip** (`sfxInRev`/`sfxMove` en None en el CDO): mudos como hoy; se revierte asignando el clip en la instancia (el código de las tres ramas queda). La piel es la única dueña de estos sonidos.

**El cuerpo viejo**: cada cuadro la piel pone `bHiddenInGame` en el `Body` del Driver y en los actores colgados de él (el aura `BP_AlmaAura_SC`, que nace en el `BeginPlay` del Driver, quizás después que la piel). `BP_Alma_SC` escribe la **escala** de su `Body`, nunca su `bHiddenInGame`: un solo escritor. El Driver sigue tickeando (la voz, `StepVOReact`), sin dibujarse.

**La cámara**: la piel nunca se ubica con la cámara. Solo `LabPlace` la lee, igual que el laboratorio aprobado, para dos cosas de dibujo: la dirección a la cabeza (`Vdir`, la cara que te mira) y la orientación de las motas (sprites). La pose de mundo del cuerpo no cambia al mover la cabeza. (Para REV y la prueba de cabeza de QA.)

**Orden de tick**: `AddTickPrerequisiteActor(Driver)` → la piel lee la pose y el `AppearT` de este cuadro.

**Qué se borra del duplicado en la misma pasada** (memoria `variante-por-duplicado-deja-basura`): 13 funciones (`LabAnchor`, `LabAnim`, `LabFinish`, `LabQueued`, `GoAppear/Disappear/Move`, `Appear`, `Disappear`, `MoveNext`, `Speak`, `StopVoice`, `LabPerf`) y 31 variables (`inDur`, `outDur`, `moveDur`, `inStyle`, `points`, `pointScales`, `vo`, `voVol`, `bAnchorToHead`, `bStartPresent`, el estado de tareas…). Lista exacta: `out/ani/almav7_prune.json`. Los grafos que quedan del laboratorio no las usan (comprobado sobre `almalab_src.dsl`).
**Qué se reescribe** (vaciar + escribir): `UserConstructionScript`, `LabBoot`, `LabCmdLine` (solo `-AlmaHidden`), `LabTick`. **Nuevos**: `V7Boot`, `V7EdPlace`, `V7Follow`, `V7HideOld`, `V7Read`, `V7Pop`, `V7Sfx`, `V7Voice`, `V7VoiceOn`, `V7Anim`. **Intactos**: `LabAudio`, `LabClipEnd`, `LabSpawn`, `LabMotion`, `LabPlace`, `LabPushStatic`, `LabRipples`, `LabRipA`, `LabPlaySfx` y el EventGraph.
Materiales, mallas y SFX: los de `AlmaLab/` por referencia (no se copian ni se tocan).

**Duraciones (D30).** Con la fase atada al Driver, la duración de la entrada y la salida es `AppearTime` / `DisappearTime` de la instancia del Driver (hoy CDO: 1,2 / 0,6). El laboratorio aprobado usa 1,8 / 1,8 y sus sonidos duran eso. Por defecto, en las **copias V7** las instancias del Driver pasan a **1,8 / 1,8**; `TravelTime` queda en 3 (la Obra). Revisado contra lo que espera el director:
- nadie espera a que Alma termine de aparecer o irse: el director avanza por su reloj (`PT`), no por Alma;
- las etapas preguntan "¿Alma libre?" con `AppearT` ≥ 0,95-0,99: con 1,8 s llega 0,6 s más tarde; la voz de bienvenida sale a 1,5 s (el 83 % de la entrada);
- `AlmaResults` decide `AppearAt` o `MoveTo` con `AppearT` < 0,5: Alma se fue mucho antes;
- riesgo: un `AppearAt` con Alma todavía saliendo hace saltar la fase a 0 (como hoy, pero la ventana pasa de 0,6 a 1,8 s). **Se mide**: la piel escribe `ALMA V7 AVISO: salto de aparicion` cada vez que pasa. QA lo busca en el humo.
Volver a la Obra = dos valores de instancia del Driver.

### 1.5 Rasgos de voz (hecho)
- `VR_Test/Saved/ClaudeScripts/ObraV7/src/ani/precalc_voz_v7.py`: importa `leer`/`analizar`/`asset_de` de `tools/alma_lab/unreal/precalc_voz.py` (el mismo análisis de `audio.js`, sin reimplementar) y escribe en `out/ani/` (no pisa el del laboratorio).
- Entran: los 63 `VO_*` de `Obra/Audio` y `Hall/Audio` + `VO_12c/12f1/12f2` de `Mechanics/Breath/Audio` (los dice Alma por `StageSay`) + los 4 SFX de Alma. **No** entran `V6_01..03` (no deben cocinarse en el APK V7) ni los `FX_*` (no son voz).
- 70 clips, 18.610 cuadros a 60 Hz, 74.440 floats (≈ 300 KB en el CDO). Los wav no se tocaron.

### 1.6 Riesgos y cómo se verifica
| Riesgo | Mitigación / prueba |
|---|---|
| Dos Almas visibles o el cuerpo viejo a la vista | `V7HideOld` cada cuadro; prueba: PIE en `V7_Entering` y en la obra, recorte de Alma en reposo, hablando y saliendo; `get_properties` del `Body` del Driver: `bHiddenInGame` true; ningún otro actor `BP_AlmaAura` visible |
| Desfase con el director | por construcción (fase = `AppearT`); prueba lado a lado con la Obra en el mismo `DebugStart` (QA) |
| La voz no la mueve | log `ALMA V7 AVISO: voz sin rasgos` debe dar 0 en el humo; en PIE, `VoIdx` ≥ 0 mientras suena `VO_10` |
| Salto de fase por `AppearAt` temprano | log `ALMA V7 AVISO: salto de aparicion` (contarlo en el humo) |
| Algo pegado a la cámara | la pose del cuerpo sale solo del Driver; prueba de cabeza de QA sobre Alma |
| Costo | el del laboratorio medido en Quest: ~0 ms en reposo, ~0,5 ms hablando. Las pieles de los ensayos se destruyen al arrancar la obra (`TestOnly`) |
| Ids del DSL | `ids_check_mcp.py` comprueba los 84 `type_id` antes de escribir |

### 1.7 Turnos
- **TK-06 (riesgo B, ~35 min):** construir `BP_AlmaV7_SC` (duplicar, variables y funciones, ids, escribir, podar, rasgos, compilar, guardar). No toca niveles. Tracker nuevo.
- **TK-07 (riesgo A, ~35 min, después de M0 y de REV):** colocar las 7 pieles, `Driver` y `TestOnly` donde lo tenga el Driver, `AppearTime`/`DisappearTime` 1,8 en las 7 instancias del Driver; PIE en `V7_Entering` (ensayo) y en la obra con `DebugStart` 10.

---

## 2. V7-011 · `BPC_ArmadoV7_SC`

### 2.1 Responsabilidad (una)
Poner cada objeto nuevo **armándose**, **armado**, **desarmándose** o **desarmado**, con la animación del paquete y el `ArmadoT` del material en el mismo cuadro. Nada más: no sabe de mecánicas, no mueve el objeto, no suena.

### 2.2 Contrato
| | |
|---|---|
| Llamadas | `Armar()` · `Desarmar()` · `SetDuraciones(DurA, DurD)` |
| Estado | `bArmado` (lo pedido) · `Fase` 0 desarmado · 1 armando · 2 armado · 3 desarmando · `ArmadoT` |
| Eventos | `OnArmado` · `OnDesarmado` (al terminar) |
| Perillas | `AnimArmar` · `AnimDesarmar` · `ArmarDur` 1,5 · `DesarmarDur` 1,2 · `bStartArmado` true · `bSeguirAparicion` false · ondas `OndaMax` 0,75, `OndaInA` 0,1, `OndaInB` 0,7, `OndaOut` 0,3 · prueba `bDemo`, `DemoPausa` 1,2 |
| Tags en el dueño | `ArmadoSK` (el Skeletal Mesh) · `ArmadoUso` (las estáticas de P0) · `ArmadoOnda` (mallas con `OndaOpacidad`) |

### 2.3 Cómo funciona
- **Dos cuerpos, uno a la vez.** El SK solo se ve mientras se arma o se desarma. Armado y quieto se ven las **estáticas de P0** (`ArmadoUso`), que son las que maneja la mecánica (gatillo, perilla, teclas, curva del HUD). Así P1 **no cambia nada de P0**: la mecánica sigue tocando las mismas piezas. El último cuadro del armado es la pose de reposo (LEEME de cada paquete), así que el cambio SK ↔ estáticas no se ve. Si el dueño no tiene `ArmadoUso` (el portal), el SK queda visible armado.
- **Reloj propio, animación detenida.** `SetAnimation` + `Stop` al empezar cada toma y `SetPosition(P)` cada cuadro; `ArmadoT` sale del mismo `P`. El SK tickea **después** del componente (`AddTickPrerequisiteComponent`, componente en `PrePhysics`) y con `AlwaysTickPoseAndRefreshBones`, así la pose de este cuadro es la que se dibuja.
- **Sin destello al empezar:** el primer cuadro del armado se prepara con el SK oculto (`bPrep`); si no, un SK que estuvo oculto podría mostrar un cuadro de la pose vieja (armada).
- **`ArmadoT`** en segundos de la línea de tiempo del armado (la del material): armando = `P`; desarmando = `LenA·(1 − P/LenD)` (en el sensor, `1,5 − 1,25·u`, el LEEME); armado quieto = `LenA`; desarmado = 0. **Se escribe solo en el SK** (las estáticas usan el default del material, que tiene que ser 1,5: traspaso a MAT).
- **Interrupción sin salto.** `Desarmar()` a mitad del armado retoma el desarmado desde el punto equivalente (`u = DesarmarDur·(1 − t/ArmarDur)`) y al revés. `ArmadoT` es continuo; la pose, casi (el desarmado es "el armado al revés" en los cuatro paquetes).
- **Duraciones.** El tiempo real lo ponen `ArmarDur`/`DesarmarDur`; la pose avanza en los segundos de su toma (`P = Len·u/Dur`), así el contenedor, el HUD y el panel (tomas de 1,6 s) se arman en `Armado_Dur` sin que cambie su coreografía relativa ni los umbrales del material. Decisión: **todos los objetos con `Armado_Dur` 1,5 / `Desarmado_Dur` 1,2 de la Partitura** (el panel de 1,6 s se reproduce a 1,07×; imperceptible). Quien arranca el objeto (V7Objetos o el dueño) llama `SetDuraciones` con los valores de la Partitura; las perillas traen los mismos valores por si nadie llama.
- **Ondas del sensor** (`ArmadoOnda`): 0 durante el armado; suben de 0 a `OndaMax` entre `OndaInA` y `OndaInB` después de armado; al desarmar bajan a 0 en `OndaOut` **dentro** del desarmado (no lo alargan: el desarmado sigue en 1,2 s, la luz y las ondas se apagan juntas al principio).
- **Modo puente** (`bSeguirAparicion`): sensor, paleta y HUD ya aparecen con `BPC_AppearLuz_SC` (llamado por sus dueños de hoy: `ToSensor`, `Release`, `HudBirth`, `Prepare`…). Con el puente, el componente lee cada cuadro el estado del AppearLuz (`AppearT`, `Dir`, `Playing`) y pide armar o desarmar **por estado, no por flanco**. Así no hay que sobreescribir ninguna función del dueño para P1. El primer cuadro se acomoda sin animar (si el dueño lo dejó oculto con `Prepare`, no se ve un desarmado al arrancar). El AppearLuz no anima las mallas nuevas porque no llevan sus tags.
- **Un escritor.** El componente es el único que escribe `ArmadoT`, `OndaOpacidad`, la animación del SK y el `bHiddenInGame` de los componentes con sus tags. El dueño oculta con `SetVisibility` (otra bandera: las dos se combinan, no se pisan) o con el `bHiddenInGame` del actor.
- **Log** (sin pantalla): `ARMADO <dueño>: armado en X s` y `: desarmado en X s` → la medición del criterio de V7-104.

### 2.4 Por objeto (para MEC, V7-302)
| Objeto | SK / tomas | `ArmadoUso` | Otros | Quién llama |
|---|---|---|---|---|
| Sensor v4 | `SK_Sensor4_SC` · `A_Sensor4_Armado_SC` 1,5 · `A_Sensor4_Desarmado_SC` 1,2 | `SM_Sensor4_SC` | `SM_Sensor4Waves_SC` → `ArmadoOnda` | puente (AppearLuz del `BP_UserToolV7_SC`) |
| Mando v2 | `SK_Mando2_R/L_SC` · armado 1,5 · desarmado 1,2 (la toma del gatillo no se usa: el gatillo lo mueve P0) | cuerpo + gatillo (+ perla) | — | el rig, o `bStartArmado` |
| Paleta | `SK_PaletteTerr4_SC` (morphs en las tomas) | las 11 piezas | — | puente (AppearLuz de la base) |
| Contenedor | `SK_Contenedor_SC` (1,6 → 1,5) | `SM_Contenedor_Piezas_SC` | — | `BP_ChargeFxV7_SC` / V7Objetos |
| HUD2 | `SK_HUD2_SC` (1,6 → 1,5) | `SM_HUD2_Piezas_SC` | lámina en las dos | puente (AppearLuz del HUD) |
| Panel | del paquete de ART (1,6 → 1,5) | sus estáticas, si las trae | — | V7Panel (INT) |
| Portal | del paquete de ART | — (el SK queda visible) | membrana | V7Portal (INT) |

### 2.5 Fuentes y prueba
- Fuente: `VR_Test/Saved/ClaudeScripts/ObraV7/src/ani/armadov7_src.dsl` · generador `build_armadov7.py` (reusa el expansor de `build_almalab.py`) · salida `out/ani/armadov7_spec.json`, `armadov7_dsl.json`, `ga_*.dsl`.
- 16 funciones + EventGraph. Varias son chicas a propósito: el DSL solo admite una rama al final de cada lista (`ArmLen`/`ArmLenD`, `ArmSK`/`ArmSKApply`).
- **V7-104** (TK-05): `BP_ArmadoPrueba_V7_SC` (solo para `Test_V7Modelos`, no entra en la obra) con el sensor importado (`SK` + `SM` + ondas) y el componente en `bDemo`. Mide en el log 1,5 / 1,2; recorte del sensor a 0,5 s, 1,2 s, 1,5 s y 3 s de armado (el color con su relieve, no antes; estado estable = pose de reposo), y lado a lado con `preview/sensor_importada_armado_desarmado.mp4`.

---

## Hallazgos
- 18:35 · **Paleta "no se arma como en Blender" (sin editor, datos de QA TK-40 y del paquete):**
  - **Estáticas `ArmadoUso` durante el armado: no se ven.** La silueta relativa a 0,3 s es 0,91, igual a la del video (`caps/hoja_paleta_lado_a_lado.json`). Con las piezas visibles daría 1,0.
  - **Toma, velocidad y cuadro 0: bien para los huesos.** El plato escala de 0,25 a 1 entre 0 y 0,32 s (LEEME), y a 0,3 s mide 0,91 en los dos.
  - **Sospechoso principal: el RELIEVE no lo mueven huesos sino 14 morph targets** (`plano_*`, LEEME l. 60). El FBX trae sus curvas (126 `DeformPercent`). Si en Unreal esas curvas no llegan a la malla, el plato muestra el relieve final desde el cuadro 0: "plato entero con terrazas" a 0,3 s, en vez de la "cúpula lisa". Dos causas posibles:
    - (a) la toma importada no tiene las curvas de morph (reimportación de TK-12);
    - (b) las tiene, pero no se evalúan con la toma detenida + `SetPosition` del componente.
  - **Teclas +0,25 s y más saturadas:** su color entra por `aparece` (`M.r`·1,5) del material. Si `T_PaletteTerr4_M` se importó con **sRGB** (el LEEME pide lineal), los umbrales se corren. Es de MAT; se mide.
- 15:10 · **Círculo negro al final del título (análisis sin editor, para TK-37 de QA):**
  - Cómo nace la piel: `V7Anim` con `xe = 1 − AppearT`. El `Body` es **opaco** y se dibuja apenas `Scale` > 0,001 (`LabPlace`); `Presence` solo afecta a las motas. Al nacer, `Lift` = 0,5·xe² lo blanquea, así que el primer instante es claro, no oscuro.
  - La luz es **fija en el mundo**: `LightDir` = (−0,32; −0,82; 0,47) (`lightAz` −69°, `lightEl` 28°, `LabPushStatic`) contra la normal de mundo (`AlmaPS`). Con la cámara mirando +X (como en el laboratorio) la cara visible está iluminada. Si la cámara mira hacia otro lado, se ve el lado en sombra (`cShadow` (0,08; 0,10; 0,58), azul muy oscuro).
  - El sospechoso más fuerte es el velo. Alma está a 220 cm y el velo es una esfera de 120 cm alrededor del ojo: la piel opaca queda **detrás** del velo translúcido claro, y a T ≥ 4,7 el velo todavía está. La Alma vieja era translúcida y clara y no oscurecía el fondo; la nueva, opaca y más oscura que el cielo, se lee como un disco oscuro a través del velo.
  - Prueba rápida para QA: perilla `bPerfHidden` de la instancia de la piel (oculta toda la piel). Si el disco desaparece, es la piel.
- 15:10 · **El aura vieja no se ve nunca:** la piel oculta cada cuadro el actor del aura y el `Body` con sus hijos (`SetHiddenInGame` con propagación). En la obra queda una sola (las de las celdas se destruyen solas al perder su Alma). En el primer cuadro, antes del primer tick de la piel, su `AuraReveal` es el `AppearT` de su Alma, que nace en 0 (`bStartHidden`).
- 03:15 · `ObraAlmaA/B` son tags de TargetPoints, no Almas (PLAN §4.1 lo da por Almas). 7 instancias de `BP_Alma_SC` en total. Evidencia: §1.1.
- 03:20 · Las Almas de las 7 instancias tienen `AppearTime`/`DisappearTime` del CDO (1,2/0,6): `Saved/ClaudeScripts/obra/alma_diff.json` solo difiere en look y `Size` (Obra 1; Hall 0,864).
- 03:25 · UE 5.8 (cabeceras del motor): `UAudioComponent::Sound` es BlueprintReadWrite (se puede leer el clip), `VisibilityBasedAnimTickOption` BlueprintReadWrite, `SetPosition`/`SetAnimation`/`Stop`/`SetAnimationMode`, `SetTickGroup`, `AddTickPrerequisiteComponent`/`Actor`, `GetPlayLength` son BlueprintCallable. `AActor::IsHidden()` no lo es: la piel no copia el `bHidden` del actor del Driver (nadie oculta a Alma por actor en las fuentes).
- 03:30 · `BPC_AppearLuz_SC` vive en el plugin: `/SC_Base/Blueprints/BPC_AppearLuz_SC`. Escribe `SetVisibility` de sus mallas con tag: el armado usa `bHiddenInGame`, sin pelea.

## Decisiones tomadas
- Piel (peldaño 2) para Alma; fase atada al `AppearT` del Driver (DECISIONES A-ANI-1).
- Driver con 1,8 / 1,8 en las copias V7 (por defecto D30).
- Armado: SK solo durante la animación + estáticas de P0 en reposo; un reloj; puente con AppearLuz; `Armado_Dur`/`Desarmado_Dur` para todos (DECISIONES A-ANI-2).

## Traspasos
- **Turno de diagnóstico de la paleta (~10 min, sin PIE):** en `Test_V7Modelos`, un `SK_PaletteTerr4_SC` suelto en modo `AnimationSingleNode` con `AnimToPlay` = `A_PaletteTerr4_Armado_SC` y `SavedPosition` 0,3 / 0,75 / 1,2, capturado con `CaptureViewport` (el editor evalúa la toma). Si el plato sale liso a 0,3, la toma tiene las curvas → causa (b). Si sale con terrazas → causa (a). Además: las curvas de la toma, `sRGB` y compresión de `T_PaletteTerr4_M`, y el `ArmadoT` efectivo del SK.
  - **Arreglo (a):** reimportar las 2 tomas desde `ParaImportar/PaletaDibujo/SK_PaletteTerr4_SC.fbx`, con Import Morph Targets y curvas (MEC).
  - **Arreglo (b):** en `BPC_ArmadoV7_SC`, `ArmAnim` usa `PlayAnimation(toma, false)` + `SetPlayRate(Len/Dur)` en vez de `Stop` + `SetPosition`, y `ArmadoT` sale de `GetPosition` del SK (sigue siendo un solo escritor). Escrito antes del turno.
  - **sRGB:** `T_PaletteTerr4_M` a lineal + compresión Masks (MAT).
- **MEC · TK-38 (15:50):** objetos armables y orden de llamadas en `turnos/TK-38-MEC-objetos-lab.md`, sección "Parte ANI".
- **QA · TK-37 (15:10):** arreglo mínimo listo si el disco es la piel. (a) Si es el lado oscuro: `V7Light`, una función nueva después de `LabPushStatic` en `LabTick`, que gira `LightDir` alrededor de Z por el yaw de la cámara. Así la piel queda siempre iluminada como en el laboratorio (cámara mirando +X). Es solo sombreado, como `Vdir`; la pose no cambia. (b) Si es por verse a través del velo: es de tiempos. Alma tendría que entrar cuando el velo ya abrió (Partitura `Alma_Entra` / velo, NAR/INT); la piel no lo decide.
- **NAR · GUION-V7 §8 (14:45, TK-33, REV T33-d):** pedido de Beltrán (14:15), que manda sobre N13. Sensor `ToSensor`/`Release` y sensor del Hall: `BreathSensorIn_SC`/`BreathSensorOut_SC` (en lugar de `ProtoSelect`/`VR_shep_scale_down_02`). Mando en la mano del Hall (`ShowMando`): `MotionControllerIn_SC` (en lugar de `Tomado`). Mando de los rigs: In/Out con el armado P1. Paleta: `PaletteIn_SC`/`PaletteOut_SC` (en lugar de `VR_shep_scale_up_02`/`down_02`); los clics no cambian. Todos en `/Game/SoulCharger/ObraV7/Audio/Objetos/`, sin procesar. Panel, contenedor, HUD2 y portal: sin cambios. Detalle: `turnos/TK-33-ANI-sonidos-objetos.md`.
- **MEC · TK-18b (14:35, TK-33):** en `BP_DrawPaletteV7_SC`, componente `Appear`: `AppearSound` = `/Game/SoulCharger/ObraV7/Audio/Objetos/PaletteIn_SC`, `VanishSound` = `PaletteOut_SC` (reemplazan a `VR_shep_scale_up_02`/`down_02`). Los clics no se tocan. Si lo prefieren, lo pongo yo en mi turno después de que exista la hija.
- **MAT · V7-102/103:** (1) `ArmadoT` con **default 1,5** en `M_Sensor4_SC`, `M_Mando2_SC`, `M_PaletteTerr4_SC` (las estáticas de P0 no reciben `ArmadoT`: con default 1,5 se ven armadas). (2) `OndaOpacidad` con default 0,75 en `M_Sensor4Waves_SC` (P0 sin componente); si las ondas responden a la señal, que sea con **otro** parámetro multiplicado, no con `OndaOpacidad`. (3) El componente escribe `ArmadoT` solo en el SK con `SetScalarParameterValueOnMaterials` (crea su MID): no hace falta MID propio.
- **MEC · V7-201..204, V7-302:** tags `ArmadoSK` / `ArmadoUso` / `ArmadoOnda` en los componentes del BP; el SK y las estáticas en el mismo marco; para ocultar desde el dueño, `SetVisibility` (no `SetHiddenInGame`); sensor, paleta y HUD con `bSeguirAparicion` true (no hace falta sobreescribir `ToSensor`/`Release`/`HudBirth`); mando y contenedor llaman `Armar`/`Desarmar`. Detalle §2.4.
- **INT · V7-014/207/304:** (1) `V7Objetos` / `V7Panel` / `V7Portal` llaman `SetDuraciones(Armado_Dur, Desarmado_Dur)` al tomar cada objeto y `Armar()`/`Desarmar()`; por estado cada cuadro: `if quiero != bArmado → Armar/Desarmar`. (2) Las pieles de Alma suman 1 actor por nivel al censo después de TK-06 (a propósito). (3) La hija del Hall llama a Alma igual que hoy: la piel no pide ningún gancho. (4) "Alma entra al portal" = `MoveTo(hall_alma_exit)` + `Disappear`, como hoy: el exhale de la piel dura `DisappearTime`.
- **NAR:** (1) N15 aplicado: de la piel solo suena la salida, nunca sobre una voz; entrada y viaje sin clip. (2) `Armado_Dur`/`Desarmado_Dur` se usan para **todos** los objetos, incluido el panel (1,6 s de toma → 1,5 s). (3) D30 (duración de entrada y salida de Alma) y D31 (tamaño).
- **QA:** líneas de log nuevas para el humo V7: `ALMA V7: piel lista, sigue a …` (7 en los ensayos, 1 en la obra), `ALMA V7 AVISO: voz sin rasgos` (tiene que dar 0), `ALMA V7 AVISO: salto de aparicion` (contar), `ARMADO <dueño>: armado en X s` / `desarmado en X s`.

## Trampas nuevas
- (candidata) `run()` de `execute_tool_script` tiene que devolver un dict con claves **string**. Un dict con claves numéricas lo rechaza el sandbox **después** de hacer todo y dispara el Undo del script (TK-38: dejó 3 BP recién creados a medias y la lectura siguiente tiró el editor).
- (candidata) Con la Alma nueva OPACA, un TargetPoint de Alma sobre una superficie (la membrana del portal) la corta con un borde recto; la de la Obra, translúcida, lo disimulaba. Los puntos de Alma necesitan su radio real (~44 cm) libre alrededor.
- (candidata) `AssetTools.read_file` no lee archivos de más de 80 KB: partir los datos y juntarlos en el script.
- (candidata) Un `set_properties` con un arreglo de ~75.000 floats deja el editor sin responder ~10 min; el MCP corta a los 300 s pero el script sigue y termina. No reintentar: esperar `Responding` y leer el json que deja el script.
- (candidata) Leer un `.umap` con un barrido de nombres (regex de identificadores sobre los bytes) basta para saber qué clases y etiquetas tiene un nivel sin abrir el editor (`ObraAlmaA/B` salió así).

## Registro
- 03:05 · arranque, lectura obligatoria hecha.
- 03:20 · inventario de llamadas a Alma (§1.2) y de instancias (§1.1).
- 03:30 · rasgos de voz V7 calculados (§1.5).
- 03:45 · fuentes de la piel (`almav7_src.dsl`, `build_almav7.py`) y del armado (`armadov7_src.dsl`, `build_armadov7.py`); scripts de turno (`bp_builder_v7_mcp.py`, `writer_v7_mcp.py`, `ids_check_mcp.py`, `almav7_prune_carga_mcp.py`).
- 04:15 · tickets renumerados por el director (TK-06 piel, TK-07 niveles); D30/D31; DECISIONES ANI-1/ANI-2; tablero.
- 04:25 · N15 (NAR): `V7Sfx` solo con la salida y muda bajo voz (`bVozSuena`, var nueva); `sfxInRev`/`sfxMove` a None en la carga del CDO; fuentes regeneradas (`build_almav7.py spec/check`, 86 ids). TK-06 y TK-07 ajustados.
- 04:13 · TK-06 hecho y devuelto: BP_AlmaV7_SC construido, podado, con rasgos, compilado y guardado. Incidente: editor ocupado ~10 min con la carga de 74k floats (terminó bien).
- 04:20 · REV A1 aplicado en la fuente (`V7HideOld` propaga a los hijos); TK-07 con REV A1-A4; TK-05 partido en 05a/05b.
- 06:26 · TK-07 + TK-05a hechos: 7 pieles (D30), A1 aplicado, PIE ensayo y obra OK; componente de armado construido. Hallazgo: `Test_Hall` original cargado como subnivel de `L_SoulCharger_V7`.
- 11:20 · TK-25 (V7-209) escrito y numeración a TK-26; TK-05b listo con la nota de REV.
- 11:45 · REV aprobó TK-25 (C1, C2 incorporadas al ticket). Orden: TK-05b y después TK-25, ~13:30.
- 12:00 · Cola movida: TK-05b y TK-25 después de la prueba de Beltrán (14:30). Nada pendiente sin editor.
- 13:53 · TK-31: ninguna Alma vieja visible (obra y 4 ensayos medidos); la Alma cortada era la membrana del portal (`hall_alma_exit` en su plano) → TP a x 290 (ANI-3). Hall y Surrounding en ensayo sin probar.
- 14:35 · TK-33 (sonidos de objetos, Beltrán): ticket, `importar_fx.py` (seco OK), `tk33_sonidos_mcp.py` (modo seco), `ArmSonido` en la fuente del armado. Va en el turno con TK-05b y TK-25.
- 14:45 · REV aprobó TK-33 con notas; T33-a (guarda del puente en `ArmSonido`), T33-b (sensor del Hall), T33-c (tracker) y ToolApply vivo incorporados; traspaso a NAR.
- 15:01 · TK-33 hecho (sin PIE): 6 sonidos importados sin procesar; sensor del UserTool y del Hall, mando del Hall; guarda del puente en `ArmSonido`. Paleta espera TK-18b. Ojo: el sensor del Hall hoy era mudo (se le agrega sonido por decisión del director).
- 15:50 · TK-38: 4 objetos armables especificados (`src/ani/tk38/`), prueba en seco OK; `ArmarDesdeCero` en la fuente del componente; orden de llamadas para MEC.
- 15:56 · TK-38: `ArmarDesdeCeroMudo` (volver a flotar en silencio, decisión del director); `ArmSonido` respeta `bMudo`.
- 15:57 · TK-38: componente guardado (ArmarDesdeCero/Mudo); 4 BP de Lab creados y guardados; un Undo del sandbox (return con claves int) rompió 3 en memoria y Unreal se cayó al leerlos. Aviso al director: no Restore; verificar al reabrir.
- 16:05 · TK-38: los 3 BP de Lab regenerados de a uno; los 4 compilan y están guardados. Listo para MEC.
- 18:35 · Diagnóstico de la paleta en seco: estáticas bien, huesos bien; sospecho de las curvas de morph del relieve. Plan de 10 min con turno y arreglos (a)/(b).
- 18:35 · Diagnóstico de la paleta con turno:
  - En PIE, el `Armado` de `BP_DrawPaletteV7_SC` va bien: toma `A_PaletteTerr4_Armado_SC`, Len 1,5, `ArmadoT` = P, tick en PrePhysics.
  - La captura congelada (`caps/ani_pal_cmp_0_3.png`, con la de QA y la del video) muestra los huecos y terrazas ya formados al principio del armado. El video, en cambio, muestra una cúpula lisa.
  - En el motor, `FAnimNode_SingleNode::Evaluate_AnyThread` saca las curvas en el tiempo actual aunque la toma esté detenida. Por eso la causa (b) queda descartada.
  - **Causa (a): las curvas de morph de la toma no llegan a los morph targets.** O la toma importada no las trae, o no están marcadas como curvas de morph en el esqueleto. La reimportación (TK-12) es de MEC.
  - Para verificar al reimportar: en el editor de la toma, la lista de curvas tiene que tener las 14 `plano_*` con tipo Morph Target. El FBX las trae (126 `DeformPercent`).
- 18:40 · **Medición de la paleta (turno de 15 min, sin PIE: no hizo falta):**
  - (1) El SK tiene **14 morph targets**: `plano_terrC`, `terrB`, `borr`, `canal`, `enc0..8`, `rampa`. La toma reimportada (18:35, 90 cuadros, 1,5 s, compresión ACL) tiene **las mismas 14 curvas, con los mismos nombres**. El esqueleto tiene `CurveMetaData` para las 14, con la marca `bMorphtarget` en el binario; no pude leer su valor. **El esqueleto es de las 06:12**: la reimportación de la toma no lo tocó. `bDisableMorphTarget` del SK de `BP_DrawPaletteV7_SC` = **false**.
  - (2) y (3) **No se pueden hacer por MCP**: no hay manera de llamar `GetMorphTarget`/`SetMorphTarget` (funciones de BP) ni de leer los pesos activos (no son propiedades). Hace falta una función de prueba en un BP, o mirarlo en el editor de la toma (Preview: la curva y el morph).
  - **Diseño del arreglo sin la entrega de la toma** (si se confirma que los morphs funcionan a mano): `ArmMorph(t)` en `BPC_ArmadoV7_SC`, llamada desde `ArmSKApply`, con una tabla de perillas por morph (nombre, inicio, fin) sacada del LEEME. Peso = 1 − smoothstep(inicio, fin, t) en el armado; en el desarmado, al revés con t = `ArmadoT`. `SetMorphTarget(SK, nombre, peso)`. Un solo escritor (la toma no entrega nada). La tabla queda vacía para el mando y el sensor, que no tienen morphs. Supone que el morph en 1 es "plano"; el control causal tiene que confirmarlo antes.
- 18:46 · **ArmadoT de la paleta, medido en PIE** (`BP_DrawPaletteV7_SC`, armado real disparado por el toque del lab, congelado):
  - componente: U = ArmadoT = P = **0,101 / 0,301 / 0,751** a 0,1 / 0,3 / 0,75 s (Fase 1);
  - el SK tiene **un solo MID** (`SK.MID_M_PaletteTerr4_SC_0`, padre `M_PaletteTerr4_SC`), con `ArmadoT` como parámetro escalar; quieto lee 1,5, igual que el componente;
  - durante el armado el parámetro está en el MID, pero no saqué su valor en esos instantes (leí mal la clave: `parameterValue`). Lo escribe la misma llamada que en reposo, cada cuadro, sin otro escritor en el SK;
  - **conclusión:** el componente entrega ArmadoT al material de la paleta. Si las terrazas se ven al principio, la fórmula `aparece` de `M_PaletteTerr4_SC` no oculta BC/N con ArmadoT bajo (de MAT).
- 18:55 · **"ArmadoT llega en U (0..1)": no es así.** En `BPC_ArmadoV7_SC`, `U` son SEGUNDOS: `ArmTick` hace U += Dt y `ArmFin` termina con U ≥ `ArmarDur`. `ArmadoT` = P = Len·U/`ArmarDur` (segundos de la toma); con `ArmarDur` = Len = 1,5 vale exactamente U.
  - Mi medición: U = ArmadoT = 0,301 en el mismo cuadro.
  - Las de MAT (0,076 / 0,201 / 0,501) son 1/1,5 de los "tiempos" porque se congeló cuando **U ≥ t/1,5**: el supuesto `U = t / ArmarDur` de la herramienta de QA (`objetos_visual*.py`, función `hasta`: `u*dur >= t`). Los instantes reales fueron 0,076 / 0,201 / 0,501 s y el material recibió los segundos correctos.
  - LEEME: sensor, mando, paleta y portal piden `ArmadoT` en segundos; el panel no lo usa. **No hay que cambiar nada en el componente ni agregar una perilla.**
  - Lo que sí hay que corregir: la herramienta de QA (`t = U`, no `U·dur`). Las hojas lado a lado de la paleta y del mando se tomaron en t·2/3: a "0,3" fue en 0,2 s, a "0,75" en 0,5 s. Eso explica también "las teclas llegan +0,25 s tarde".
- 19:00 · Control causal (turno +15): `Test_V7Morph`, dos `BP_PruebaMorphV7_SC` (BeginPlay → `SetMorphTarget` de las 14 `plano_*` al `Peso`, `bRemoveZeroWeight` false), escala 1, en PIE puestos por turno en el mismo punto (55, 0, 80) frente a la cámara (DrawPalette subida a z 2000 solo en PIE). Peso 0 vs Peso 1: **diferencia 0 en todos los píxeles** (media 0, máx 0). Peso releído en las instancias PIE (0 y 1), `bDisableMorphTarget` false, malla `SK_PaletteTerr4_SC`. Conclusión según el criterio del director: los deltas no están en la malla → MEC reimporta la malla desde `import_cm` con morphs (umbral, normales). Reserva: el SK no tiene clase de animación (modo AnimationBlueprint sin clase); si después de reimportar sigue igual, probar con una toma de morphs puesta como control positivo. Capturas: `caps/win/morph_peso0_x2.png`, `morph_peso1_x2.png`, `morph_peso0vs1_lado.png`.
- 19:12 · Control causal sobre la copia fresca de MEC (`_tmp40/SK_PaletteTerr4_SC_Copia`): el BP de prueba hace `SetSkeletalMeshAsset` a la copia en BeginPlay y después las 14 `SetMorphTarget`. Peso 0 vs 1 = 0 píxeles distintos, igual que la original. Dos dudas abiertas: (1) en PIE `skeletalMeshAsset` lee la copia pero `skinnedAsset` sigue leyendo la original, así que no hay prueba de cuál se dibuja (las dos se ven iguales en reposo); (2) el SK no tiene clase de animación. Falta la prueba sin Preview Platform: no hay vía MCP para apagarla y computer-use no resuelve la ventana del editor. Control positivo sugerido: cualquier SK del proyecto con morphs que ya se vea deformar, con el mismo BP.
- 19:28 · Control con positivo: `BP_PruebaMorph2V7_SC` (Lab; `Malla`, `Morph`, `Peso` editables; BeginPlay `SetSkeletalMeshAsset` + `SetMorphTarget`). En PIE, 0 contra 1, misma cámara: variante `_tmp41` `plano_rampa` 0 px; `SK_Contenedor_SC` `cuerpo_0` 0 px y `cuerpo_10` 0 px. El contenedor se dibuja (la malla sí cambia), el morph no → **el instrumento no sirve**: `SetMorphTarget` en un SK sin anim instance (modo AnimationBlueprint sin clase) no llega al render, aquí o en el preview móvil. Los controles de 18:59 y 19:12 NO prueban nada sobre el import. Siguiente instrumento propuesto: la misma BP con `AnimationMode` = AnimationSingleNode y la toma de armado pausada en un instante (como `BPC_ArmadoV7_SC`), o con un AnimBP mínimo; validar primero con el contenedor (su toma `A_..._Armado` a t = 0 contra t = 1,6 s).
- 🪤 Trampa: un control 0/1 sin control positivo dio dos veces "0 píxeles" y apuntó al import. Lo destapó el contenedor.
- 19:50 · Instrumento válido = `SkeletalMeshActor` (sin BP) con `animationMode` AnimationSingleNode y `animationData` {toma, savedPosition, bSavedPlaying false}; se ve también en el editor. Contenedor t 0 contra 1,6: 165.826 px ✔. Mi BP con `SetAnimation`/`SetPosition` en BeginPlay/Tick no animó nada (0 px): causa sin averiguar, quizás porque `skinnedAsset` sigue con la malla del template, de otro esqueleto. Paleta a t 0,1: original = variante (0 px), y las dos con terrazas. Conclusión: el import no es la causa; lo que falta es que a 0,1 la toma deje el plato liso. Sin probar todavía: que en esta vista se dibujen los morphs (el contenedor puede haber cambiado solo por huesos). Próximo control: el contenedor a 0,8 contra 1,6 con los huesos interruptor ya en 1, o una toma solo de morph.
- 20:02 · Los morphs SÍ se dibujan: contenedor 0,8 contra 1,6 = 18.841 px (las gotas nacen por morph). Paleta 0,1 contra 0,6: el relieve a 0,1 es más suave pero hay terrazas. Hipótesis: los deltas `plano_*` del FBX (0,35–0,65 cm) no alcanzan para el plato liso → es tarea de ART. Pendiente que MEC o ART lo midan: la profundidad del relieve contra el delta de cada `plano_*`.
- 20:10 · Preparado sin editor el control de `_tmp43` (`prueba_30cm`), en `ObraV7/src/ani/tk43/`:
  - `a_leer_mcp.py`: qué hay en `_tmp43` (SK, esqueleto, morphs, tomas).
  - `b_bp_mcp.py`: una BP por corrida. Va primero `BP_PruebaMorph4V7_SC` con la malla de `_tmp43` y después `BP_PruebaMorph4CV7_SC` con el contenedor (control positivo). La malla y la toma SingleNode detenida van en la PLANTILLA del componente, para que haya anim instance y no cambie la malla en runtime. EventTick → `SetMorphTarget(Morph, Peso)`.
  - `c_colocar_mcp.py`: 4 instancias (prueba 0/1, contenedor `cuerpo_0` 0/1).
  - `poner_mcp.py`: con PIE, lleva cada rol al encuadre. El plato va de lado a X 120 y Z 50, así la subida de 30 cm se ve vertical.
  - `d_comparar.py`: px y hojas.
  - Orden: leer → BP4 → BP4C → colocar → StartPIE → poner y captura ×4 → comparar → StopPIE.
  - Si `_tmp43` trae una toma con la curva, se suma la vía sin BP (SkeletalMeshActor SingleNode en sus dos instantes, validada en t43).
  - Si la malla de `_tmp43` no usa `SK_PaletteTerr4_SC_Skeleton`, la toma de `b_bp` tiene que ser una de su esqueleto. Si no hay ninguna, no habrá anim instance (vía que ya falló): se avisa antes de construir.
- 20:25 · Diagnóstico de `_tmp43`. Funciona el instrumento con BP: malla y toma SingleNode detenida en la PLANTILLA del componente (no en runtime), más `SetMorphTarget` en el Tick. Control positivo: contenedor `cuerpo_0` 148.224 px. `prueba_30cm`: el plato sube unos 30 cm (25.404 px) y las teclas no se mueven. **UE aplica los morphs de la paleta**: lo que falla es la magnitud o el orden de los `plano_*` (ART). Corrección a la nota de 20:02: vale lo mismo, ahora probado. `skinnedAsset` lee bien cuando la malla va en la plantilla.
- 20:40 · TK-41 (plan B2, domo de la paleta) diseñado sin editor: `turnos/TK-41-ANI-domo-paleta.md`. Fuentes con B2: `armadov7_src.dsl` y `build_armadov7.py`; versiones de antes: `*_preB2.*`. El `out/ani/armadov7_dsl.json` ya es el B2: no reconstruir el componente sin aplicar TK-41 entero. Tag `ArmadoDomo` y perillas `DomoHasta` (0 = sin domo), `bDomoEnDesarme` y `DomoSocket` ("root"). El domo se cuelga del hueso raíz, así hereda la escala de la toma. Un escritor: ArmApply → ArmDomoApply → ArmSKApply. Pendiente: REV (riesgo A), el material de MAT (parámetro `ArmadoT` en s) y el domo de ART.
- 20:50 · REV aprobó TK-41 con 2 notas, incorporadas al ticket y a la fuente. (1) `get_bone_names` en el turno; en el grafo, `DoesSocketExist`: si falla, no hay domo (`DomoHasta` 0) y avisa por log. (2) Solo el tag `ArmadoDomo`; la regresión del mando y el sensor la hace QA después. Espero el paquete de ART y el material de MAT para el turno.
- 21:00 · TK-41 aplicado (ver acta). Trampa: la variable nueva quedó en `None` en las plantillas de componente que ya existían (`DomoSocket`); la puse a mano. La guarda `DoesSocketExist` habría dejado la paleta sin domo, sin romper nada. Falta la hoja de QA.
- 21:10 · TK-41 v2 preparado sin editor (planB v2: cúpula de 0 a 1,1 s, SK visible a la vez). Perilla `bSKConDomo` (false por defecto) en `ArmSKApply`; dueños con `DomoHasta` 1,1, `bSKConDomo` true y la SM `Cupula2`. Scripts en `tk41/v2_*`; fuente v1 en `*_B2v1.*`. Pasa por REV (toca el componente).
- 21:20 · TK-41 v2 aplicado (acta en el ticket). Sigue QA.
- 16:58 · TK-67: Alma en la galería (Driver + piel + `BP_AlmaGaleria_SC` para la voz en loop). Tracker nuevo: `blueprints/BP_AlmaGaleria_SC.md`. Ningún clip con rasgos dura más de 10,4 s; para uno de 15-20 s habría que precalcular sus rasgos (`precalc_voz_v7.py`) y cargarlos en la piel.
- 17:10 · TK-67b: la Alma vieja se ocultaba solo al jugar; en la galería Driver Size 1 + Body.bVisible false + piel size 1,5. Test_V7Objetos estaba sucio al llegar (no era mío): se guardó con mi cambio.
- 17:19 · TK-67c: las motas son de la piel; en la galería eran subpíxel (a 5,4 m) y sin contraste (claras sobre el Hall blanco). Instancia: moteSize 0,015 · alpha 0,7 · cMote (0,42; 0,46; 0,92). Si Beltrán quiere el color de la Obra, hace falta un fondo más oscuro o acercar a Alma.
- 18:30 · TK-67d preparado sin editor (`ObraV7/src/ani/tk67/tk67d_a_bp_mcp.py` y `tk67d_b_instancias_mcp.py`).
  - Alma empieza oculta: Driver con `bStartHidden` true, como en la Obra V7.
  - `AlmaAparece()`: función pública de `BP_AlmaGaleria_SC`. Hace el `Appear` del Driver (1,8 s). La piel lo dibuja como Exhale reverso, la misma entrada que en la Obra. Una segunda llamada no hace nada.
  - La voz arranca cuando `AppearT ≥ 0,999` y pasa `EsperaInicial` (0,5).
  - Perilla `bAparecerAlInicio` (false): si está en true, aparece en el primer Tick, para no pisarse con el `HideNow` del BeginPlay del Driver.
  - Orden del turno: (1) GUARDAR `Test_V7Objetos`, que tiene los mandos que movió Beltrán; (2) cargar `Test_QuestCtrl`; (3) paso A; (4) cargar `Test_V7Objetos`; (5) paso B; (6) PIE: oculta hasta la llamada.
  - Para MEC, desde `BP_GaleriaHall4_SC` al cruzar la puerta: `GetActorOfClass(BP_AlmaGaleria_SC)` → `AlmaAparece`. En DSL: `(Class|BPAlmaGaleriaSC|AlmaAparece (Utilities|GetActorOfClass "/Game/SoulCharger/ObraV7/Blueprints/BP_AlmaGaleria_SC.BP_AlmaGaleria_SC_C"))`; confirmar los ids con `find_node_types`.
- 19:10 · TK-67e preparado (`tk67/tk67e_colgar_mcp.py`): el asa es la PIEL; Driver y voz colgados de ella en el nivel. Nada recoloca al Driver al Play (Appear no teletransporta).
