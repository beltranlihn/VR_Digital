---
name: estado-2026-08-27-cierre-f1-f5
description: El cierre de la obra (plan PLAN-CIERRE-2026-08-27) quedó con F1 a F6 construidas y verificadas en PIE el 2026-08-27; falta la pasada de gafas y NADA está commiteado
metadata: 
  node_type: memory
  type: project
  originSessionId: e0fc0511-e131-4efb-9d9b-35010bbc1dc3
  modified: 2026-08-27T15:57:10.635Z
---

**2026-08-27 (segunda mitad del día):** se ejecutó entero `docs/historia/PLAN-CIERRE-2026-08-27.md`, **F1 → F6**, todo verificado por log en PIE y **cero `Accessed None`**. El final de la obra corre punta a punta por autotest: retrato → gesto al corazón → guardar → constelación de 19 + la propia → recorrer vecinos → VO 33 → `FIN del guion`.

Lo nuevo en disco: `SG_Portrait_SC`, `BP_SoulArchive_SC`, `BP_Portrait_SC`+`WBP_Portrait_SC`, `BP_Constellation_SC`, 20 `TP_const_00..19` en `L_SoulCharger`, y `RunEnding` del director pasó de 6 a **13 pasos**.

**Why:** el detalle técnico completo YA ES CANÓNICO EN EL REPO (trackers `BP_SoulArchive_SC.md`, `BP_Portrait_SC.md`, `BP_Constellation_SC.md`, secciones nuevas en `BP_ProtoSoul_SC`/`BP_Sensor_Soul`/`BP_DrawCanvas`/`BP_Director_Story`, y `gotchas.md` §242-250). Esto es solo el puntero de estado.

**🔄 Cambio de arquitectura pedido por Beltrán mirando el PIE (mismo día):** la tarjeta de resultados **vive dentro de `BP_ProtoSoul_SC`** — cada ameba tiene la suya y viaja con ella — en vez de un atril compartido al que todas se acercaban. Sólo la enfocada instancia el widget, así hay **un solo render target**. Él dio el criterio; yo aporté el límite (esconder un WidgetComponent NO libera su render target) y los dos números que estaban mal: el usuario está en **X=7151,7** (yo había supuesto 7500) y la escala se aplicaba **dos veces**.

**Why (además):** trabajó desde el teléfono y pidió **fotos** del PIE. La receta quedó en `gotchas.md` (§"Sacar capturas"): `CaptureEditorImage` + `write_file` a un `.txt` con base64 + decode local. `CaptureViewport` NO sirve, captura el mundo del editor.

**🔴 Lo más caro del día:** `bStartAsleep` del CDO dejaba las 20 estrellas en **escala 0** y el log decía `estrellas = 20` en tres corridas seguidas. Si el resultado es que algo SE VEA, la aserción tiene que medir el **tamaño**, no la cantidad. Ver [[verificar-estado-estable-no-spawn]].

**🤖 Campaña de pasadas con el robot (misma noche):** 4 pasadas completas. Cazaron **dos bugs que sólo aparecen con datos reales** (las verificaciones anteriores usaban ficción): el **dibujo del usuario no se guardaba** (el canvas ya no existe en el paso 8 → ahora se captura en `DrawFinish` y vive en `Sensor.SignCSV`) y los **anillos se guardaban en 0** (`DrawRing` nunca tocaba `RingsShown`, sólo lo hacía el camino de teclas de debug; y `TakeSoul` dependía de `PickRef`, que llega en None). Última entrada verificada: `stamp 29 | anillos 5 | calma 1052 | ritmo 899 | dibujo 6129`, y los stamps 25→29 prueban que **el SaveGame acumula**.

🔴 **El robot NO puede correr la obra entera en V2**: `RunAuto` está atado a `BP_StageDirector`, el director del esqueleto viejo. Sólo la rutina 3 (dibujar en Surrounding) funciona, y cierra la etapa en 29 s por interacción. Entering, Recognizing y Attracting siguen cerrando por cortafuego. Construir esas rutinas es el próximo paso si se quiere una pasada sin cortafuegos.

**How to apply:**
- ✅ Commiteado y pusheado (`d0547c5` el cierre F1-F6, y un segundo commit con los arreglos de la campaña de pasadas). ⚠ GitHub avisó que `EasyFog/Demo/Meshes/SM_demoMountain.uasset` pesa **78 MB** — la nota de "ningún archivo >50MB, sin LFS" ya no vale.
- ✅ `StepTimes` de vuelta en los valores de obra `[0,90,240,0,300,300]`.
- 🔴 **Insumos suyos pendientes**: `TP_signature_spot` (durante la exploración lo mueve `PlaceSign` en runtime, pero su posición autorada manda en el momento del retrato propio), la posición/escala de los 20 puntos de la constelación, y la diagramación fina del panel del retrato en el Designer.
- **F6 cerrada** salvo la pasada de gafas y la medición en APK. El crossfade se resolvió como continuidad de compás (`SwapMelody`). Lo que queda está listado en la **§9 del plan**; lo más vivo: las esferas de la melodía siguen naciendo en el atril viejo (lo único del conjunto que no viaja con la estrella).
- `DebugStartRoom` quedó en **5** y `bAutoTest` en false — ver [[no-tocar-flags-debug-del-director]].

Relacionado: [[estado-2026-08-27-surrounding-afinada]] · [[soulcharger-version-limpia-v2]] · [[instance-editable-nace-en-cero]]
