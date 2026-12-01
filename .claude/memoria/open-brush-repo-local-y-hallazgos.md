---
name: open-brush-repo-local-y-hallazgos
description: "El repo de Open Brush (Tilt Brush) está clonado local fuera del git; la variedad de sus 83 pinceles viene de 6 familias de generador, no de texturas"
metadata:
  node_type: memory
  type: reference
  originSessionId: fcd33757-7487-4097-a5d2-26c86f53db0d
  modified: 2026-09-25T13:04:58.637Z
---

**Repo clonado en `C:\Users\beltr\Desktop\Alma Digital Studio\Projects\open-brush`** — a propósito FUERA del git de Soul Charger (`Recursos/` no está en `.gitignore`, clonar ahí lo ensuciaría). Clon sparse de 16 MB. Se puede hacer `grep` sobre todo el código fuente.

Cuál repo: **`icosa-foundation/open-brush`** es el vivo y el principal. `googlevr/tilt-brush` está archivado (2021) y sirve de control histórico. **`open-brush-toolkit`** documenta cómo cada pincel se dibuja *fuera de Unity* → el más pertinente para replicar en Unreal. `open-blocks` es otra app, no aplica.

**Licencia: Apache 2.0 incluidas las 72 texturas de pincel.** Uso comercial OK conservando el aviso. Lo restringido es solo la marca "Tilt Brush" (nombre y logo).

**El hallazgo:** de sus 83 pinceles, **36 (43%) son cinta plana texturizada** igual a la nuestra; la variedad sale de **6 familias de generador** (QuadStrip, Tube, Hull, Spray, GeniusParticles, FlatGeometry), no de texturas. Beltrán tenía razón al desconfiar de mi afirmación anterior, y su intuición fue exacta: dijo que el único que se notaba distinto era el de puntitos — ese es Splatter, el único de los cinco que en Tilt Brush usa otro generador.

**Lo que vale más que los pinceles:** Tilt Brush **nunca reconstruye la malla**. Cada `Knot` es dueño de una tajada `[iVert, iVert+nVert)` de un pool persistente y solo esa tajada se reescribe. Nuestro `BP_Stroke` llama `CreateMeshSection` por punto → recrea el buffer de GPU entero, trabajo cuadrático. Su límite blando es 9000 vértices: al pasarlo cortan el trazo y empiezan otro (el troceado es la respuesta oficial, no un truco).

Otros tres que nos faltan: presión del gatillo → tamaño/opacidad/**espaciado**; suavizado de presión **por distancia** (`k = 0.1^(d/0.20m)`, no por tiempo como nuestro `SpeedTau`); suavizado de posición con kernel (1,2,1)/4 aplicado retroactivamente al nudo de atrás.

El gatillo de la Quest es analógico por hardware — que llegue como Axis1D o Boolean **es decisión nuestra al configurar el Input Action**, no un límite.

Todo el detalle verificado contra el código en `.claude/skills/unreal-vr/references/tiltbrush-brush-architecture.md`. Relacionado: [[estado-2026-09-24-3a-dibujo-neural-canvas]], [[estado-2026-09-24-4a-draw-director]], [[funcion-nueva-no-degrada-aprobada]].
