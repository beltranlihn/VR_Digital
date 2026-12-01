---
name: estado-2026-09-25-4a-pincel-tiltbrush
description: Pincel construido de cero como lo hace Tilt Brush en Neural Canvas — motor, herramienta, pawn y nivel aislado, compilando, sin visor
metadata:
  type: project
---

Pedido de Beltrán: *"dejemos de lado el blueprint que nosotros construimos y construye uno nuevo de cero exactamente como lo haría Tilt Brush… me interesa que probemos un sistema que ya está testeado."* Réplica de `BaseBrushScript` + `GeometryBrush` + `FlatGeometryBrush` leídos del repo clonado.

**Listo y compilando, en `/Game/Drawing/TB/`:** `BP_TBStroke` (15 funciones) · `M_TBRibbon_NC` · `BPC_TBTool_NC` · `BP_TBPawn` · nivel **`/Game/Drawing/Maps/L_TBTest`** (duplicado de `L_DrawTest`, pawn viejo sacado con permiso, aislado). **`L_DrawTest` y la cinta aprobada intactos.**

Lo que trae que no teníamos: `ComputeSurfaceFrameNew` (dos cross mezclados + transporte paralelo → la cinta no se da vuelta ni colapsa al tirar el pincel hacia uno) · presión → tamaño, opacidad **y espaciado** · suavizado de presión **por distancia** (`0.1^(d/20cm)`, no por tiempo) · tangente por diferencia central · **recorte por auto-intersección** (el anti-arrugas) · límite de crecimiento del ancho · segundo suavizado (0.3,0.4,0.3) · `u += TileRate·(largo/ancho)` — la textura en **anchos de pincel**, que es la causa exacta de "se ven todos como una textura estirada" · trozos como `MeshSection` propias que no se vuelven a tocar (O(N) en vez de O(N²)).

🟢 **Color y opacidad viajan en los VÉRTICES** como en Tilt Brush → **no hace falta un MID por trazo**, así que desaparece el problema de draw calls anotado como riesgo para Quest en `BPC_DrawTool_NC.md`.

**Todo el pipeline salió sin una sola rama, solo con `select`** — el parser no admite varios `if` dentro de un `for`, pero casi todo acá es elección de *valor*, no de ejecución.

🟢 **VALIDADO EN VISOR (2026-09-25).** Beltrán: *"El dibujo se siente muy fluido. Se pasó… se sintió de una como una mecánica mejor."* En la PRIMERA pasada, sin afinar y sin textura. La apuesta se confirma: el problema era la arquitectura, no la estética.

**Bug que encontró y ya está arreglado:** el trazo se ponía NEGRO pasado cierto largo. Cada trozo es una `MeshSection` nueva y `StartStroke` solo daba material a la **sección 0**; las siguientes caían en el material por defecto. `PushSection` ahora hace `SetMaterial(Mesh, <idx nuevo>, PaintMaterial)`. 💡 **La lección: un trozo nuevo NO es un trazo nuevo** — todo lo que se inicializa por trazo hay que revisarlo en el corte de trozo.



**Cerrado el 2026-09-25: mecánica APROBADA en visor** tras cuatro pasadas. Los tres bugs posteriores al primer OK salieron todos de **una optimización mía que Tilt Brush no tiene**: yo troceaba el trazo cada 64 nudos y ellos usan **una sola malla por trazo** (el límite de 9000 verts TERMINA el trazo, no lo parte). Beltrán me cortó con *"Arreglalo como lo solucionan en TiltBrush, no inventando"* y tenía razón: el arreglo fue **borrar el troceado** (`ChunkKnots` 64 → 4500 = 9000÷2), no parchearlo. Gotcha 386. 💡 **Una optimización propia encima de un sistema que se replica deja de ser una réplica.**

El cuarto bug (el gatillo quedaba colgado) fue lo mismo en otra cara: yo usaba **eventos** `Started`/`Completed` y TB **consulta el estado cada cuadro** (`GetCommand(Activate)`). Fix: el Tick del pawn consulta `Input|EnhancedActionValues|IA_Hand_IndexCurl_Right` (nodo puro, Float) y `GateStop` cierra si la presión < 0.08. Gotcha 387. Y de paso reincidí en los defaults de `AddMappingContext` (gotcha 388) — una regla que cité en mi propio tracker media hora antes sin aplicarla.

⬜ **Lo que falta, por orden:** respaldo (el backup manual es del 24 y todo `TB/` es posterior) · medición en device (sin troceado, cada cuadro regenera el trazo entero; si tironea, el fix fiel es `m_FirstChangedControlPoint`, NO volver a trocear) · texturas reales + los 6 pinceles planos · `HullBrush` · paleta con los 83 iconos.

Detalle en `blueprints/BP_TBStroke.md`. Tres asimetrías del DSL nuevas ahí (setter cruzado con `self` al final, el cast conserva el guión bajo, los eventos de Enhanced Input van por cirugía). Dos crashes en el camino: [[script-que-falla-borra-el-nivel]]. Investigación: [[open-brush-repo-local-y-hallazgos]].
