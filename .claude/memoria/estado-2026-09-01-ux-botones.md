---
name: estado-2026-09-01-ux-botones
description: "Jornada de UX: reveal de Recognizing, espera del panel del titulo, zona de toque en CAJA y tope visual de la mano en botones y timbre; validado en visor salvo el timbre"
metadata:
  type: project
---

Jornada del **2026-09-01** sobre `MapsV2`, rama `core/esqueleto`. Todo el detalle tecnico es
**canonico en el repo** (`blueprints/BP_Elevator_SC.md`, `BP_InstructionsPanel_SC.md`, `BP_Bell.md`);
aca solo queda el estado y lo que no se deduce de ahi.

**Cuatro cosas cerradas, en orden:**
1. **Recognizing**: los meshes de abajo nacen escondidos y aparecen al llegar al centro de la sala
   (`ElvHide` / `ElvReveal` + `RevealDist` en `BP_Elevator_SC`). ⬜ **sin probar** — no se pudo correr
   porque `DebugStartRoom` esta en 5 y no se toca (ver [[no-tocar-flags-debug-del-director]]).
2. **Panel del titulo**: `ShowDelay` = 3,5 s antes de aparecer. Los dos botones no necesitaron nada
   porque ya seguian el `bVisible` del panel. ⬜ sin probar.
3. **Zona de toque en CAJA orientada** (reemplaza la esfera) con gizmo `BoxComponent` verde que se ve
   y se ajusta en el viewport. 🟢 **validado en visor por Beltran** ("funciona").
4. **Tope visual de la mano**: la mano dibujada se apoya en el boton en vez de atravesarlo.
   🟢 **validado en visor** ("Funciona. Buen trabajo") en los botones · ⬜ **el timbre falta probar**.

**Lo que hay que saber para seguir:**
- 🔴 **`BP_VRPawn_SC` NO se toco.** El truco funciona porque `HandRight`/`HandLeft` **cuelgan de sus
  MotionController**: se mueve el mesh y la posicion trackeada queda intacta, asi que el touch, el
  dibujo y el grab siguen leyendo la mano verdadera. Si alguna vez hay que reemplazar esos
  componentes, se reapuntan dos accesores y listo; cambiar solo el **mesh** adentro no rompe nada
  (pero obliga a reafinar `HandStopBias`).
- **Una sola perilla gobierna las dos cosas**: `TouchOffset.z` mueve a la vez donde empieza el
  contacto y donde frena la mano, y el gizmo lo dibuja. Decision de diseno tomada justo por eso.
- Beltran eligio explicitamente que **`TouchRadius` siga siendo el tamano** y que la forma viva en un
  vector aparte (`TouchShape`, proporciones) — no queria una variable huerfana en el panel.
- **Nada commiteado** desde `d09c318`.

**Pendientes suyos:** visor del timbre y de las dos cosas sin probar; y `HandStopBias` es la perilla
de afinado fino si la mano frena en el lugar equivocado.
