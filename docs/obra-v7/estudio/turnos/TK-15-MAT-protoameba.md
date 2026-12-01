# TK-15 · MAT · protoameba con el shader de Alma Lab (V7-206) + juntas y gotas

> Plan antes del turno; acta al devolver. Diseño: `notas/MAT.md` §V7-010 (REV: aprobado con notas, 03:17). Acuerdos: DECISIONES #13, #15, M7, M8, D29.

## Plan
- **Objetivo:**
  1. **Parte A (antes de V7-204):** crear los materiales de la protoameba y las MI que las clases de MEC van a referenciar.
  2. Verificar el aspecto, el hover y el WPO en `Test_V7Modelos`.
  3. Mirar las juntas del contenedor y del HUD2 de cerca y de lejos (sin *Full Precision UVs*).
  4. Probar las gotas con valores de carga.
  5. **Parte B (después de V7-204, en un turno corto aparte o dentro del de QA):** en PIE, leer el material **efectivo** (`GetMaterial(0)` del `MeshComponent` del actor hijo **vivo**, no la plantilla) de `RingSoul` y `Sister` a ≥ 3 s, después de que el HUD los recrea, y del `Soul` del contenedor durante una carga. El pez lo verifica MEC en V7-204 (R15-b).
- **Tareas del tablero:** V7-206 (y los pendientes del acta de TK-04: juntas, gotas).
- **Riesgo:** B en la parte A (materiales nuevos + `Test_V7Modelos`). La parte B es solo lectura en PIE.
- **Revisión previa de REV:** **aprobado con notas** (R15-a: `bStartAsleep` = false en las 2 amebas de prueba; parte B: leer el material EFECTIVO después de la recreación; R15-b: el pez pasa a MEC en V7-204). Va después de QA TK-14. Notas de V7-010 ya atendidas:
  - P-a (la escala) sin cambio.
  - P-b: paso 2, lectura de `ApplyOnTop` y del Construction Script.
  - P-c: #13, #15, M7 y M8.
  - P-d: las amebas del HUD van con el padre opaco.
  - P-e: la normal se mira en la hoja.
- **Orden con MEC** (cuaderno de MAT, Traspasos): la parte A va **antes** de V7-204, porque `BP_ChargeSoulV7_SC`, `BP_HUDRingSoulV7_SC` y `BP_HUDSisterV7_SC` ponen en su plantilla MI que crea este turno. Si V7-204 tiene que ir antes, MEC usa las MI de hoy y cambia una línea de plantilla después de este turno; el cambio no es de diseño.
- **Assets que se CREAN** (todo en `/Game/SoulCharger/ObraV7/Materials/ProtoSoul/`):
  - `M_ProtoSoulV7_SC`: duplicado de `/Game/SoulCharger/Core/ProtoSoul/M_ProtoSoul`, opaco.
  - `M_ProtoSoulV7Top_SC`: duplicado de `.../M_ProtoSoul_HUD`, translúcido sin depth test, `Opacity` 1.
  - MI con **todos** los valores de las MI de hoy copiados (`FloatAmount`/`RotAmount` incluidos):
    - `MI_ChargeSoulV7_SC` (de `MI_ChargeSoul_SC`, padre V7);
    - `MI_ChargeSoulTopV7_SC` (de `MI_ChargeSoulTop_SC`, padre Top);
    - `MI_HUD2RingSoul_SC` y `MI_HUD2Sister_SC` (de `MI_HUDRingSoul_SC` y `MI_HUDSister_SC`, padre V7 opaco, REV P-d);
    - `MI_CreditStarV7_0..4` (de `MI_CreditStar_0..4`, padre V7).
  - Para probar: `MI_ContenedorCargaPrueba_SC` (padre `M_ContenedorCarga_SC`, `Charge_*` = 1, 1, 0,6, 0, 0 como el LEEME), solo en `Test_V7Modelos`.
- **Assets que se MODIFICAN:**
  - `Test_V7Modelos`: +1 `BP_ProtoSoul_SC` (`V7M_Proto`) con `Body` → `M_ProtoSoulV7_SC`, +1 `BP_ProtoSoul_SC` de comparación con el material de hoy, y el override de las gotas del actor `SkeletalMeshActor_2` con la MI de prueba. 19 → 21 actores.
  - **Ninguno fuera de `ObraV7/`.** Se **leen** sin modificar: `M_ProtoSoul`, `M_ProtoSoul_HUD`, las 9 MI de hoy, `BP_ProtoSoul_SC` (grafo).
- **No es de MAT** (lo hacen otros con estos materiales):
  - Las 3 hijas de solo datos y su `childActorClass` (MEC, V7-204).
  - El override del `Body` en las 5 almas `soul_pick` de `V7_Hall` y las estrellas de créditos del persistente V7 (INT).
- **Nivel abierto que necesito:** `Test_QuestCtrl` para crear los materiales; después `Test_V7Modelos`.
- **Fuentes y scripts ya escritos** (`VR_Test/Saved/ClaudeScripts/ObraV7/src/mat/`):
  - `proto_v7_mat.py` (modos `leer` → `duplicar` → `cirugia` → `instancias`) + `out/mat/plan_proto.json`.
  - `hlsl/ProtoMattePS.hlsl` compila con dxc (`dryrun_v7_mat.py`, TODO OK).
  - `cirugia` no cambia el Emissive si queda una entrada sin conectar.
- **Duración estimada:** 35 min.
- **Orden dentro del turno:**
  1. `get_current_level` · `IsPIERunning` · paquetes sucios. Validar las clases que usa `plan_proto` con `list_expression_classes` (lección de TK-04).
  2. **Solo lectura:** `MODE=leer`, para ver qué entra hoy al Emissive, la Opacity y el WPO de los dos maestros, y los valores de las 9 MI. Después `read_graph_dsl` de `BP_ProtoSoul_SC`: `UserConstructionScript` y `ApplyOnTop`, y quién llama a `ApplyOnTop` (P-b). Si el CS crea el MID **desde** `M_ProtoSoul` por literal, el override de instancia en el Hall no sirve: se anota y se lo pasa a INT; este turno sigue igual.
  3. `duplicar` → `cirugia` → recompile de los dos con corte del log → `instancias`.
  4. `Test_V7Modelos`: los dos `BP_ProtoSoul_SC` lado a lado con los colores de la ameba 0 (`protosoul_v3_values.json`). 🔴 R15-a: en las dos instancias `bStartAsleep` = **false** (arranca dormida e invisible: en Simulate la captura saldría vacía). Se relee después de ponerlo.
     - Capturas: reposo; hover forzado (`EdgeIntensity` × `HoverEdgeBoost` y `FresnelPower` = `HoverFresnelPower` puestos a mano en la MI de prueba, sin tocar el BP); de lado, para ver el borde.
     - En Simulate, 2 capturas separadas 3 s: el WPO sigue flotando y no se va de su lugar.
  5. Juntas: el contenedor y el HUD2 a 40 cm, 1,5 m y 3 m. Recorte ×2: la línea no se escalona ni titila. Si se escalona, el ancho mínimo por `fwidth` se ajusta en el material y se anota.
  6. Gotas: el override de prueba en el contenedor. Captura: arriba y derecha llenas, abajo a la derecha al 60 %, en sentido horario.
- **Cómo se verifica dentro del turno:**
  - log sin errores nuevos después del recompile final;
  - `cirugia` devuelve `entradas n de n` y `wpo_intacto` true;
  - MI copiadas: `copiados n de n` y los escalares releídos iguales a los de hoy;
  - hoja lado a lado en `ObraV7/caps/mat/proto_*.jpg`.
- **Punto seguro de corte:** después del paso 3 (materiales y MI guardados). Los pasos 4-6 son solo para mirar.
- **Guardado:** rutas explícitas: los de "se crean" + `Test_V7Modelos`. Nunca `save_assets([])`. `BP_ProtoSoul_SC` queda sucio solo por leerlo: **no se guarda**.

## Guion del turno (preparado 11:20, objetivo 30 min) — todo probado en seco
**Prueba en seco:**
- `src/mat/dryrun_proto.py`: **TODO OK**. Corre `proto_v7_mat.py` en los modos leer → duplicar → cirugía → instancias, **dos vueltas**, contra el editor simulado con un `M_ProtoSoul` falso. Comprueba que:
  - el Custom queda entre el color de hoy y el Emissive;
  - el WPO sigue igual y el original no se toca;
  - V7 queda opaco y sin Opacity, y Top queda con `Opacity` = parámetro;
  - la segunda vuelta no duplica expresiones y las MI copian todos los valores.
- `dryrun_v7_mat.py`: TODO OK (el HLSL compila con dxc).

**Llamadas, en orden** (los scripts no levantan nunca: `T()` con `BaseException`):
1. Lectura (directas): `get_current_level` · `IsPIERunning` · `is_dirty` del nivel abierto.
2. Script de **solo lectura**:
   - `list_expression_classes` de VertexNormalWS, CameraVectorWS, ScreenPosition, CollectionParameter y Custom. Si falta una, se para;
   - `proto_v7_mat.py` con `MODE=leer`.
   - Revisar: Emissive/Opacity/WPO de los dos originales, y que las 9 MI fuente existan y traigan valores.
3. `read_graph_dsl` (lectura) de `BP_ProtoSoul_SC:UserConstructionScript` y `:ApplyOnTop`, y `grep` de `ApplyOnTop` en el resultado (P-b). Volcado a `ObraV7/out/mat/protosoul_cs.txt`. No se guarda el BP.
4. **Duplicados con llamadas directas** (gotcha 383: duplicar no va dentro de un script): `AssetTools.duplicate` de `M_ProtoSoul` → `.../ProtoSoul/M_ProtoSoulV7_SC` y de `M_ProtoSoul_HUD` → `.../ProtoSoul/M_ProtoSoulV7Top_SC`. **Guardar** los dos.
5. Script `proto_v7_mat.py` con `MODE=cirugia`. Riesgo aceptado por tiempo: la cirugía va en script, como TK-04, que salió limpio. Mitigaciones:
   - clases validadas en el paso 2;
   - el script no cambia el Emissive si falta una entrada;
   - todo es sobre duplicados recién guardados.
   Después: `recompile` de los dos (llamadas directas) + corte del log → 0 errores → **guardar**.
6. Script `proto_v7_mat.py` con `MODE=instancias` (9 MI con los valores copiados) → releer 2 al azar → **guardar**.
7. **Mirar** en `Test_V7Modelos` (punto de corte seguro antes de esto). Antes de cargarlo: `is_dirty` del nivel abierto.
   - Dos `StaticMeshActor` con `/SC_Base/Meshes/SM_AlmaSphere` (la malla de `BP_ChargeSoul_SC`), uno con `MI_ChargeSoul_SC` (hoy) y otro con `MI_ChargeSoulV7_SC`, a z 150, escala 0,3. Uso estáticos y no `BP_ProtoSoul_SC`: no dependen de `bStartAsleep` (R15-a) ni del Construction Script. El material se pone con `set_properties overrideMaterials` sobre el componente y se relee.
   - `MI_ContenedorCargaPrueba_SC` (padre `M_ContenedorCarga_SC`, `Charge_*` = 1, 1, 0,6, 0, 0) como override del slot de gotas de `SkeletalMeshActor_2`.
   - Capturas (Unreal escribe el PNG): ameba de hoy y V7, de frente y de lado; gotas desde arriba; juntas del contenedor y del HUD2 a 40 cm, 1,5 m y 3 m. Hoja en `ObraV7/caps/mat/proto_*.jpg`.
8. Guardar `Test_V7Modelos` + la MI de prueba → `load_level Test_QuestCtrl` → devolución en TURNO.md + mensaje.

**Lista de guardado** (rutas explícitas):
- `/Game/SoulCharger/ObraV7/Materials/ProtoSoul/{M_ProtoSoulV7_SC, M_ProtoSoulV7Top_SC, MI_ChargeSoulV7_SC, MI_ChargeSoulTopV7_SC, MI_HUD2RingSoul_SC, MI_HUD2Sister_SC, MI_CreditStarV7_0, MI_CreditStarV7_1, MI_CreditStarV7_2, MI_CreditStarV7_3, MI_CreditStarV7_4}`;
- `/Game/SoulCharger/ObraV7/Materials/ContenedorHUD/MI_ContenedorCargaPrueba_SC`;
- `/Game/SoulCharger/ObraV7/Maps/Test_V7Modelos`.
- **NO** se guardan `BP_ProtoSoul_SC`, `M_ProtoSoul`, `M_ProtoSoul_HUD`, las MI de hoy (se leen) ni los sucios de otros.

**Conteo de actores:** `Test_V7Modelos` 19 → 21.

## Acta (11:05)
- **Turno 06:36-07:15 NO usado.** El aviso de "turno concedido" no le llegó a MAT, que siguió esperando en la cola (cuaderno, 06:40). Ninguna llamada al MCP `unreal` después de TK-04 (04:30).
- **Hecho:** nada en el editor. **Guardado:** nada. **Sucios míos:** ninguno. **PIE:** no lo arranqué. **Nivel:** el que haya dejado el turno anterior; no lo toqué.
- **Conteo de actores:** sin cambios.
- **Lo que necesita el siguiente:** este mismo plan, sin cambios, en un turno nuevo. Tiene que ir **antes** de MEC TK-17a (V7-204), que necesita las MI de este ticket.

## Acta (turno 2, 11:24)
- **Al empezar:** `Test_QuestCtrl` · PIE detenido · sucios ajenos: los 5 de lectura de INT (no tocados).
- **Hecho:**
  - Pasos 1-2, lectura:
    - las 6 clases de nodo existen;
    - `M_ProtoSoul`: Emissive ← `Multiply_46`, Opacity ← `Saturate_0`, WPO ← `Add_20`. Translúcido, precisión Full. `M_ProtoSoul_HUD` igual, más `bDisableDepthTest`;
    - las 9 MI fuente existen (16 escalares + 7 vectores; las estrellas, 15 + 7).
  - Paso 3 (P-b de REV), **cerrado**:
    - el Construction Script de `BP_ProtoSoul_SC` hace `CreateDynamicMaterialInstance(Body)` **sin material fuente**, o sea, desde el material que tenga el componente: el override de instancia en el Hall **sí sirve** (traspaso a INT);
    - `ApplyOnTop` existe pero **nadie la llama** (ni dentro ni fuera del BP).
    - Volcado: `ObraV7/out/mat/protosoul_grafos.txt`.
  - Paso 4: dos duplicados con llamadas directas, guardados.
  - Paso 5, cirugía: `13 de 13` entradas en los dos; Emissive = `ProtoMattePS` con el color de hoy (`Multiply_46`) como Alb.
    - V7: `BLEND_Opaque`, Opacity desconectada.
    - Top: translúcido sin depth test, Opacity = parámetro 1.
    - WPO intacto en los dos.
    - Recompile con corte del log (línea 3.139.304): **0 errores**. Guardados.
  - Paso 6: 9 MI con **todos** los valores copiados (23 de 23; estrellas 22 de 22). `FloatScale` releído igual que hoy (0,5 / 0,05 / 0,1). Guardadas. **Punto seguro alcanzado.**
  - Paso 7, para mirar:
    - `MI_ContenedorCargaPrueba_SC` (`Charge_*` 1, 1, 0,6, 0, 0, releídos), como override de las gotas de `SkeletalMeshActor_2`;
    - dos `SM_AlmaSphere` (hoy / V7, escala 0,3), con override releído.
- **Lo que se ve:**
  - `caps/mat/proto_hoja.jpg`, fila 1: la ameba de hoy es una burbuja translúcida con filo magenta; la V7 es mate opaca lila-celeste con luz y sombra. Conserva la forma (WPO) y el color de su ameba.
  - `caps/mat/proto_gotas_obl.jpg`: las 5 gotas en sentido horario (azul, rojo, violeta, durazno, verde). Las cargadas (azul, rojo, violeta) se ven saturadas y las vacías en pastel. La junta oscura y la espalda celeste también se ven.
  - ⚠ La luz de las gotas cargadas se lee como **color, no como brillo**, y el 60 % de la violeta no se distingue bien a esta distancia. Ajuste si hace falta: `Intensity` (4) o `Hot` del MPC. Se juzga con la carga real en V7-204.
- **No concluyente:** las juntas a 1,5 m y 3 m. En la captura del editor el objeto ocupa pocos píxeles y lo tapan los íconos del editor. A 40 cm no hay escalón. Sin *Full Precision UVs* queda **sin probar a distancia: se mira en el visor**.
- **Conteo de actores:** `Test_V7Modelos` 19 → 21. `Test_QuestCtrl`: sin cambios.
- **Guardado con rutas explícitas:** `/Game/SoulCharger/ObraV7/Materials/ProtoSoul/{M_ProtoSoulV7_SC, M_ProtoSoulV7Top_SC, MI_ChargeSoulV7_SC, MI_ChargeSoulTopV7_SC, MI_HUD2RingSoul_SC, MI_HUD2Sister_SC, MI_CreditStarV7_0..4}` · `/Game/SoulCharger/ObraV7/Materials/ContenedorHUD/MI_ContenedorCargaPrueba_SC` · `/Game/SoulCharger/ObraV7/Maps/Test_V7Modelos`.
- **Sucios que quedan:** `BP_ProtoSoul_SC` (solo por leer su grafo: **NO guardar**) + los 5 de INT.
- **Banderas de prueba:** no se tocó ninguna. **PIE:** detenido. **Nivel al devolver:** `Test_QuestCtrl`.
- **Lo que necesita el siguiente:**
  - MEC (TK-17a): las MI ya existen; las rutas están en mi Traspasos.
  - INT: override del `Body` de las 5 `soul_pick` → `M_ProtoSoulV7_SC` (el CS lo respeta); las estrellas, si las quiere mate.
  - Parte B (material efectivo en PIE, después de V7-204): pendiente.

## Parte B · plan (preparado sin editor; entra después de MEC TK-17b, ~13:05, 20 min) — CAMBIÓ: pasa a REV
**Qué cambió desde el plan aprobado** (por el acta de MEC 17a): la plantilla heredada (`Body`) de una clase hija **no se escribe por MCP**, así que las "hijas de solo datos" (#13, #15, M7) no se pueden armar con `OverrideMaterials`. Además, la ameba del contenedor **ya sale V7** por `V7SoulMat`/`V7Sorts` de `BP_ChargeFxV7_SC` (MEC). Quedan sin V7 las dos del HUD (`RingSoul`, `Sister`) y la del pez.
**Propuesta (DECISIONES M10):** tres hijas mínimas, cada una con **un solo nodo** en su Construction Script: `SetMaterial(Body, 0, <MI V7>)`. UE corre primero el CS del padre y después el de la hija, en cada construcción (también cuando el ChildActor se recrea en runtime). Así el único escritor del material es la clase. Los colores del alma los sigue escribiendo `ApplySoulLook` con los mismos nombres.
- `/Game/SoulCharger/ObraV7/Blueprints/BP_HUDRingSoulV7_SC` (padre `BP_HUDRingSoul_SC`) → `MI_HUD2RingSoul_SC`.
- `/Game/SoulCharger/ObraV7/Blueprints/BP_HUDSisterV7_SC` (padre `BP_HUDSister_SC`) → `MI_HUD2Sister_SC`.
- `/Game/SoulCharger/ObraV7/Blueprints/BP_ChargeSoulV7_SC` (padre `BP_ChargeSoul_SC`) → `MI_ChargeSoulV7_SC`. Solo para el pez (R15-b). **Condición:** `BP_ChargeSoul_SC` tiene un `SetMaterial` en su grafo. Si cambia el material en runtime por literal, esta clase no alcanza: se para y se le avisa a MEC.
- Fuentes: `src/mat/bp/BP_*V7_SC_CS.dsl` (sin los comentarios al escribir).
- Rol: son BPs (campo de MEC), pero los asigna el director a esta parte B. Sin tocar ningún BP existente. Tracker de cada una al terminar.
**Guion (20 min):**
1. `get_current_level` (tiene que ser `Test_QuestCtrl`, nivel neutro para estructura) · `IsPIERunning` · sucios.
2. Lectura: `list_graphs` + `read_graph_dsl` de `BP_HUDRingSoul_SC`, `BP_HUDSister_SC` y `BP_ChargeSoul_SC`, a `out/mat/amebas_grafos.txt`. Se confirma el nombre del componente de la malla (`Body`) y que nada escriba el material en runtime. Si algo no coincide, se corta.
3. `BlueprintTools.create` de cada hija (llamadas directas), `write_graph_dsl` del CS (grafo nuevo y vacío) y `compile_blueprint` → 0 errores → guardar con rutas.
4. Verificación sin director:
   - colocar una de cada en `Test_V7Modelos`, leer el material **efectivo** del `Body` (`GetMaterial(0)` = la MI V7) y quitarlas (21 → 24 → 21);
   - o dejarlas, si REV prefiere la evidencia guardada.
5. Guardar, `Test_QuestCtrl`, devolución.
**Lo que queda para MEC (una línea por componente, en su próximo turno o como cierre de 17b):** `childActorClass` de `RingSoul`/`Sister` en `BP_SoulHUD3DV7_SC` = las hijas nuevas. El pez (`BP_SoulFish_SC_C_0` del persistente V7): su ChildActor = `BP_ChargeSoulV7_SC` por dato de instancia (#15). **La prueba de la parte B** (material efectivo a ≥ 3 s, después de la recreación, en PIE del persistente V7) va con la de QA de V7-204.

### Parte B · condiciones de REV (M10 aprobado con condiciones, 12:55) y cómo se cumplen
1. **`Parent: Construction Script` ANTES del `SetMaterial`, y el CS del padre vacío (confirmarlo en la lectura).**
   - Paso 2: se lee el CS de `BP_HUDRingSoul_SC`, `BP_HUDSister_SC` y `BP_ChargeSoul_SC`, y se anota si está vacío.
   - Paso 3, sin `write_graph_dsl` (el CS de la hija recién creada no está vacío si trae el nodo del padre): `read_graph_dsl` del CS de la hija.
     - Si trae `Parent: ConstructionScript`: **cirugía** (`create_node` del `SetMaterial` + el getter de `Body`, `connect_pins` del `then` del nodo del padre al `execute` del `SetMaterial`, `set_pin_value` del material). Después se relee y queda `entrada → Parent → SetMaterial`.
     - Si no lo trae y el MCP no lo crea (MEC, #20: el nodo `Parent:` no se ofrece en `find_node_types`): **se para esa hija** y se pregunta al director/REV. No se escribe un CS sin la llamada al padre.
2. **Material efectivo en PIE, después de la recreación.**
   - En este turno: Simulate en `Test_V7Modelos` con una instancia suelta de cada hija; a los 3 s se lee `GetMaterial(0)` del `Body` del actor **del mundo de PIE**. Es la prueba de que el CS corre al construir en juego.
   - La lectura **después de la recreación del ChildActor dentro del HUD** necesita que MEC ponga las clases en `BP_SoulHUD3DV7_SC`. Si MEC lo hizo en 17b, se mide en el PIE del persistente V7 (`RingSoul`/`Sister` a 1 s y a ≥ 4 s). Si no, queda para la prueba de QA de V7-204 y se escribe "sin probar: falta childActorClass".
3. **`BP_ChargeSoul_SC` sin `SetMaterial`:** se confirma en la lectura del paso 2 (`grep` del volcado).

## Acta parte B (12:32)
- **Al empezar:** `L_SoulCharger_V7` (lo dejó MEC), sin cambios (`is_dirty` false) · PIE detenido. Se pasó a `Test_QuestCtrl` para la estructura de los BPs.
- **Paso 2, lectura** (`out/mat/amebas_grafos.txt`):
  - el CS de `BP_HUDRingSoul_SC`, `BP_HUDSister_SC` y `BP_ChargeSoul_SC` está **vacío** (`(fn ConstructionScript ())`);
  - el EventGraph de las tres solo late por escala;
  - **ningún `SetMaterial`, `CreateDynamicMaterialInstance` ni `Set*ParameterValue`**, tampoco en `BP_ChargeSoul_SC` (condición de REV cumplida);
  - el componente de la malla es `Body`.
- **Paso 3:**
  - Creadas `BP_HUDRingSoulV7_SC`, `BP_HUDSisterV7_SC` y `BP_ChargeSoulV7_SC` en `/Game/SoulCharger/ObraV7/Blueprints/`. Cada una trae el nodo `Parent: ConstructionScript`.
  - Cirugía, sin `write_graph_dsl`: `entrada → Parent: ConstructionScript → SetMaterial(Body, 0, MI V7)`, releído con `read_graph_dsl`.
  - Compilan con `warnings_as_errors`. Guardadas.
- **Paso 4, verificación:**
  - una instancia suelta de cada una en `Test_V7Modelos` (21 → 24; quedan como evidencia);
  - Simulate de 4 s;
  - `overrideMaterials[0]` del `Body` **en el mundo de PIE** (`UEDPIE_0_…`) = `MI_HUD2RingSoul_SC`, `MI_HUD2Sister_SC` y `MI_ChargeSoulV7_SC`, iguales a los del editor;
  - sin errores de runtime en el log.
- **No hecho (va a QA en V7-204):** el material efectivo dentro del HUD y del pez después de la recreación del ChildActor. Necesita que MEC ponga estas clases en `RingSoul`/`Sister` de `BP_SoulHUD3DV7_SC` y en el ChildActor del pez.
- **Guardado con rutas:** las 3 clases + `/Game/SoulCharger/ObraV7/Maps/Test_V7Modelos`.
- **Sucios que quedan (NO guardar):** `BP_HUDRingSoul_SC`, `BP_HUDSister_SC`, `BP_ChargeSoul_SC` (por crear hijas de ellas y leerlas), `BP_ProtoSoul_SC`, `BP_TBDirector_NC` + los 5 de INT.
- **PIE:** detenido. **Nivel al devolver:** `Test_QuestCtrl`. **Trackers:** `.claude/skills/unreal-vr/blueprints/BP_HUDRingSoulV7_SC.md`, `BP_HUDSisterV7_SC.md`, `BP_ChargeSoulV7_SC.md`.
