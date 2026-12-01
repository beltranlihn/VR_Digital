# BP_AlmaV7_SC — la piel de Alma Lab para la V7 (ObraV7/Blueprints/)

- **Ruta**: `/Game/SoulCharger/ObraV7/Blueprints/BP_AlmaV7_SC` · duplicado podado de [[BP_AlmaLab_SC]] (el original no se tocó).
- **Dueño**: ANI (estudio V7). Diseño y razones: `docs/obra-v7/estudio/notas/ANI.md` §1 · DECISIONES ANI-1 · dudas D30 (1,8 s), D31 (size 0,8).
- **Estado (2026-11-23 06:25)**: 🟢 construido y guardado (TK-06) · 🟢 7 pieles colocadas (TK-07) · 🟢 PIE ensayo `V7_Entering` y obra (Hall, VO_02 la mueve) · ⬜ visor.
- **Fuentes**: `VR_Test/Saved/ClaudeScripts/ObraV7/src/ani/almav7_src.dsl` (solo los grafos nuevos o reescritos) + `build_almav7.py` (reusa el expansor y las variables de `tools/alma_lab/unreal/build_almalab.py`). Salidas en `ObraV7/out/ani/` (`almav7_dsl.json`, `g7_*.dsl`, `almav7_readback.txt`).

## Qué es
Una piel: **no tiene API propia**. Cada instancia tiene un `Driver` (una `BP_Alma_SC` del mismo nivel) que sigue haciendo todo lo de hoy (puntos, tiempos, voces, `OnVOFinished`). La piel copia su lugar, su escala y su **fase**, y se dibuja con el material y las animaciones de Alma Lab. El cuerpo viejo y su aura quedan con `bHiddenInGame`.
- La fase es el `AppearT` del Driver: `xe = 1 − AppearT` con las curvas de salida del laboratorio (la entrada `exhale_rev` es la salida al revés). Sin reloj propio: no puede desfasarse del director.
- No es de la clase `BP_Alma_SC`: los `GetActorOfClass(BP_Alma_SC)` de la obra siguen encontrando solo al Driver.

## Registro de variables (lo nuevo y lo que cambia; el resto, ver [[BP_AlmaLab_SC]])
| Categoría | Variable | Rol |
|---|---|---|
| 0-Driver | `Driver` (BP_Alma_SC, instance-editable) | la Alma que sigue. Sin Driver: la piel queda oculta y lo dice en el log |
| 0-Driver | `V7JumpCm` 30 | un salto de más que esto en un cuadro (o salir de oculta) = teletransporte: reinicia los resortes, sin latigazo |
| Z-Estado | `DrvA` · `bDrvLeave` · `bDrvTravel` | el `AppearT`/`bLeaving`/`bTraveling` del Driver en el cuadro anterior (para los cambios de estado) |
| Z-Estado | `bJump` · `TmpV` | temporales de `V7Read` (guardados en variable por el bind del DSL) |
| Z-Estado | `bVozSuena` | el `VOComp` del Driver suena en este cuadro (lo escribe `V7Voice`/`V7VoiceOn`) |
| 1-Forma | `size` 0,8 | el del laboratorio; escala de mundo = `size × Driver.Size × escala del actor del Driver` |
| 6-Audio | `sfxOut` = `Alma_Out_Exhale_t1` · `sfxInRev` **None** · `sfxMove` **None** | NAR N15: solo suena la salida, nunca sobre una voz. Asignar el clip en la instancia vuelve a encender entrada o viaje |
| 8-Datos | `featSounds` (70) · `featStart` · `featFrames` · `featData` (74.440 floats) | rasgos de las 66 voces de la obra (Hall, Obra, Breath) + 4 SFX. Generados con `ObraV7/src/ani/precalc_voz_v7.py` |
Borradas del duplicado (31): `inDur outDur moveDur inStyle sfxIn sfxInVol vo voVol points pointScales bAnchorToHead bStartPresent bPerfSpeak bPerfMove Task NextTask TaskT PointIdx TmpK TmpN From To S0 S1 bPresent bAnchored bInRev bOutCurve TmpX TmpXe PerfT`.

## Grafos
- EventGraph (del laboratorio, intacto): `BeginPlay → LabBoot` · `Tick → LabTick(min(dt, 0,05))`.
- `LabTick` (reescrito): `V7Follow` → `LabAudio` → `V7Anim` → `LabMotion` → `LabPlace` → `LabPushStatic` → `LabRipples` → `LabRipA`.
- `V7Follow`: Driver válido → `V7HideOld` (cuerpo y aura ocultos) → `V7Voice` → `V7Read`; si no, todo a 0.
- `V7Read`: lugar = `Driver.Body.GetWorldLocation` (en local de la piel), `PScale`, `DrvA`; llama `V7Sfx` y `V7Pop` antes de actualizar los "últimos".
- `V7Voice`/`V7VoiceOn`: componente nuevo y sonando → `VoIdx = FindItem(featSounds, VOComp.Sound)`, `VoT` 0; sin voz → `VoFadeRate` 4. Clip sin rasgos → `ALMA V7 AVISO: voz sin rasgos …`.
- `V7Anim`: `Scale`, `Excite`, `Lift`, `Presence` desde `xe` (constantes de forma copiadas de `LabAnim`).
- `V7Sfx`: entrada / salida / viaje por cambio de estado del Driver, mudos si `bVozSuena`.
- `V7Pop`: `ALMA V7 AVISO: salto de aparicion desde X` si el Driver salta de visible a 0 (un `AppearAt` con Alma todavía saliendo).
- `V7Boot` (al final de `LabBoot`): `AddTickPrerequisiteActor(Driver)`, `Pos`/`Prev` en el Driver, log `ALMA V7: piel lista, sigue a <Driver>`.
- `LabCmdLine` (reescrito): solo `-AlmaHidden`. `UserConstructionScript`: tamaño + `V7EdPlace` (en el editor se dibuja sobre el Driver).
- Intactos del laboratorio: `LabAudio`, `LabClipEnd`, `LabSpawn`, `LabMotion`, `LabPlace`, `LabPushStatic`, `LabRipples`, `LabRipA`, `LabPlaySfx`.
- Borradas (13): `LabAnchor LabAnim LabFinish LabQueued GoAppear GoDisappear GoMove Appear Disappear MoveNext Speak StopVoice LabPerf`.

## Cómo se coloca (TK-07)
Una por cada `BP_Alma_SC` (7 en la V7), en su lugar, `Driver` = esa Alma, tag `TestOnly` si la Alma lo tiene. `AppearTime`/`DisappearTime` de la Alma a 1,8 (D30). Script: `ObraV7/src/ani/almav7_colocar_mcp.py`.

## Trampas de esta construcción
- `AssetTools.read_file` no lee archivos de más de 80 KB: los rasgos (565 KB) se partieron en `out/ani/voz_partes/` y se juntan dentro del script.
- **Cargar 74.440 floats + 70 sonidos con `set_properties` dejó el editor sin responder ~10 min** (un núcleo al 100 %, memoria estable). El MCP corta a los 300 s, pero el script siguió y terminó bien. No reintentar: esperar con `Get-Process UnrealEditor` (`Responding`) y leer el json de resultado que deja el script.
- Ids corregidos contra el editor: `Actor|Tick|AddTickPrerequisiteActor`, `Audio|Components|Audio|IsPlaying`, `Development|SetHiddeninGame` (con `in` minúscula), `Math|Vector|Distance(Vector)`.
- `read_graph_dsl` rotula las llamadas a las funciones del duplicado como `Class|BPAlmaLabSC|LabAudio` y el getter de Alma como `Class|BPCAppearLuzSC|GetAppearT`: es la colisión de nombres; `get_node_infos` confirma llamadas a self y el getter del Driver.
- El `.uasset` pesa 5,7 MB por `featData` (editor); en el APK son ~300 KB de floats.

## Session log
- 2026-11-23 03:58-04:12 (TK-06, ANI): duplicado, 8 variables y 10 funciones, 86/86 ids, 14 grafos escritos, 13 funciones y 31 variables borradas, rasgos cargados (74.440 / 70, dato 100 = 0,1279 igual a la fuente), compila sin errores, guardado.
- 2026-11-23 06:16-06:25 (TK-07, ANI): `V7HideOld` propaga a los hijos (REV A1). 7 pieles colocadas (`AlmaV7_Piel`), Driver 1,8/1,8 (D30). PIE: ensayo y obra OK, 0 `Accessed None`, 0 avisos.
