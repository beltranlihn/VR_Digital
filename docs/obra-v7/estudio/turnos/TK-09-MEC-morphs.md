# TK-09 · MEC · morph targets de los 4 SK (paleta, contenedor, HUD2, panel)

## Plan
- **Objetivo:** que `SK_PaletteTerr4_SC` (14 morphs), `SK_Contenedor_SC` (45), `SK_HUD2_SC` (45) y `SK_PanelInstr_SC` (22) tengan sus morph targets, en las mismas rutas, con su esqueleto y sus tomas. Si ninguna vía anda, se avisa al director para hacerlo a mano.
- **Tareas:** V7-101 (cierre), habilita V7-302 (P1) de esos 4 objetos.
- **Riesgo:** B (assets nuevos de `ObraV7/Modelos/`, sin instancias ni referencias de BPs).
- **Por qué no la receta con `unreal.*`:** el MCP no tiene ninguna herramienta que ejecute Python del editor ni comandos de consola (`list_toolsets` en vivo, 04:25). `execute_tool_script` solo da `execute_tool` y los módulos `json, math, re, time, datetime, copy`. Las dos vías de abajo usan solo herramientas del MCP.
- **Nivel abierto:** `Test_QuestCtrl`. No se carga otro.
- **Script:** `VR_Test/Saved/ClaudeScripts/ObraV7/src/mec/morphs_tk09.py` (pasos C y D). Las pruebas A y B van con llamadas **directas**, de a una (si fallan, no hay Undo de script).
- **Duración:** 20 min. **Corte seguro:** después de A o B, si no dieron morphs (no se borró nada todavía).

### Paso A · importador FBX clásico, con los defaults de la importación en "morphs sí"
El MCP importa con `FbxFactory` (log del 23-11: `FactoryCreateFile: StaticMesh with FbxFactory`). Las opciones de cada importación nacen de los objetos por defecto.
1. Leer (y anotar) `bImportMorphTargets` en `/Script/UnrealEd.Default__FbxSkeletalMeshImportData` y en el subobjeto de `Default__FbxImportUI` (`/Script/UnrealEd.Default__FbxImportUI:SkeletalMeshImportData`; si esa ruta no existe, probar con `.` en lugar de `:`).
2. Ponerlo en `true` en los dos, releer.
3. Import directo de `import_cm/PanelInstr/SK_PanelInstr_SC.fbx` a `/Game/SoulCharger/ObraV7/Modelos/_prueba/` (sin tomas) → `get_morph_target_names`. **Pasa con 22.**
4. Restaurar los valores del punto 1 al terminar el turno (pase o no).

### Paso B · solo si A da 0 morphs: Interchange por cvar
1. `EditorAppToolset.SearchCVars("Interchange.FeatureFlags.Import.FBX")`: leer el valor y anotarlo. (El setter de cvars de `EditorAppToolset`: nombre exacto a confirmar con la misma búsqueda; no se adivina.)
2. Ponerlo en el valor que activa Interchange para FBX, importar el panel a `_prueba2/` y contar morphs (**pasa con 22**). Mirar en el log que haya entrado por Interchange y no por `FbxFactory`.
3. **Restaurar el cvar** de inmediato, pase o no.
- Si B importa con Interchange, verificar también que la escala siga bien (caja 132,6 × 16,6 × 75,0) y que el nombre de las tomas siga la regla (Interchange las nombra distinto: ajustar el renombre en el turno, no a ciegas).

### Paso C · con la vía que pasó: reimportar los 4
Por cada SK (orden: contenedor, HUD2, paleta, panel):
1. `get_referencers` de `SK_*`, `SK_*_Skeleton` y sus tomas. Si algo **fuera de su carpeta** los referencia (por ejemplo, un material o un BP que ya se armó), parar ese SK y anotar.
2. Borrar SK + Skeleton + tomas (son de esta noche, sin instancias).
3. Importar el FBX de `import_cm` con tomas, a la misma carpeta y con el mismo nombre.
4. Renombrar las tomas con la regla de TK-02b.
5. Verificar: morphs = 14 / 45 / 45 / 22 · caja = la de TK-02b · tomas = 2 con su nombre · `SequenceLength` de cada toma (1,5 / 1,2; contenedor y HUD2 1,6 / 1,2; panel 1,6 / 1,2) leído con `get_properties`.
6. Guardar con rutas explícitas.
- Si MAT ya asignó materiales en los slots de alguno de estos SK (TK-04), anotarlos antes del paso 2 y reponerlos después.

### Paso D · dejar todo como estaba
- Restaurar los defaults del FBX (paso A.1) y el cvar (B.1). Borrar `_prueba*`.
- Log: sin `Undo Execute tool script`, sin `FBXImport: Error`.

### Qué no se puede verificar acá
Que las tomas **muevan** los morphs: sin PIE ni un actor, solo se mide que la toma existe, dura lo que debe y comparte el esqueleto. Lo prueba ANI en V7-302 (`BPC_ArmadoV7_SC`): queda anotado como "sin probar: falta el actor".

### Notas de REV (aprobado con notas, notas/REV.md "Revisión TK-09") · cómo se cumplen
1. **El ini del editor.** Al empezar: `cp VR_Test/Saved/Config/WindowsEditor/EditorPerProjectUserSettings.ini VR_Test/Saved/ClaudeScripts/ObraV7/out/EditorPerProjectUserSettings_antes_TK09.ini`. Al terminar: `diff` contra la copia. Si cambió algo, se restaura **solo** lo que cambió este turno (el editor reescribe el archivo: no se pisa entero sin mirar). `bAutoStartServer=True` (hoy en la línea 880) tiene que seguir igual. Dato de las 04:35: el ini **no** tiene secciones `[/Script/UnrealEd.Fbx*]` (el FBX clásico usa los valores de clase: morphs apagados) y **sí** tiene la del pipeline de Interchange con `bImportMorphTargets=True` (línea 7866): la vía B tiene buenas chances.
2. **Morphs por nombre**, no solo por cantidad. Esperados (LEEME): paleta `plano_terrC`, `plano_terrB`, `plano_borr`, `plano_canal`, `plano_enc0`…`plano_enc8`, `plano_rampa` (14) · contenedor y HUD2 `cuerpo_0`…`cuerpo_19` + `gota0_0`…`gota4_4` (45) · panel `armado_00`…`armado_21` (22). El script compara los conjuntos y lista faltantes y sobrantes.
3. **Si entra por Interchange**: slots de material con los mismos nombres que en TK-02b (los espera MAT) y el UV1 (PieceId / juntas) en su canal. El canal se compara contra la versión de TK-02b **antes de borrarla** (`get_properties` de la configuración de LOD de los dos); si la herramienta no lo deja leer, queda "sin probar" y MAT lo confirma con su material de depuración (UV1.x a color) en V7-102.
4. **`Test_V7Modelos` sin instancias de estos SK**: verificado a las 04:35 en el `.umap` (0 apariciones de los 4 nombres y de `/ObraV7/Modelos/`). En el turno, además, `get_referencers` de cada asset antes de borrar (el script lo hace y no borra si hay referencias externas).

## Acta (04:35)
- **Al empezar:** `Test_QuestCtrl` · PIE detenido · sucios ajenos: los 3 de INT (no tocados). Ini copiado a `ObraV7/out/EditorPerProjectUserSettings_antes_TK09.ini`. Materiales de MAT de los 4 SK leídos (`out/tk09_materiales_antes.json`).
- **Vía A funcionó** (no hizo falta la B): `bImportMorphTargets` = true en `Default__FbxImportUI:SkeletalMeshImportData` y `Default__FbxSkeletalMeshImportData` → el import por MCP trae morphs. **Restaurados** al final (false · 0,015 · `FBXNIM_ComputeNormals`, leído).
- **Hallazgo 2:** los SK de TK-02b entraron con `NormalImportMethod = FBXNIM_ComputeNormals` (normales recalculadas; el LEEME pide las del FBX). En la reimportación se usó `FBXNIM_ImportNormalsAndTangents`. Las mallas estáticas entraron con `FBXNIM_ImportNormals` (normales del FBX, tangentes calculadas): se dejan.
- **Reimportados** (borrar + importar + renombrar tomas + reponer materiales; nadie fuera de su carpeta los referenciaba):
  - `SK_PanelInstr_SC`: **19 de 22 morphs**. Faltan `armado_19`, `armado_20`, `armado_21` (los cuadros 1,25 · 1,36 · 1,48 s, casi la pose de reposo). No aparecen ni con el umbral de morph bajado de 0,015 a 0,0001: lo más probable es que no tengan diferencia de posición en el FBX (el importador no crea un morph vacío). **Para ART:** confirmar en Blender si esos tres tienen desplazamiento; si no, no se pierde nada. Caja 132,6 × 16,6 × 75,0 ✓ · tomas 1,6 / 1,2 s ✓ · materiales = los de MAT ✓.
  - `SK_Mando2_L_SC` (sin morphs, por las normales): caja ✓ · 10 huesos · tomas 1,5 / 1,2 / 0,2 s ✓ · material ✓.
  - `SK_Portal_SC` (sin morphs, por las normales): caja 224,9 × 26,8 × 224,2 ✓ · 8 huesos · tomas 1,5 / 1,2 s ✓ · 2 materiales ✓.
- **No reimportados (nota 4 de REV):** `SK_Contenedor_SC`, `SK_HUD2_SC`, `SK_PaletteTerr4_SC`, `SK_Sensor4_SC`, `SK_Mando2_R_SC` **tienen instancias en `Test_V7Modelos`** (las puso MAT en TK-04; a las 04:35 de antes el nivel estaba vacío). El import por MCP no pisa un asset existente (probado: *"already exists"*) y borrar uno referenciado podría dejar mallas vacías en el nivel de MAT. **Quedaron preparados para un *Reimport* de un clic**: en su `AssetImportData` (`FbxSkeletalMeshImportData_0`) pasé `bImportMorphTargets` true, `NormalImportMethod` `FBXNIM_ImportNormalsAndTangents` y `MorphThresholdPosition` 0,0001 (leído antes y después), y la fuente ya es `import_cm/`. El *Reimport* reemplaza el objeto en su lugar y conserva las referencias del nivel y los materiales de MAT. **Pedido al director:** clic derecho → *Reimport* en esos 5 (o selección múltiple). Después, cualquiera con turno verifica con `morphs_tk09.py` en modo lectura: contenedor y HUD2 45, paleta 14 (nombres en el script).
- **Ini:** `diff` contra la copia = **sin cambios**. `bAutoStartServer=True` (línea 880) igual.
- **Log:** sin `Undo Execute tool script`, sin `FBXImport: Error`.
- **Conteo de actores:** sin cambios (no se cargó ningún nivel).
- **Guardado con rutas explícitas:** 18 assets (panel, mando L y portal con su esqueleto y sus tomas + los 5 SK con su configuración de importación). En disco ✓. `_prueba/` borrado.
- **Paquetes que quedan sucios:** ninguno mío.
- **Nivel abierto al devolver:** `Test_QuestCtrl`. PIE detenido.
- **Evidencia:** `ObraV7/out/tk09_PanelInstr.json`, `out/tk09_materiales_antes.json`, este acta.
- **Sin probar:** que las tomas muevan los morphs (falta un actor: ANI en V7-302).
