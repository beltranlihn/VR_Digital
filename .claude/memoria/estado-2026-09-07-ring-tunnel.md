---
name: estado-2026-09-07-ring-tunnel
description: "2026-09-07: túnel Turrell BP_RingTunnel_SC (estación 10, tag GAL_9) en v3.4 y Beltrán dijo 'estamos con este' — la dirección quedó fijada; falta visor y commit; StartAt=9; él ajusta perillas a mano en la instancia (no pisarlas)"
metadata: 
  node_type: memory
  type: project
  originSessionId: 37b29bcb-aec5-4563-bdfa-6c7856fd2ff5
  modified: 2026-09-07T15:50:18.184Z
---

Estación 10 de la galería: **túnel infinito Turrell** (`BP_RingTunnel_SC` + `M_RingTunnel_SC` + `SM_RingTunnel_SC`/`SM_RingFrame_SC`, Core/Light/). **Beltrán cerró la jornada con "estamos con este"** — la arquitectura v3.4 es LA dirección. Todo lo técnico es canónico en el tracker [`BP_RingTunnel_SC.md`] y gotchas §306-311; acá el estado.

## Dónde quedó (v3.4)
- Anillos **translúcidos** (opacidad `FadeInTime`/`FadeOutTime`), ley **geométrica** de recorrido (`TunnelCurve` = K de `1−e^(−K·t)`, cada anillo ~78% del anterior), **sombra paper-cut** (`ShadowAmount`/`ShadowSoft`), deformación física desde `TwistStart`, marco fijo **opaco con `M_Ganzfeld_SC`** (`FrameColor`, malla `SM_RingFrame_SC`), **`Backplate`** de fondo (`BackRadius`/`BackColor` — se llama así y no "Backdrop" por el gotcha §311 del registro fantasma).
- **Ordenador de translucidez autocorrectivo**: `StepSort` recalcula prioridades desde `GetGameTimeInSeconds` (timer en Play + llamada al final del CS para el editor). Sin estado; `WrapCount` quedó huérfano-privado.
- Iterado EN VIVO ~15 pasadas con capturas/PIE; verificado con el director (teleport + show/hide + timer).

## 🔴 Lo que importa al retomar
1. **Beltrán ajusta perillas A MANO en la instancia del nivel** (lo vi medido: túnel a 18 m, curva 2.17, etc.). **Leer la instancia antes de escribir y NO pisar sus valores**; mis defaults van al CDO, los suyos a la instancia.
2. **NADA COMMITEADO** (esta jornada + las 2 anteriores). Al retomar, primero ofrecer `/commit`.
3. `StartAt` del director sigue en **9** (iterando esta estación); a 0 para empaquetar.
4. Falta **visor** (paralaje, fill de translúcidos apilados, y verificar el supuesto reloj-material = reloj-juego del ordenador).
5. Pendientes menores: `GAL_10_Shell` huérfano del fur (preguntar si se borra), sacar `WidthFreq` (sin efecto), assets huérfanos del fur en disco.
6. Las "esferas grises" de las capturas eran el **ícono de BP del editor** — no perseguir gizmos de editor por MCP, preguntarle.

**How to apply:** ante "sigamos con el túnel" → leer el tracker; perillas de look = instancia + `load_level` (§310); regenerar funciones llamadas = la danza del §308; un cambio visual por pasada y él juzga.

Ver [[estado-2026-09-07-metaball-y-fur]] y [[beltran-autora-mirando]].
