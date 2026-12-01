---
name: verificacion-post-write-y-asercion-espacial
description: "Las 3 lecciones de método del 2026-08-14 (jornada HUD/guión) — post-write read+sweep obligatorio, aserciones espaciales cazan bugs de magnitud, y comparar contra el asset que YA funciona"
metadata: 
  node_type: memory
  type: feedback
  originSessionId: f8f2f181-4537-40c0-8161-46462ad3a165
  modified: 2026-08-14T16:09:47.647Z
---

Tres lecciones de la jornada del guión + HUD (2026-08-14), canónicas en el repo (`gotchas.md` cosecha 2026-08-14, #8-#13):

1. **Después de CADA `write_graph_dsl`: leer el grafo Y correr el barrido de huérfanos.** La trampa del `IsValid` en expresión (grafo roto que compila verde) me mordió DOS VECES EL MISMO DÍA, con la gotcha ya escrita por mí horas antes. El sweep con `deleted >> remaining` es el detector; el compile verde no prueba nada.

2. **Las aserciones espaciales por log ganan a los logs de flujo.** "HUD attacheado OK" decía verdad y mentía: attacheado sí, a 4,5 cm del ojo (offset multiplicado por la escala 0.15 del padre). `VerifyHudPose` (distancia HUD→cámara 1 s después del attach) cazó ese bug Y el de la escala 0.0004 (100× chico). Todo objeto posicionado relativo al usuario merece su verificación numérica permanente.

3. **Ante "no se ve / no funciona": comparar campo a campo contra el asset equivalente que YA funciona** (regla del proyecto que volvió a pagar): el `Panel` de `BP_Instructions` reveló en una sola comparación que la escala iba 100× mal. Y **la observación de Beltrán le gana a mi teoría**: yo afirmé "los WidgetComponent no renderizan en editor" — falso; él lo sabía por sus instrucciones.

**Why:** hoy se perdieron ~2 horas entre fantasmas e invisibles que estas tres prácticas, aplicadas de entrada, habrían evitado.
**How to apply:** write → read → sweep como un solo paso atómico; toda pieza head-relative o user-relative recibe su log de pose; ante síntomas visuales, diff contra el gemelo sano ANTES de teorizar.

Relacionado: [[debugging-instrumento-sin-validar]] · [[verificar-estado-estable-no-spawn]] · [[soul-charger-declarado-no-aplicado]]
