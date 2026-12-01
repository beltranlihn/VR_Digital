---
name: dsl-colision-nombres-funcion
description: "En el DSL de Unreal, CallFunction|MiFuncion puede cablearse a la funcion homonima de OTRO Blueprint, en silencio y compilando"
metadata: 
  node_type: memory
  type: feedback
  originSessionId: 58b6deef-0646-4d89-9949-0501101fc94b
  modified: 2026-08-25T12:49:41.777Z
---

Al escribir DSL en Soul Charger, `(CallFunction|Apply ...)` no resolvio a mi propia funcion `Apply`
sino a `Class|BPInstructionsPanelSC|Apply`. Compila, corre, y hace otra cosa. Paso tres veces en una
sesion (`Apply`, `Advance`, y hasta el renombre `RingApply`/`RingAdvance`, que choco con `BP_ProtoSoul`).
Los event dispatchers tienen el mismo problema, pero ahi si falla la compilacion y avisa.
Y los **eventos custom** tambien: llamando desde el director a `Appear` y `Play` del anillo, se cablearon a
`Class|BPAlmaSC|Appear` y `Components|Animation|Play`. Cinco veces en una sola sesion.

**Why:** el proyecto tiene ~80 Blueprints y los nombres genericos (`Apply`, `Advance`, `Step`, `Layout`,
`Update`, `Init`) estan todos tomados. `compile_blueprint` no lo detecta porque el grafo es valido:
simplemente llama a otra cosa. Es la misma familia que la trampa de los literales string perdidos.

**How to apply:** antes de nombrar una funcion propia, correr
`find_node_types(graph, "MiNombre", [])` y confirmar que devuelve `[]` (o que no hay ningun
`Class|OtroBP|MiNombre`). Y despues de escribir cualquier grafo, **leerlo**: si aparece
`Class|OtroBP|MiFuncion` donde escribi `CallFunction|MiFuncion`, es esto.
Detalle canonico en el repo: `references/gotchas.md` §219-238 (cosecha 2026-08-25).
⚠ `find_node_types` **no lista los eventos custom recien creados** desde otro BP, pero el DSL **si los crea**
con el id armado a mano — que no aparezcan en el listado no significa que no se puedan llamar.
Relacionado: [[verificacion-post-write-y-asercion-espacial]], [[soul-charger-declarado-no-aplicado]].
