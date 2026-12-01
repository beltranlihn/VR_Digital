# TK-52b · INT · banco de medición por capas en Test_V7Mind (MINDPERF)

En el Quest, `Test_V7Mind` va a 3-4/72 fps (Prd 131 ms, ~300 ms de GPU por cuadro) y el runtime XR falla por la lentitud. Antes de optimizar hay que saber qué cuesta. Copia del patrón de `BP_EntPerf_SC` (Entorno Elegante, `-MBPerf`; volcado en `VR_Test/Saved/ClaudeScripts/EntornoElegante/e9/entperf_dump.txt`).

## Plan
- **`BP_MindPerf_SC`** (`ObraV7/Blueprints`), colocado en `Test_V7Mind`.
  - `BeginPlay`: busca `BP_MindClaro_SC` y el fluido; `bPerf` = `ParseParam(GetCommandLine, "MBPerf")` **o** `bForcePerf` (perilla de instancia, false: para el PIE). Sin la bandera no hace nada.
  - `Tick`, solo con `bPerf`: fases de `PhaseDur` 10 s en ciclo. Descarta los primeros `Skip` 2 s de cada fase (la entrada) y al cerrar la fase loguea `MINDPERF fase=<n> <nombre> dt_ms=<promedio> fps=<cuadros/s>`. Al arrancar loguea `MINDPERF config dur=10`.
- **Fases**, cada una contra "todo" (una sola pieza menos; el costo de una pieza es todo − su fase):
  1. `todo`
  2. `sin_ameba`: `Ameba` y `AmebaMotes` ocultos, **y sin el Draw al RT** (perilla `PerfNoAmeba` de `BP_MindClaro_SC`, 9-Medicion; la escribe solo el banco)
  3. `sin_motas_ameba`: solo `AmebaMotes` oculto
  4. `sin_fluido`: el `BP_FluidMedium_SC` oculto
  5. `sin_cielo`: `Sky` oculto
  6. `solo_near`: el claro solo con `Near` (sin el resto de las capas, el cielo, la ameba, sus motas, el Draw ni el fluido)
  7. `nada`: todo oculto y sin el Draw (solo la cámara)
- Visibilidad: `SetVisibility` por **nombre exacto** de componente. No se usa el prefijo de `BP_EntPerf_SC`, porque `Ameba` también agarraría `AmebaMotes`.
- **Ph con fmod (pedido del director, MAT lo verificó):** `PhA..PhD` = fmod(·, 20π) en `MCTick`. `AdvanceCm` y `ShapeClock` no cambian.
- **APK:** variante `v7mind`. En `tools/unreal/instalar_quest.ps1`, el resumen suma `MINDPERF`.
- **Medición:** `tools/metaball_opt/medir_mbperf.sh` adaptado → `tools/unreal/medir_mindperf.sh`. Escribe `-MBPerf` en `UECommandLine.txt`, espera `MINDPERF config`, junta el logcat (VrApi + UE) durante 2 pasadas × 7 fases × 10 s y lo resume. Cuando haya visor; lo empaqueta el director.
- **Verificación en PIE:** con `bForcePerf` true en la instancia salen `MINDPERF config` y `MINDPERF fase=1 todo …`; después vuelve a false y se relee. Sin la bandera: 0 líneas.

## Acta (02:5x, INT)
- **`BP_MindPerf_SC`** (`ObraV7/Blueprints`) está creado, compila y está colocado en `Test_V7Mind` (`BP_MindPerf_SC_C_0` en el origen; el nivel pasa de 15 a **16 actores**).
  - Variables: `Perf`, `ForcePerf` (IE, false), `Phase`, `PhaseT`, `PhaseDur` (IE, 10), `Skip` (IE, 2), `SumDt`, `NFr`, `Mind`, `Fluid`.
  - Grafos: `MPBoot` (`ParseParam(GetCommandLine, "MBPerf")` o `ForcePerf`), `MPTick` (con la guarda `Perf`) → `MPStep`, `MPApply`, `MPSetVis` (nombre exacto), `MPFluid`, `MPLog`/`MPLine`.
- **`BP_MindClaro_SC`:**
  - `Ph` = **fmod(·, 20π)** en `MCTick` (los 4 con `Math|Float|%(Float)`, releído);
  - perilla nueva **`PerfNoAmeba`** (9-Medicion, la escribe solo el banco): `MCAmeba` no hace el Draw al RT si está en true.
  - Los materiales no se tocaron.
- **PIE:**
  - **sin la bandera:** 0 líneas MINDPERF (control negativo);
  - **con `ForcePerf` y fases de 2 s:** `MINDPERF config dur=2.0` y las 7 fases en orden, `MINDPERF fase=1 todo dt_ms=16.67 fps=60.6` … `fase=7 nada`, y vuelve a la 1;
  - durante el PIE se leyó en la fase `sin_cielo` `Sky.bVisible` false y `PerfNoAmeba` false;
  - 0 `Accessed None`. El PIE está topado a 60, así que los números no dicen nada: sirven solo de prueba de vida.
  - Después: `ForcePerf` false, `PhaseDur` 10 y `Skip` 2, releídos; `Test_V7Mind` guardado y limpio.
- **APK:** variante `v7mind` del instalador; su resumen ahora incluye `MINDPERF`.
- **Medición** (cuando haya visor): `bash tools/unreal/medir_mindperf.sh` (2 pasadas × 7 fases × 10 s, `com.almadigital.v7mind`).
  - Escribe `-MBPerf` en `UECommandLine.txt`, junta logcat VrApi + UE, y `tools/unreal/parse_mindperf.py` da por fase el dt/fps del BP, App/GPU%/FPS de VrApi y el **costo por pieza = todo − fase**.
  - El parser está probado con un log de ejemplo.
- ⚠️ **Riesgo:** la fase 1 (`todo`) es la que hoy tira el runtime XR (3-4 fps). Si el visor no pasa de ahí, conviene una perilla de fase inicial por línea de comandos (`-MindPerfStart=N`). No la agregué: queda para pedir.
