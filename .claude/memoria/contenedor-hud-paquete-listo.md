---
name: contenedor-hud-paquete-listo
description: Contenedor de la proto ameba + HUD nuevo (piedra en capas) empaquetados v2 en ParaImportar/ContenedorHUD (2026-11-23): sin texturas, cuna cóncava fija, sin peso; al Director solo cuando Beltrán diga
metadata:
  node_type: memory
  type: project
  originSessionId: 13762307-9df3-421c-8a78-38782b479a3a
  modified: 2026-11-22T23:50:10.417Z
---

El CONTENEDOR (reemplaza al anillo de carga: cuna donde se hunde la ameba + 5 cargas en GOTA horario) y el HUD nuevo (píldora con un contenedor por extremo y ventana del EEG máxima translúcida) quedaron empaquetados el 2026-11-23: "guarda este modelo listo para que el director lo integre".

- Paquete v2: `VR_Test/Saved/ClaudeScripts/ParaImportar/ContenedorHUD/`. Contiene SK con morphs de aparición y 2 animaciones, piezas estáticas, LEEME y la prueba reimportada.
  - **Sin texturas:** las juntas salen de los canales UV.
  - **Sin peso:** Beltrán dijo *"olvidate de la membrana, que simplemente tenga una forma cóncava donde encaje el proto soul"*.
  - El v1 (texturas horneadas) salió "pésimo".
- Sin esferas: la ameba y el dato de la etapa entran desde Unreal.
- HUD exportado PLANO: la curva = el WPO del HUD de hoy (`HudCurve` +56, extremos hacia el usuario). El "−30" del tracker viejo estaba desactualizado.
- Tracker: `.claude/skills/blender-3d/assets/contenedor-hud.md`; fuentes `tools/bp_fuentes/Contenedor/`.

**Why:** Beltrán separa modelar de integrar; el Director integra cuando él lo pide.

**How to apply:** no tocar Unreal ni pasarlo al Director hasta que lo diga. Si hay cambios: `export_contenedor2.py -- ambos` (~10 s) + `verify_contenedor.py` (~45 s por pieza).

**Lección:** llevó más de 2 horas, y Beltrán reclamó *"llevamos más de dos horas en un modelo básico"*. Ante una función que falla 2 veces (el peso), recortar o proponer otra vía, no seguir parchando. Ver [[hall-v9-paquete-listo]].
