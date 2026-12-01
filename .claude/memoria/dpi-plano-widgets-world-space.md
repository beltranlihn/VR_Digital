---
name: dpi-plano-widgets-world-space
description: La curva de DPI del proyecto se dejó PLANA en 1.0 (2026-08-18) para que el Designer y el WidgetComponent muestren lo mismo — la obra no tiene UI de pantalla
metadata: 
  node_type: memory
  type: project
  originSessionId: 349b4d49-7d90-4eb8-9ca9-3646ee5ab979
  modified: 2026-08-18T16:22:09.215Z
---

**`Config/DefaultEngine.ini` → `[/Script/Engine.UserInterfaceSettings]` con `UIScaleCurve` de una sola llave en 1.0 y `ApplicationScale=1.0`** (2026-08-18). La sección **no existía**, o sea que el proyecto venía usando la curva por defecto del motor sin que nadie lo hubiera decidido. Backup: `DefaultEngine.ini.bak-dpi`. Canónico en el repo: `gotchas.md` §152.

🔴 **La razón de fondo, y por eso no es un parche:** esta obra **no tiene UI de pantalla**. Todos los widgets son world-space y su tamaño físico lo da la escala del `WidgetComponent`, no la resolución de una pantalla que no existe. La curva de DPI está pensada para adaptar UI 2D entre un teléfono y un monitor 4K: acá no adaptaba nada y sólo metía un factor invisible entre el editor y el mundo.

💡 **La firma del síntoma, que es lo que más sirve recordar:** el mismo widget se veía bien en el Designer y "apretado" en el mundo — **se agrandaba todo lo definido en PÍXELES** (fuente, corner radius) y **no lo definido en FRACCIONES** (las anclas). Eso significa que el widget se está maquetando a una resolución lógica distinta y estirándose después. Si vuelve a pasar, mirar el DPI antes que el widget.

⚠ **Y la otra mitad del problema es el preview del Designer**: el dropdown que importa es **`Fill Screen` → `Custom`** (el de `Screen Size` sólo lista dispositivos y no ofrece Custom). Tiene que ser `Custom`, **no `Custom on Screen`** — ese sí aplica DPI y vuelve a mentir.

**Why:** Beltrán lo pidió con el criterio correcto: *"quiero ver en los editores las mismas cosas que veré en el world y luego en la experiencia"*. La regla mental que él mismo formuló y que quedó: **widget a NxM + `DrawSize` a NxM = se ve idéntico**; si no coincide, sospechar del modo de preview o del DPI, nunca del widget.

**How to apply:** el cambio **afecta a TODOS los widgets del proyecto** (`WBP_BellRing`, `WBP_DoorTitle`, `WBP_SoulHUD`, los de Touch) — se ven distintos, probablemente más chicos. Falta revisarlos. Requiere **reiniciar el editor**. Relacionado: [[sistema-instrucciones-widgetswitcher]].
