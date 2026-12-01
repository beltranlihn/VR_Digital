---
name: unreal-crash-protocolo
description: "Si Unreal crashea: abrir el proyecto, continuar el restore con el mouse, consola ModelContextProtocol.StartServer 8000; NUNCA hablarle al MCP por HTTP con un script propio"
metadata:
  node_type: memory
  type: feedback
  originSessionId: de0f035b-a9ce-4b9b-8f21-0e01555624fa
  modified: 2026-11-21T02:18:11.967Z
---

Procedimiento de Beltrán (2026-10-20 noche) si el editor crashea: tomar el control del mouse, abrir el proyecto, si aparece la ventana de Restore continuar con el mouse (lo seguro es Skip Restore, ver [[cerrar-unreal-sin-forzar]]) y escribir en la consola del editor `ModelContextProtocol.StartServer 8000`. No hace falta reiniciar Claude.

**Why:** esa noche, con la sesión sin conexión al MCP, le hablé al servidor `localhost:8000/mcp` con un cliente HTTP propio (initialize + tools/call): las llamadas volvían vacías y el editor crasheó. Beltrán pidió mucho cuidado para que no vuelva a pasar.

**How to apply:** nunca llamar al MCP de Unreal por HTTP crudo (curl/urllib); solo con las herramientas `mcp__unreal__*`. Si la sesión las perdió, pedirle a Beltrán que reconecte el servidor `unreal` en `/mcp` (es de tipo proyecto: `reconnect_session_connector` no lo reconecta). Para el control del mouse sobre Unreal, `request_access` NO resuelve "Unreal Editor", "Unreal Engine", "UnrealEditor" ni el título de la ventana. **Sí funciona con la ruta completa del exe**: `C:\Program Files\Epic Games\UE_5.8\Engine\Binaries\Win64\UnrealEditor.exe` (2026-11-22, tier full).

**Crash del 2026-11-23, 12:53 (estudio V7).** Lo causó un agente que corrió `execute_tool_script` con PIE adentro y esperó unos 3 min dentro del script, con un `-game` corriendo en paralelo. El Python del editor (asyncio, `python311`) murió con EXCEPTION_ACCESS_VIOLATION.
- **Reglas que salieron de esto:**
  - `execute_tool_script` dura menos de 60 s y no arranca PIE ni espera adentro. PIE se arranca con `StartPIE` y se lee con llamadas cortas aparte.
  - Nada de `-game` mientras haya PIE en el editor.
- **El "Restore Packages" al reabrir pisó 21 .uasset** con sus autosaves: los que estaban sucios solo por lectura, incluidos plugins, la Obra, Inner Canvas y XRMannequins.
- **Cómo se recuperó:**
  - Cerrar Unreal sin forzar (`CloseMainWindow`).
  - Comparar contra `out/git_antes.txt`: los que estaban limpios en la base van con `git checkout --`, con respaldo previo.
  - Los que ya tenían cambios sin commitear se validan con el humo de la Obra.
- **En el diálogo de Restore se elige SKIP.**
