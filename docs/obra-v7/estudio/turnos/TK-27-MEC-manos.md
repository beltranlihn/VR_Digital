# TK-27 · MEC · la mano de Inner Canvas en la V7 (pedido de Beltrán, 12:40)

## Plan
- **Objetivo:** en la V7 la mano es la de Inner Canvas (v8, "Perfecto" de Beltrán el 11-12), en lugar de la del VR template. **Copia** de lo que ya anda en `BP_ICFlow_IC` (tracker `.claude/skills/unreal-vr/blueprints/InnerCanvas.md`, sección "Mano nueva de Inner Canvas", FINAL; fuente `VR_Test/Saved/ClaudeScripts/InnerCanvas/ic_flow2_dsl.py`: `FHands` final, `EnsureHands`, el bloque del índice de `FlowTick` y el `EnableInput` de `FBoot`). No se reinventa nada.
- **Tareas del tablero:** nueva (fuera de la lista V7; pedido directo).
- **Riesgo:** B según la cola de TURNO (actor nuevo, pasivo, el pawn no se toca). Pasa por REV igual por los dos puntos de abajo.
- **Assets que se CREAN:** `/Game/SoulCharger/ObraV7/Blueprints/BP_ManosV7_SC` (Actor, una sola responsabilidad).
- **Assets que se MODIFICAN:** `L_SoulCharger_V7` (+1 actor `ManosV7`) y las celdas `V7_*` que tengan ensayo propio (+1 actor con tag `TestOnly`, que la Obra descarta al cargar la celda).
- **El pawn (`BP_VRPawn_SC`) NO se toca.** En **runtime**, sobre sus componentes `HandRight`/`HandLeft`: malla `/Game/InnerCanvas/Hands/SKM_ICMano8_R`/`_L`, material `MI_Hand_SC` (el de manos de la Obra) y escala 0,9 (`FHands`, reintentado por `EnsureHands` hasta que existe el pawn). En cada Tick: `ABP_MannequinsXR.PoseAlphaIndexCurl` con `FInterpTo` (16) hacia `IA_Shoot_Right/Left`, porque `IA_Hand_IndexCurl` no llega (OpenXR: `IMC_Weapon` a 1000 le gana).
- **Dependencia de otro proyecto:** usa `SKM_ICMano8_R/L` de `/Game/InnerCanvas/Hands/` (de Inner Canvas, CLAUDE.md §3.b: no se mueve ni se borra). Licencia: "Free Pack – VR Hands" de PolyOne Studio, **CC-BY 4.0: hay que darle crédito**. Queda como **duda para Beltrán** (el director: NAR no toca los créditos).
- **Nivel abierto que necesito:** `Test_QuestCtrl` (leer y crear) → `L_SoulCharger_V7` → cada celda con ensayo.
- **Script:** `VR_Test/Saved/ClaudeScripts/ObraV7/src/mec/tk27_manos.py`, fases `leer` → `crear` → `colocar` (con `NIVEL`). Idempotente. Probado en seco (`seco.py`): las tres fases sin errores de Python, paréntesis del DSL balanceados y el bloque del índice **idéntico** al de `ic_flow2_dsl.py` (comparado sin espacios).
- **Duración estimada:** ~10 min (leer 2 · crear 3 · colocar en el persistente y las celdas 3 · PIE 2).

### Dos puntos para REV (los mira la fase `leer` antes de escribir)
1. **¿Dos escritores del índice?** `BP_VRPawn_SC.uasset` contiene `PoseAlphaIndexCurl`: el pawn también lo escribe. En IC anduvo junto al pawn, lo que sugiere que el pawn lo escribe por un evento de `IA_Hand_IndexCurl` (que nunca llega). La fase `leer` vuelca el grafo del pawn donde aparece (`out/tk27_pawn_<grafo>.dsl.txt`). **Si lo escribe en el Tick, se para** y se ve con REV antes de crear nada.
2. **¿Alguien más cambia la malla o el material de la mano?** Nombran `HandRight`: `BP_UserTool_SC`, `BP_HeartManager_SC`, `BP_BreathRig_SC`, `BP_SoulPicker_SC`, `BP_ObraV7_SC`, `BP_MindDirector_SC`. La fase `leer` busca `SetSkeletalMesh`/`SetSkinnedAsset`/`SetMaterial` en cada uno. Si alguno escribe la malla de la mano, se para. `FHands` corre **una vez**, igual que en IC: no compite cuadro a cuadro. Leer la posición o cambiar la visibilidad no choca.

### Verificación (en el turno, input sin visor)
- PIE de `L_SoulCharger_V7` (`DebugStart` 12): a ≥ 3 s, `HandRight`/`HandLeft` del pawn con `SKM_ICMano8_R/L`, `MI_Hand_SC` (o su MID) y escala 0,9 (valores **efectivos**). Lo mismo con `DebugStart` 22 (latido: la mano al pecho) y 42 (Attracting, el mando en la mano).
- Índice: con `IA_Shoot` sin apretar, `PoseAlphaIndexCurl` → 0 en los dos `ABP_MannequinsXR`. El gatillo real va al **visor** (Beltrán, ~10 min).
- Que no haya `Accessed None` de `ManosTick`/`FHands` en el log; 1 solo `BP_ManosV7_SC` vivo en el mundo de la Obra (el de la celda se descarta por `TestOnly`).
- Conteo de actores por nivel (+1); guardado con rutas explícitas.

### Vuelta atrás
Quitar los `BP_ManosV7_SC` colocados (ticket con conteo): la mano vuelve a la del pawn, sin nada más que deshacer.

### REV 12:44: aprobado con condición (aplicada 12:45)
- En Hall, Entering y Recognizing el pawn escribe el índice **por eventos de `IA_Hand_IndexCurl`** (no en Tick), y ahí `IA_Shoot` no llega: con solo `IA_Shoot` mi Tick lo pisaría y el dedo quedaría abierto.
- **Arreglo:** el objetivo del `FInterpTo` es, por lado, `max(IA_Shoot ? 1 : 0, Clamp(IA_Hand_IndexCurl))`. Uso los nodos de valor tal como los usa `QCtrlHand` (`Input|EnhancedActionValues|GetIA_Hand_IndexCurl_Right/Left`). El bucle sobre las manos sigue siendo idéntico al de IC.
- Prueba en seco de nuevo: las tres fases sin errores, paréntesis balanceados (41/41) y la tabla del objetivo (gatillo 1 → 1; curl 0,7 → 0,7; nada → 0; curl 1,3 → 1).
- Verificación nueva en el turno: con `DebugStart` 12, `PoseAlphaIndexCurl` sigue el valor de `IA_Hand_IndexCurl` que escribe el pawn (sin bajarlo a 0 cada cuadro). El gatillo real, en el visor.

## Acta (MEC, 13:36)
- **leer:** ninguna de las 7 BP que nombran `HandRight` escribe la malla de la mano, salvo `BP_MindDirector_SC.MdHands`, que pone **la misma** mano IC v8 + `MI_Hand_SC` + 0,9: no hay choque. El índice del pawn va por eventos (dato de REV).
- **crear:** `/Game/SoulCharger/ObraV7/Blueprints/BP_ManosV7_SC` compila con 0 errores y no tiene grafos duplicados. BeginPlay → `ManosInit`; Tick → `ManosTick(DeltaSeconds)`. Corrección en el turno: el nodo del curl es `Input|EnhancedActionValues|IA_Hand_IndexCurl_Right/Left` (**sin** `Get`; ya corregido en el script).
- **colocar:** `L_SoulCharger_V7` 65 → 66 (`ManosV7`, sin tag); `V7_Hall` 65 → 66, `V7_Entering` 26 → 27, `V7_Recognizing` 20 → 21, `V7_Loving` 18 → 19, `V7_Attracting` 33 → 34 y `V7_Surrounding` 22 → 23, todos con `TestOnly`. Guardados con su ruta.
- **PIE** (persistente, `DebugStart` 12; StartPIE aparte y lecturas cortas): a los 15,9 s (fase 6) hay **1 solo** `BP_ManosV7_SC` vivo, y `HandRight`/`HandLeft` tienen `SKM_ICMano8_R/L`, `MI_Hand_SC` y escala 0,9. `HandR`/`HandL` = los grips. Ningún mensaje de `ManosTick`/`FHands` en el log. Banderas restauradas (−1 / 1 / true) y persistente guardado (66).
- **Sin verificar en el editor:** el índice con el gatillo o el curl real (en el PIE no llega input) → **visor (Beltrán)**.
