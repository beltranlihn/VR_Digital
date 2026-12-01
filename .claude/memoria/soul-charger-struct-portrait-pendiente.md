---
name: soul-charger-struct-portrait-pendiente
description: "La constelación persiste con arrays paralelos porque F_SoulPortrait está vacío y el MCP no puede editar structs; si Beltrán lo llena a mano, hay que migrar"
metadata: 
  node_type: memory
  type: project
  originSessionId: 1c3bd192-4a6d-4153-819b-f49267d5f061
  modified: 2026-08-14T23:11:43.771Z
---

`SG_Constellation` (la persistencia multi-usuario de Soul Charger, 2026-08-15) guarda **6 arrays paralelos** — variante, color, anillos, promedio de calma, promedio de ritmo, melodía como string — con una entrada por usuario. Funciona y el round-trip de disco está verificado, pero es menos elegante que un array de structs.

**Por qué no se usó el struct:** `Core/Amoeba/F_SoulPortrait` existe pero está **VACÍO** (sólo un miembro placeholder `tBD`), y **el MCP no puede agregar miembros a un UserDefinedStruct** (no hay toolset de structs).

**Why:** Beltrán quedó al tanto y dijo que lo guardara para no olvidarlo — es una deuda de diseño consciente, no un descuido.

**How to apply:** si Beltrán llena `F_SoulPortrait` a mano en el editor (variante int, color LinearColor, anillos int, calma float, ritmo float, melodía string), **ofrecer migrar** `SG_Constellation` a un solo array de ese struct y adaptar `AppendMe` / `BP_Constellation.SpawnOneSoul`. Ojo con la trampa ya documentada: los pines del Make de un struct de usuario llevan GUID → usar posicionales.

Canónico en el repo: `blueprints/BP_SoulArchive.md` y el §4 de `docs/historia/PLAN-GUION-2026-08-14.md`. Relacionado: [[soul-charger-esqueleto-estado]].
