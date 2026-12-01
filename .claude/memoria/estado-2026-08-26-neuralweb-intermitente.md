---
name: estado-2026-08-26-neuralweb-intermitente
description: "La red neuronal de Loving vuelve a verse (recompile de Alma+NeuralWeb) pero quedó una intermitencia SIN CAUSA en el disparador — el plan de caza está diseñado en el tracker, sin ejecutar"
metadata: 
  node_type: memory
  type: project
  originSessionId: 23602ad6-1fce-470a-afa8-6038d1dee126
  modified: 2026-08-26T16:57:23.471Z
---

**2026-08-26 (noche):** Beltrán reportó "el Niagara de Loving no aparece". Se resolvió el síntoma y él lo confirmó en visor, pero **la causa raíz NO está cerrada**.

- Lo que se hizo: `compile_blueprint` de `BP_Alma_SC` + `BP_NeuralWeb_SC` (cero cambios de grafo) y guardar. Tras eso funcionó en 3 corridas viewport y en la corrida VR final de Beltrán.
- 🔴 **Lo abierto:** una corrida VR *posterior* al recompile volvió a fallar (log 16:47) y la siguiente funcionó. En la fallida, `CurrentVO==21` fue falso ~18 s de ticks seguidos sin ningún `Accessed None`. Es **una moneda por corrida, no una carrera de un frame**. Descartado con evidencia: segunda Alma en sublevels (grep), AlmaRef nulo, defaults sucios.
- **La firma en el log de una corrida fallida:** `NEURALWEB: se fue, destruyo` SIN un `NEURALWEB: nace` antes.
- **El plan de caza quedó diseñado y sin ejecutar** (print de armado en `WatchAlma`, con los refs de nodos ya verificados): detalle en el tracker del repo → `.claude/skills/unreal-vr/blueprints/NS_NeuralWeb_SC.md`, sección "2026-08-26 (noche)".

**Why:** si reaparece "no se ve la red" en visor o APK, NO es regresión nueva: es esta intermitencia conocida. No repetir el ciclo de diagnóstico desde cero.

**How to apply:** ante el síntoma, mirar primero la firma en el log; si es la misma, ejecutar el plan del tracker (sembrar el print) en vez de re-teorizar. Relacionado: [[verificar-estado-estable-no-spawn]], [[buscar-por-sintoma-no-por-hipotesis]].
