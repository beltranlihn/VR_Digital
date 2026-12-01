---
name: no-revisar-blender-sin-pedido
description: Nunca inspeccionar Blender ni el MCP blender salvo que Beltrán lo pida explícitamente; el trabajo por defecto es Unreal
metadata: 
  node_type: memory
  type: feedback
  originSessionId: 08fcb84e-e545-4314-bd2a-bbc1bdd69877
  modified: 2026-09-02T09:48:40.907Z
---

🔴 **Nunca revisar Blender (ni llamar al MCP `blender`) salvo pedido explícito de Beltrán.** El trabajo por defecto de este proyecto es **Unreal**; la escena de Blender no es fuente de verdad de nada.

**Why:** el 2026-09-02, buscando las medidas de un mesh (`Card`) que él había creado, consulté la escena de Blender por mi cuenta. Su respuesta fue doble y clara: *"Pero esto es unreal. Olvidate de blender"* y *"Nunca revisemos blender a no ser que yo explicitamente lo pida"*. La consulta además no sirvió de nada (la escena estaba vacía), y el dato que buscaba estaba en Unreal todo el tiempo.

**How to apply:** si necesito medidas o estructura de un asset, se leen **en Unreal** (`StaticMeshTools.get_bounds`, `ActorTools.get_components`, `ObjectTools.get_properties` sobre el CDO). Un mesh que ya se importó tiene toda su información del lado de Unreal. La skill [[blender-mcp-setup]] y la skill `blender-3d` del repo siguen siendo válidas, pero **solo se activan cuando él dice "Blender"**.
