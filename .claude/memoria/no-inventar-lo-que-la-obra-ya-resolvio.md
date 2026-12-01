---
name: no-inventar-lo-que-la-obra-ya-resolvio
description: "Beltrán 20-10 \"Los haptic los teníamos súper resueltos en Soul Charger. No inventes cosas porfa\": antes de escribir una interacción, usar la función que la Obra ya tiene"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 457250e6-d1bc-42f5-a939-00165c7f256b
  modified: 2026-10-20T11:05:05.443Z
---

Para hápticos, sonidos, tomar objetos, botones y láseres: buscar primero la función que ya usa la Obra y llamarla. No escribir una variante propia.

**Why:** el 2026-10-20 empecé a escribir un pulso con `SetHapticsByValue` para la demo. La Obra ya lo tenía resuelto y validado en el visor: `PlayHapticEffect` + `GrabHapticEffect` al PlayerController, y en los niveles de la demo está como `BP_SeqRig_SC.Pulse(bRight)`. Además, `SetHapticsByValue` pisa los pulsos. Beltrán lo frenó.

**How to apply:**
- Antes de construir, revisar `references/assets-existentes.md` (el mapa de hápticos de la Obra está ahí), `docs/MECANICAS-PORTABLES.md` y las fichas de `blueprints/`. Es la regla 7.b.2 de CLAUDE.md.
- Si existe, llamarla tal cual. Si hay dudas sobre si funciona, se dice, pero no se reemplaza.
- Relacionado: [[demo-bdw-2026-10-16]], [[no-reimplementar-scripts-de-la-skill]].
