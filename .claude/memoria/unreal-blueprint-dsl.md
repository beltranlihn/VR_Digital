---
name: unreal-blueprint-dsl
description: "Respaldo reducido: puntero a la skill unreal-vr (versión autoritativa del DSL de Blueprints) + los pocos datos que solo viven aquí"
metadata: 
  node_type: memory
  type: reference
  originSessionId: e992fe90-d886-4d7a-8c2a-ffb6ce3287c2
---

**La versión autoritativa y MÁS COMPLETA de todo esto vive en la skill `unreal-vr`** (`.claude/skills/unreal-vr/`). Este archivo quedó como puntero de respaldo:

- Flujo core (`create` → `list_graphs` → `write_graph_dsl`) y reglas de oro → `SKILL.md`.
- 🔴 Huérfanos de `write_graph_dsl` (cada reescritura ABANDONA los nodos viejos; medido 3665 nodos donde viven 405, 8.88 → 1.20 MB tras limpiar), el método de **limpieza validado** (vitalidad dirigida en 2 pasadas vía ProgrammaticToolset), defaults del CDO que no llegan a instancias colocadas, `compile_blueprint` obligatorio tras tocar un CDO, firmas raras (`set_properties` = JSON string), delegates con `Assign<Delegate>`, herencia (función sin retorno se overridea como evento), nodos puros re-evaluados por consumidor, SwitchOnString, read lossy/mislabel → `references/gotchas.md`.
- Gramática del DSL, `elif`/`else` anidados, eventos antes de llamarlos, `self` como arg 0, multi-exec, y "escribir DSL compacto" → `references/dsl.md`.
- Nodos verificados + recetas (comms pull entre BPs, OSC server + handler, structs de usuario) → `references/nodes.md`.
- Método de diagnóstico PrintString → `LogsToolset.GetLogEntries` (prefijos numerados, imprimir identidades, un cambio a la vez) → `references/workflow.md` §8.
- El MCP NO puede crear Structs/Enums ni instalar plugins (los crea el humano) → `references/gotchas.md`.

## Datos que SOLO están aquí (no borrar)
- **La escala autoral de un componente no es 1.0.** `add_cube(dimensions: 30)` deja `RelativeScale3D = 0.3` (el cubo base de UE mide 100 cm). Escribir escala absoluta encima produce un salto → capturar `Class|SceneComponent|GetRelativeScale3D` en BeginPlay y usar multiplicadores.
- **Appends anidados = errores de paréntesis constantes.** Construir strings con `bind` paso a paso (`(bind s1 (Append ...))`, `(bind s2 (Append s1 ...))`), que se verifica línea por línea.
