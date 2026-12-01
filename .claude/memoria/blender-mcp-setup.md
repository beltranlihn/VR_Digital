---
name: blender-mcp-setup
description: "El MCP OFICIAL de Blender quedó instalado el 2026-09-01 (Blender 5.2.1 LTS, add-on + servidor stdio); incluye las 3 trampas del setup"
metadata: 
  node_type: memory
  type: project
  originSessionId: ec8554d6-6666-4ca3-884c-7389b4618e67
  modified: 2026-09-01T17:34:30.634Z
---

Para trabajar los **assets 3D de Soul Charger** se conectó el **MCP oficial de Blender Foundation** (proyecto Blender Lab, `projects.blender.org/lab/blender_mcp`), elegido por Beltrán sobre el comunitario `ahujasid/blender-mcp`.

**Arquitectura:** Claude Code --stdio--> `blender-mcp.exe` --TCP 127.0.0.1:9876--> add-on dentro de Blender.
🔴 **Blender tiene que estar ABIERTO** para que las tools sirvan, igual que el MCP de `unreal`. El add-on tiene `use_autostart=True` por defecto, así que levanta solo al abrir Blender.

**Qué quedó en la máquina (2026-09-01):**
- **Blender 5.2.1 LTS** en `C:\Program Files\Blender Foundation\Blender 5.2\`. Se **desinstaló Blender 4.0.2** (no tenía ningún add-on; solo 180 KB de preferencias, que quedaron en AppData).
- Repo clonado en `C:\Users\beltr\.blender-mcp\src`, venv en `C:\Users\beltr\.blender-mcp\venv`.
- Registrado en Claude Code a **nivel usuario** (`~/.claude.json`, server `blender`) — NO en el `.mcp.json` del proyecto, porque el path es absoluto y le rompería a Nico.
- Backup de los `.blend` en `D:\Studio\02_Proyectos\06_VR Development\Soul Charger VR\Modelos 3D _BACKUP_pre-Blender52` (485 MB).

**Las 3 trampas del setup (costaron tiempo, no repetirlas):**
1. **`blender_version_min = "5.1.0"`** en el manifiesto del add-on. Blender 4.x **no lo corre**, por eso hubo que actualizar.
2. **Bug de empaquetado upstream:** el `pyproject.toml` declara `mcp[cli]>=1.2.0` **sin tope**, se instala el SDK 2.x y el código revienta con `No module named 'mcp.server.fastmcp'` (FastMCP → MCPServer en v2). **Fix: pinear `mcp[cli]<2`** en el venv. Si algún día se reinstala, repetir el pin.
3. **El add-on declara permiso de red**, y Blender 5.x lo bloquea si "Online Access" está apagado (error: *"Online access must be enabled in the system preferences"*). Se **activó `use_online_access=True`** en preferencias (decisión de Beltrán). Alternativa sin tocar prefs: lanzar con `--online-mode`.

**Otros datos:**
- El repo trae el manual de Blender embebido → el `git clone` **falla en Windows por rutas largas**; hay que usar `-c core.longpaths=true` y una ruta base corta.
- Transporte HTTP del servidor usa el **puerto 8000 por defecto = el mismo que el MCP de `unreal`**. Se usa `stdio`, así que no chocan; no cambiar a HTTP sin mover el puerto.
- ⚠️ **Advertencia de la propia Blender Foundation:** el servidor ejecuta código generado por el LLM en Blender **sin guardas**; recomiendan VM o máquina sin datos sensibles. Regla adoptada: trabajar sobre **copias** de los `.blend`, nunca sobre los originales sin respaldo.
- El MCP oficial está orientado a **inspeccionar/entender** escenas (polycount, relaciones de datos, documentación de Geometry Nodes) más que a modelar; la potencia para construir viene de ejecutar Python (`bpy`).

**2026-09-01 (más tarde):** se creó la **skill `blender-3d`** en el repo (`.claude/skills/blender-3d/`) — bucle de modelado (plan→partes→render→crítica, destilado de LL3M), patrones seguros de `bpy`, presupuestos Quest, checklist FBX→Unreal, y gotchas sembradas con las 3 trampas de este setup. Lo operativo canónico ahora vive AHÍ; esta memoria queda como registro del setup de la máquina.

Relacionado: [[soul-charger-target-quest]], [[no-tocar-el-world-sin-permiso]], [[beltran-autora-mirando]]
