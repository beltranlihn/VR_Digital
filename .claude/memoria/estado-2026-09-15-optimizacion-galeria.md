---
name: estado-2026-09-15-optimizacion-galeria
description: "2026-09-15/16: galeria optimizada midiendo en visor. Estaciones 3, 7 y 8 a 72 fps (fondo liso via ShellMaterial). Solo Line Field bajo 72. Commiteado en 0ee3265 (core/esqueleto); borrado del fur SIN commitear."
metadata: 
  node_type: memory
  type: project
  originSessionId: d5dc393b-a06a-403e-a6b8-2ff98391849e
  modified: 2026-09-16T10:26:38.369Z
---

Rama `core/esqueleto`, nivel `/Game/TestMeshes` (galeria). ✅ **Commiteado y pusheado en `0ee3265`** (2026-09-16, incluye jornadas previas en disco). Detalle canonico en el tracker `BP_Ganzfeld_SC.md` (secciones 2026-09-15) y en el nuevo `BP_MetaBlob_SC.md`.

## Guardado y medido en visor
- `M_Ganzfeld_SC`: modos 0/1 podados (sin efecto medible) + relieve tras rama uniforme en el `Custom` (input `UseShade` = `WaveShade`): salta 3 de 6 simplex 4D cuando `WaveShade = 0`. **Midio −10 ms** por cascaron.
- `Config/Android/AndroidEngine.ini`: `HMDRenderTarget` 135 → **125** (decision de Beltran).
- `GAL_3_Ganzfeld`: `WaveShade = 0` (pedido suyo). Estacion 3: 25,6 → **~12 ms, 72 fps**. `WaveAmount` quedo en su valor (−1161,6).
- `BP_MetaBlob_SC_C_0`: `Steps` 86,68 → 64 (el shader ya clampeaba a 64; no cambia el render). Beltran: "el metaball se veia super".
- Estaciones 7 y 8 siguen en ~15–20 ms: **el cascaron de fondo cuesta ~12 ms, el doble que el metaball**.

## ✅ Fondo liso HECHO y medido (2026-09-16)
`M_GanzSolid_SC` + variable `ShellMaterial` + nodo `SetMaterial` en `ApplyGanzfeld` (detalle en el tracker). GAL_7/GAL_8 con fondo liso.
Visor: 7 → 9,4–11,4 ms, 8 → 8,9–9,3 ms, ambas 72–73 fps; 3 igual (12–13 ms). Beltran: **"funciona super bien… perfe para seguir trabajando"**.
Lo unico bajo 72 fps: **estacion 5 Line Field (61–62)** — la proxima si se optimiza. La 3 (12–13 ms) es la mas justa; su palanca restante: derivar los 3 canales de color de UN solo simplex 4D (decision de aspecto de Beltran).

## Despues del commit (2026-09-16)
- 🔴 **Borrados SIN commitear**, a pedido de Beltran: `Content/Hang.uasset` + los 6 assets del fur (`BP_GrassField_SC`, `M_FurField_SC`, `M_GrassBlade_SC`, `SM_FurHair_SC`, `SM_FurStrand_SC`, `SM_FurStrand2_SC`). Verificado que nada los referenciaba. Falta el commit.
- ⚠ `AssetTools.delete` devolvio `true` para `BP_GrassField_SC` pero el archivo siguio en disco (cargado en memoria); un segundo `delete` lo borro. **Verificar borrados en disco.**
- ⚠ Unreal crasheo entre sesiones: el dialogo modal **"Restore Packages"** bloquea el arranque del servidor MCP (puerto 8000 nunca escucha, sin linea `Starting MCP server` en el log). Si pasa: cerrar el dialogo NO alcanza, hay que reiniciar Unreal y luego la sesion de Claude. Sintoma diagnosticable con `MainWindowTitle` del proceso.

Medicion: logcat `I/VrApi` del PID de la app, cruzado con `BOTON apretado: NEXT` del log del device (UTC, local = +2). **Comparar siempre al mismo MHz de GPU.** Instalar con `adb install -r` + `adb push` del OBB (el `.bat` falla al empujar el OBB).
