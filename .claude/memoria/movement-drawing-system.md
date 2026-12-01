---
name: movement-drawing-system
description: "Sistema de dibujo 3D para el stage Movement (interior de la ameba, bakeable + persistible por usuario). Decisión: procedural mesh ribbon (NO Niagara). Algoritmo de referencia extraído del TiltBrush propio del usuario (PincelA_AddPoint)."
metadata: 
  node_type: memory
  type: project
  originSessionId: 4b0907d9-32b8-4c00-a286-fa51146be8e3
  modified: 2026-07-22T10:21:19.768Z
---

El stage **Movement** de Soul Charger será un **sistema de dibujo 3D** (el usuario dibuja el **interior de su ameba**). Requisito duro: el dibujo debe **guardarse por usuario** para mostrar las amebas de distintas personas → necesita geometría **bakeable/persistible**. Ver [[soul-charger-stages-progress]]. Inspiración: Tilt Brush / Open Brush (ambos Unity; en Unreal se construye).

## Decisión de arquitectura (confirmada)
- **Procedural Mesh ribbon** (NO Niagara). Niagara genera geometría efímera en GPU que no se puede extraer ni serializar → no sirve para bakear. Con procedural mesh sos **dueño de los vértices** → serializás y reconstruís. El usuario confirmó por experiencia propia: "lo que mejor funcionaba era el procedural".
- **Cada cosa en su BP**, sin sobrecargar el pawn — ver [[bp-una-responsabilidad-pawn-liviano]].
- Recursos oficiales de bake/persistencia y trade-offs: en el research previo (CopyMeshToStaticMesh es editor-only; en runtime se serializan los datos y se reconstruye; RealtimeMeshComponent > ProceduralMeshComponent en perf).

## 🎯 Algoritmo de referencia — `PincelA_AddPoint` (del TiltBrush propio del usuario)
Revisado por MCP el 2026-07-22 en el proyecto **Neural Canvas** (`/Game/Drawing/BP/BP_Stroke`). Es un **ribbon plano incremental**. Rearmar LIMPIO en Soul Charger (no migrar el .uasset — arrastra todo el VRTemplate).

**Estado (arrays + vars):** `Points`, `Vertices`, `Triangles`, `Normals`, `UVs`/`UV_Array` (buffers del ProceduralMesh) + `TotalDistance`, `LastLocation`, `LastControllerUp`, `LastDirection`, `IsDrawing`, `StrokeWidth`, `MinDistance`.

**`StartStroke(startLoc)`:** limpia arrays, `IsDrawing=true`, `AddPoint(startLoc)`, play + fadeIn audio del pincel.

**`AddPoint(newLoc, controllerUp, overrideWidth)`** — el corazón:
1. `dir = normalize(newLoc − lastPoint)`.
2. `side = normalize(cross(dir, controllerUp)) * StrokeWidth` → la cinta se orienta con el **up del mando** (pinceles planos tipo Tilt Brush).
3. **Decimación:** si `distance(newLoc, lastPoint) < MinDistance` → no agrega punto.
4. Agrega **2 vértices** por punto: `newLoc + side` y `newLoc − side`.
5. Agrega **2 normales** (dir, y la invertida `*-1` para doble cara).
6. Agrega **2 UVs**: U=0 y U=1 (ancho), **V = TotalDistance** → textura fluye a lo largo del trazo (clave para pinceles texturados).
7. `TotalDistance += longitud del segmento`.
8. Cose **triángulos** con el par de vértices anterior (2 tris por quad).
9. `CreateMeshSection(StrokeMesh, 0, Vertices, Triangles, Normals, UVs)` incremental.
10. Material dinámico: `SetScalarParameterValue("StrokeLength", TotalDistance)` y `("ShrinkAmount", -StrokeWidth)` → animación de revelado + taper.
11. Actualiza `LastControllerUp / LastDirection / LastLocation`.

**`EndStroke()`:** `IsDrawing=false`, fadeOut + stop audio.

**Driver:** el `VRPawn` llama `AddPoint` cada tick mientras el trigger está apretado. El punto de dibujo = una **"Sphere"** en el pawn (la punta del pincel). El pawn spawnea **un BP_Stroke por pincel** y le pasa el **color al spawnear**.

## Segunda familia de pincel (opcional) — ISM stamping
Pincel B/C del mismo proyecto: timer 0.1s + gate `MinDistanceMesh` → `AddInstance` en un **InstancedStaticMesh** con rotación/escala random. Ideal para pinceles de **confeti/partícula/estrellas**; ISM = 1 draw call; las transforms también se serializan. Buena 2ª familia.

## Extras que valen la pena
- **Audio + háptico por pincel** mientras dibujás (play/fadeIn al empezar, fadeOut/stop al soltar; háptico por punto/estampa) → feedback orgánico.
- **`SceneCapture2D`** que fotografía el dibujo (en un TargetPoint "SceneCapture", ShowOnlyActor = el stroke) → **thumbnails para mostrar las amebas de distintos usuarios**.

## ⭐ Color picker (rueda HSV) — del Drawing Toolkit, para la PALETA de Movement
Patrón muy usable para elegir color apuntando (el usuario lo marcó como valioso). Mecánica (de `BP_BrushSetting`):
- Rueda de color **circular** (widget/quad con textura de color wheel). Se apunta con el mando → la **colisión da UV (X,Y) ∈ [0,1]** (`FindCollisionUV`, requiere "Support UV From Hit Results" en Project Settings).
- Convertir UV a coords de disco centrado: `ClampX = map(X, 0..1, -1..1)`, `ClampY = map(Y, 0..1, -1..1)`.
- **Hue = Atan2(ClampY, ClampX)** (grados → mapeado a 0-360).
- **Saturación = length(ClampX, ClampY)** (distancia al centro, 0..1).
- **Value/brillo = un slider aparte** (`SliderBar_ColorValue`).
- **Color final = `HSVtoRGB(Hue, Sat, Value)`** → se setea en el material del pincel (param vector "Brush Color") + preview de UI. Un **"DotPoint"** se mueve a la posición apuntada como feedback visual.
- Bonus del mismo widget: sliders **Size/Opacity/Rotation** (`MapRangeClamped` a rangos del pincel → params del material) y **selector de forma de punta** que cicla 5 texturas (Basic/Soft/Charcoal/Chisel/Ink) vía param de textura "BrushTipShape".

**En 5.8 / para nosotros:** la matemática (UV→disco→atan2/length→HSVtoRGB) es idéntica en 5.8. En VR world-space: la rueda es un **widget/quad world-space**; el "apuntar" = laser del mando (line trace + FindCollisionUV) o, si la paleta va en la mano, tocar con la otra mano. Es EL patrón de selección de color para nuestra paleta de pinceles. (Complementa el enfoque data-driven `DA_Brush` que ya teníamos pensado.)

## Plan (cuando encaremos Movement)
- Rearmar UN `BP_Stroke` limpio con el ribbon ProcMesh (Pincel A) + serialización de los arrays a SaveGame por trazo (rebuild al cargar).
- **Optimizaciones** sobre el original: `UpdateMeshSection` en vez de `CreateMeshSection` completo en cada punto; evaluar RealtimeMeshComponent; **materiales unlit emisivos** para Quest; **buenas texturas** (el UV-a-lo-largo ya lo soporta); merge de trazos al finalizar.
- Dirección del usuario: explorar pinceles procedurales de este tipo, optimizarlos y complementar con buenas texturas → apuntar a algo lindo.
- El material dinámico (StrokeLength/ShrinkAmount) rehacerlo unlit para Quest.

## Comparación de proyectos de la biblioteca de Epic (uno a la vez por MCP)
⚠ Vienen de versiones viejas → interesa la **lógica/elementos y cómo se harían en 5.8**, no copiar nodos. Abrir cada uno con el server MCP arrancado (`ModelContextProtocol.StartServer 8000` o auto-start).

- **Drawing Toolkit** (revisado 2026-07-22): 🔴 **NO sirve para el core.** Es **pintura 2D sobre paneles (render target)**, no mesh 3D en espacio libre. `BP_Pen` hace LineTrace → si pega en `BP_DrawingPanel`, pinta `M_Brush` en la UV de colisión con `BeginDrawCanvasToRenderTarget`/`DrawMaterial`. Output = textura, no geometría. Transferible solo: (a) técnica de **render-target painting** por si queremos pintar una superficie plana algún día (la API sigue igual en 5.8); (b) patrón de **brush settings (size/opacity/angle/color) + UI** y **color picker por UV** para inspirar la paleta. VR viejo (attach a hand_r, FlipFlop) → en 5.8 Enhanced Input + XR pawn.
- **3D Draw** (revisado 2026-07-22): 🟡 **Mejor arquitectura de los 3, pero NO bakeable ni persistente.** La lógica de dibujo vive en un **COMPONENTE** `BP_DrawComp` (no en el pawn — coincide con [[bp-una-responsabilidad-pawn-liviano]]), con `BP_DrawingsManager` central (pool de DrawPoints, perf, multiplayer) y **decimación por distancia** (`DidCursorExceedDistanceThreshold`). PERO los pinceles (`SFX_*`) son **ParticleSystems de Cascade** → trazo = partículas (efímero, como Niagara, no bakeable), y **NO hay SaveGame** (sin persistencia). **Jugada:** tomar la ESTRUCTURA (componente `BP_DrawComp` + manager + decimación + pincel-como-asset + los 6 modelos de herramienta: Crayon/InkPen/SprayCan/PaintBrush/MagicWand/MagicStick) y combinarla con el **motor de geometría del ribbon ProcMesh (Proyecto 1)** + **nuestra persistencia SaveGame**. Cascade deprecado en 5.8 pero da igual (no usamos su render).
- **GDXR Ultimate template** (revisado 2026-07-22): 🟢 **No tiene dibujo**, pero aporta **framework de interacción VR moderno** (base VRTemplate UE5 + Enhanced Input, pawn `VRCharacter`). Gema: **`C_GrabComponent`** — grab **por componente** (se agrega a cualquier actor) con `GrabType` (Free/Snap/Custom) y `E_Hands`; el patrón correcto para agarrar la herramienta de dibujo/paleta/props, mejor que los attach ad-hoc (FlipFlop) de los proyectos viejos. También: botones/sliders/palancas/válvula/joystick (`BP_SlidingButton`, `BP_Slider`, `BP_SwitchLever`, `BP_CrankValve`, `BP_JoyStick`), cajón (`BP_SlidingDraw`), "insertar para activar" (`BP_CardReader`+`BP_KeyCard`), one/two-hand grab, menú world-space. Adoptar el PATRÓN del `C_GrabComponent` (integrarlo al XR pawn propio — ver skill `vr-pawn` — no reemplazar el pawn). Útil para interacción GENERAL de Soul Charger, no solo Movement.

## 🧭 Síntesis provisional (tras 3 proyectos)
El mejor sistema para Movement = **combinación**: arquitectura de **3D Draw** (componente `BP_DrawComp` + `DrawingsManager` + decimación + multi-pincel + modelos de herramienta) × geometría **ribbon ProceduralMesh** del **Proyecto 1** (bakeable) × **color picker HSV** del **Drawing Toolkit** × **persistencia SaveGame propia** (serializar arrays por trazo). Todo unlit + buenas texturas para Quest. Ninguno de los descargados trae persistencia — eso lo armamos nosotros.
