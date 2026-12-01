---
name: estado-2026-09-04-luz-y-nubes
description: "Jornada larga de Core/Light: haces v8.3, oceano de nubes v5 y BP_FogSlab_SC (niebla falsa) - todo aprobado y guardado. ATENCION: el nivel TestMeshes quedo sucio con un actor de Beltran movido; hay que reabrirlo descartando cambios"
metadata: 
  node_type: memory
  type: project
  originSessionId: 78fa47c4-5451-4aa8-8908-c9428a2d3987
  modified: 2026-09-04T09:20:13.489Z
---

Jornada 2026-09-03/04 (larga, iterando en vivo con Beltrán). Detalle técnico canónico en el repo: `blueprints/BP_LightShaft_SC.md` (v6→v8.2 + las 3 versiones del material de nube) y ~15 trampas nuevas en `gotchas.md` (cosechas bis/ter + Sine×2π + espejo Y del OBJ + literales muertos tras delete+reimport).

**Lo que quedó construido (Core/Light/, todo guardado y compilando):**
- `BP_LightShaft_SC` v8.2 — el sistema completo de haces: ShapeIndex (cono/cilindro/rect `SM_ShaftBox` denso), Spread (apertura WPO), láser con wobble, pozo/fuente con perspectiva y forma, bAutoFloor por trace, suelo ficticio, gradiente, apertura con forma, meshes bañados (MPC + `M_BeamReceiver_SC`), 7 categorías A-G de parámetros.
- `BP_CloudPlane_SC` v4 — el océano de nubes CALCADO del tutorial de Pitchfork (ver [[referencias-externas-se-leen]]): nodo Noise procedural + deriva 3D + DepthFade 400 + camera fade, plano 129×129. Todas las perillas expuestas (A - Nube). Aprobado por Beltrán con olas 4,2 m y paleta cálida de la obra, solo mar abajo.
- Composición en `/Game/TestMeshes` carpeta `LightShaftTest`: 6-7 haces + `CloudOcean` + velos + `NS_VoidDust` + cubo receptor.

**Segunda tanda del 2026-09-04 (Beltrán volvió a prender y pidió dos arreglos, ambos hechos y guardados):**
- Pozo de piso GIRADO respecto a la forma del haz → `BoxAngle` + `AspectX/AspectY` en `M_ApertureGlow_SC` y función nueva `ApplyGlowAspect` al final del UCS. Detalle canónico en el tracker (v8.3).
- Nube con "píxeles o recortes" → `VertexInterpolator` entre el nodo Noise y el color (el PS coloreaba en la posición POST-WPO). De regalo, el Noise pasó a por-vértice.
- 🔴 La lección cara del día: **un MID creado antes de que el material gane un parámetro nunca lo honra** (el valor se lee de vuelta en el MID y aun así no rendera) — se arregla recargando el nivel. Ver gotchas "Cosecha 2026-09-04".

**Tercera tanda del 2026-09-04 — `BP_FogSlab_SC` + `M_FogSlab_SC` (Core/Light), el exponential fog FALSO:**
Pedido de Beltrán con croquis: una losa que "genere un depth sobre todos los elementos que toca". Aprobado en tres pasadas ("funciona súper", "excelente"). Detalle canónico en el tracker nuevo `blueprints/BP_FogSlab_SC.md`; acá solo lo que no se deduce del repo:
- La idea que lo resolvió: **el mismo `DepthFade` con dos distancias** — chica = intersección blanda con los objetos, grande = espesor de niebla (lo lejano se lechea). No hizo falta `SceneDepth` ni nada dudoso en móvil.
- Las tres pasadas de feedback fueron: (1) tamaño en variables + borde configurable, (2) **"rectángulo con bordes difuminados, no círculo"** — el default de `EdgeRound` quedó en 0, (3) ondulación por WPO y después **más polígonos** → malla propia `SM_FogSlab` 257×257.
- 🟡 Nada de esto se probó en visor. El riesgo compartido con el haz y la nube sigue siendo el mismo: `DepthFade` en el APK.

**🔴 PENDIENTE QUE DEJÉ ABIERTO EN EL NIVEL (lo primero de la próxima sesión):**
El nivel `/Game/TestMeshes` está SUCIO: moví por error un actor de Beltrán (`StaticMeshActor_17`, label **`Cylinder`**) y **no puedo revertirlo** (no hay Undo por MCP y `load_level` se niega con cambios sin guardar). El nivel en disco está intacto porque NO lo guardé. La salida acordada: **Beltrán reabre el nivel descartando cambios** — eso devuelve el `Cylinder` y se lleva mi maqueta de prueba (4 actores en x=6000). Los assets nuevos sobreviven porque los guardé por ruta explícita. **Confirmar con él que ya lo hizo antes de tocar el nivel de nuevo.**

**Pendiente para la próxima:**
- Beltrán volvió a prender el mismo 09-04 y siguió trabajando: el juicio en EDITOR ya está dado y es bueno; lo que falta es el VISOR, para los tres sistemas (haz, nube, niebla).
- 🔴 Verificar en APK: nodo Noise (gradient-tex, sin verificar en mobile — plan B con `T_smoothCloudsNoise` documentado en tracker), DepthFade/CamFade, fill-rate del two-sided.
- Multi-haz del receptor MPC (hoy un solo `bDriveMPC`), rangos UIMin/UIMax (el MCP no los expone — tabla recomendada en el tracker), `SmokeStretch`.
- NADA commiteado de estas jornadas.
