---
name: unreal-mcp-setup
description: Cómo está configurado el MCP nativo de Unreal Engine 5.8 para el proyecto VR Unreal
metadata: 
  node_type: memory
  type: project
  originSessionId: e992fe90-d886-4d7a-8c2a-ffb6ce3287c2
---

El proyecto VR Unreal (UE 5.8) usa el plugin MCP nativo del editor: servidor HTTP streamable en `http://localhost:8000/mcp` (Project Settings > General - Model Context Protocol; Auto Start Server activado).

Configurado el 2026-07-15 como servidor MCP `unreal` (transporte http, scope user) en `~/.claude.json`. Se eliminó la entrada antigua `unrealMCP` que apuntaba al servidor comunitario de Python en `C:\Users\beltr\unreal-mcp\Python` (usaba el puerto 55557 y un plugin distinto; respondía vacío). Ese repo sigue en disco por si se quiere restaurar.

ORDEN DE ARRANQUE (importante): **primero Unreal, después Claude**. El enlace MCP se establece al iniciar la sesión de Claude; si Unreal no está corriendo en ese momento, las tools `unreal` no existen y no se pueden enganchar a mitad de sesión. 🔴 **CORRECCIÓN 2026-09-18: el servidor NO arranca solo, aunque el plugin sí cargue.** Ese día el editor estaba abierto y el log mostraba `LogModelContextProtocol: Tool search enabled ... 32 toolsets`, pero **nada escuchaba en el puerto 8000** y Claude arrancó con `unreal (ConnectionRefused)`. Lo resolvió Beltrán corriendo en la consola del editor:
```
ModelContextProtocol.StartServer 8000
```
**Diagnóstico rápido (3 comandos, sin MCP):** `tasklist | grep UnrealEditor` (¿está abierto?) · `Get-NetTCPConnection -State Listen -OwningProcess <PID>` (¿tiene el 8000?) · `grep -i "LogModelContextProtocol" VR_Test.log` (¿cargó el plugin?). Si el plugin cargó y el puerto no está = falta el StartServer; el log lo confirma después con `Created new HttpListener on 127.0.0.1:8000`.
⚠ Y el server de proyecto (`.mcp.json`) **no se puede re-enganchar desde la sesión**: `reconnect_session_connector` solo sirve para connectors. Hay que usar `/mcp` o reiniciar Claude con el server ya encendido. Si el enlace se cae a mitad de sesión NO se reengancha solo (verificado: el puerto seguía respondiendo y las tools no volvieron) → reiniciar **Claude**, dejando Unreal abierto.

El servidor nativo usa el patrón Tool Search ("Enable Tool Search" activado): expone `list_toolsets`, `describe_toolset` y `call_tool` (parámetro `toolset_name` para describe). De fábrica solo registraba `ToolsetRegistry.AgentSkillToolset` (Agent Skills del proyecto).

Los toolsets de control viven en `Engine/Plugins/Experimental/Toolsets/`. El clave es **EditorToolset** ("interacting with the Unreal Editor and core types — Blueprints, Actors, Properties — via the AI Toolset Registry"); depende de ToolsetRegistry. **AllToolsets** es un agregador que enciende todos (UMG, Niagara, Physics, GAS, PCG, StateTree, etc.). OJO: **MCPClientToolset** es lo contrario de lo que queremos — hace que Unreal actúe como *cliente* MCP hacia afuera, no expone control.

El 2026-07-15 agregué `EditorToolset` (Enabled) al `VR_Test.uproject` junto a `ModelContextProtocol`, reinicié editor + Claude, y quedó operativo. Ahora `list_toolsets` expone ~18 toolsets: SceneTools, ActorTools, AssetTools, BlueprintTools, MaterialTools, StaticMeshTools, SkeletalMeshTools, ObjectTools, PrimitiveTools, DataTable/CurveTable/DataAsset/StringTable, Texture, ProgrammaticToolset (orquestación vía Python sandbox), más EditorAppToolset y LogsToolset.

CÓMO LLAMAR: `mcp__unreal__call_tool` con `toolset_name` = nombre completo del toolset (ej. `editor_toolset.toolsets.scene.SceneTools`) y `tool_name` = SOLO el nombre corto SIN prefijo (ej. `get_current_level`, no la ruta completa). Usar el nombre completo en tool_name da "Unknown tool".

Proyecto: `VR_Test.uproject`, motor UE 5.8, nivel activo de trabajo `/Game/XRFramework/Levels/L_XRTemplate` (template XR). Para más capacidades (UMG, Niagara, Physics, GAS, PCG) agregar esos plugins o usar AllToolsets.
