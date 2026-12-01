# TK-39 · MEC · lab v2: paleta interactiva, objetos nuevos en el editor, 5 flotantes, una pose por objeto (Beltrán 16:40, después de probar TK-38)

## Pedido (Beltrán, por el director)
1. **Paleta interactiva:** la paleta en la mano izquierda y el mando en la derecha. Con eso se tocan los botones y el fader. El mando lleva el **puntito** (la punta de dibujo, `SM_Tip` del TBDirector, como en el dibujo). Es la paleta V7 de TK-18b (`BP_TBPaletteV7_SC` + `BP_DrawPaletteV7_SC`), no el SK estático. El lab pasa a ser **el banco de prueba de TK-18b**.
2. **En el editor tienen que verse los objetos NUEVOS** (Construction Script, no solo en runtime), con perillas por instancia para mover la ubicación en la mano (loc, rot y escala por objeto), cada uno sobre una mano de referencia.
3. **5 flotantes:** mando R, mando L, sensor R, sensor L y paleta.
4. **Una perilla por objeto:** la derecha toma el valor y la izquierda, su espejo.

## Diseño

### A. Una sola fuente de las poses: `DA_PosesManoV7`
- **Clase** `ObraV7/Data/BP_PosesManoV7_SC` (hija de `PrimaryDataAsset`) y su **asset** `ObraV7/Data/DA_PosesManoV7`. Por objeto (Mando, Sensor, Paleta): `Pose<Obj>` (Transform, **lado derecho**, relativo al grip `MotionController<R>Grip`), `Espejo<Obj>` (int, ver B) y `Origen<Obj>` (texto: de qué rig salió). Además `PuntaPose` (Transform de la punta respecto del mando R) y `PuntaMalla`/`PuntaMat` (los de `SM_Tip` del TBDirector).
- **Valores iniciales** = `out/tk38_poses_final.json` (los copiados de los rigs en TK-38) + la punta leída del `TBDirector` de `V7_Surrounding`.
- **Quién la lee:** el lab, ahora. **Después**, en un ticket aparte, `BP_SeqRigV7_SC`, `BP_UserToolV7_SC` y `BP_TBDirectorV7_NC` (hoy cada uno tiene sus valores de instancia). Así, lo que Beltrán ajusta en el lab vale para toda la obra.
- **Cómo la edita Beltrán (la vía más simple con una fuente):** perillas **en la instancia del lab** (`PoseMando`, `PoseSensor`, `PosePaleta`, con 3D widget), que el Construction Script muestra al instante sobre las manos de referencia. Dos botones `CallInEditor` en el lab:
  - **`Cargar poses`**: DA → perillas (para empezar o deshacer);
  - **`Guardar poses`**: perillas → DA. Si la fase `sondear` muestra que una escritura de BP sobre el DA en el editor **no** lo marca sucio, guardar lo hago yo por MCP (`guardar_da`: copia y `save_assets` del DA).
- **En PIE el lab usa las perillas** (lo que Beltrán ve en el editor es lo que toma la mano). Si difieren del DA, al empezar avisa en pantalla: `POSES SIN GUARDAR EN DA_PosesManoV7`. Los rigs de la obra leen **solo** el DA.
- **Plan B**, si `sondear` muestra que el MCP no crea un asset de DataAsset: la fuente es el **CDO** de `BP_PosesManoV7_SC` (`GetClassDefaults`). Funciona igual y `set_properties` sobre el CDO ya está probado.

### B. El espejo (una perilla por objeto)
- El lado izquierdo **no se guarda**: `PoseL = Espejo(PoseR) ∘ K`, con `Espejo(loc, rot, esc)` = loc (x, −y, z), rot (p, −y, −r) y la escala igual. Es la conjugación por el plano XZ del grip, comprobada numéricamente (`Sy·R·Sy` = rotador (p, −y, −r)).
- `K` es la corrección local según cómo se hizo la malla del lado izquierdo (`Espejo<Obj>`):
  - **0 = malla simétrica, la misma en las dos manos** (sensor v4): `K` = identidad. Da los valores viejos del UserTool: R roll 90 → L roll −90, Y negada;
  - **1 = la malla L es el espejo X de la R** (mando v2: `export_mando2.py` usa `S = diag(−1, 1, 1)` para malla, reposo y tomas): `K` = giro local de 180° en Z. Comprobado: `Sy·T·Sx` = Espejo(T)·Rz(180), con determinante +1, sin escalas negativas;
  - **2 = la misma malla, asimétrica** (paleta): `K` = escala (1, −1, 1). Es el espejo de verdad, y el arte V7 lo compensa con `PiezasRaiz` (P18-1: escala X = signo del mundo), así que el texto se lee. **Ajuste MEC 17:00:** la perilla de la paleta guarda **su lado real, la izquierda** (la pose medida en el TBDirector, con escala positiva 0,529). La derecha, solo si `ManoPaleta` = 0, es `Espejo(PoseL)` con escala Y negativa (lo mismo que hace hoy `MirrorPalette`). Así Beltrán nunca ve una escala negativa en la perilla. Algebraicamente es la misma relación R ↔ L.
- Se verifica en PIE con la lectura de la pose relativa al grip L, y con un recorte de las dos manos de referencia (C).

### C. En el editor: los objetos nuevos y las manos de referencia (Construction Script)
- 🔴 **Condición de REV (17:00): nada de ChildActor.** Sus hijos correrían BeginPlay en PIE (sonidos, el arte de la paleta) antes de que `LabInit` los destruyera. La vista previa son **mallas** (`StaticMeshComponent`, y `SkeletalMeshComponent` solo para las manos) con **`bHiddenInGame` true**, así que en el juego no existen a la vista. Ningún grafo de juego las toca.
- El lab gana **componentes nativos** (se agregan por MCP con el nivel neutro abierto):
  - **la receta de cada objeto** sale de la fase `sondear` (parte `objs`): de cada BP de ANI (`BP_ObjMandoR/LV7_SC`, `BP_ObjSensorV7_SC`) y del arte V7 de la paleta (`BP_DrawPaletteV7_SC`: plato + 11 piezas de `piezas.json`) se leen las `StaticMeshComponent` (malla, materiales, relativa al actor). Las piezas que en el juego son SK (armado) se muestran con su malla estática equivalente, la pieza armada;
  - **5 flotantes de vista previa:** por ranura, una raíz `PF<k>` (Scene) en `Base<k>` (perilla Transform con 3D widget, reemplaza a los TargetPoint) y debajo las mallas de su receta;
  - **banco de manos**, a la derecha de los flotantes: 3 pares (mando, sensor, paleta). Cada mano es un `GR<Obj><R/L>` (Scene, el grip de referencia) con la **malla de la mano de IC** (`SKM_ICMano8_R/L`, `MI_Hand_SC`, escala 0,9 como `BP_ManosV7_SC`) en la misma relativa que `HandRight`/`HandLeft` tienen bajo el grip en el pawn (R leída en PIE: (−2,98; 3,5; 4,56), rot (25; 0; 90); la L se lee). Encima, una raíz `PO<Obj><R/L>` en `PoseR` o en `PoseL` (B) con las mallas de su receta. En el mando R va también la punta (`PrevPunta`, `SM_Tip`, en `PuntaPose`).
- **Construction Script** → `LabPrev()`: escribe las transformadas de `PF<k>` y `PO<Obj><R/L>`, y de la punta, a partir de las perillas. Es el **único escritor** de la vista previa: si Beltrán mueve una perilla o un 3D widget, se ve al instante. Las mallas no se escriben en el CS (son fijas, puestas por MCP); solo se mueven las raíces.
- **En el juego:** las mallas de vista previa siguen ocultas (`bHiddenInGame`) y `LabInit` no las toca. Los 5 objetos de juego se spawnean como hoy. Para no cargar en vano: `PF*`/`GR*`/`PO*` sin colisión y sin sombra.
- Se verifica con un recorte del editor (`CaptureViewport`, que aquí sí sirve: es el mundo del editor), comparado con la captura de Simulate de TK-38.

### D. Los 5 flotantes, cada uno con su mano
| Ranura | Objeto | Clase | Mano | Pose |
|---|---|---|---|---|
| 0 | mando R | `BP_ObjMandoRV7_SC` | derecha | `PoseMando` |
| 1 | mando L | `BP_ObjMandoLV7_SC` | izquierda | Espejo(`PoseMando`) ∘ K1 |
| 2 | sensor R | `BP_ObjSensorV7_SC` | derecha | `PoseSensor` |
| 3 | sensor L | `BP_ObjSensorV7_SC` | izquierda | Espejo(`PoseSensor`) |
| 4 | paleta | `BP_TBPaletteV7_SC` | izquierda (perilla `ManoPaleta`) | Espejo(`PosePaleta`) ∘ K2 |
- **Cada ranura tiene mano fija**: solo esa mano la toma (más simple que hoy: se va `Mano<e>` y la ranura `Obj3` escondida). Si una mano que ya tiene objeto toca otro **suyo**, se intercambian como hoy (Desarmar → vuelve a su base → se rearma **en silencio**).
- **Mismos estados y mismo único escritor** de la visibilidad de las manos que en TK-38. Con las correcciones de hoy: la mano correcta (0 = derecha) y `IsValid` del grip antes del toque.
- **Punta:** el lab tiene un `StaticMeshComponent` `Punta` (`SM_Tip`), que cuelga del mando R con `PuntaPose` cuando el mando está en la mano. No se toca la BP de ANI.

### E. La paleta interactiva (TK-18b en el lab)
- **Antes, TK-18b (scripts ya probados en seco):** `tk18b_paleta.py` en sus fases `leer_arte` → `crear_arte` (`BP_DrawPaletteV7_SC`) → `crear_tbpal` (`BP_TBPaletteV7_SC`), un asset por corrida. `montar` (TBDirectorV7) **no** hace falta para el lab.
- **En el lab:** la ranura 4 es la paleta V7 (para tocar). Para que reaccione hay que llamar a `TBTool.Setup(Palette, TipComp)`. El lab tiene su propio **`BPC_TBTool_NC`** (componente del plugin, sin modificarlo) y, cuando la paleta y el mando R están los dos en sus manos, llama `Setup(paleta, Punta)`. Así corren la `ArtSense` V7 (zonas), `ArtPush` y la elevación y el brillo de `V7PalTick`, iguales a la obra.
- **`sondear` decide** si `BPC_TBTool_NC` vive solo (sin `BP_TBDirector_NC` como dueño: ¿castea `GetOwner`?, ¿necesita el pawn o el director para el trazo?). **Plan B** si no puede: la paleta con `bDebugTip`, con el lab como único escritor de `DebugTipLocal` = la punta en el marco de la paleta. Así se ven el hover, la elevación y la perilla sobre el arco. Las acciones (`ArtColorAct`…) se protegen con `IsValid(TBTool)` en `V7ArtSense`, que es de la hija V7, no del plugin.
- **Dibujar** (trazos con el gatillo) queda **fuera** de TK-39, salvo que con `BPC_TBTool_NC` salga solo.

## Fases del script `src/mec/tk39_lab2.py` (< 60 s cada una, un asset por corrida, sin PIE adentro, `plano()` en el return)
1. `sondear` (neutro, lectura): ¿se crea un DataAsset por MCP? (si no, plan B CDO) · ¿un `Set` de BP sobre el DA lo marca sucio? (se prueba en `da`) · dependencias de `BPC_TBTool_NC` (casts de `GetOwner`, variables de objeto que espera) · `SM_Tip` (malla, material y relativa en el TBDirector de `V7_Surrounding`) · malla y material de la mano de IC en `BP_ManosV7_SC` · ids de `AddChildActorComponent`/`SetChildActorClass`/`CallInEditor`.
2. `da_clase` → `da_asset` (con los valores de `tk38_poses_final.json` + la punta; `Espejo` 0/1/2).
3. TK-18b: `tk18b_paleta.py` `leer_arte` → `crear_arte` → `crear_tbpal` (los tres, de a uno).
4. `lab_estructura` (neutro): variables nuevas (5 ranuras, `PoseMando/Sensor/Paleta`, `Base0..4`, `ManoPaleta`, `Espejo`, referencia al DA) y componentes (raíces `PF*`/`GR*`/`PO*` con las mallas de vista previa, todas `bHiddenInGame`; 6 manos; `PrevPunta`; `Punta` y `TBTool` de juego). Se borran las variables que ya no se usan (`Mano<e>`, `Pose<e>_<k>R/L`, `Origen<e>_<k>`, `PoseFuente<e>`; la elección de fuente pasa al DA). Compila.
5. `lab_grafos` (neutro, varias corridas): **vacía y reescribe** las funciones del lab, igual que con los Toque hoy (nunca un `write_graph_dsl` sobre un grafo con nodos): `LabPrev` (CS), `Espejo`, `PoseDe(ranura)`, `LabInit`, `LabPawn`, `Paso0..4`, `Toque0..4`, `LabTick`, `Gatillo`, `PuntaPaleta`, `CargarPoses`/`GuardarPoses` (CallInEditor). Log del compile limpio → guarda.
6. `colocar` (Test_V7Objetos): `Base0..4` en dos filas (los 3 TargetPoint quedan, con tag `TestOnly`, sin borrar), `Cargar poses` desde el DA, conteo (21 → 21) y guardado.
7. **Verificación:** recorte del editor (5 flotantes nuevos y 3 pares de manos; R y L espejados) · PIE (StartPIE aparte, lecturas cortas): toque de cada ranura con su mano, la relativa al grip = `PoseDe` (L = espejo ∘ K), intercambio, mano oculta/visible. Paleta: la punta llevada por script al centro de cada tecla → `HoverC/HoverB/HovUndo/HovSlider`, elevación y perilla sobre el arco. A 1 cm afuera no pasa nada. Captura de juego: Simulate (los 5 flotando) + un recorte del banco de manos.

## Punto seguro
Después de la fase 4 (estructura compilada y guardada, sin grafos nuevos), el lab de TK-38 sigue andando (las funciones viejas no se tocan hasta la fase 5). Después de cada función reescrita, el BP compila.

## REV (17:00): aprobado con una condición 🔴
- 🔴 Vista previa **sin ChildActor**: mallas con `bHiddenInGame` (en C, ya aplicado). Lo mismo para las manos de referencia y la punta.
- Aprobados: `DA_PosesManoV7` como fuente única; perillas como borrador con Guardar/Cargar y aviso si no se guardó; el espejo con K por objeto; el plan B con `bDebugTip`.
- Las variables se borran **con el nivel neutro abierto** y después se relee la instancia del lab en `Test_V7Objetos`.

## Para REV (propuesta original)
- La vía de "una fuente": el DA como fuente, perillas en la instancia del lab para ver en vivo y un botón `Guardar`. Mientras no se guarde, en PIE manda la perilla y avisa en pantalla.
- El espejo con `K` por objeto (0/1/2), deducido de cómo se exportaron las mallas, en vez de guardar dos poses.
- Plan B de la paleta (`bDebugTip`) si `BPC_TBTool_NC` no vive sin el director.
- La vista previa con ChildActor (y su riesgo de que en el editor se vean desarmados).

## Hecho (17:45 fase 1 · 18:40 fase 2) y listo para el próximo turno (19:00, sin editor)
- **Fase 1** (ver TURNO 17:45): 5 ranuras de mano fija, perillas `PoseMando`/`PoseSensor` (derecha) y `PosePaleta` (izquierda) + `Base0..4`, espejo con K, vista previa en el CS (38 mallas `bHiddenInGame`). Por el recorte del director, sin DataAsset: la fuente es la instancia del lab.
- **Fase 2** (ver TURNO 18:40): `BP_DrawPaletteV7_SC` (arte V7) en la ranura 4, `Punta` en el mando R (`PuntaPose`) y `Paleta(Dt)` con las zonas de TK-18b. El lab es el único escritor del estado del arte. PIE: hover y elevación de tecla verificados.
- **Listo para correr cuando Beltrán salga del editor** (todo probado en seco):
  1. **D25, arco de tinta viejo**: lo crea el padre en runtime (`InitArt → InkBuild → InkEnsure`, un `ProceduralMeshComponent` en la variable `InkArc`), así que no se oculta por plantilla. `src/mec/tk39_arte_fases.py`: fase `getters` (resuelve una vez los 15 getters + `InkArc` → `out/tk39_getters.json`) y fase `tinta` (`V7Tinta`: si `InkArc` es válido, `SetVisibility(InkArc, bShowInkArc)`, enganchada **después** de `V7PalTick` en el Tick; CDO `bShowInkArc` false; compila; guarda). El lab no cambia.
  2. **Prueba del fader y del ERASER**: `src/mec/tk39_prueba_paleta.py` (StartPIE aparte; cada PASO < 5 s). `preparar` → `ir` C2 + `leer` (calibra `SIGNO_X`: hoy la punta cayó en la tecla 1 al apuntar a la 2) → `fader_bajo`/`medio`/`alto` (esperado Thickness ≈ 0,08 / 0,50 / 0,92 y la perilla sobre el arco) → `erase` (HoverUndo true, UndoPulse 1) → `fuera` (todo en −1/false, UndoPulse baja a 0). El delta del grip se calcula en el script con la matriz de UE (la misma que `FRotationMatrix`, verificada).
  3. **Corridas partidas**: el arte en 7 fases cortas (`getters`, `base`, `apply`, `tecla`, `tick`, `enganche`, `tinta`; antes eran 2 de 55,6 y 60,7 s) y las funciones del lab de a una con `src/mec/tk39_escribir.py` (`VACIAR` para reescribir).
- **Errores de hoy que quedan anotados:** (a) el id de nodo de una variable pierde el `_`; (b) nada después de un `IsValid` en la misma línea; (c) un cast con ejecución que falla (objeto sin el componente) corta la función entera; (d) los componentes nativos del lab se leen como `Variables|Default|Get<Nombre>`; (e) `bHiddenEd` no está expuesto por MCP; (f) en PIE, los avisos "Accessed None" del BP llegan como error de la llamada y tapan el resultado: detener PIE para leer.

## Listo para aplicar después de la prueba de Beltrán (21:05, sin editor, probado en seco)
- **(1) Guardas `IsValid` sobre `Obj0..4`** (`src/mec/tk39_gen_fase5.py` → `out/tk39_dsl_f5.json`): `Paso0..4`, `Toque0..4`, `Paleta` (Obj4 y Obj0) y `PerlaTinte` (Obj4), con todo el cuerpo dentro de "Is Valid", la única sentencia de la función (12 funciones, balanceadas). `LabPrev` (CS) **no** lee objetos: no cambia. Se aplica con `src/mec/tk39_escribir.py`, `FUENTE='tk39_dsl_f5.json'` y `VACIAR=True`, **una función por corrida** (Paleta sola: ~50 s).
- **(2) Ajustes según Beltrán** (`src/mec/tk39_ajustes.py`; no toca los materiales de MAT, solo MI hijas en ObraV7 y valores de BP de MEC):
  - `leer`: primero, para saber qué parámetros existen (materiales de la paleta y del mando, `AnimRate`/`KeyLift`/`HoverLift` del arte y `armarDur` de su armado).
  - **Saturación de las teclas** contra el pastel del video: `mi_paleta` (`MI_PaletteTerr4_V7_SC` con `PARAM` = `VALOR`) y después `tk39_arte_fases.py` fase `apply` con `MAT` = esa MI (vaciando `V7PalApply`). Si el material no tiene un parámetro de saturación, lo tiene que exponer MAT.
  - **Teclas +0,25 s tarde**: `valor` con `CAMPO='armarDur'` (1,5 → 1,25 en el armado del arte) o `CAMPO='AnimRate'` (14 → ~20: las teclas suben antes). Cuál de los dos depende de si el retraso es la aparición de las piezas o su subida.
  - **Tinte de la perla** (hoy M.r × 0,55): `mi_perla` (`MI_Mando2Perla_SC`, hija de `MI_Mando2_SC`, en `Punta` y `PrevPunta`). ⚠ Solo si el 0,55 es un parámetro (lo dice `leer`); si está fijo en `M_Mando2_SC`, lo tiene que exponer MAT.

## Variantes del SK de la paleta para el control causal (23:10, sin editor, CONGELADO)
- ART dejó a las 19:07 en `import_cm/PaletaDibujo/variantes/`: (a) `SK_PaletteTerr4_SC.fbx` (triangulada, sin aplicar modificadores, cm) y (b) `SK_PaletteTerr4_SC.glb` (glTF, morph targets glTF, en metros). Medí (a) fuera del editor con `src/mec/fbx_shapes.py`: los mismos deltas (0,35–0,65 cm y rampa 3,4).
- Script `src/mec/tk39_variantes.py` (probado en seco): una variante por corrida (`ARCHIVO`), como copia en `PaletaDibujo/_tmp41/SK_PaletaVar_<nombre>_<ext>`. El FBX va con el esqueleto de `SK_PaletteTerr4_SC` (igual que la copia de `_tmp40`) y el GLB con esqueleto propio (viene en metros). Defaults del FBX con morphs activos (umbral 0,0001, normales y tangentes importadas) **y restaurados siempre al final**, pase lo que pase con el import. Devuelve morphs (contra los 14 nombres), vértices, caja y esqueleto, y guarda la copia.
- Orden cuando Beltrán salga: `ARCHIVO='SK_PaletteTerr4_SC.fbx'` → `ARCHIVO='SK_PaletteTerr4_SC.glb'` → ANI repite el control 0/1 (`plano_rampa`) sobre `_tmp40` (la copia del FBX de antes), y las dos de `_tmp41`. Ninguna toca `SK_PaletteTerr4_SC` ni nada referenciado.

## Normales del plato con surcos a 0,1/0,3 s (23:40, sin editor, probado en seco)
- Causa (ART, reproducida en Blender): el morph mueve los vértices, pero las normales importadas son las del plato con terrazas. En TK-12 el SK se reimportó con `FBXNIM_ImportNormalsAndTangents` (normales del FBX, como pedía el LEEME), y con esa opción los morphs no traen normales propias. Arreglo: `FBXNIM_ComputeNormals`.
- `src/mec/tk39_tmp42.py`:
  - `importar`, en una llamada: defaults del FBX con morphs activos, umbral 0,0001 y ComputeNormals; copia `PaletaDibujo/_tmp42/SK_PaletteTerr4_SC_CN` desde `import_cm`, con el esqueleto existente (las tomas `A_PaletteTerr4_*` le sirven); restaura los defaults del proyecto (false · 0,015 · ComputeNormals); comprueba los 14 morphs y el `AssetImportData`; guarda. Si un error de la herramienta corta el script, correr `restaurar`.
  - Si QA pasa la hoja (0,1 y 0,3 s lisos, 1,6 s comparable al aprobado), hay dos opciones:
    - **A** (no toca el original): `mover` → `PaletaDibujo/SK_PaletteTerr4_SC_CN`, y `apuntar` con `BP='arte'` (`BP_DrawPaletteV7_SC`), `'ani'` (`BP_ObjPaletaV7_SC`) y `'lab'` (`MF4_0`/`MP4_0`, la vista previa del lab), una BP por corrida y con el neutro abierto.
    - **B** (el original en su lugar): `preparar_reimport` pone ComputeNormals en su `AssetImportData`, y después alguien hace Reimport a mano con `import_cm/PaletaDibujo/SK_PaletteTerr4_SC.fbx` (`sourceData` está vacío). Con B no cambia ninguna referencia: sirve también para los niveles de MAT y de ANI.

## Corrección por mano en el mando L y el sensor L + LAB GRIP (01:00, sin editor, probado en seco)
- `AjusteDerecha` (A) ya corrige la paleta en la derecha. En la izquierda va **D = espejo(A⁻¹)**. Verificado numéricamente: con el valor por defecto, D = 13,66° (loc 0,167; −1,563; −0,366) y **el mando L corregido coincide exacto con la pose L medida del SeqRig** de la Obra a partir de la R. La inversa se arma con nodos ya probados en el lab (`InverseTransformLocation`/`InverseTransformDirection` + `MakeRotFromXZ`), sin `InvertTransform`.
- `src/mec/tk39_gen_fase8.py` → `out/tk39_dsl_f8.json`: `PoseDe1 = Compose(espejo(PoseMando) ∘ K1, D)` y `PoseDe3 = Compose(espejo(PoseSensor), D)`; `GripPrint` cada 1 s: `LAB GRIP R rot …` y `LAB GRIP L rot …` (rotación de mundo de cada grip), con `IsValid`.
- `src/mec/tk39_ajuste_l.py` con el neutro abierto: `ids` (resuelve con `find_node_types` el rotador a texto, `Append` y `GetWorldRotation`) → `poses` (vacía y reescribe PoseDe1/PoseDe3) → `print` (variable `GripT`, escribe `GripPrint`, la engancha después de `PerlaTinte`, compila y guarda). Una perilla para las tres: `AjusteDerecha`.
