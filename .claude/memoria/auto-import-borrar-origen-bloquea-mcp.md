---
name: auto-import-borrar-origen-bloquea-mcp
description: "Borrar de Content/ el archivo de origen (wav/png) de un asset auto-importado abre el modal 'Delete Assets' y el MCP queda bloqueado (timeouts)"
metadata:
  type: feedback
---

2026-09-30 (noche): copié 20 wav a `VR_Test/Content/.../Audio/` para que Unreal los auto-importara (no hay herramienta MCP de import de sonido) y después borré los wav. Unreal detectó la falta del origen y abrió el diálogo MODAL **"Delete Assets"** (pedía borrar las 20 SoundWave). Con ese modal abierto, TODAS las llamadas al MCP dieron timeout, aunque el proceso figuraba "Responding".

**Why:** el auto-import vigila Content/; sacar el origen se interpreta como "borrar el asset".

**How to apply:** después de un auto-import, **dejar los archivos de origen en Content/** (o moverlos solo con el editor cerrado). Si el MCP da timeout con el editor vivo, sacar una captura de pantalla (PowerShell `CopyFromScreen`) y buscar un modal; cerrarlo con `WScript.Shell.AppActivate('<título>')` + `SendKeys('{ESC}')` (ESC = Cancel, nunca Enter). Ver [[noche-2026-09-30-director-general]].
