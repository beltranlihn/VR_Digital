---
name: sistema-instrucciones-widgetswitcher
description: "El sistema de instrucciones por etapa (2026-08-18): un WidgetSwitcher de 12 páginas, un panel que elige su rango por sala y un botón de hold duplicado de BP_Bell"
metadata: 
  node_type: memory
  type: project
  originSessionId: 349b4d49-7d90-4eb8-9ca9-3646ee5ab979
  modified: 2026-08-18T16:21:06.340Z
---

**`Core/UI/WBP_Instructions` + `BP_InstructionsPanel_SC` + `BP_InstrButton_SC`** (2026-08-18). Detalle canónico en el repo: `blueprints/BP_InstructionsPanel_SC.md`. Acá sólo lo que no hay que reabrir:

🔴 **Las páginas son un `WidgetSwitcher`, no un array.** Beltrán preguntó *"¿eso sería armar varios canvas?"* y sí: cada hijo del switcher es un Canvas que se **diseña y se previsualiza en el Designer** con `activeWidgetIndex`. Agregar una página = duplicarla en la Hierarchy. Además **sólo se renderiza el hijo activo**, así que es la opción barata a pesar de que los Canvas Panel son caros. Hay **12 páginas**; nada del BP las referencia por nombre (las únicas variables del widget son `Pages` y `Bg`).

🔴 **Un solo widget para toda la obra; cada sala es dueña de un RANGO** (`StartIndex`/`EndIndex`). Ese `EndIndex` **no estaba en el plan** y hace falta: sin él el botón de una sala caminaría hasta las páginas de la siguiente. Colocados en **Entering, Recognizing, Attracting, Surrounding** — **el Hall no lleva**, y Loving quedó afuera.

🔴 **Panel y botón viven en SU sublevel** (no en el persistente) para aparecer y desaparecer con la sala, y se enlazan con **un solo actor tag** por sala: lo que los distingue es la **clase** que cada uno busca. Para colocar en un sublevel por MCP: `load_level(<sublevel>)`, colocar, guardar, y volver al persistente.

🔴 **El botón es `BP_Bell` DUPLICADO**, no reconstruido — así llegaron gratis y probados el hold, el anillo, la háptica y los sonidos. Sólo cambiaron `Fire` (avisa al panel y se rearma), `TickLeave` (sin puertas ni caminata) y un `Leave()` nuevo.

⚠ **`BgColor` por instancia sólo se ve en Play**: en el editor `GetUserWidgetObject` da null y **`InitWidget`/`RequestRedraw` no están expuestos a Blueprint**. Beltrán lo aceptó así. Para tunear se usa el color propio del widget.

**Why:** era el sistema de instrucciones de cada etapa, y se armó sobre la preferencia explícita de Beltrán de **maquetar viendo el diseño**, no de mantener arrays. Relacionado: [[bp-minimo-disenar-antes-de-construir]].

**How to apply:** lo único que falta para cerrarlo es **bindear algo a `OnFinished`** (el dispatcher del panel al terminar la última página) — hoy el aviso sale y no lo escucha nadie. Antes de tocar nada, leer el tracker: tiene las trampas de UMG por MCP y la del preview del Designer ([[dpi-plano-widgets-world-space]]).
