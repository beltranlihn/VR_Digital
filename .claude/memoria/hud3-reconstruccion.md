---
name: hud3-reconstruccion
description: "HUD rehecho con cuidado (2026-11-23): el HUD2 del paquete se veía horrible en Unreal; ahora malla analítica + material unlit con volumen horneado, sin luz direccional; lab web/hud-lab"
metadata:
  node_type: memory
  type: project
  originSessionId: 13762307-9df3-421c-8a78-38782b479a3a
  modified: 2026-11-23T19:28:26.994Z
---

**Pedido (2026-11-23).** Beltrán sobre el HUD2 (paquete ContenedorHUD v2, importado por el estudio V7 en `ObraV7/Modelos/ContenedorHUD`): *"se ve horrible en unreal, blanco y plano. Las normales están malísimas y se ve la malla en la parte transparente... volver a construirlo con cuidado"*. Y además: *"quedó con unas sombras feas... esto va sin directional light. La idea de armar por piezas es darle sensación de 3D"*.

**Causa.** La malla salía de un SDF mallado con surface nets y diezmado. Eso dejaba triángulos irregulares, normales con ruido y una lámina con malla visible. Encima, el material se iluminaba con luces de la escena.

**Hecho:**
- **Generador** `VR_Test/Saved/ClaudeScripts/HUD3/scripts/gen_hud3.py` (Blender sin interfaz). Mismo diseño que la v9 aprobada.
  - Cada pieza es su propia isla: cara L/R (banda superior + parche CDT plano), marco L/R, membrana L/R (torneadas), canto L/R, espalda L/R, lámina y 5 gotas.
  - Normales exactas.
  - Ventana con contorno EXACTO: recta + arco concéntrico a la cuna + empalme r 0,12. El SDF aproximado dejaba esquinas poligonales y muescas oscuras.
  - Oclusión horneada por vértice (BVH, 48 rayos).
  - Unos 34,6k triángulos.
- **Lab** `web/hud-lab` (puerto 8769). Muestra **la misma malla** (`hud_mesh.bin`) con **el mismo material unlit** que va a Unreal:
  - el color de cada pieza × la oclusión × arriba más claro × costados más oscuros × una "luz suave fija al HUD" desde arriba a la izquierda;
  - la junta sale del canal de distancia `jd`.
  - No hay luces de escena.

**Why:** sin luz direccional, el 3D sale de las piezas, las juntas y el volumen horneado. Nada debe depender de las luces de la escena.

**Después (mismo día):** contenedor rehecho y la carga en 3 opciones (A canal, B segmentos, C líneas); Beltrán eligió **B** (segmentos: atrás sin carga, adelante y del color de su etapa al cargar; sus valores en `web/hud-lab/presets/Beltran_2026-11-23.json`), almas con el shader de Alma en el lab, armado por grupos (primero lo blanco del frente; el interior de las piezas en su color, no oscuro). *"Super. Ahí está. Guarda y deja listo para yo decirle al Director que importe"* → 📦 `ParaImportar/HUD3` (LEEME con el contrato del material; tracker `.claude/skills/blender-3d/assets/hud3.md`); video y fotos en `D:\Studio\02_Proyectos\06_VR Development\Soul Charger - Modelos nuevos/8 HUD y contenedor/`.

**How to apply:**
- Paquete LISTO; Beltrán le dice al Director que importe (no mandarlo yo).
- Si pide cambios: lab (gen_hud4.py → web/hud-lab) y después export_hud4.py + verify_hud4.py.
- Ver [[contenedor-hud-paquete-listo]] y [[scan-lab-plataforma-manos]].
