---
name: estado-2026-09-17-galeria-respiracion
description: "Respiración portable (BP_BreathManager_SC + MPC_Breath) en la galería /Game/TestMeshes. Pasadas 1-4 commiteadas (33c37f5, f31c2a3). 5ª pasada del 2026-09-18 (puntos más exagerados, apertura+brillo del eclipse, brillo+radio del metaball) construida y guardada, SIN commitear y SIN visor"
metadata:
  node_type: memory
  type: project
  originSessionId: 9c82fd32-65f8-46fa-aaef-4e7782aa0437
  modified: 2026-09-18T14:53:05.680Z
---

Pedido de Beltrán (2026-09-17): respiración portable (umbral + háptica) controlando parámetros por estación en `/Game/TestMeshes`.

**Estado al cierre del 2026-09-18:**
- ✅ Pasadas 1-4 **commiteadas y pusheadas** (`33c37f5` = v1, `f31c2a3` = 2ª a 4ª). La 4ª trajo la **ganancia automática por usuario** (`AmpEMA` 8 s, `HorizTau 8`, `SmoothFreq 4`).
- 🟡 **5ª pasada (2026-09-18): construida, compilada y GUARDADA en disco, sin commitear y sin visor.**
  - Estaciones **04 y 05** (VoidField, 5 instancias): `BreathSizeIn` 0,6 → **1,5** (cascarón ×2,5).
  - Estación **06 (eclipse)**: mapeos NUEVOS de **apertura de cono** y **brillo de esfera**. La apertura va por CPU (`ConeSpreadNow` + función `StepAperture` + **Tick reordenado a `StepBreath → StepSweep`**) porque `AimCone` calcula la tangencia con el spread. El brillo va en `M_ShadowSphere_SC` para que se vea con `PreviewBreath`.
  - Estación **07 (metaball)**: `Custom` nuevos sobre `Brightness` y `BlobRadius`; inhalar apaga y achica.
- 🟡 **6ª pasada (2026-09-18): la LEY de las velocidades.** Probando en visor, los túneles llegaban a la velocidad rápida **recién al final de la exhalación**. La causa estaba en el manager: `FlowOut = ∫neg(S)dt` y al empezar a exhalar `S` todavía está arriba. **Ninguna `f(S)` sin memoria lo arregla** (gotcha 339) → función `StepFlows` con seguimiento de pico/valle que integra el PROGRESO de cada media onda. Medido en PIE: a mitad de exhalación pasó de 0 a 0,26. Afecta solo a velocidades/giros (túneles y VoidField), no a las posiciones. Y GAL_10 quedó sin giro por pedido.
- 🔴 **El 2026-09-18 el editor crasheó 3 veces por un bucle infinito que introduje** reordenando el Tick del eclipse: los pines de exec de ENTRADA son multi-conexión (gotcha 338). Arreglado y verificado corriendo PIE desde el MCP.
- ⬜ **Falta el visor de la 4ª, la 5ª y la 6ª.** El eclipse además solo responde en Play (apertura y largo son CPU, no se previsualizan con el slider).

**Why:** las decisiones de cuánto exagerar son de Beltrán, y la única forma de cerrarlas es que las mire. Lo que quedó sin verificar está marcado en cada tracker.

**How to apply:** al retomar, preguntar **qué vio** y con cuál de las tres no está conforme. Perillas de primer recurso: puntos → `BreathSizeIn`; eclipse → `BreathApertureIn` (también es la que baja el fill-rate si se cae de 72 fps) y `BreathBrightOut`; metaball → `BreathRadiusIn`. Si el problema es la señal y no la estación, es `SignedGain`/`SmoothFreq` del manager. Canónico: `docs/historia/PLAN-GALERIA-RESPIRACION-2026-09-17.md` + los trackers de `BP_VoidField_SC`, `BP_ShadowStudy_SC`, `BP_MetaBlob_SC`, `BP_BreathManager_SC`.

Relacionado: [[calibracion-analisis-hallazgos]] · [[debugging-instrumento-sin-validar]] · [[mecanicas-exportables-mandato]] · [[iterar-en-vivo-con-beltran-en-visor]] · [[beltran-autora-mirando]]
