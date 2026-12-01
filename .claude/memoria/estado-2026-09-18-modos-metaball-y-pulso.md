---
name: estado-2026-09-18-modos-metaball-y-pulso
description: "2026-09-18: 4 modos de deformación del metaball (CURL/SIMETRIC/ROUND/GROUP) + estación 12 nueva BP_PulseField_SC (ondas del latido con gota, dos modos: malla y raymarch) + BPM por OSC enganchado. Todo compilado, guardado y verificado en PIE; SIN visor y SIN commitear"
metadata:
  node_type: memory
  type: project
---

Pedido de Beltrán (2026-09-18, con 3 dibujos): poder **explorar formas** en el metaball para usarlo en Breath/Mind/Heart, y una estación de **ondas que nacen de un latido**.

**Lo que quedó listo para que pruebe:**
- 🟢 **Metaball con `BlobMode` 0-3** (`B - Modo`): 0 CURL = idéntico a antes · 1 SIMETRIC (anillo que se adapta a `BlobCount`, gotas iguales) · 2 ROUND (se abre girando, `Twist`) · 3 GROUP (racimos, `Attract` junta cada gota a SU grupo). Los modos son casi gratis; **lo caro es `BlobCount`** (`Steps × BlobCount`) y él iba a hacer pruebas de optimización.
- 🟢 **Estación 12 `GAL_11_PulseField`** (x=333.604, registrada en el director): anillos gaussianos que salen del centro, `HeightStart`/`HeightEnd` para que la ola crezca o decrezca al alejarse, y una **gota** en el origen.
- 🟢 **Dos modos de gota**: `bRaymarchDrop` ✔ = blob raymarcheado con `smin(esfera, superficie)` (fusión real, como el metaball) · ✘ = esfera de malla + bulto. `bShowDrop` apaga todo.
- 🟢 **BPM**: `bUseBioHub` toma `HeartSmooth` de `BP_BioHub`. Se colocó **`GAL_BioHub` con `bFakeSignal = true`** para probar sin sensor.
- ✅ PIE limpio (0 errores, 0 Accessed None, 0 bucles). ⬜ **Sin visor, sin juicio de aspecto, sin commitear.**

**Why:** tres iteraciones se perdieron porque yo daba por buenas hipótesis razonables sobre lo que se veía. La que costó más: *"no logro separar la gota"* → el componente `Drop` de la instancia tenía **`staticMesh = None`** (gotcha 341) y lo que él ajustaba era otra cosa.

**How to apply:** al retomar, preguntar **qué vio en cada una**. Perillas de primer recurso: metaball → `BlobMode` y `BlobCount` · gota → `bRaymarchDrop` (si el raymarch pesa o se ve mal, el tilde lo devuelve a malla), `DropZ`, `DropReach` · onda → `HeightStart`/`HeightEnd`. Pendiente conocido: **resync de la fase al latido** (`OnBeatPulse` de `BP_Sensor_Soul`). Canónico: `docs/historia/PLAN-MODOS-METABALL-Y-PULSO-2026-09-18.md` + trackers `BP_MetaBlob_SC` y `BP_PulseField_SC`.

Relacionado: [[estado-2026-09-17-galeria-respiracion]] · [[beltran-autora-mirando]] · [[instance-editable-nace-en-cero]]
