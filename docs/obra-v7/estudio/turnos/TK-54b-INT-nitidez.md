# TK-54b · INT · nitidez en el Quest sin tocar ningún .ini (galería y Mind)

Beltrán: la galería se ve poco nítida en los bordes, y las juntas finas del Hall3 se ven pixeladas y "geométricas" desde los 2 m.

Medido en el log del visor:
- `xr.SecondaryScreenPercentage.HMDRenderTarget` = 125 y `r.MSAACount` = 4.
- El perfil del Quest 3 sube **`xr.VRS.DynamicFoveation` de 0 a 1**: foveación dinámica. Gotchas de `lighting-quest`/`gotchas` l.432: en 1, el runtime sube solo el nivel de foveación cuando la GPU se aprieta, y la periferia pierde resolución de forma intermitente.
- La galería va a 72/72 con la GPU en nivel 2 de 4: sobra GPU.

`DefaultEngine.ini` y `AndroidEngine.ini` están prohibidos, así que todo va por comandos de consola desde un actor del nivel.

## Diseño
- **`BP_NitidezXR_SC`** (`ObraV7/Blueprints`, Actor, una sola responsabilidad). Se coloca en `Test_V7Objetos` y en `Test_V7Mind`.
- **Perillas** (instance editable, categoría `1-Nitidez`):
  - `ResolucionPct` (float): 150 en la galería y 125 en Mind.
  - `FoveacionOff` (bool, true): manda `xr.VRS.DynamicFoveation 0`, `xr.OpenXRFBFoveationLevel 0` y además `xr.OpenXRFBFoveationDynamic 0`. Este último es el cvar del gotcha l.432; es inofensivo si ya está en 0.
  - `Reaplicar` (float, 5 s).
- **`BeginPlay` → `NxAplicar`:** `ExecuteConsoleCommand` con los 3-4 comandos, construidos con el valor de la perilla.
  - Se **reaplica a los 0,5 s, a los 2 s y a los `Reaplicar` s**, con timer: la gotcha 445 dice que `BP_VRPawn_SC` (Core, no se toca) ejecuta `xr.SecondaryScreenPercentage.HMDRenderTarget 100` en su BeginPlay y pisa lo anterior. El orden de los BeginPlay no está garantizado, así que la última escritura tiene que ser la nuestra.
  - Después de cada aplicación **relee** los cvars (`Development|GetConsoleVariableIntValue`/`FloatValue`; el lector de int ya se usó en TK-51d) y loguea `NITIDEZ: HMDRenderTarget=<v> DynamicFoveation=<v> FBFoveationLevel=<v> FBFoveationDynamic=<v> (t=<s>)`. Así el logcat del visor dice el valor **efectivo**, no el pedido (memoria "declarado ≠ aplicado").
- **Sin texto en el visor y sin tick.**

## Riesgos
- **Mind:** va a 72 con la GPU en nivel 4, sin margen. Apagar la foveación le suma costo de píxel.
  - La resolución queda en 125 (lo que ya tiene); la foveación, apagada, como pidió el director.
  - Si en el visor baja de 72, se pone `FoveacionOff` en false **solo en `Test_V7Mind`**, desde la instancia y sin recompilar. El banco MINDPERF (TK-52b/53d) lo muestra.
- **Galería a 150:** ×1,44 de píxeles contra 125. Tiene margen (nivel 2/4), pero hay que confirmarlo en el visor con OVR Metrics o el logcat VrApi (FPS, GPU%, nivel). Si no llega, se baja la perilla a 135 o 140.
- **Puede que el runtime de OpenXR lea la foveación solo al crear la sesión** y no en caliente. El logcat lo dice: los cvars quedan en 0, pero hay que ver si las juntas siguen igual. Si no cambia nada, el arreglo es en el ini y eso le toca al director o a Beltrán.

## Plan de turno (reglas del crash; un asset por script; return plano; idempotente)
1. Crear `BP_NitidezXR_SC`, solo (`Test_QuestCtrl` abierto).
2. Variables y defaults; grafos `NxAplicar`, `NxLeer` y el BeginPlay con los timers (`Utilities|Time|SetTimerbyFunctionName` o `Delay` en el EventGraph). Compilar y guardar.
3. `Test_V7Objetos`: `is_dirty` antes (si está sucio, no se toca y aviso). Colocar con `ResolucionPct` 150, guardar y releer.
4. `Test_V7Mind`: colocar con `ResolucionPct` 125, guardar y releer.
5. PIE corto en cada uno: las 4 líneas `NITIDEZ:` con los valores efectivos. En PC el HMD no existe, así que puede que solo se lean los cvars, y eso alcanza como prueba de vida. La prueba real es el logcat del visor, cuando el director empaquete.
6. Acta, línea en TURNO y tracker.

## Acta (09:35, INT)
- **`BP_NitidezXR_SC`** (`ObraV7/Blueprints`) compila y está guardado.
  - Perillas, categoría 1-Nitidez: `ResolucionPct` (150), `FoveacionOff` (true), `Reaplicar` (5).
  - `BeginPlay` → `NxBoot`: aplica enseguida y deja timers a 0,5 s (`NxT1`), 2 s (`NxT2`) y `Reaplicar` s (`NxT3`). Cada uno llama `NxAplicar`, que ejecuta los comandos y después `NxLeer`, que relee los 4 cvars y escribe la línea `NITIDEZ:` en el log.
- **`Test_V7Objetos`:** 26 → **27** actores (+ `BP_NitidezXR_SC_C_0` con `ResolucionPct` **150**). Guardado y limpio; no se tocó lo de MEC.
- **`Test_V7Mind`:** 16 → **17** actores (+ `BP_NitidezXR_SC_C_0` con **125**). Guardado y limpio.
- **PIE, cuatro líneas en cada nivel:**
  - en `Test_V7Objetos`, `NITIDEZ: HMDRenderTarget=150.0 DynamicFoveation=0 FBFoveationLevel=0 FBFoveationDynamic=0`, en t = 0 / 0,52 / 2,02 / 5,02;
  - en `Test_V7Mind`, lo mismo con 125.
  - 0 errores.
  - En PC no hay HMD, así que esto solo prueba que los cvars quedan aplicados. Lo que el visor toma de verdad lo dice su logcat (la línea `NITIDEZ` con t ≥ 2 viene después del BeginPlay del pawn, gotcha 445).
- **Pendiente (visor):** confirmar 72 fps en la galería a 150 y en Mind con la foveación apagada (MINDPERF), y que las juntas del Hall3 mejoren.
- **TK-54d (09:44):** visor: Mind con la foveación apagada bajó a 64-65/72. En la instancia de `Test_V7Mind`, `FoveacionOff` pasa a **false** (releído, guardado): Mind vuelve a la foveación del perfil y la resolución sigue en 125. La galería sigue en 150 con la foveación apagada.
- **TK-54e (09:51):** visor: Mind seguía a 64/72 con la foveación del perfil. La causa era la resolución: el APK que iba a 72 tenía 100 (el pawn la bajaba, gotcha 445), y este actor la dejaba en 125. En `Test_V7Mind`, `ResolucionPct` pasa a **100** (releído, guardado) y `FoveacionOff` queda en false. La galería sigue en 150 con la foveación apagada (72/72, más nítida).
