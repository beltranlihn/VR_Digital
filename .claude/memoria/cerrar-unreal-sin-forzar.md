---
name: cerrar-unreal-sin-forzar
description: "Cerrar Unreal con CloseMainWindow, nunca taskkill /F; un cierre forzado deja autoguardados que al aceptar \"Restore\" pisan los .uasset"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 457250e6-d1bc-42f5-a939-00165c7f256b
  modified: 2026-10-20T13:12:06.567Z
---

Cerrar el editor con `(Get-Process UnrealEditor).CloseMainWindow()` (PowerShell), no con `taskkill /F`. Si queda algo sin guardar, Unreal pregunta y el proceso no se cierra.

**Why:** el 2026-10-19 lo cerré con `taskkill /F` y apagué el equipo. Al día siguiente salió "Restore Packages" con 7 BP; Beltrán aceptó y el restore **copió los autoguardados encima de los .uasset** (PackageRestore.cpp: `IFileManager::Copy`). Eran BP "sucios" solo por lecturas y compilaciones, pero quedaron distintos de lo cocinado en el APK.

**How to apply:**
- Antes de cerrar, revisar `AssetTools.is_dirty` de lo que se tocó, y después `CloseMainWindow`.
- Si ya apareció el diálogo, lo seguro es **Skip Restore**.
- Para saber si un .uasset es el mismo que se cocinó: los bytes 24-44 del encabezado (`SavedHash`) se buscan en `Saved/Cooked/<plataforma>/VR_Test/Metadata/DevelopmentAssetRegistry.bin`. Con eso se encontró qué versión de git era la buena.
- 2026-10-20 (tarde), segunda vez: crash del editor provocado por mí. Dupliqué un mapa y lo abrí en el MISMO `execute_tool_script`; al fallar la apertura, el undo automático del MCP tumbó Unreal (gotcha 588). Al reabrir se restauraron 7 BP que solo había LEÍDO. Los recuperé: 5 con `git checkout`, 2 con el autoguardado anterior.
- Duplicar un mapa: en una llamada sola; guardar; recién después abrirlo.
- Relacionado: [[demo-bdw-2026-10-16]].
