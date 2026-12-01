---
name: buscar-por-sintoma-no-por-hipotesis
description: "Ante un síntoma global, buscar QUIÉN puede causarlo en los 77 Blueprints (2 s de grep), no adivinar DÓNDE del flujo pasa; y no afirmar un límite del MCP sin leer antes mi propia referencia"
metadata: 
  node_type: memory
  type: feedback
  originSessionId: 1c3bd192-4a6d-4153-819b-f49267d5f061
  modified: 2026-08-16T17:38:07.457Z
---

Dos veces el 2026-08-16 perdí tiempo por el mismo vicio: **afirmar en vez de buscar**.

1. **El negro de 0,58 s en Attracting.** Busqué fundidos en los dos Blueprints donde *suponía* que estaba el momento (`BP_StageDirector`, `BP_Stage_Attracting`), no encontré nada, y construí una teoría equivocada sobre tirones de carga. El `StartFade` culpable estaba en un tercero, `BP_TouchInstrPanel`. Encontrarlo costaba **dos segundos**: `grep -rl "StartFade" --include="*.uasset" .` sobre los 77 BPs (los `.uasset` son binarios pero los nombres de función quedan como texto plano adentro).

2. **"Reparentar componentes no se puede por MCP".** Falso, y **ya estaba documentado en mi propia skill** (`toolsets.md`: `ActorTools.set_parent_component`). Lo corrigió Beltrán con un "tú puedes arrastrar elementos via mcp, asique dale".

**Por qué:** el proyecto no es grande (77 Blueprints). Lo que falla no es la escala, es empezar por la hipótesis. La pregunta correcta ante un síntoma global no es *"¿en qué parte del flujo pasa?"* sino **"¿quién puede provocar esto?"**.

**Cómo aplicarlo:**
- Síntoma global (negro, luz, audio, háptico) → primero el grep sobre todo el Content, después leer los pocos candidatos. El mapa vive en `references/recursos-compartidos.md`.
- Antes de decir "el MCP no puede X" → `list_toolsets` (barato) o buscar X en `references/toolsets.md`. Ya pasó con Niagara (2026-08-04) y con reparentar (2026-08-16).
- Cuando un recurso compartido tiene muchos comandantes (el fundido tenía 7), que **el dueño loguee QUÉ le pidieron**. Una línea (`FADE -> alpha 1.0`) reemplaza una tarde de búsqueda.

Relacionado: [[soul-charger-declarado-no-aplicado]] · [[debugging-instrumento-sin-validar]] · [[verificar-estado-estable-no-spawn]]
