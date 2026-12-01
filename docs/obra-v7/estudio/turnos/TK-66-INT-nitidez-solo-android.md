# TK-66 · INT · BP_NitidezXR_SC solo actúa en Android (crash en VR Preview)

- **Turno:** 15:46–15:47. Causa (log del crash, director): `HMDRenderTarget` 150 con la sesión XR de Link en marcha → "Resizing VR buffer to 5232 by 2880" → `EXCEPTION_ACCESS_VIOLATION`. Además, `xr.OpenXRFBFoveation*` son de solo lectura en el PC.
- **Arreglo** (`BP_NitidezXR_SC`, guardado; grafos cambiados con `Test_QuestCtrl` abierto; fuentes en `src/tk66/dsl/`):
  - `NxAplicar`: si `GetPlatformName` == "Android", hace lo de siempre (los 4 comandos + `NxLeer`). Si no, **ningún comando**, y una sola línea `NITIDEZ: omitido (plataforma <X>)`.
  - `NxBoot`: los timers de reaplicación (0,5 s / 2 s / `max(Reaplicar, 2,5)` s) solo se ponen en Android.
  - Recorrí los grafos: los únicos `ExecuteConsoleCommand` están en `NxAplicar`, detrás de la condición. `NxT1..3` solo llegan por los timers.
  - El APK queda igual: 150 en la galería (`Test_V7Objetos`) y 100 en Mind, con los valores de cada instancia sin tocar.
- **PIE corto, no VR** (`Test_V7Objetos`, 27 actores, limpio): en el log aparece `NITIDEZ: omitido (plataforma Windows)`. **Ningún** "Resizing VR buffer", ningún "read only", ningún comando de resolución, 0 `Accessed None`.
- El PIE recompiló el BP antes de jugar y lo dejó sucio: lo guardé otra vez (solo el BP).
- **No probado:** el VR Preview con Link (lo hace Beltrán) ni el APK (que la condición dé "Android" en el Quest). La línea `NITIDEZ: HMDRenderTarget=…` del logcat lo confirma.
