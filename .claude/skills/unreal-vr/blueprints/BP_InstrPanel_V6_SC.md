# BP_InstrPanel_V6_SC — Soul Charger V6 · tracker

- **refPath**: `/Game/SoulCharger/ObraV6/Blueprints/BP_InstrPanel_V6_SC.BP_InstrPanel_V6_SC` · **parent**: Actor · **en nivel**: en producción NO (lo spawnean los guiones al abrir y lo destruyen al cerrar); para pruebas, `PanelV6_Test` en `ObraV6/Maps/Test_SoulV6` (`TestDemo` 0 = apagado, `bAutoDestroy` false).
- **Propósito**: el panel de instrucciones de todas las etapas (modelo Inner Canvas, plan §1.6, guion §2): marco translúcido, título, puntos de paso, una línea, etiquetas con línea y punto, y una maqueta con actores reales animados.
- **Estado (2026-11-21, T13)**: 🟢 marco, texto, puntos de paso y **maquetas 2, 3 y 7 probados en PIE** (capturas H0). Medido: el marco mide **137 × 75 cm a 150 cm** (`get_actor_bounds`: y ±68,5, z 52,5…127,5 con el actor a x 150). 🟡 `PanelStepOk`, `SetLive`, `PanelClose` (con y sin `GiveOut`) y `PanelLabel`: compilan, **sin ejercitar en PIE**. ⬜ Maquetas 1, 4, 5, 6 (Fase B3). ⬜ Visor.
- Fuentes: `VR_Test/Saved/ClaudeScripts/ObraV6/src/t13/` (`panel_spec.py`, `panel_src.dsl`, `gen_panel_dsl.py` → `panel_dsl.json`).

## Assets
- `ObraV6/Textures/T_V6Texts` (atlas, L 2048²) y `T_V6Instr_Torso` (importado como **gris = el alfa del PNG**: el PNG de P3 es blanco con alfa y la compresión `TC_Grayscale` del texto se lo comía). Ajustes copiados de `T_ICTexts` tal como están de verdad: `TEXTUREGROUP_World`, streaming permitido, mips del grupo, `TC_Grayscale`, sRGB off (el plan decía "grupo UI, sin streaming": `T_ICTexts` no lo tiene).
- `ObraV6/Materials/`: `M_V6Panel_SC` (= `M_ICPanel_IC`), `M_V6Text_SC` (= `M_ICText_IC`, `Tex` → `T_V6Texts`), `M_V6Mantle_SC` (= `M_ICMantle_IC`), `M_V6InstrFig_SC` (= copia de `M_ChargeHalo_SC`: aditivo, `Radius`, `Width`, `Fill`, `Inner`, `Flicker`, `Amount` (= el "Fade" del plan), `Color`), `MI_V6Torso_SC` (hijo de `M_V6Text_SC` con `Tex` = torso, `Rect` (0,0,1), `VS` 1).

## Componentes (planos; textos con giro (P0, Y90, R90) como Inner Canvas; actor: +X lejos de la persona, +Y derecha, +Z arriba)
`Frame` · `Title` · `Line` · `SD0..2` (puntos de paso) · `Fig0` (aro vivo / punto de luz) · `Fig1` (disco de la maqueta 2) · `Torso` · `Beam` (línea del láser) · `L0..5` (etiquetas) · `K0..5` (líneas) · `DA0..5` / `DB0..5` (puntos en ancla y punta) · `M0..4` (mantos de la paleta). Todos ocultos y sin colisión al nacer (R17).

## Variables (todas en la categoría **Default**, a propósito: así `PlaceLabels`, `MantleSet`, `DemoStep`, `LabTick`, `StrokeOut` se toman tal cual de `ic_tutor2_dsl.py`)
- **Perillas (instancia)**: `Dist` 150 · `Below` 2 · `FrameW` 137 · `FrameH` 75 · `FrameR` 6 · `FrameX` 7 · `FrameZ` 0 · `RimW` 0,45 · `FillA` 0,272 · `InT` 0,5 · `OutT` 0,45 · `PedScale` 1,8 · `PalScale` 0,91 · `DotD` 1,1 · `LabH` 5,8 (alto del plano de las etiquetas, = letra de 4 cm) · `LineW` 0,22 · `MSign` 1 · `GiveTime` 0,9 · `OkTime` 0,3 · `StepOkSound` (placeholder `ProtoSelect` hasta `SFX_V6_StepOk`) · `PalInSound` (`SND_IC_PaletteIn`) · `OutSound` (`SND_Demo_InOut`) · `bAutoDestroy` true · `AnchorTag` `v6_start` · `GiveTarget` · `LabB[6]` (puntas de las etiquetas) · `LabKeys2` (`e_point`, `e_trigger`) · `LabKeys7` (`e_color` … `e_trigger`) · `SlotA/SlotB` (colores de ranura = CDO de `BP_TBDirector_NC`; el panel no depende del director de dibujo).
- **Atlas** (CDO, desde `tools/obra_v6/out/texts_*_v6.json`): `Keys[30]`, `KRect[30]` (u0, v0, us), `KMeta[30]` (vs, aspecto, alto del plano en cm).
- **Prueba**: `TestDemo` (0 apagado; 2/3/7 abre esa maqueta a los 1,5 s), `TestTitle`, `TestLine`, `TestSteps`, `TestDone`.
- **Estado**: `bOpen`, `bClosing`, `bGiveOut`, `K` (0..1 de entrada/salida), `T`, `OutT0`, `OkT`, `LiveSet` (−1 = el aro respira solo), `DemoId`, `DemoT`, `DemoPrev`, `Steps`, `StepI`, `Yaw`, `GiveP0`, `Ped`, `Pal`, `Stroke`, `TB` (sin uso), `Pc`, `PedP`, `RestRot` (R 180), `DrawRot`, `TouchC`, `TouchB`, `On[6]`, `LabK[6]`, `Anch[6]`, arreglos de componentes `Labs/Lines/DotsA/DotsB/Mants/StepDots`.

## API
- `PanelOpen(TitleKey, Steps)`: se ubica a `Dist` al frente y `Below` bajo los ojos con el **yaw del actor con tag `AnchorTag`** (sin él, el de la cámara); título arriba a la izquierda; `Steps` > 1 muestra los puntos; entra en `InT`.
- `PanelLine(LineKey)` · `PanelLabel(Lab, bOn)` · `PanelDemo(Demo)` (2, 3, 7; otro = sin maqueta) · `SetLive(R)` (radio del aro de la maqueta 3/4; < 0 = respira solo) · `PanelStepOk()` (borde `Hover` `OkTime` s + sonido + avanza el punto) · `PanelClose(GiveOut)` (funde en `OutT`; con `GiveOut` y `GiveTarget` válido, `Fig0` vuela a `GiveTarget` en `GiveTime`; al terminar limpia la maqueta y, con `bAutoDestroy`, se destruye) · `bOpen`.
- 🔴 **Claves de texto** (`t_*`, `l_*`, `e_*`, `h_*`, `f_headset`): un **literal** pasado a una función propia del BP se pierde (dsl.md trampa 4). Desde los guiones, pasarlas **cableadas** (una variable `string` del guion con el valor puesto en la instancia o el CDO) y **leer el grafo** después de escribirlo; o hacer `set_pin_value` en el pin.

## Maquetas
| Id | Qué hace | Estado |
|---|---|---|
| 2 | mando a la izquierda apuntando a un disco a la derecha, línea fina que late con el gatillo (`SetTrigger(0,5 + 0,5·sin 5T)`), etiquetas *Point* (sobre la línea) y *Pull the trigger* (en el gatillo) | 🟢 PIE |
| 3 | torso (46 cm) + el mando que entra, se apoya plano bajo las costillas y sale (ciclo 7 s); un punto de luz que al apoyarse pasa a aro (respira 5 s o `SetLive`) | 🟢 PIE |
| 7 | la de Inner Canvas: paleta real a 0,91, mando a 1,8, 6 etiquetas (Color, Brush, Size, Undo, Redo, *Pull the trigger*) con mantos, y el trazo de `DemoStep` (ciclo de 9 s de etiquetas + 7,8 s de trazo) | 🟢 PIE |
| 1, 4, 5, 6 | sin hacer (Fase B3) | ⬜ |

## Trampas (T13)
- Dos `Utilities|IsValid` seguidos al nivel superior de una función: el DSL rechaza el segundo ("Unreachable code after branch"). `PlaySound2D` con un sonido nulo no falla: no hace falta el `IsValid`.
- `(- a b)` dentro de un `bind` que va a un pin `Alpha` dio "Could not connect pin ReturnValue to Alpha": forzar float con `Math|Float|Max(Float) (- a b) 0.0`.
- Ids que el DSL escribe con minúsculas: `Actor|GetAllActorswithTag`, `Utilities|Array|FindItem`, `Utilities|Time|GetGameTimeinSeconds`, `Math|Float|FInterpEaseinOut`. Validar todos los ids antes de escribir (`gen_panel_dsl.py` deja `_ids.json`).
- Para capturar lo que se ve en PIE: `EditorAppToolset.CaptureEditorImage` (todo el editor) y recortar el viewport; `CaptureViewport` con transform muestra el mundo del EDITOR, no el de PIE. Antes, cerrar ventanas que tapan: `SlateInspectorToolset.Windows(close)` (Message Log) y el botón "Content Drawer" (`Snapshot` → ref → `Click`).

## TODO / next
- Ejercitar `PanelStepOk`, `SetLive`, `PanelClose(true)` con los guiones (T20–T25).
- Maquetas 1, 4, 5, 6 (B3). Sonido `SFX_V6_StepOk` (T31).

## Session log
- 2026-11-21: esqueleto (P5).
- 2026-11-21 (agente Unreal, T13): construido; capturas H0 en `VR_Test/Saved/ClaudeScripts/ObraV6/caps/H0_panel_maquetas.png` (+ `t13_demo*_panel.png`).

## B3 (2026-11-21)
- Maquetas 1 y 4 (`Demo1`, `Demo1Tick`, `Demo4`, `Demo4Tick`) y `PanelDemo`/`DemoTick` reescritas desde `panel_b3.py`. Compila limpio. ⬜ Las maquetas 1 y 4 no tienen captura.

## 2026-11-21 · maquetas 5 y 6 (agente Unreal)
- Componentes nuevos: `Mote` y `Pt0`…`Pt5` (esferas con `M_MindMote_SC`, `bVisible` false; `PanelBoot` las oculta igual).
- `Demo5`/`Demo5Tick` (foco, Loving): un punto «ojo» (`Fig0`) a la izquierda y la linea de mirada (`Beam`), que llega a la amebita, se posa (la amebita se enciende y los 6 puntos se juntan) y a los 5 s se va hacia arriba. Ciclo de 8 s.
- `Demo6`/`Demo6Tick` (golpear el hang, Attracting): el mando (`Ped`) baja y toca el disco `Fig0`; onda chica, rebote, onda grande en `Fig1`. Ciclo de 4 s.
- `PanelDemo` y `DemoTick` tienen las ramas 5 y 6. Las llaman los guiones de Loving y Attracting con su `DemoId` (5 y 6) al abrir el panel.
- El aro de las maquetas 3 y 4 queda acotado entre 0,12 y 0,45 (`SetLive` con la respiracion cruda lo sacaba de escala). `MI_V6Torso_SC.Color` sube a 2,2 para darle mas presencia al torso.
- Capturas en `VR_Test/Saved/ClaudeScripts/ObraV6/caps/PANEL_<etapa>.png` y `PANEL_hoja.jpg`. En Entering y Recognizing tapa la vista un arco grande cerca de la camara. Es un artefacto del PIE sin visor arrancado con `DebugStage`: probablemente el anillo del alma no nacida, en el origen. Con `set_properties` en PIE no se pudo ocultar (`bHidden` y la escala de la raiz no se reflejan en el render).

## CORRECCIONES-1, resto (2026-11-21, agente Unreal)
- **Dibujo (5)**: `DemoTick` (== 7) → `Demo7Tick`. Se borraron 50 nodos de la cadena vieja.
  - `Demo7Play` corre **una sola vez**; el log lo confirma: `PANEL6 demo7: demostracion (una vez)` sale una vez.
  - Las teclas usan `SlotA`/`SlotB`, que llegan del guion.
