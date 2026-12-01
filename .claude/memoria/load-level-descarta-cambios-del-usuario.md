---
name: load-level-descarta-cambios-del-usuario
description: "load_level por MCP DESCARTÓ cambios sin guardar de Beltrán en el nivel (10-27, Test_Harp): antes de cambiar de nivel, is_dirty del nivel actual; si está sucio, preguntar"
metadata:
  node_type: memory
  type: feedback
  originSessionId: ca3a02ec-3605-46d9-b676-cdc939b77b3d
  modified: 2026-10-27T17:09:57.574Z
---

El 2026-10-27, mientras Beltrán probaba el arpa en `Test_Harp`, borró actores (2 StaticMeshActor, DirectionalLight, ExponentialHeightFog, SkyAtmosphere, SkyLight) y cambió perillas del arpa sin guardar. Mi siguiente `SceneTools.load_level` (a `Test_QuestCtrl`, para hacer cambios de estructura del BP) **no se negó: descartó todo en silencio**. La gotcha que decía que `load_level` se niega con cambios sin guardar no se cumplió esta vez. Los borrados quedaron en el log (`LogEditorActor: Deleted Actor`); los cambios de Details no quedan registrados en ningún lado.

**Why:** el editor es compartido con Beltrán. Entre dos turnos míos puede estar editando a mano el nivel en el que trabajo.

**How to apply:** antes de CADA `load_level` (también al nivel neutro de la regla 3), `AssetTools.is_dirty` del nivel actual. Si está sucio, no cambiar de nivel: preguntarle si guardo sus cambios. Y si Beltrán probó en el visor entre turnos, asumir que pudo haber tocado cosas. Relacionado: [[editor-compartido-avisar-y-tomar-prioridad]], [[no-pisar-valores-del-editor]].
