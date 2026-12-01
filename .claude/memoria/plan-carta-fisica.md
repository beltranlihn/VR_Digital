---
name: plan-carta-fisica
description: "El final de la obra se rehace con BP_Card como carta física contenedora; plan aprobado en docs/historia/PLAN-CARTA-2026-09-02.md, sin implementar aún"
metadata: 
  node_type: memory
  type: project
  originSessionId: 08fcb84e-e545-4314-bd2a-bbc1bdd69877
  modified: 2026-09-02T09:54:03.925Z
---

**2026-09-02** — Beltrán decidió rehacer el cierre de la obra: *"la parte mas debil de la experiencia es al final, con las cartas que muestran los graficos y resultados"*. Creó a mano el mesh `/Game/Card` (200 × 178 × 10 cm, 122 verts) y `/Game/BP_Card`, con **6 `TextRender` que marcan los huecos** (Ameba · Dibujo · Grafico Calm · Grafico Heart · Grafico Breath · Melody).

**La decisión de arquitectura: se invierte la dependencia.** Hoy los gráficos, las esferas de melodía y el dibujo cuelgan de `BP_ProtoSoul_SC` y de `BP_Portrait_SC`; pasan a ser **contenidos de la carta**, que es el único dueño de la composición. API de una sola puerta: `Feed(Index)` contra [[BP_SoulArchive_SC]], con `-1` para la corrida actual. **Una sola carta en el mundo** que se re-alimenta (resuelve de raíz el límite de render targets que ya había obligado al truco de `WidgetClass=None`).

**Why:** cada elemento se colocaba por su cuenta con su propio offset relativo a la ameba, así que mover algo obligaba a re-derivar cuatro offsets — la deuda estaba anotada en dos trackers como "lo que NO viaja todavía".

**How to apply:** el plan completo, con el mapa de huecos medido, las 7 fases y sus criterios de aceptación, está en **`docs/historia/PLAN-CARTA-2026-09-02.md`** (canónico, en el repo). **Nada implementado todavía** al cerrar esta sesión: quedó esperando cuatro definiciones suyas — cuál cara del mesh es el frente, el material (hoy usa `M_DoorSolid`, que se apagaría con `MPC_Room.RoomLight`), el orden de las 4 ranuras de abajo, y su ajuste visual de las anclas en F1. Se retiran al cerrar: el `Card` y el `OrbAnchor` de [[BP_ProtoSoul_SC]] y `BP_Portrait_SC` entero — dejar los dos sistemas conviviendo es justo lo que dejó cosas rotas la vez pasada.
