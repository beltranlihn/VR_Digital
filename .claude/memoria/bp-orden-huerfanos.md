---
name: bp-orden-huerfanos
description: higiene de Blueprints — huérfanos de write_graph_dsl y convención de orden/layout
metadata: 
  node_type: memory
  type: project
  originSessionId: 34772209-5bc5-45e2-8698-3b27cf79f3fc
---

Todo grafo construido/reescrito con `write_graph_dsl` **acumula nodos huérfanos** (islas muertas) con cada iteración, y `read_graph_dsl` **NO las muestra** → un grafo se ve prolijo y está inflado. Para detectar: comparar `find_nodes(title="")` (total real) vs el conteo del DSL vivo.

El **2026-07-20** se hizo un barrido completo: **531 huérfanos borrados** en 4 BP (BP_BreathSensor_V2 `Step` 645→226, BP_FadeSphere EventGraph 118→40 + StartFade + FadeFromBlack, WBP `SetVisMode` 47→25, BP_Instructions 3). `.uasset` −47/−49%. Verificado DSL vivo idéntico byte por byte (lógica intacta). BP_IntroFade ya estaba limpio.

Conviene **re-correr el barrido cada tanto** (tras varias reescrituras de un grafo). Herramientas en la skill `unreal-vr`:
- Script listo: `scripts/clean_orphans.py` (vitalidad dirigida + dry-run + verificación DSL antes/después; quirks del sandbox anotados). Backup de `.uasset` antes (no hay git).
- Convención de orden/layout: `references/bp-layout.md` (exec en fila, datos debajo, getter por consumidor; comment boxes NO creables por API → los pone el humano). Aplicar `set_node_position` al construir. Ver [[unreal-blueprint-dsl]].
