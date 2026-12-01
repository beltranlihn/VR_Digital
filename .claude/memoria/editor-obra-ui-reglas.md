---
name: editor-obra-ui-reglas
description: "Reglas de Beltrán (2026-10-01) para la UI del editor web de la obra: código de diseño de ISP, app en inglés, sin mayúsculas, sin mute/solo, nada de ISP que no sirva acá"
metadata:
  node_type: memory
  type: feedback
  originSessionId: c5fe4ce1-f688-4688-b3d0-60d97942b228
  modified: 2026-10-01T17:43:50.001Z
---

El editor web de la obra (editor de gameplay/narrativa para Beltrán y su socio editor de cine) se diseña con estas reglas:

- **Sobre el código de diseño de Immersive Studio Pro / VEATION** (proyecto propio, `Projects/Immersive Studio Pro/`): CSS de `index.html:15-1202` copiado tal cual, mismas clases, medidas y componentes. Nunca imitar desde capturas ni inventar otra estética. La sesión "Immersive Studio Pro" pasó una guía con números y ofreció extraer el CSS a un archivo cuando se construya.
- **App en inglés** (como ISP). Los documentos del equipo siguen en español.
- **Nada de textos en mayúscula sostenida**, aunque ISP los use en metadatos y etiquetas de grupo (se pisa con `text-transform:none`).
- **Sin Mute ni Solo**: la partitura es el orden de la obra en Unreal; apagar una pista rompería la experiencia. Queda solo el candado (protege de ediciones).
- **No traer de ISP lo que no aplica**: cuchilla, herramientas de recorte/slip, riel de herramientas, pestañas de secuencia, salida de video, botones que no hacen nada.
- Sub-pistas separadas por líneas suaves (`--line-soft`), que el usuario crea; un clip nunca se monta ni recorta.
- Los objetos muestran en el inspector las perillas reales de Unreal (p. ej. timbre: BellPressDepth, BellPressTime, BellHold, FW_Bell), con el nombre de la variable al pasar el mouse.
- Se puede agregar un sonido vacío, nombrarlo y cargarle un WAV; queda "pendiente de importar a Unreal".

**Why:** Beltrán: "toda la UX está horrible diagramada… aprovecha que eso ya lo construimos"; "mutear una pista podría cortar toda la experiencia y romperla"; "no agregues cosas de ISP que no sean utilizables acá".

**How to apply:** toda iteración del editor parte del mockup `web/editor-obra/mockup/` (ver [[editor-obra-estado-2026-10-01]]). Relacionado: [[prototipo-web-sigue-a-unreal]], [[beltran-autora-mirando]].

**10-15 (Beltrán): "Todo lo de dentro del software debe estar en inglés"** — incluye los DATOS que muestra (rótulos, títulos de momentos, notas, descripciones de perillas, ayudas del 3D), no solo la interfaz. Los nombres de perillas de Unreal (`Etapa_Tope`...) son identificadores y no se traducen.
