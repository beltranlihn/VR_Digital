---
name: estado-2026-09-03-rig-dibujo
description: "Estado al cierre del 2026-09-03: BP_ControllerRig DIBUJA con háptica, VALIDADO EN VISOR por Beltrán; anclaje agnóstico del pawn (FindHand), offsets horneados como default, perillas de visibilidad, y colocado en /Game/TestMeshes con el pawn de la obra; TODO SIN COMMITEAR"
metadata: 
  node_type: memory
  type: project
  originSessionId: 23cf0f4c-da35-4ef8-ac4d-63ee9a9afc07
  modified: 2026-09-04T20:20:49.627Z
---

Jornada en el **VR template** (`/Game/XRFramework/Levels/L_XRTemplate`, mismo proyecto `VR_Test`), no en la obra. Beltrán quería integrar meshes de mando propios y terminó siendo la prueba de fuego de la portabilidad ([[mecanicas-exportables-mandato]]).

## Lo que quedó construido: `BP_ControllerRig` (`/Game/BP_ControllerRig`)
Un actor por mano, **dos instancias colocadas y guardadas** en el nivel (`ControllerRig_R` en (−40, 25, 120), `ControllerRig_L` en (−40, −25, 120)). Componentes: `HandRef` (mano de Manny fantasma, `Hidden in Game`, **solo referencia visual para calzar en el viewport**) · `Controller` (mesh `/Game/ControllerR|L`) · `Breath` (`/Game/BreathR|L`) · `Marker` (esfera del motor a escala 0,02 = **2 cm**). El Construction Script elige el trío correcto según `bRightHand`, así se ve bien en el viewport sin Play.

En `BeginPlay`: `SetActorEnableCollision(false)` → Delay 0,2 → cast a `BP_XRPawn` → **attach de los 3 meshes al componente de la mano** (`HandLeft`/`HandRight`, que son de clase `BP_MannequinsXR`) con `KeepRelative` → `InitDraw`. La transform que Beltrán autora en el componente ES el offset respecto de la mano; la posición del actor en el mundo no importa.
🔴 Las manos del pawn (`BP_XRPawn.HandLeft/HandRight`) quedaron en **`Hidden in Game`** por pedido suyo, para ver solo el mando. Y él sacó del pawn los `ControllerL/R` y `BreathL/R` que había puesto a mano.

## El dibujo montado encima (SIN VERIFICAR)
Reusa **`BP_DrawCanvas` intacto** (`/Game/SoulCharger/Stages/Movement/`), que el rig spawnea en identidad. `DrawPress`/`DrawRelease` cuelgan de los eventos `IA_Attract_Right/Left` (los del `IMC_Touch`, que es el único IMC que mapea el gatillo **por mano**); `DrawTick` manda un `AddPoint` por frame **desde el centro del `Marker`**. Perillas por instancia: `DrawWidth` 1,8 · `DrawColor` · `bCanDraw`. Sin paleta, sin One-Euro, sin práctica, sin metas, sin fade — a pedido.

⬜ **Estado real: nunca dibujó EN VISOR.** La revisión de la tarde (2026-09-03) encontró y corrigió DOS bugs, con una pasada de visor de Beltrán en el medio:
1. **El material**: `BeginStroke` tiene un 5º parámetro `Mat` desde el port de Neural Canvas (2026-08-31) y el rig lo llamaba sin material → `SetMaterial(None)`. Fix: perilla **`DrawMat`** (default `M_Emissive_Inst`) cableada al pin, escrita en CDO + las 2 instancias y verificada.
2. 🔴 **El input — el que la pasada de visor desenmascaró** (log: `INIT` ×2, `PRESS` ×0): los eventos eran `IA_Attract_*` vía `IMC_Touch`, elegidos "en papel"; **en visor jamás dispararon en un actor**. Fix: reemplazados por **`IA_Shoot_Left/Right`** (Started→Press, Completed→Release), el camino probado del sensor/Instructions, que anda en cualquier nivel por los `IMC_Weapon_*` automáticos de `DefaultInput.ini`. El `AddMappingContext` pasó a `IMC_MenuTrigger` (clon del combo del sensor). La lección quedó canónica en `assets-existentes.md` §ZANJADO.

El print `RIGDRAW AX` por frame se borró con sus alimentadores. ✅ **Tras el fix de input, Beltrán en gafas: "Funciona"** — el rig DIBUJA desde el Marker con el gatillo. 🟡 Mismo día se agregó la **háptica continua** (clones textuales de `DrawHaptic`/`DrawHapOff` del sensor: `SetHapticsByValue(1.0, HapticAmp 0.25)` mientras `bDrawHeld`, flanco con `bWasDrawHap`; llamada al inicio de `DrawTick`), **sin probar en visor**. Dos trampas DSL nuevas quedaron en el tracker: la `b` de los bools se cae solo en forma completa (`Variables|Default|SetWasDrawHap`), y el read etiqueta la llamada local como `Class|BPSensorSoul|DrawHaptic` (falso — verificado con `get_node_infos`). Pendiente después de la háptica: pawn `BP_VRPawn_SC` (ofrecido por Beltrán), paleta en mano contraria, One-Euro si tiembla.

## Cierre de la tarde (2026-09-03) — la mecánica quedó PORTADA Y VALIDADA
Tras los dos fixes, **Beltrán en gafas: "Funciona"** (dibujo desde el Marker con gatillo, ambas manos), y luego **la háptica también: "Funcioan"**. Después, en la misma tarde:
1. **Anclaje agnóstico del pawn**: `FindHand(bRight)` busca en el pawn el SceneComponent de `GetObjectName` == "HandRight"/"HandLeft" — sin cast de clase. Verificado con **`BP_VRPawn_SC`** (el de la obra) en **`/Game/TestMeshes`**, donde Beltrán trabaja ahora con los 2 rigs colocados. Ese es el contrato del Controller: cualquier pawn con manos así nombradas.
2. **Offsets horneados como default** (su pedido): mano derecha en los templates SCS del BP, izquierda como espejo en el Construction Script (x/pitch/yaw invertidos). Rig nuevo = nace configurado; la derecha sigue autorable por gizmo y es la master del espejo.
3. **Perillas de visibilidad** `bShowController/Breath/Marker/Hand` (CS + BeginPlay para la mano del pawn).
⚠ Al reabrir `L_XRTemplate`: sus 2 rigs tendrán las `bShow*` en **false** (trampa de la instancia) — escribirlas en true.

Detalle técnico canónico: tracker `blueprints/BP_ControllerRig.md` + `gotchas.md` "Cosecha 2026-09-03" (templates SCS vs instancias) + `assets-existentes.md` §ZANJADO (IA_Attract nunca dispara en actores; lo probado es IA_Shoot).

## El plan vigente (acordado con Beltrán: "Vamos uno a uno. Probamos, y resolvemos")
La arquitectura de destino es [[arquitectura-manager-control]]. Orden: Drawing → Breath → Heart/Mind.
🟢 **DRAWING YA SE HIZO (2026-09-04)**: la herramienta se extrajo del modo 5 como **`BPC_DrawTool`** y este rig quedó de primer consumidor (ya **no** tiene canvas/filtro/háptica propios: llama `Setup`/`Press`/`Release`). También se le agregó `FindHandMC` y la paleta se desató del pawn. **No re-extraer.** Detalle: [[estado-2026-09-04-mecanicas-portables]] y el tracker `BP_ControllerRig.md`.
⬜ Restante: **Breath**, después Heart/Mind (ambos OSC), moviendo lo probado y no reescribiendo.

⚠ Nada de esto está commiteado. Rama `core/esqueleto`.
