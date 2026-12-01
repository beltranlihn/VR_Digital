---
name: estado-2026-09-29-recorrido-v4-cortes-negros
description: "Recorrido v4 (commit 915807b): título fijo al frente, cola de encendido, siembra escalonada; quedan tirones de 8-11 cuadros en 1->2, 2->3, 3->4 — seguir midiendo cuando la Quest cargue"
metadata:
  node_type: memory
  type: project
  originSessionId: 4e6c96c4-8fb5-4b5e-a4f1-3786731604db
  modified: 2026-09-29T16:34:23.094Z
---

**Pedido de Beltrán (2026-09-29 mediodía):** "No puede pasar": corte/cuadro negro al cambiar de etapa en el recorrido. Además, títulos fijos al frente en el mundo (como los interactivos), no según hacia dónde mira. Sugerencia suya: que en cada etapa las cosas aparezcan en orden (entorno → Alma → gusano → esferas) y usarlo a favor de la optimización.

**Qué es el "corte negro":** rachas de cuadros sin cuadro nuevo (`Stale2/5/10/max` en la línea `VrApi FPS=` del logcat). Con la cabeza moviéndose, la reproyección muestra bordes negros. Racha ≥5 = visible.

**Hecho en v4 (commit 915807b, instalado en la Quest, APK en Escritorio/"Soul Charger Recorrido APK"):**
- `PlaceTitle`: XY del PlayerStart, Z de la cámara, yaw = StartYaw[k].
- Cola `QueueCell`/`StepQueue` (8 componentes + 1 actor por cuadro) en vez de prender/apagar la celda en un cuadro de 30 ms.
- `BP_Sequencer_SC.SpawnDomeStep`: 4 esferas por cuadro (antes 68 en un cuadro = 105 ms GT). TourSleep limpia ese timer (lo señaló Secuencer).
- `r.TextureStreaming=0` en el `[SystemSettings]` TEMPORAL del empaquetado (bajó 7-9 → 5).

**Resultado medido (v4):** 4→5 = 0 ✅ · 3→4 = 8 (antes 14) · 2→3 = 11 · 1→2 = 8. También tirones dentro de etapa: LOVING ~s55, ATTRACTING ~s40. El CSV mostró CPU plana en algunos → parte es GPU.

**Pruebas de la tarde (15:00-15:25, sin reempaquetar):**
- La variable del BP se cambia en el device con `-ExecCmds="set BP_StageTour_SC_C QBatch N,getall BP_StageTour_SC_C QBatch"` en `UECommandLine.txt`.
- **Racha máxima de cuadros perdidos por transición:**

  | QBatch | 1→2 | 2→3 | 3→4 | Loving ~s40 |
  |---|---|---|---|---|
  | 8 | 8 | 9 | 5-6 | 5 |
  | 2 | 6 | 4 | 5 | 5 |
  | 1 | 7 | 5 | 5 | 6 |

  → **Lotes chicos ayudan (usar 2)**, pero **1→2 queda en 6-7** sea cual sea el lote: es **una pieza pesada puntual** de la celda de Heart, a ~1-2 s de entrar.
- CSV: el GT se clava en 13,9 (pacing); `WorldTickMisc` absorbe la espera. La traza de GPU (`ovrgpuprofiler --trace=2.5` con `-e` antes de lanzar) **no mostró cuadros de GPU largos** en el instante del corte (todos ~12,3 ms) → el tirón no es de GPU.
- ⚠ Si el visor se duerme en la prueba, no hay líneas `VrApi FPS` y la prueba no vale. Hacer `input keyevent KEYCODE_WAKEUP` + `prox_close` antes de cada corrida.
- Device restaurado: `prox_open`, `guardian_pause 0`, sin `UECommandLine.txt`, profiler detallado apagado.

**Siguiente paso:** la Quest se quedó sin batería en plena captura CSV de vuelta completa (`-ExecCmds="csvprofile frames=26000"` en `UECommandLine.txt` del device — **borrarlo** después: `adb shell rm /sdcard/Android/data/com.almadigital.recorrido/files/UnrealGame/VR_Test/UECommandLine.txt`). Repetirla, alinear frames con el fin de captura, y atacar etapa por etapa la coreografía de entrada (≈2 s después de TourWake). No decirle "solucionado" hasta que las 4 transiciones den 0.

Relacionado: [[estado-2026-09-29-noche-recorrido]], [[instrumento-saturado-no-mide-costo]], [[medir-a-la-segunda-hipotesis]].

## v6 (17:15) — LovingCell optimizada por Mind (SimDivider 3, sin commit)
- Transiciones: 1→2 = 7-8 · 2→3 = 5 (antes 9) · 3→4 = 5 (antes 7) · 4→5 = 2. LOVING 72,4 fps promedio.
- Pendiente: 1→2 (xrWaitFrame tras la membrana del latido) y ATTRACTING en el recorrido a 66 fps promedio (mín. 54); solo daba 72.

## v7 (18:33, sesión Drawing) — gatillo del dibujo arreglado, APK instalado
- Causa: `BP_SeqRig_SC.DropInput` (TourSleep de la etapa 4) quita `IMC_Weapon_Right/Left`, que es el IMC del pawn que da `IA_Shoot`. Sonda en PIE: NO/NO → SI/SI. Arreglo en `BP_TBDirector_NC.InstallInput` (tracker BP_TBStroke 5t). Sin commit.
- Empaquetar exige `-unrealexe=".../UnrealEditor-Cmd.exe"`, (la receta de Narrativa lo tiene; faltaba solo en el resumen que me pasó): sin él, falta `VR_TestEditor.target`. Script: scratchpad de la sesión fcd33757 `pack/pack_recorrido.bat`.
- `GRABAR_ALTA_CALIDAD.bat` en la carpeta del escritorio: setprop `debug.oculus.capture.*` + `fullRateCapture`. **Sin probar.**
