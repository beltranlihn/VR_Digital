# Guía de la V6 · qué se cambia dónde y cómo se prueba

> **Esqueleto** (P5, 2026-11-21, pista paralela sin Unreal). Se completa en el cierre (T43) con lo que de verdad quedó construido.
> Lo marcado con ⬜ está por confirmar contra el editor. La guía de la Obra original sigue siendo [`docs/GUIA-DE-DIRECCION.md`](../GUIA-DE-DIRECCION.md): la V6 no la reemplaza.
> Qué tiene que pasar: [`GUION-V6.md`](GUION-V6.md) · cómo está armada: [`PLAN-DESARROLLO-V6.md`](PLAN-DESARROLLO-V6.md) · tiempos: `PARTITURA-V6.md` (se genera en T11).

---

## 1. La V6 en una página

- **Nivel de arranque**: `/Game/SoulCharger/ObraV6/L_SoulCharger_V6` (el persistente). Las **celdas** se cargan de a una, siempre bajo el velo:
  `V6_Hall` · `V6_Entering` · `V6_Recognizing` · `V6_Loving` · `V6_Attracting` · `V6_Surrounding` (en `ObraV6/Maps/`).
- **Las celdas son copias**: de `Test_Hall`, `L_Demo_Breath`, `L_Demo_Heart`, `Test_Mind_Still`, `Test_Attract_ContraluzV4` y `L_InnerCanvas`. Los niveles de origen **no se tocan**; lo que se ajusta para la V6 se ajusta en la copia.
- **El director** es `BP_ObraV6_SC` (reloj y fases 0–18). **El alma del usuario** es un solo actor, `BP_SoulV6_SC`. **El panel de instrucciones** es `BP_InstrPanel_V6_SC` (lo abren los guiones de etapa). **Cada etapa** tiene su guion `BP_Stage<Etapa>_V6_SC`, que es el único que conoce a su mecánica. **Los resultados** son `BP_ResultsV6_SC`.
- Todo vive bajo `/Game/SoulCharger/ObraV6/`. El único asset compartido modificado es `BP_Harp_SC` (función `Release`, T24b; respaldo en `_Deprecated/respaldo-v6-2026-11-21/`).
- Trackers de cada BP: `.claude/skills/unreal-vr/blueprints/BP_*V6*.md`.

## 2. ¿Dónde se cambia cada cosa?

| Pregunta | Dónde |
|---|---|
| **¿Cuándo?** (todo tiempo narrativo: voces, velos, cargas, topes, ayudas) | `ObraV6/Partitura/DA_Partitura_V6` (clase `BP_PartituraV6_SC`). Definición en `tools/unreal/partitura_v6_def.py` → `docs/obra-v6/PARTITURA-V6.md`. **Nunca** un número en un grafo. |
| **¿Dónde?** (Alma, la carga, el título de cada etapa, el asiento) | TargetPoints de cada celda: `v6_start` (asiento), `sc<K>_alma_in`, `sc<K>_alma_side`, `sc<K>_charge`, `sc<K>_title`; en el persistente `V6LeadTP`, `V6SketchTP`, `V6SoulRestTP`; en `V6_Surrounding`, `v6_sketch_home`. |
| **¿Cómo se ve y se siente una mecánica?** | Sus perillas, en la instancia de su celda (`V6_*`), como en la Obra ([`docs/PERILLAS.md`](../PERILLAS.md)). Los tiempos internos de las mecánicas (fases del pacer, `ApproachTime`, coda del hang) siguen siendo perillas de instancia. |
| **¿Color del velo de cada etapa?** | `VeilTop[6]` / `VeilHor[6]` de la instancia de `BP_ObraV6_SC` (índice 5 = final). Color de cada carga: `StageColor[5]`. |
| **¿Qué dice Alma?** | Bienvenida, cierre e invitación: `VoWelcome[5]`, `VoClose[5]`, `VoInvite[4]` del director. Voces de instrucción e intermedias: variables del guion de cada etapa. Archivos en `Recursos/Audio/V6/VO/` (lista en el guion §12). |
| **¿Qué dice el panel?** | Atlas `T_V6Texts` generado por `tools/obra_v6/gen_texts_v6.py` (claves en `texts_rects_v6.json`). Para cambiar un texto: editar la lista `TEXTS`, regenerar, verificar con `tools/obra_v6/verificar_texts_v6.py` y reimportar la textura. |
| **¿Aspecto del alma y de Alma?** | Perillas `Look*` y `Halo*` de `BP_SoulV6_SC`; Alma por parámetros desde `AlmaTick` (`M_Alma` no se edita). |
| **¿Volúmenes?** | `VoiceVol` y `SfxVol` del director (de partida 1 y 0,6). |
| **¿Resolución por tramo?** | `RenderPct[7]` del director (se aplica con el velo pleno). |

## 3. El contrato de etapa

El director **pide**, el guion **cumple**; el guion nunca llama al director (PLAN §1.4):
`StagePrepare(bRight, bAuto)` · `StageIntro()` → `bInstrReady` · `StageBegin()` · `StageRequestEnd()` (a `Etapa_Tope[K]`) → `bStageDone` · `StageOutro()` (deja los `Res*` para resultados).

## 4. Cómo probar

### 4.1 En el editor (PIE)
- **Una etapa sola**: en la instancia de `BP_ObraV6_SC` de `L_SoulCharger_V6`, `DebugStage`:
  - `−1` = la obra entera (normal);
  - `0`–`4` = arranca en esa etapa (Entering, Recognizing, Loving, Attracting, Surrounding);
  - `5` = la carga final y el viaje;
  - `6` = los resultados.
- **`Speed`**: acelera el reloj del director (las mecánicas siguen en tiempo real).
- **`bAuto`**: simula al usuario (zona del sensor forzada, notas automáticas, foco intermitente, trazo sintético); lo pasa a los guiones de etapa.
- ⬜ Cada celda abierta sola (sin el persistente): por confirmar si su guion corre con un ensayo propio, como `BP_StageRunner_SC` en la Obra.

### 4.2 Sin editor: línea de comandos
El director lee, además de las variables de la instancia:
- `-V6Start=N` (igual que `DebugStage`);
- `-V6Speed=N` (igual que `Speed`);
- `-V6Auto` (igual que `bAuto`);
- `-V6Smoke` (opcional: aviso de prueba de humo).
En el visor, la línea va en `UECommandLine.txt` (un build Development la reemplaza por la del archivo); `tools/obra_v6/medir_v6.sh` la escribe y la borra al terminar.

### 4.3 Prueba de humo
```
python tools/unreal/smoke_obra_v6.py                 # la V6 entera, Speed 4 (≈ 30 min de tope)
python tools/unreal/smoke_obra_v6.py --start 5       # solo el final
python tools/unreal/smoke_obra_v6.py --log <ruta>    # analizar un log ya escrito
```
Lanza `L_SoulCharger_V6` con `-game -nohmd -V6Auto -V6Smoke -V6Speed=4` y exige, en orden:
- `V6 FASE <n> K=<K>`: 0, 1; para K = 0…3, de 2 a 9; para K = 4, de 2 a 7 y de 10 a 18;
- `V6 CELL <nombre>` de las seis celdas;
- `V6 END`;
- cero errores de Blueprint.

Reporte en `VR_Test/Saved/Smoke/smoke_v6_<fecha>.json`. **La prueba de humo de la Obra original** (`python tools/unreal/smoke_obra.py`) tiene que seguir en OK: la V6 no puede romperla.

### 4.4 En el visor
```
python tools/unreal/empaquetar_obra.py --variante v6 --en-seco   # revisar mapas y cambios temporales al ini
python tools/unreal/empaquetar_obra.py --variante v6             # ≈ 15–20 min, Development
powershell -File tools/unreal/instalar_quest.ps1 -Variante v6    # app aparte: com.almadigital.soulchargerv6
bash tools/obra_v6/medir_v6.sh 2                                 # dos pasadas con -V6Auto, tabla por tramo
```
- `instalar_quest.ps1 -Variante v6` y `medir_v6.sh` **no lanzan nada** si hay una app en primer plano que no sea del sistema (alguien está usando el visor).
- `medir_v6.sh` reparte cada línea de VrApi en el tramo de la última marca `V6 FASE`:
  - por tramo da fps promedio y mínimo, `App=` en ms y cuadros `Stale`;
  - toma `meminfo` en Attracting y en resultados, y capturas en la primera pasada;
  - salida en `VR_Test/Saved/ClaudeScripts/ObraV6/out/` y `caps/`.
- Objetivo por tramo (PLAN §5.1): **≥ 71 fps** promedio y **`App=` ≤ 11,5 ms**. Solo con el velo pleno se permiten cuadros repetidos.

## 5. Checklist de build (antes de cada APK de la V6)

En la instancia de `BP_ObraV6_SC` (`L_SoulCharger_V6`):
- [ ] `DebugStage` **−1** · `Speed` **1** · `bAuto` **false**.
- [ ] En cada celda, los guiones de etapa con `bAuto` **false**, y ningún flag de prueba encendido en las mecánicas:
  - `bDebugNotes` del `BP_AttractWorld_SC`;
  - `DbgDrawSynth` del dibujo.
  ⬜ La lista exacta se completa al construir.
- [ ] `Save All` y prueba de humo V6 **OK** con el estado guardado; prueba de humo de la Obra **OK**.
- [ ] `git diff VR_Test/Config/DefaultEngine.ini` sin cambios inesperados; `python tools/unreal/ini_respaldo.py` (el empaquetador cambia el ini solo mientras cocina y lo restaura).
- [ ] `--en-seco` revisado: los 7 mapas y `GameDefaultMap = L_SoulCharger_V6`.
- [ ] En el visor: que no quede `UECommandLine.txt` con `-V6Auto` (`medir_v6.sh` lo borra al terminar; si se cortó, borrarlo a mano en `/sdcard/Android/data/com.almadigital.soulchargerv6/files/UnrealGame/VR_Test/`).
- [ ] ⬜ Una línea `V6 CONFIG: ...` al arrancar, con el estado de las perillas de prueba (como `OBRA CONFIG` en la Obra), para mirarla primero en el logcat.

## 6. Herramientas de la V6

| Archivo | Qué hace |
|---|---|
| `tools/obra_v6/gen_texts_v6.py` | atlas del panel `T_V6Texts.png` + `texts_rects_v6.json` + `texts_meta_v6.json` (alto del plano por clave); respaldo de resultados `T_V6TextsRes.png` |
| `tools/obra_v6/verificar_texts_v6.py` | cada clave con su rectángulo, sin celdas pisadas ni texto cortado |
| `tools/obra_v6/gen_torso_v6.py` | figura `T_V6Instr_Torso.png` + `torso_anclas_v6.json` (abdomen, corazón) |
| `tools/obra_v6/medir_v6.sh` | medición en el visor por tramo |
| `tools/unreal/smoke_obra_v6.py` | prueba de humo de la V6 |
| `tools/unreal/empaquetar_obra.py --variante v6` | APK `com.almadigital.soulchargerv6`, carpeta `Android_ObraV6` |
| `tools/unreal/instalar_quest.ps1 -Variante v6` | instala y espera `V6 FASE 1` |
| `tools/unreal/partitura_v6_def.py` | la Partitura V6 (90 filas, con `Alma_AlLadoDur`) → `gen_partitura_v6_doc.py` regenera `PARTITURA-V6.md` |

## 7. Qué mirar en el visor (la pasada de Beltrán, 2026-11-21)

Todo esto se probó en el editor y en `-game` sin visor (humo OK, 0 errores de Blueprint). Lo que solo se decide con las gafas puestas:

| Dónde | Qué mirar | Perilla |
|---|---|---|
| Hall | elegir la mano tocando la luz; el alma nace y va al HUD | `BP_StageHall_V6_SC` en `V6_Hall` |
| Entering / Recognizing | que el torso de las maquetas 3 y 4 se lea; en Recognizing la instrucción espera 3 pulsos reales (si no llegan, cierra por `Instr_Tope` a los 40 s) | `Instr_Tope` en la Partitura |
| Recognizing / Attracting | silencios largos en la práctica (36 y 54 s; 62 s antes de `V6_45`): ¿son el tiempo de escuchar o sobran? | `Etapa_Tope`, filas de la etapa en la Partitura |
| Loving | la mirada real: cono de foco, cuánto tarda en encenderse, el punto guía al distraerse | instancia de `BP_LovingFocus_V6_SC` en `V6_Loving` (`FocusHold`, cono) |
| Attracting | 3 notas reales cierran la instrucción; la salida del hang (`Release`) y la vuelta de las manos | `BP_StageAttracting_V6_SC` |
| Final | el alma arriba en la carga final (en el editor la cámara no mira hacia arriba); el cometa sobre el negro | `BP_SoulV6_SC`, fila `Carga_Dur` |
| Resultados | distancias y tamaños; la frase grande al apuntar; el dibujo chico (solo aparece si se dibujó) | `BP_ResultsV6_SC` en `L_SoulCharger_V6` |
| Aspecto | alma y halo menos saturados, protoamebas menos neón, Alma más suave: son valores de partida (capturas `caps/T30_*`) | `Look*`, `Halo*`; instancias de las amebas |
| Sonido | los efectos nuevos no existen todavía (falta el permiso `sound_generation` de ElevenLabs): suenan mudos | `python tools/obra_v6/gen_sfx_v6.py` y T31 |

En las capturas del editor aparece una barra curva y unos arcos a la izquierda: es el mando-sensor pegado a la cámara (sin visor no hay manos rastreadas). En las gafas va en la mano.
