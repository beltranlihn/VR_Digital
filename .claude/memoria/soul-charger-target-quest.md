---
name: soul-charger-target-quest
description: "Soul Charger corre en Meta Quest 3 STANDALONE (APK Android), no en PC VR — cambia el renderer y todo lo demás"
metadata:
  node_type: memory
  type: project
  originSessionId: e992fe90-d886-4d7a-8c2a-ffb6ce3287c2
---

**Soul Charger tiene como target Meta Quest 3 STANDALONE (APK Android), no PC VR.** Confirmado por el usuario el 16/07/2026 y por el config (`bPackageForMetaQuest=True`, `vr.MobileMultiView=True`, `r.Mobile.ShadingPath=0`).

**Why:** El documento de diseño decía "Meta Quest (tethered a PC)" desde el día uno y **era falso**. Sobre esa premisa se investigaron y escribieron conclusiones enteras que hubo que tirar. El dato está en el `.ini` pero su significado no es obvio: la plantilla VR de Epic apila su bloque móvil **encima** de los defaults de escritorio de UE 5.8, así que el proyecto tiene a la vez `r.ForwardShading` (escritorio), Lumen, VSM, RayTracing y Substrate — **la mitad no corre en el APK** y miente sobre lo que hace el proyecto.

**How to apply:** Standalone = **renderer MÓVIL**. Antes de opinar de config, materiales, luces o presupuesto, leer [[unreal-blueprint-dsl]] y los references del skill `unreal-vr` (`materials-vr.md`, `lighting-quest.md`). Consecuencias que se olvidan:
- **No corren**: Lumen, Nanite, Virtual Shadow Maps, SSR, Distance Fields, Volumetric Fog. Ni `r.ForwardShading` (ese es el cvar de escritorio; en móvil manda `r.Mobile.ShadingPath`).
- **Presupuesto: 72 fps = 13.9 ms.** Fill-rate bound, no geometry bound (Quest 3 admite 700-1000 draw calls y 1.3-1.8M tris en carga liviana). Gastar polígonos sin miedo; gastar overdraw con cuidado.
- **`r.MobileHDR=False` apaga el tonemapper y TODO el post-procesado.** El compromiso con Multi-View que justifica ese ajuste **no existe en 5.8** — es folclore de UE4 verificado en el código. Con `MobileHDR=True` el Multi-View enciende solo el tonemap subpass por ~600 µs.
- **La VR Preview por Link NO sirve para juzgar color**: por Link el PC renderiza con el renderer de escritorio. Usar **Preview Rendering Level → Android Vulkan**.
- **El panel no distingue nada bajo 13/255** → los "vacíos oscuros" de la estética Turrell colapsan a negro plano. Hay que subir el piso de luminancia.
- **Todo horneado.** Los emisivos SÍ iluminan (es el mecanismo Turrell), y el target Android **no** bloquea el GPU Lightmass (el bloqueador es tener el Preview Rendering Level en móvil al hornear).
- **`TargetSDKVersion` debe ser 34** — 32 bloquea la subida a la tienda desde marzo 2026.
- El **OSC por WiFi sí funciona** en Quest (testeado por el usuario). No hay que replantear la arquitectura de señales por ser standalone.
