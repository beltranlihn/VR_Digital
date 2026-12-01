---
name: hall-v9-paquete-listo
description: "Hall nuevo \"switch\" v9 cerrado por Beltrán (2026-11-22) y empaquetado en ParaImportar/Hall2; sin Alma; al Director solo cuando Beltrán diga"
metadata:
  node_type: memory
  type: project
  originSessionId: 13762307-9df3-421c-8a78-38782b479a3a
  modified: 2026-11-22T22:13:08.269Z
---

El Hall nuevo (cápsula "switch" + cúpula negra + interior de yeso cálido con óculo, 17 anillos de luz ámbar y la base de SU foto del plato, 2,5 m) quedó cerrado el 2026-11-22: "Guarda este modelo listo para que luego el director lo pueda integrar".

- Paquete: `VR_Test/Saved/ClaudeScripts/ParaImportar/Hall2/` (11 FBX `SM_Hall2_*_SC`, 4 texturas `T_Hall2_*_Luz` con la luz final horneada y el look del render, LEEME, piezas.json, preview con la verificación render vs reimportado).
- **Sin Alma**: "Alma sácala porque esa entrará desde Unreal".
- Tracker canónico: `.claude/skills/blender-3d/assets/hall2.md`; fuentes en `tools/bp_fuentes/Hall2/`.

**Why:** Beltrán separa "modelar en Blender" de "integrar en Unreal"; el Director integra cuando él lo pide.

**How to apply:** no pasar el paquete al Director ni tocar Unreal hasta que Beltrán lo diga. Si pide cambios del Hall, regenerar con `HL_EXPORT=1 HL_NCOL=128 HL_BAKE_SAMPLES=1024` (~23 min) y volver a correr `verify_hall2.py`. Ver [[sin-video-de-recorrido-solo-fotos]], [[mando-v2-en-capas]].
