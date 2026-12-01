---
name: paleta-plato-esculpido
description: "2026-11-22: paleta de dibujo 'terrazas' v8 APROBADA + capas del canto + armado de 1,5 s; reglas de Beltrán: se elige tocando, lo más usado más grande, offsets constantes desde un trazado, pendiente ergonómica, textos curvos en la dirección de los botones"
metadata:
  node_type: memory
  type: project
  originSessionId: 13762307-9df3-421c-8a78-38782b479a3a
  modified: 2026-11-21T23:42:25.187Z
---

Rediseño de la paleta física de la etapa de dibujo, en la línea del sensor aprobado ([[sensor-v4-piedra-en-capas]]). El estado y las vueltas están en el tracker `.claude/skills/blender-3d/assets/palette-plato.md`.
- **Elementos**: 4 pinceles, 4 colores, tamaño de pincel (slider táctil) y UN borrador (sin deshacer/rehacer). El visor se quitó a pedido suyo.
- **Estructura**: una sola, con texto COLORS / BRUSHES / BRUSH SCALE / ERASER.
- **Rechazadas**:
  - disco con botones alrededor ("juguete");
  - "flujo" con filas y canal fino ("difícil de usar; el slider fino es un infierno; el visor parece botón; poco orgánico").
- **En curso**: "plato esculpido", según sus referencias (platos de cerámica con cuenco descentrado de borde barrido y meseta que emerge), con piezas y líneas como el sensor. Último estado enviado: desde arriba, 3/4, detalle, perfil y sin luz. ⬜ veredicto.

**Why:** él define la forma mirando y corrige rápido. Estas reglas valen para cualquier interfaz física de la obra.
**Estado 11-22:** 🟢 "terrazas" v8 APROBADA ("Super"): cuña que sube hacia atrás, pinceles abajo y más anchos, colores arriba, slider, borrador en la punta, botones-segmento y nombres curvos de 5 mm como pie. Canto con dos capas orgánicas a una fracción de la altura local ("Eso sí"; las curvas de nivel horizontales fueron "super feo"). Armado de 1,5 s enviado (`DrawPaletteV5/renders/paleta_armado.mp4`, generador `gen_palette_terrazas4.py` con `PAL_ANIM=1`); "Perfecto".
**📦 Guardado para el Director (11-22, pedido de Beltrán):**
- Modelo congelado: `VR_Test/Saved/ClaudeScripts/DrawPaletteV5/PaletteTerrazas4_APROBADA.blend`.
- Fuentes copiadas a `tools/bp_fuentes/DrawPaletteV5/scripts/`.
- Paquete completo (mallas, medidas, materiales, tabla del armado, notas para Quest) en la sección "📦 PAQUETE PARA EL DIRECTOR" de `palette-plato.md`.
- 🔴 Se pasa SOLO cuando Beltrán lo diga, igual que el sensor ([[sensor-v4-piedra-en-capas]]).
- Al pasarlo, quedan dos decisiones suyas: la escala (mide 35 × 31 cm; la vieja, Ø 18 cm) y qué hace el ERASER.

**How to apply:**
- 🔴 Mira la geometría en detalle, con recortes de esquinas y márgenes. Todo tiene que salir de UN trazado con offsets constantes: separaciones paralelas, márgenes iguales, redondeos concéntricos. Nada de "el mismo botón girado".
- Ergonomía: lo de atrás va más alto (pendiente), para no rozar lo de adelante.
- Lo más usado va al frente y es lo más grande.
- Se elige **tocando**: blancos grandes y mullidos, nada fino.
- Los **botones** mandan.
- Los elementos se **distribuyen según la forma** del objeto.
- **Textos**: curvos, siguiendo la dirección de los botones (no horizontales), todos del mismo tamaño.
- Mostrar solo el objeto ([[objetos-no-figurativos-y-mostrar-solo-el-objeto]]).
- En un armado, cada detalle pintado (líneas, luces, nombres) aparece junto con su relieve, no antes.

**📦 LISTO PARA IMPORTAR (11-22):** `VR_Test/Saved/ClaudeScripts/ParaImportar/PaletaDibujo/`.
- Contiene el SK con el relieve como 14 morph targets, 11 huesos, las tomas armado (1,5 s) y desarmado (1,2 s), las piezas estáticas, las texturas BC/N/M y un `LEEME.md` con todo.
- Beltrán: *"Ya le explicaré yo al director cómo integrarla y qué hace el eraser"* → no proponer la integración ni el ERASER; solo dejar el modelo listo con sus animaciones.
