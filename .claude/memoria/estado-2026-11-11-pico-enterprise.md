---
name: estado-2026-11-11-pico-enterprise
description: "2026-11-11: la demo bilingüe corre en un Pico 4 Enterprise, pero trabada (55-75 fps sobre 90). Diagnóstico listo, nada aplicado. Draw para Pico se diseña a 90 Hz y sin C++"
metadata:
  node_type: memory
  type: project
  originSessionId: 19632669-b127-498d-90fd-5311c999f42d
  modified: 2026-11-11T18:05:10.641Z
---

**2026-11-11.** Beltrán conectó un Pico 4 Enterprise. Instalé el APK bilingüe (`Saved/Packaged/Android_DemoBi/VR_Test-arm64.apk`, paquete `com.almadigital.soulchargerdemobi`). Funciona sin cambios con el OpenXR de Unreal y el plugin de mandos PICO del motor (XR_BD_controller_interaction).

Beltrán: *"funcionó en general todo bien, más laggeado"*. Lo medí con las líneas `PxrMetric` del logcat:

| Momento | FPS | GPU por cuadro |
|---|---|---|
| Menú | 75 de 90 (mínimo 57) | 13,0 ms |
| Final de Draw | 55 de 90 (caídas a 16) | 13,8 ms (picos de 20) |

Breath y Heart quedaron sin medir: el aviso del seguimiento de ojos llenó el registro.

**Causas**
- El Pico corre a **90 Hz**, o sea 11,1 ms por cuadro. La demo está hecha para 72 Hz (13,9 ms).
- La GPU va lenta, entre 456 y 599 MHz.
- La resolución quedó alta: el menú al 120 % y Draw al 115 %, valores del Quest.
- AppSW está apagado.

**Restricción de Beltrán:** va a hacer una app de Draw paralela que solo corre en Pico. Los visores son de una empresa local, así que no se pueden pasar a 72 Hz. Hay que diseñar para 90 Hz.

**Lo que propuse (nada aplicado; Beltrán pidió "todavía no toquemos Unreal")**
1. Resolución al 100 %, sin recompilar: `-DemoRenderPct=100` por `UECommandLine.txt` (`tools/demo/quest_ip_espejo.ps1 -Paquete`). Son 24-31 % menos píxeles. Se prueba primero, recorriendo Draw y leyendo los fps.
2. Si no alcanza: interpolación de cuadros. En UE 5.8 es `xr.OpenXRFrameSynthesis`, y el Pico la soporta. Requiere recompilar.
3. Una variante `pico` en `empaquetar_obra.py`: reescribe el DefaultEngine.ini mientras cocina, como las otras variantes. Así el APK de Quest no se entera.
4. Plugin oficial **PICO OpenXR** (Fab), solo si hace falta fijar 72/90 Hz desde la app (`XR_FB_display_refresh_rate`), subir la GPU o usar foveado. Se usa desde Blueprints, pero se compila, así que exige las herramientas C++ de Visual Studio. Algunas funciones piden el motor de PICO. Habría que activarlo solo al cocinar la variante Pico.
   - El OpenXR de UE 5.8 no tiene cómo pedir la frecuencia.

**Pico no requiere C++:** el proyecto, que es solo Blueprints, ya corre ahí.

**Why:** Draw-Pico es una app propia, para visores que no son de Beltrán. El presupuesto es 11,1 ms, no 13,9.
**How to apply:**
- Al retomar Pico, empezar por la prueba de resolución al 100 % en el visor y medir con `PxrMetric`.
- No pedirle a Beltrán que cambie los visores a 72 Hz.

## Plugin PICO OpenXR 1.6.1 instalado (11-11 18:25, por Beltrán)
**Canónico en el repo: `docs/PICO-EMPAQUETADO.md`** (+ aviso en CLAUDE.md §7). Beltrán: "déjalo documentado para ajustar después"; primero se construye la experiencia.
Está en `VR_Test/Plugins/Marketplace/PICOOpenXR` (UE 5.8, ~1 GB; los Binaries/PDB los ignora git). Es plugin de proyecto, así que **queda activo en todos los builds, también en el de Quest**.
- **Cada vez que arranca el editor, reescribe el `DefaultEngine.ini` compartido** (`PICOOpenXRRuntimeSettings.cpp` PostInitProperties + `PICOOpenXREditor.cpp` StartupModule). Borró todos los comentarios y agregó `r.AllowOcclusionQueries=False`, `bIsFBFoveationEnabled=True` (el que se había mudado a AndroidEngine.ini por los crashes de Link), `pvr.app.type=vr` y sus secciones. HEAD está limpio: restaurar con git devuelve todo.
- En Android, `DisableRHIThread=True` apaga el hilo RHI aunque el visor no sea PICO (OnCreateSession). Sus cvars en cambio solo se aplican si el runtime se llama "pico".
- Lo que aporta: **pedir 72/90 Hz desde la app** (`DisplayRefreshRate`, sale del ini al iniciar sesión, sin nodos BP; Pico 4 Enterprise está soportado). Así no hay que tocar los visores de la empresa. También: swapchain R8G8B8A8, que según PICO evita 2-4 ms o crashes; RHI apagado; resolución adaptativa; nitidez/superresolución. AppSW en 5.7+ = `xr.OpenXRFrameSynthesis` del motor.
- Docs: PICO dice "UE 5.7 does not support PICO 4 series" y pide OS ≥ 5.13.0. La demo con 5.8 corrió igual sin plugin. Con plugin falta probarlo en el visor.
- PICO CLI (`@picoxr/pico-cli` 0.7.0, npm): `setup` solo acepta `--platform spatial|unity` (no hay Unreal) e instala hooks, MCP y Java en Claude Code. No lo instalé. Sus comandos `device`/`perf` podrían servir.
- Propuesta (nada aplicado): plugin `Enabled:false` en el uproject y activarlo solo en la variante `pico` de `empaquetar_obra.py`, junto con `bPackageForMetaQuest=False` y paquete propio. Restaurar el ini desde git.

Relacionado: [[demo-bdw-2026-10-16]], [[soul-charger-target-quest]], [[estudio-negocio-vr-wellness]].
