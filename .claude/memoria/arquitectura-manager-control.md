---
name: arquitectura-manager-control
description: "Arquitectura de destino definida por Beltrán (2026-09-03): cada mecánica con su Manager (conecta el sistema al pawn/controller) y sus Controls (los elementos reactivos), sobre un Controller que es el único que conoce al pawn; las 2 reglas que la sostienen"
metadata: 
  node_type: memory
  type: feedback
  originSessionId: 52a7d0ba-460a-4366-be6e-d3a9094f6b8e
  modified: 2026-09-04T20:20:34.394Z
---

**El esquema es de Beltrán, textual (2026-09-03)**, y es la evolución natural de [[mecanicas-exportables-mandato]]:

> Controller: conecta los controles al pawn y sus manos. · Breath: Manager (conecta el sistema con pawn y controller) + Control (elemento reactivo al breath). · Heart: Manager + Control (los elementos que se mueven con heart). · Mind: Manager (recibe el OSC de calm) + Control (objeto o Niagara reactivo). · Attracting: Manager (beam Niagara + line trace selector) + Control (secuenciador + objetos seleccionables). · Drawing: Manager (sistema de dibujo anclado a pawn y controller).

**Why:** quiere que traer una mecánica a cualquier level/experiencia sea "llamar al manager que ya existe y configurar algún parámetro". La jornada del 2026-09-03 demostró el costo de no tenerlo: dos enchufes de la misma mecánica (sensor y rig) divergieron en silencio (material por parámetro, acción de input) y cada divergencia costó una pasada de visor.

**How to apply — las 2 reglas que lo sostienen:**
1. **El Manager publica señales (variables públicas + dispatchers); el Control las consume. Un manager, N controles.** El Manager no sabe qué controles existen. Precedente ya funcionando: `BP_Elevator_SC` consume `OnBeatPulse` del sensor.
2. **Solo el Controller conoce al pawn.** Los managers le piden la mano/marker al Controller; el contrato actual es `FindHand` por nombre de componente (`HandRight`/`HandLeft`). Cambiar de pawn = ajustar un solo BP.

Más las reglas heredadas del mandato: el Manager no contiene lógica de etapa (metas/práctica/director = capa de cada experiencia), trae input propio desconectable (default `IA_Shoot_*` + verbos públicos `Press()`/`Release()`), y viaja como carpeta-paquete con página en `docs/`.

**Estado (actualizado 2026-09-04)**: 🟢 **la página de arquitectura YA EXISTE en el repo: [`docs/MECANICAS-PORTABLES.md`](../../../Desktop/Alma%20Digital%20Studio/Projects/VR%20Unreal/docs/MECANICAS-PORTABLES.md)** — es lo canónico, esta memoria es solo el apunte. Y **el Manager de Drawing ya está separado**: se llama **`BPC_DrawTool`** (ActorComponent, no "BP_Draw_Manager"), con `BP_ControllerRig` de primer consumidor; la paleta también quedó desatada del pawn. Falta su visor.
👉 **Orden restante: Breath → Heart/Mind.** No re-extraer Drawing: ya está hecho, ver [[estado-2026-09-04-mecanicas-portables]].
